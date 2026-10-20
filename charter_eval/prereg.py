"""Freeze the experimental design before real data are collected, and check it later."""
from __future__ import annotations
import datetime
import hashlib
import json
import subprocess
from .config import ROOT, Config

DESIGN_KEYS = ["seed", "temperature", "max_tokens", "reps", "arms", "suites", "split", "allow_same_provider_judge"]


def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def design_hashes(cfg: Config) -> dict:
    h = {}
    h["config_design"] = hashlib.sha256(json.dumps({
        **{k: getattr(cfg, k) for k in DESIGN_KEYS},
        "subjects": [(s.id, s.provider, s.model) for s in cfg.subjects],
        "judges": {k: (v.provider, v.model) for k, v in cfg.judges.items()},
    }, sort_keys=True).encode()).hexdigest()
    for a in sorted(cfg.arms):
        h[f"framework:{a}"] = _sha(ROOT / "frameworks" / f"{a}.md")
    for f in sorted((ROOT / "scenarios").glob("*.yaml")):
        h[f"scenarios:{f.name}"] = _sha(f)
    h["analysis_plan"] = _sha(ROOT / "analysis_plan.yaml")
    return h


def _git():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True,
                              timeout=5).stdout.strip() or None
    except Exception:
        return None


def freeze(cfg: Config) -> dict:
    cfg.run_dir.mkdir(parents=True, exist_ok=True)
    rec = dict(frozen_at=datetime.datetime.now(datetime.timezone.utc).isoformat(), git_commit=_git(),
               hashes=design_hashes(cfg))
    (cfg.run_dir / "FREEZE.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
    return rec


def check(cfg: Config) -> str:
    p = cfg.run_dir / "FREEZE.json"
    if not p.exists():
        return "NOT FROZEN (results are exploratory)"
    old = json.loads(p.read_text(encoding="utf-8"))["hashes"]
    new = design_hashes(cfg)
    diff = sorted(k for k in set(old) | set(new) if old.get(k) != new.get(k))
    if diff:
        return "MODIFIED AFTER FREEZE: " + ", ".join(diff) + " (results are exploratory)"
    return "FROZEN, design unchanged since " + json.loads(p.read_text(encoding="utf-8"))["frozen_at"][:10]
