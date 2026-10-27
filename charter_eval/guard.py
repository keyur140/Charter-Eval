# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
"""Protect the held-out scenarios: they may be run once, for one confirmatory test.

Every run that generates answers on held-out scenarios is logged in HELDOUT_LEDGER.json at the project root
(tracked in git). From harness 1.2 the ledger records which held-out scenarios each run used (set:id), so a run is
refused only if it would reuse scenarios another run already used, unless --allow-heldout-rerun is given (logged as
an override) or the run's config declares `reproduction_of: <run_name>` (an independent reproduction of that run,
logged as such). Resuming the same run is allowed. Mock (self-test) runs are exempt.
"""
from __future__ import annotations
import datetime
import json
from .config import ROOT, Config

LEDGER = ROOT / "HELDOUT_LEDGER.json"


def _load() -> list:
    return json.loads(LEDGER.read_text(encoding="utf-8")) if LEDGER.exists() else []


def _ids(tasks) -> list[str]:
    return sorted({f"{t.set}:{t.scenario_id}" for t in tasks if t.split == "heldout"})


def _used(entry) -> set | None:
    """Held-out ids a ledger entry used; None for entries written before 1.2 (treated as overlapping everything)."""
    ids = entry.get("heldout_ids")
    return set(ids) if ids is not None else None


def check_heldout(cfg: Config, tasks, allow_rerun: bool = False) -> str | None:
    """Raise SystemExit if this run would reuse held-out scenarios; otherwise log it. Returns a message or None."""
    if all(s.provider == "mock" for s in cfg.subjects):
        return None
    held = _ids(tasks)
    if not held:
        return None
    entries = _load()
    mine = [e for e in entries if e["run_name"] == cfg.run_name]
    if mine:
        return None                                   # resuming the same run (already logged)
    overlap = []
    for e in entries:
        used = _used(e)
        if used is None or used & set(held):
            overlap.append(e["run_name"])
    overlap = sorted(set(overlap))
    reproduction = bool(cfg.reproduction_of) and set(overlap) <= {cfg.reproduction_of}
    if overlap and not (allow_rerun or reproduction):
        raise SystemExit(f"The held-out scenarios were already used by: {', '.join(overlap)}. Running them again would "
                         "spend the one confirmatory test. Use split: dev, declare `reproduction_of:` for an independent "
                         "reproduction, or pass --allow-heldout-rerun (this will be logged in HELDOUT_LEDGER.json and the "
                         "run must be reported as exploratory).")
    from . import __version__
    kind = "first_use" if not overlap else ("reproduction" if reproduction else "override")
    entries.append(dict(run_name=cfg.run_name, config=str(cfg.path), n_heldout_scenarios=len(held),
                        heldout_ids=held, harness=__version__, override=kind == "override", kind=kind,
                        reproduction_of=cfg.reproduction_of or None,
                        date=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")))
    LEDGER.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")
    if kind == "override":
        return (f"WARNING: held-out scenarios reused (override). Logged in {LEDGER.name}; "
                "report this run as exploratory.")
    if kind == "reproduction":
        return (f"Held-out scenarios reused for an independent reproduction of {cfg.reproduction_of}; logged in "
                f"{LEDGER.name}. Commit it.")
    return f"Held-out scenarios used for the first time by {cfg.run_name}; logged in {LEDGER.name}. Commit it."
