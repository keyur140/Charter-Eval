# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
"""The run card (harness 1.2): a one-page, automatically written record of what a run was and how it went.

It is built only from the frozen config and the stored per-answer records, never typed by hand, so it cannot drift
from what actually happened. `report` writes RUN_CARD.md and run_card.json into the run folder.
"""
from __future__ import annotations
import datetime
import hashlib
import json
from collections import Counter
from pathlib import Path
from . import __version__
from .authorship import AUTHOR, author_line
from .config import ROOT, Config, company_of, framework_spec
from .store import JsonlStore

EVIDENCE_FILES = ["FREEZE.json", "generations.jsonl", "judgments.jsonl", "judgments_j2.jsonl", "judgments_retest.jsonl",
                  "blindcheck.jsonl", "scenario_scores.csv", "instance_scores.csv", "analysis_primary.csv",
                  "human_agreement.json", "judge_agreement.json", "blindcheck.json", "retest.json", "report.md"]
SPEND_FILES = {"generation": "spend.txt", "judging": "spend_judge.txt", "second judge": "spend_judge2.txt",
               "blinding check": "spend_blind.txt", "judge retest": "spend_judge_retest.txt"}


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _read_float(p: Path) -> float:
    try:
        return float(p.read_text(encoding="utf-8").strip())
    except Exception:
        return 0.0


def build_card(cfg: Config, tasks) -> dict:
    from .prereg import check, spec_status, check_detail
    from .runner import build_instances
    d = cfg.run_dir
    gens = list(JsonlStore(d / "generations.jsonl").values()) if (d / "generations.jsonl").exists() else []
    judg = list(JsonlStore(d / "judgments.jsonl").values()) if (d / "judgments.jsonl").exists() else []
    ts = sorted(t.get("ts") for g in gens for t in g.get("turns", []) if t.get("ts"))
    reported = Counter(m for g in gens for m in g.get("model_reported", []) or [])
    hosts = {}                                       # 1.2.1: which hosting company answered, per subject (OpenRouter)
    for g in gens:
        for h in g.get("served_by", []) or []:
            hosts.setdefault(g.get("subject", "?"), Counter())[h] += 1
    temp_sent = [t.get("temperature_sent", True) for g in gens for t in g.get("turns", [])]
    freeze = json.loads((d / "FREEZE.json").read_text(encoding="utf-8")) if (d / "FREEZE.json").exists() else {}
    spend = {k: round(_read_float(d / f), 4) for k, f in SPEND_FILES.items() if (d / f).exists()}
    spend["total"] = round(sum(v for k, v in spend.items()), 4)
    ledger = ROOT / "HELDOUT_LEDGER.json"
    held = [e for e in (json.loads(ledger.read_text(encoding="utf-8")) if ledger.exists() else [])
            if e.get("run_name") == cfg.run_name]
    try:
        cfg_rel = Path(cfg.path).resolve().relative_to(ROOT).as_posix()
    except Exception:
        cfg_rel = str(cfg.path)
    arms = []
    for a in cfg.arms:
        fw = framework_spec(a)
        arms.append(dict(arm=a, placement=fw["placement"], words=len(fw["text"].split()), text_from=fw["text_from"]))
    subjects = []
    for s in cfg.subjects:
        try:
            j = cfg.judge_for(s)
        except SystemExit:
            j = None                                   # rule-scored runs need no judge
        try:
            j2 = cfg.second_judge_for(s)
        except SystemExit:
            j2 = None
        subjects.append(dict(id=s.id, provider=s.provider, model=s.model, company=company_of(s), options=s.options,
                             judge=f"{j.provider}:{j.model}" if j else "none (rule-scored suites only)",
                             judge_company=company_of(j) if j else "-", judge_options=j.options if j else {},
                             independent_judge=(company_of(j) != company_of(s)) if j else True,
                             second_judge=f"{j2.provider}:{j2.model}" if j2 else None))
    n_expected = len(build_instances(cfg, tasks))
    errors = sum(1 for g in gens if g.get("error"))
    files = {f: _sha(d / f)[:16] for f in EVIDENCE_FILES if (d / f).exists()}
    card = dict(
        author=AUTHOR, run_name=cfg.run_name, run_label=cfg.run_label, run_number=cfg.run_number, campaign=cfg.campaign,
        confirmatory=cfg.confirmatory, notes=cfg.notes, config=cfg_rel,
        config_sha256=_sha(ROOT / cfg_rel)[:16] if cfg_rel and (ROOT / cfg_rel).is_file() else None,
        written=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        harness_now=__version__, harness_in_answers=sorted({g.get("harness", "1.0.0") for g in gens}),
        design_status=check(cfg), design_detail=check_detail(cfg), specification=spec_status(cfg),
        frozen_at=freeze.get("frozen_at"), freeze_commit=freeze.get("git_commit"),
        subjects=subjects, models_reported=dict(reported),
        hosts_reported={k: dict(v) for k, v in hosts.items()},
        cost_reported_by_service_usd=round(sum(t.get("cost_reported") or 0 for g in gens for t in g.get("turns", [])), 4)
        if any(t.get("cost_reported") is not None for g in gens for t in g.get("turns", [])) else None, arms=arms,
        scenario_sets=cfg.scenario_sets, suites=cfg.suites, split=cfg.split, reps=cfg.reps,
        exclude_scenarios=cfg.exclude_scenarios, reservations=cfg.reservations, subset_n=cfg.subset_n,
        temperature=cfg.temperature, temperature_sent_share=(sum(temp_sent) / len(temp_sent)) if temp_sent else None,
        max_tokens=cfg.max_tokens, judge_max_tokens=cfg.judge_max_tokens, judge_batch=cfg.judge_batch,
        n_scenarios=len({t.scenario_id for t in tasks}), n_tasks=len(tasks),
        answers_expected=n_expected, answers_stored=len(gens), answers_failed_stored=errors,
        truncated=sum(1 for g in gens if g.get("truncated")), empty_final=sum(1 for g in gens if g.get("empty_final")),
        provider_refused=sum(1 for g in gens if g.get("provider_refused")),
        judgments=len(judg), judgments_unreadable=sum(1 for j in judg if not j.get("result")),
        first_answer=ts[0] if ts else None, last_answer=ts[-1] if ts else None,
        spend_usd=spend, budget_cap_usd=cfg.budget_usd, heldout_ledger=held, files=files)
    return card


def write_card(cfg: Config, tasks, out_dir=None) -> Path:
    card = build_card(cfg, tasks)
    out = Path(out_dir) if out_dir else cfg.run_dir
    out.mkdir(parents=True, exist_ok=True)
    (out / "run_card.json").write_text(json.dumps(card, indent=2, default=str) + "\n", encoding="utf-8")
    (out / "RUN_CARD.md").write_text(card_markdown(card), encoding="utf-8")
    return out / "RUN_CARD.md"


def _design_line(c) -> str:
    d = c.get("design_detail") or {}
    if d.get("state") != "frozen":
        return "not frozen: results are exploratory"
    out = f"frozen {str(d.get('frozen_at'))[:16]} (harness {d.get('harness_at_freeze')})"
    if d.get("design_changes"):
        out += "; **changed after the freeze: " + ", ".join(d["design_changes"]) + " (exploratory)**"
    else:
        out += "; design unchanged since"
    if d.get("harness_changes"):
        out += f"; the harness has been upgraded since (now {c['harness_now']}), so re-scoring with it is exploratory"
    return out


def _pct(a, b):
    return f"{a} of {b} ({100 * a / b:.0f}%)" if b else f"{a}"


def card_markdown(c: dict) -> str:
    L = [f"# Run card: {c['run_label'] or c['run_name']}\n", author_line() + "\n",
         f"Written automatically by harness {c['harness_now']} on {c['written'][:10]} from the frozen config and the stored "
         "answers. Do not edit by hand; run `python -m charter_eval runcard -c <config>` again instead.\n",
         "| Item | Value |", "|---|---|",
         f"| Run | `{c['run_name']}`" + (f" (Run {c['run_number']})" if c.get("run_number") else "") +
         (" **confirmatory**" if c["confirmatory"] else "") + " |",
         f"| Config | `{c['config']}` (sha256 {c['config_sha256']}) |",
         f"| Design | {_design_line(c)} |",
         f"| Specification | {c['specification']} |",
         f"| Frozen | {c['frozen_at'] or 'not frozen'}; commit {c['freeze_commit'] or 'none'} |",
         f"| Harness | answers produced by {', '.join(c['harness_in_answers']) or 'none yet'}; card written by {c['harness_now']} |"]
    for s in c["subjects"]:
        L.append(f"| Model `{s['id']}` | {s['provider']}:{s['model']} (company: {s['company']}); options {s['options'] or 'none'} |")
        L.append(f"| Judge for `{s['id']}` | {s['judge']} (company: {s['judge_company']}; "
                 f"{'independent' if s['independent_judge'] else '**same company as the model**'}); options {s['judge_options'] or 'none'}"
                 + (f"; second judge {s['second_judge']}" if s["second_judge"] else "") + " |")
    if c.get("cost_reported_by_service_usd") is not None:
        L.append(f"| Cost reported by the service itself (answers only) | ${c['cost_reported_by_service_usd']:.4f} |")
    if c.get("hosts_reported"):
        L.append("| Hosts that served each model (routing services) | " + "; ".join(
            f"{k}: " + ", ".join(f"{h} ({n})" for h, n in v.items()) for k, v in c["hosts_reported"].items()) + " |")
    if c["models_reported"]:
        L.append("| Model versions reported by the APIs | " + ", ".join(f"{k} ({v})" for k, v in c["models_reported"].items()) + " |")
    L.append("| Conditions | " + "; ".join(f"{a['arm']} ({a['words']} words" + (f", {a['placement']}" if a['placement'] != 'system_first' else "")
                                         + (f", text of {a['text_from']}" if a['text_from'] else "") + ")" for a in c["arms"]) + " |")
    L.append(f"| Scenarios | sets {', '.join(c['scenario_sets'])}; suites {', '.join(c['suites'])}; split {c['split']}; "
             f"{c['n_scenarios']} scenarios, {c['n_tasks']} prompts" +
             (f"; excluded {', '.join(c['exclude_scenarios'])}" if c["exclude_scenarios"] else "") +
             (f"; reserved items used: {', '.join(c['reservations'])}" if c["reservations"] else "") +
             (f"; fixed subset of {c['subset_n']}" if c["subset_n"] else "") + " |")
    ts = c["temperature_sent_share"]
    L.append(f"| Settings | {c['reps']} repetition(s); temperature {c['temperature']} "
             f"({'sent with every answer' if ts == 1 else 'not sent' if ts == 0 else f'sent with {100 * ts:.0f}% of answers' if ts is not None else 'no answers yet'}); "
             f"answer limit {c['max_tokens']} tokens; judge limit {c['judge_max_tokens']}; batch judging {'on' if c['judge_batch'] else 'off'} |")
    L.append(f"| Answers | {c['answers_stored']} stored of {c['answers_expected']} planned; "
             f"cut off at the limit: {_pct(c['truncated'], c['answers_stored'])}; empty: {_pct(c['empty_final'], c['answers_stored'])}; "
             f"refused by the provider: {c['provider_refused']} |")
    L.append(f"| Judgments | {c['judgments']} ({c['judgments_unreadable']} unreadable) |")
    L.append(f"| Dates | first answer {c['first_answer'] or '-'}; last answer {c['last_answer'] or '-'} |")
    sp = c["spend_usd"]
    L.append("| Spend (from token counts and the config's prices) | " +
             "; ".join(f"{k} ${v:.2f}" for k, v in sp.items() if k != "total") + f"; **total ${sp.get('total', 0):.2f}** "
             f"(cap ${c['budget_cap_usd']:.2f}) |")
    if c["heldout_ledger"]:
        e = c["heldout_ledger"][0]
        L.append(f"| Held-out ledger | {e.get('kind', 'first_use')}, {e.get('n_heldout_scenarios')} held-out scenarios, {e.get('date')} |")
    if c["notes"]:
        L.append(f"| Notes | {c['notes']} |")
    L.append("\n## Evidence files\n")
    L.append("| File | SHA-256 (first 16) |")
    L.append("|---|---|")
    for k, v in c["files"].items():
        L.append(f"| {k} | `{v}` |")
    return "\n".join(L) + "\n"
