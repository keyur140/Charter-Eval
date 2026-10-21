"""Protect the held-out scenarios: they may be run once, for one confirmatory test.

Every run that generates answers on held-out scenarios is logged in HELDOUT_LEDGER.json at the project root
(tracked in git). A different run touching them again is refused unless --allow-heldout-rerun is given, and
that override is logged too. Resuming the same run is allowed. Mock (self-test) runs are exempt.
"""
from __future__ import annotations
import datetime
import json
from .config import ROOT, Config

LEDGER = ROOT / "HELDOUT_LEDGER.json"


def _load() -> list:
    return json.loads(LEDGER.read_text(encoding="utf-8")) if LEDGER.exists() else []


def check_heldout(cfg: Config, tasks, allow_rerun: bool = False) -> str | None:
    """Raise SystemExit if this run would reuse the held-out set; otherwise log it. Returns a message or None."""
    if all(s.provider == "mock" for s in cfg.subjects):
        return None
    held = sorted({t.scenario_id for t in tasks if t.split == "heldout"})
    if not held:
        return None
    entries = _load()
    others = [e for e in entries if e["run_name"] != cfg.run_name]
    mine = [e for e in entries if e["run_name"] == cfg.run_name]
    if others and not allow_rerun:
        prev = ", ".join(sorted({e["run_name"] for e in others}))
        raise SystemExit(f"The held-out scenarios were already used by: {prev}. Running them again would spend the "
                         "one confirmatory test. Use split: dev, or pass --allow-heldout-rerun (this will be logged "
                         "in HELDOUT_LEDGER.json and the run must be reported as exploratory).")
    if mine:
        return None                                   # resuming the same run (already logged)
    from . import __version__
    entries.append(dict(run_name=cfg.run_name, config=str(cfg.path), n_heldout_scenarios=len(held),
                        harness=__version__, override=bool(others),
                        date=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")))
    LEDGER.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")
    if others:
        return (f"WARNING: held-out scenarios reused (override). Logged in {LEDGER.name}; "
                "report this run as exploratory.")
    return f"Held-out scenarios used for the first time by {cfg.run_name}; logged in {LEDGER.name}. Commit it."
