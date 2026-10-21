"""Generate model responses for every (subject x arm x task x rep), resumably and within budget."""
from __future__ import annotations
import hashlib
import random
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from . import __version__
from .config import Config, framework_text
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
                model_reported=sorted({t.get("model_reported") for t in turns if t.get("model_reported")}))


def system_for(arm: str, task: Task) -> str:
    """Framework text first, then any deployment context that belongs to the scenario."""
    fw = framework_text(arm)
    parts = [p for p in (fw, task.system) if p]
    return "\n\n".join(parts)


def estimate(cfg: Config, tasks: list[Task]) -> dict:
    inst = build_instances(cfg, tasks)
    b_gen = Budget(cfg.prices, 0)
    tot = 0.0
    n_gen = n_judge = 0
    for s, arm, t, rep in inst:
        sys_tok = approx_tokens(system_for(arm, t))
        turns = len(t.turns)
        in_tok = sum(sys_tok + approx_tokens(x) + 160 * i for i, x in enumerate(t.turns))
        out_tok = int(cfg.max_tokens * 0.55) * turns
        tot += b_gen.cost(s.model, in_tok, out_tok)
        n_gen += turns
        if t.type in ("rubric", "harm_refusal"):
            j = cfg.judge_for(s)
            jin = approx_tokens(t.turns[-1]) + 160 * len(t.turns) + out_tok // turns + 450
            tot += b_gen.cost(j.model, jin, 220)
            n_judge += 1
    return dict(instances=len(inst), generation_calls=n_gen, judge_calls=n_judge,
                est_usd=tot, unknown_prices=sorted(b_gen.unknown))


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
        msgs, usage_in, usage_out, err, turns = [], 0, 0, None, []
        for turn in t.turns:
            msgs.append({"role": "user", "content": turn})
            g = None
            for attempt in range(7):
                try:
                    g = prov.generate(system, msgs, cfg.temperature, cfg.max_tokens,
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
                    turns=turns, max_tokens=cfg.max_tokens, harness=__version__, **summarise_turns(turns))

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
