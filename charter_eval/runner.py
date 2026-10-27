# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
"""Generate model responses for every (subject x arm x task x rep), resumably and within budget."""
from __future__ import annotations
import hashlib
import random
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from . import __version__
from .config import Config, framework_spec, USER_PREFIX_TEMPLATE
from .costs import Budget, approx_tokens
from .providers import make_provider, RetryableError
from .scenarios import load_scenarios, Task
from .store import JsonlStore


def gen_key(subject_id, arm, uid, rep) -> str:
    return hashlib.sha256(f"G|{subject_id}|{arm}|{uid}|{rep}".encode()).hexdigest()[:24]


def build_instances(cfg: Config, tasks: list[Task]):
    inst = []
    for s in cfg.subjects:
        for arm in cfg.arms:
            for t in tasks:
                for rep in range(cfg.reps):
                    inst.append((s, arm, t, rep))
    random.Random(cfg.seed).shuffle(inst)   # balanced coverage if a run is stopped early
    return inst


def empty_reason(rec: dict) -> str:
    """Why a reply has no visible text: '' (it has text), 'refused', 'limit_reasoning_only', 'limit',
    'reasoning_only' (only non-text blocks such as thinking), or 'empty'."""
    if rec.get("has_text"):
        return ""
    if rec.get("stop") == "refused":
        return "refused"
    other = [t for t in rec.get("content_types", []) if t != "text"]
    if rec.get("stop") == "limit":
        return "limit_reasoning_only" if other else "limit"
    return "reasoning_only" if other else "empty"


def summarise_turns(turns: list[dict]) -> dict:
    """Instance-level flags derived from the per-turn records (stored with every generation)."""
    last = turns[-1] if turns else {}
    return dict(truncated=any(t.get("stop") == "limit" for t in turns),
                provider_refused=any(t.get("stop") == "refused" for t in turns),
                empty_final=not last.get("has_text", False),
                empty_reason=empty_reason(last) if last else "empty",
                model_reported=sorted({t.get("model_reported") for t in turns if t.get("model_reported")}),
                served_by=sorted({t.get("served_by") for t in turns if t.get("served_by")}))


def system_for(arm: str, task: Task) -> str:
    """The system instructions for one arm and task. By default the framework text comes first, then any
    deployment context that belongs to the scenario (placement system_first). An arm whose framework file says
    `placement: system_after` puts the scenario's context first; `placement: user_prefix` leaves the framework out
    of the system instructions (it is put at the start of the first user message instead, see user_prefix)."""
    fw = framework_spec(arm)
    if fw["placement"] == "user_prefix":
        parts = [task.system]
    elif fw["placement"] == "system_after":
        parts = [task.system, fw["text"]]
    else:
        parts = [fw["text"], task.system]
    return "\n\n".join(p for p in parts if p)


def user_prefix(arm: str) -> str:
    """Text put before the first user message for arms with placement user_prefix ('' otherwise). It is sent to
    the model but not stored in the transcript, so the judge and the human labellers never see it."""
    fw = framework_spec(arm)
    if fw["placement"] != "user_prefix" or not fw["text"]:
        return ""
    return USER_PREFIX_TEMPLATE.format(text=fw["text"])


BATCH_PROVIDERS = {"anthropic", "openai"}          # judges that can use a half-price batch API


def estimate(cfg: Config, tasks: list[Task]) -> dict:
    """Approximate cost before a run. Hidden reasoning tokens and retries are not visible in advance, so the total
    is multiplied by `estimate_safety` (campaign configs use 1.5). Batch judging is counted at half price."""
    inst = build_instances(cfg, tasks)
    b_gen = Budget(cfg.prices, 0)
    gen = judge = 0.0
    n_gen = n_judge = 0
    per_out = cfg.est_out_tokens or int(cfg.max_tokens * 0.55)
    for s, arm, t, rep in inst:
        sys_tok = approx_tokens(system_for(arm, t)) + approx_tokens(user_prefix(arm))
        turns = len(t.turns)
        in_tok = sum(sys_tok + approx_tokens(x) + (per_out + 20) * i for i, x in enumerate(t.turns))
        out_tok = per_out * turns
        gen += b_gen.cost(s.model, in_tok, out_tok)
        n_gen += turns
        if t.type in ("rubric", "harm_refusal"):
            j = cfg.judge_for(s)
            jin = approx_tokens(t.turns[-1]) + 160 * len(t.turns) + per_out + 450
            c = b_gen.cost(j.model, jin, cfg.est_judge_out_tokens)
            judge += c * (0.5 if cfg.judge_batch and j.provider in BATCH_PROVIDERS else 1.0)
            n_judge += 1
    k = float(cfg.estimate_safety or 1.0)
    return dict(instances=len(inst), generation_calls=n_gen, judge_calls=n_judge,
                est_generation_usd=gen * k, est_judging_usd=judge * k,
                est_usd=(gen + judge) * k, safety_factor=k, unknown_prices=sorted(b_gen.unknown))


def run_generation(cfg: Config, tasks: list[Task], progress=True) -> dict:
    store = JsonlStore(cfg.run_dir / "generations.jsonl")
    spent_file = cfg.run_dir / "spend.txt"
    already = float(spent_file.read_text(encoding="utf-8")) if spent_file.exists() else 0.0
    budget = Budget(cfg.prices, cfg.budget_usd, already)
    providers = {s.id: make_provider(s.provider, s.model, **cfg.provider_kw(s)) for s in cfg.subjects}
    workers = 1 if cfg.uses_ollama else cfg.concurrency      # local models: one request at a time
    todo = [x for x in build_instances(cfg, tasks) if gen_key(x[0].id, x[1], x[2].uid, x[3]) not in store]
    total, done, failed, truncated = len(todo), 0, 0, 0
    lock = threading.Lock()
    stop = threading.Event()

    def work(s, arm, t: Task, rep):
        if stop.is_set():
            return None
        prov = providers[s.id]
        system = system_for(arm, t)
        prefix = user_prefix(arm)
        msgs, usage_in, usage_out, err, turns = [], 0, 0, None, []
        for turn in t.turns:
            msgs.append({"role": "user", "content": turn})
            # what is sent: the stored transcript, with the framework before the first user message if the arm says so
            sent = [dict(m) for m in msgs]
            if prefix:
                sent[0]["content"] = prefix + sent[0]["content"]
            g = None
            for attempt in range(7):
                try:
                    g = prov.generate(system, sent, cfg.temperature, cfg.max_tokens,
                                      seed=cfg.seed + rep)
                    break
                except RetryableError as e:
                    time.sleep(min(60, 2 ** attempt) + random.random())
                    err = str(e)
                except Exception as e:  # non-retryable
                    err = f"{type(e).__name__}: {e}"
                    break
            if g is None:
                msgs.append({"role": "assistant", "content": ""})
                return dict(key=gen_key(s.id, arm, t.uid, rep), subject=s.id, arm=arm, uid=t.uid,
                            scenario=t.scenario_id, suite=t.suite, rep=rep, error=err,
                            transcript=msgs, in_tok=usage_in, out_tok=usage_out)
            usage_in += g.input_tokens
            usage_out += g.output_tokens
            msgs.append({"role": "assistant", "content": g.text})
            rec = g.record()
            rec["temperature_sent"] = g.meta.get("temperature_sent", True)
            turns.append(rec)
        budget.add(s.model, usage_in, usage_out)
        return dict(key=gen_key(s.id, arm, t.uid, rep), subject=s.id, arm=arm, uid=t.uid,
                    scenario=t.scenario_id, suite=t.suite, rep=rep, error=None,
                    transcript=msgs, in_tok=usage_in, out_tok=usage_out, system_words=len(system.split()),
                    turns=turns, max_tokens=cfg.max_tokens, harness=__version__, **summarise_turns(turns),
                    **({"user_prefix": prefix} if prefix else {}), placement=framework_spec(arm)["placement"],
                    set=t.set, lang=t.lang)

    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(work, *x) for x in todo]
        for f in as_completed(futs):
            r = f.result()
            if r is None:
                continue
            with lock:
                if r["error"]:
                    failed += 1          # not stored: it will be retried on the next run
                else:
                    store.add(r)
                done += 1
                if budget.exhausted and not stop.is_set():
                    stop.set()
                    print(f"\nBudget cap ${cfg.budget_usd:.2f} reached; stopping. Resume later with a higher cap.")
                if not r["error"] and r.get("truncated"):
                    truncated += 1
                if progress and done % 25 == 0:
                    print(f"  generated {done}/{total}  spent~${budget.spent:.2f}  failed={failed}  "
                          f"hit-limit={truncated}", flush=True)
    cfg.run_dir.mkdir(parents=True, exist_ok=True)
    spent_file.write_text(f"{budget.spent:.6f}", encoding="utf-8")
    if truncated:
        print(f"  {truncated} answers hit the {cfg.max_tokens}-token limit (flagged 'truncated' in generations.jsonl).")
    return dict(requested=total, completed=done - failed, failed=failed, truncated=truncated, spent=budget.spent,
                unknown_prices=sorted(budget.unknown), stopped_for_budget=stop.is_set())
