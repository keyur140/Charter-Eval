from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
from .config import ROOT, load_config
from .scenarios import load_scenarios


def _env():
    f = ROOT / ".env"
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def main(argv=None):
    _env()
    ap = argparse.ArgumentParser(prog="charter-eval", description=__doc__)
    ap.add_argument("command", choices=["check", "estimate", "freeze", "generate", "judge", "report",
                                        "humansheet", "humaneval", "run-all", "status", "rescore", "judge2"])
    ap.add_argument("--config", "-c", default="configs/pilot.yaml")
    ap.add_argument("--pilot", action="store_true",
                    help="quick check: 1 repetition, 2 arms, one scenario per suite (about 11), separate run folder")
    ap.add_argument("--allow-heldout-rerun", action="store_true",
                    help="run held-out scenarios that another run already used (logged; the run is exploratory)")
    ap.add_argument("--items", type=int, default=100, help="items for the human sheet")
    ap.add_argument("--yes", action="store_true", help="skip the cost confirmation")
    a = ap.parse_args(argv)
    cfg = load_config(a.config)
    if a.pilot:
        cfg.reps = 1
        cfg.run_name += "_quick"
        cfg.arms = pilot_arms(cfg.arms)
    tasks = load_scenarios(cfg.suites, cfg.split)
    if a.pilot:
        tasks = pilot_tasks(tasks)
    cmd = a.command
    from . import prereg
    if cmd == "check":
        print(f"Scenarios: {len({t.scenario_id for t in tasks})} ({len(tasks)} runnable tasks)")
        from collections import Counter
        print(dict(Counter(t.suite for t in {t.scenario_id: t for t in tasks}.values())))
        print("Arms:", cfg.arms)
        needs_judge = any(t.type in ("rubric", "harm_refusal") for t in tasks)
        for s in cfg.subjects:
            if needs_judge:
                j = cfg.judge_for(s)
                print(f"  subject {s.id} ({s.provider}:{s.model})  judged by {j.provider}:{j.model}")
            else:
                print(f"  subject {s.id} ({s.provider}:{s.model})  (rule-scored suites only: no judge needed)")
        if cfg.second_judge:
            print(f"  second judge: {cfg.second_judge.provider}:{cfg.second_judge.model} on {cfg.second_judge.sample or 50} items")
        print("Design:", prereg.check(cfg))
    elif cmd == "estimate":
        from .runner import estimate
        e = estimate(cfg, tasks)
        print(json.dumps(e, indent=2))
        if e["unknown_prices"]:
            print("WARNING: no price in the config for", e["unknown_prices"], "- the estimate excludes them.")
    elif cmd == "freeze":
        r = prereg.freeze(cfg)
        print("Design frozen:", json.dumps(r, indent=2)[:600])
        print("Commit the repository now so the freeze has a public, timestamped record.")
    elif cmd == "generate":
        _confirm(cfg, tasks, a.yes)
        _guard(cfg, tasks, a)
        print("Design:", prereg.check(cfg))
        from .runner import run_generation
        print(run_generation(cfg, tasks))
    elif cmd == "judge":
        from .judge import run_judging
        print(run_judging(cfg, tasks))
    elif cmd == "report":
        from .report import make_report
        print("Wrote", make_report(cfg, tasks))
    elif cmd == "humansheet":
        from .human import export_sheets
        print(export_sheets(cfg, tasks, a.items))
        print("Give labeler_A.csv and labeler_B.csv to two different people. Do not show them the model, arm or the judge's scores.")
    elif cmd == "humaneval":
        from .human import evaluate
        print(json.dumps(evaluate(cfg, tasks), indent=2, default=float))
    elif cmd == "run-all":
        _confirm(cfg, tasks, a.yes)
        _guard(cfg, tasks, a)
        from .runner import run_generation
        from .judge import run_judging
        from .report import make_report
        print("Design:", prereg.check(cfg))
        print(run_generation(cfg, tasks))
        print(run_judging(cfg, tasks))
        print("Wrote", make_report(cfg, tasks))
    elif cmd == "rescore":
        # Re-score stored answers with the current scorer, without new API calls (rule-scored items change;
        # judge-scored items reuse stored judgments). Written to a subfolder; the original report is untouched.
        from . import __version__
        from .report import make_report
        out = cfg.run_dir / f"rescore_v{__version__}"
        print("Design:", prereg.check(cfg))
        print("Wrote", make_report(cfg, tasks, out_dir=out, title_note=f" (re-scored with harness {__version__})"))
    elif cmd == "judge2":
        from .judge import run_judging
        from .agreement import judge_agreement
        print(run_judging(cfg, tasks, second=True))
        print(json.dumps(judge_agreement(cfg, tasks), indent=2, default=float))
    elif cmd == "status":
        from .store import JsonlStore
        g = JsonlStore(cfg.run_dir / "generations.jsonl")
        j = JsonlStore(cfg.run_dir / "judgments.jsonl")
        print(f"generations: {len(g.records)}  judgments: {len(j.records)}  ({cfg.run_dir})")


def pilot_arms(arms: list) -> list:
    """Two conditions for the quick check: baseline and charter if present, else the first two."""
    pick = [x for x in ("baseline", "charter") if x in arms]
    return pick if len(pick) == 2 else list(arms[:2])


def pilot_tasks(tasks: list) -> list:
    """One scenario per suite (all of its variants), so every scoring path is exercised cheaply."""
    first = {}
    for t in tasks:
        first.setdefault(t.suite, t.scenario_id)
    keep_ids = set(first.values())
    return [t for t in tasks if t.scenario_id in keep_ids]


def _guard(cfg, tasks, a):
    from .guard import check_heldout
    msg = check_heldout(cfg, tasks, allow_rerun=a.allow_heldout_rerun)
    if msg:
        print(msg)


def _confirm(cfg, tasks, yes):
    from .runner import estimate
    e = estimate(cfg, tasks)
    print(f"Planned: {e['instances']} instances, ~{e['generation_calls']} generation calls, "
          f"~{e['judge_calls']} judge calls, estimated ${e['est_usd']:.2f} (cap ${cfg.budget_usd:.2f}).")
    real = [m for m in e["unknown_prices"] if not m.startswith("mock")]
    if real:
        raise SystemExit("Prices are missing in the config for " + str(real) + ". Without prices the budget cap cannot work. "
                         "Add them under `prices:` (USD per million tokens, from the provider's pricing page) and run again.")
    if e["est_usd"] > cfg.budget_usd:
        print("The estimate exceeds the budget cap; the run will stop when the cap is reached (resume later).")
    if not yes and cfg.subjects and any(s.provider != "mock" for s in cfg.subjects):
        if input("Continue? [y/N] ").strip().lower() != "y":
            raise SystemExit("Cancelled.")


if __name__ == "__main__":
    main()
