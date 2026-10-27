# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
"""The campaign manifest (harness 1.2): which runs make up the campaign, in what order, and what each one is for.

  python -m charter_eval campaign -m campaign/campaign.yaml     status of every run: planned, frozen, run, reported

Runs are started one at a time with their own config (`run-all -c <config>`), so that every spend is confirmed
separately. This command only reports where the campaign stands and what comes next.
"""
from __future__ import annotations
import json
from pathlib import Path
from .config import ROOT, load_config


def _f(p: Path) -> float:
    try:
        return float(p.read_text(encoding="utf-8"))
    except Exception:
        return 0.0


def status(manifest: str) -> str:
    from .bookpack.campaign_report import load_manifest
    from .prereg import spec_status, check
    from .runner import estimate
    from .scenarios import tasks_for
    M = load_manifest(manifest)
    lines = [f"{M.get('title', 'Campaign')}  (budget about ${M.get('budget_usd', '?')})", ""]
    hdr = f"{'run':<10}{'role':<14}{'state':<12}{'spent':>8}{'cap':>8}{'estimate':>10}  specification / design"
    lines += [hdr, "-" * len(hdr)]
    total, caps, nxt = 0.0, 0.0, None
    for r in M["runs"]:
        p = ROOT / r["config"]
        if not p.exists():
            lines.append(f"{r['id']:<10}{r.get('role', ''):<14}{'no config':<12}")
            continue
        cfg = load_config(str(p))
        d = cfg.run_dir
        spent = sum(_f(d / f) for f in ("spend.txt", "spend_judge.txt", "spend_judge2.txt", "spend_blind.txt",
                                         "spend_judge_retest.txt"))
        total += spent
        caps += cfg.budget_usd
        if (d / "pack" / "run.json").exists():
            state = "reported"
        elif (d / "report.md").exists():
            state = "scored"
        elif (d / "generations.jsonl").exists():
            state = "running"
        elif (d / "FREEZE.json").exists():
            state = "frozen"
        else:
            state = "planned"
        try:
            est = estimate(cfg, tasks_for(cfg))["est_usd"]
        except SystemExit:
            est = float("nan")
        lines.append(f"{r['id']:<10}{r.get('role', ''):<14}{state:<12}{spent:>8.2f}{cfg.budget_usd:>8.2f}{est:>10.2f}  "
                     f"{spec_status(cfg)}; {check(cfg)}")
        if nxt is None and state in ("planned", "frozen"):
            nxt = (r, cfg)
    lines += ["-" * len(hdr), f"{'total':<36}{total:>8.2f}{caps:>8.2f}"]
    if nxt:
        r, cfg = nxt
        lines += ["", f"Next: {r['id']} ({r.get('purpose', '')}).",
                  f"  python -m charter_eval check -c {r['config']}",
                  f"  python -m charter_eval estimate -c {r['config']}",
                  f"  python -m charter_eval run-all -c {r['config']} --pilot      (quick check, about 1% of the cost)",
                  f"  python -m charter_eval freeze -c {r['config']}   then commit",
                  f"  python -m charter_eval run-all -c {r['config']}",
                  f"  python -m charter_eval pack -c {r['config']}"]
    return "\n".join(lines)
