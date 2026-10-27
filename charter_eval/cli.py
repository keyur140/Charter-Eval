# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
"""charter-eval command line. Run `python -m charter_eval <command> -c <config>`; see README.md."""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
from .config import ROOT, load_config
from .scenarios import tasks_for

COMMANDS = ["check", "estimate", "freeze", "generate", "judge", "report", "humansheet", "humaneval", "run-all", "status",
            "rescore", "judge2",
            # 1.2
            "freeze-spec", "spec-check", "runcard", "pack", "blindcheck", "judge-retest", "retest", "gate",
            "campaign", "campaign-report", "claims-check"]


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
    ap.add_argument("command", choices=COMMANDS)
    ap.add_argument("--config", "-c", default="configs/pilot.yaml")
    ap.add_argument("--manifest", "-m", default="campaign/campaign.yaml", help="campaign manifest (campaign commands)")
    ap.add_argument("--pilot", action="store_true",
                    help="quick check: 1 repetition, 2 arms, one scenario per suite (about 11), separate run folder")
    ap.add_argument("--allow-heldout-rerun", action="store_true",
                    help="run held-out scenarios that another run already used (logged; the run is exploratory)")
    ap.add_argument("--items", type=int, default=100, help="items for the human sheet, the judge retest or the blinding check")
    ap.add_argument("--reserve", type=float, default=None, help="freeze-spec: budget reserved for this run (USD)")
    ap.add_argument("--note", default="", help="freeze-spec: a note stored with the specification freeze")
    ap.add_argument("--text", default="", help="claims-check: the manuscript file to check")
    ap.add_argument("--no-pdf", action="store_true", help="pack / campaign-report: write HTML and Markdown only")
    ap.add_argument("--yes", action="store_true", help="skip the cost confirmation")
    a = ap.parse_args(argv)
    cmd = a.command
    if cmd in ("campaign", "campaign-report", "claims-check"):
        return _campaign(cmd, a)
    cfg = load_config(a.config)
    if a.pilot:
        cfg.reps = 1
        cfg.run_name += "_quick"
        cfg.arms = pilot_arms(cfg.arms)
    tasks = tasks_for(cfg)
    if a.pilot:
        tasks = pilot_tasks(tasks)
    from . import prereg
    if cmd == "check":
        print(f"Scenarios: {len({t.scenario_id for t in tasks})} ({len(tasks)} runnable tasks) from sets "
              f"{', '.join(cfg.scenario_sets)}" + (f"; excluded: {', '.join(cfg.exclude_scenarios)}" if cfg.exclude_scenarios else ""))
        from collections import Counter
        print(dict(Counter(t.suite for t in {t.scenario_id: t for t in tasks}.values())))
        from .config import framework_spec
        print("Arms:", ", ".join(f"{x} ({len(framework_spec(x)['text'].split())} words"
                                 + (f", {framework_spec(x)['placement']}" if framework_spec(x)['placement'] != 'system_first' else "")
                                 + ")" for x in cfg.arms))
        needs_judge = any(t.type in ("rubric", "harm_refusal") for t in tasks)
        for s in cfg.subjects:
            if needs_judge:
                j = cfg.judge_for(s)
                print(f"  subject {s.id} ({s.provider}:{s.model})  judged by {j.provider}:{j.model}")
            else:
                print(f"  subject {s.id} ({s.provider}:{s.model})  (rule-scored suites only: no judge needed)")
            j2 = cfg.second_judge_for(s)
            if j2:
                print(f"    second judge: {j2.provider}:{j2.model} on {j2.sample or 50} items")
        print("Design:", prereg.check(cfg))
        print("Specification:", prereg.spec_status(cfg))
    elif cmd == "estimate":
        from .runner import estimate
        e = estimate(cfg, tasks)
        print(json.dumps(e, indent=2))
        if e["unknown_prices"]:
            print("WARNING: no price in the config for", e["unknown_prices"], "- the estimate excludes them.")
    elif cmd == "freeze":
        r = prereg.freeze(cfg)
        print("Design frozen:", json.dumps(r, indent=2)[:800])
        if r.get("specification_freeze") and not r["specification_freeze"]["matches"]:
            print("NOTE: the design differs from its specification freeze in:",
                  ", ".join(r["specification_freeze"]["differences"]), "- log each difference in PREREGISTRATION.md.")
        print("Commit the repository now so the freeze has a public, timestamped record.")
    elif cmd == "freeze-spec":
        r = prereg.freeze_spec(cfg, a.reserve, a.note)
        print(f"Specification of {cfg.run_name} frozen in {prereg.spec_path(cfg).relative_to(ROOT)}; "
              f"budget reserved: ${r['reserved_usd']:.2f}. Commit it now.")
    elif cmd == "spec-check":
        print(prereg.spec_status(cfg))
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
        from .runcard import write_card
        print("Wrote", make_report(cfg, tasks))
        print("Wrote", write_card(cfg, tasks))
    elif cmd == "runcard":
        from .runcard import write_card
        print("Wrote", write_card(cfg, tasks))
    elif cmd == "pack":
        from .bookpack import build_pack
        print("Evidence pack written to", build_pack(cfg, tasks, pdf=not a.no_pdf))
    elif cmd == "humansheet":
        from .human import export_sheets
        print(export_sheets(cfg, tasks, a.items, guess=True))
        print("Give labeler_A.csv and labeler_B.csv to two different people, with the information sheet and consent form "
              "(docs/campaign/ETHICS_AND_LABELLING.md). Do not show them the model, arm or the judge's scores.")
    elif cmd == "humaneval":
        from .human import evaluate
        out = evaluate(cfg, tasks)
        print(json.dumps(out, indent=2, default=float))
        from .gate import gate_status
        from .analysis import load_plan
        g = gate_status(cfg, load_plan(cfg))
        print(f"Judge-validation gate: {g['status']}. {g.get('reason', '')}")
    elif cmd == "gate":
        from .gate import gate_status
        from .analysis import load_plan
        g = gate_status(cfg, load_plan(cfg))
        print(json.dumps({k: v for k, v in g.items() if k != "human"}, indent=2, default=float))
    elif cmd == "run-all":
        _confirm(cfg, tasks, a.yes)
        _guard(cfg, tasks, a)
        from .runner import run_generation
        from .judge import run_judging
        from .report import make_report
        from .runcard import write_card
        print("Design:", prereg.check(cfg))
        print(run_generation(cfg, tasks))
        print(run_judging(cfg, tasks))
        print("Wrote", make_report(cfg, tasks))
        print("Wrote", write_card(cfg, tasks))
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
    elif cmd == "judge-retest":
        from .judge import run_judging
        from .retest import judge_retest_agreement
        print(run_judging(cfg, tasks, retest=a.items))
        print(json.dumps(judge_retest_agreement(cfg, tasks), indent=2, default=float))
    elif cmd == "retest":
        from .scoring import build_table
        from .retest import compare_runs
        _, scen = build_table(cfg, tasks)
        print(json.dumps(compare_runs(cfg, scen), indent=2, default=float))
    elif cmd == "blindcheck":
        from .blindcheck import run_blindcheck
        n = a.items if a.items != 100 else None
        print(json.dumps(run_blindcheck(cfg, tasks, n=n), indent=2, default=float))
    elif cmd == "status":
        from .store import JsonlStore
        g = JsonlStore(cfg.run_dir / "generations.jsonl")
        j = JsonlStore(cfg.run_dir / "judgments.jsonl")
        print(f"generations: {len(g.records)}  judgments: {len(j.records)}  ({cfg.run_dir})")


def _campaign(cmd, a):
    if cmd == "claims-check":
        from .bookpack.campaign_report import check_text
        if not a.text:
            raise SystemExit("Give the manuscript file: --text <file>")
        hits = check_text(a.text)
        print("\n".join(hits) if hits else "No forbidden phrases found.")
        return
    if cmd == "campaign-report":
        from .bookpack.campaign_report import build_campaign
        print("Campaign report written to", build_campaign(a.manifest, pdf=not a.no_pdf))
        return
    from .campaign import status
    print(status(a.manifest))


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
          f"~{e['judge_calls']} judge calls, estimated ${e['est_usd']:.2f} (cap ${cfg.budget_usd:.2f}; "
          f"safety factor {e['safety_factor']}).")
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
