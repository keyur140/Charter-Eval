# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
"""Freeze the experimental design before real data are collected, and check it later.

Two kinds of freeze:
  * a run freeze (`freeze`), written to results/<run>/FREEZE.json just before the run starts; and
  * a specification freeze (`freeze-spec`, 1.2), written to campaign/spec_freezes/<run>.json when a run is
    planned, long before it starts. The confirmatory Run 8 is specified and frozen this way before Run 2, so that
    nothing learnt from Runs 2 to 7 can change it unnoticed. When the run is later frozen for real, its hashes are
    compared with the specification freeze and any difference is reported.
"""
from __future__ import annotations
import datetime
import hashlib
import json
import subprocess
from . import __version__
from .config import ROOT, Config, framework_spec

DESIGN_KEYS = ["seed", "temperature", "max_tokens", "reps", "arms", "suites", "split", "allow_same_provider_judge"]
# 1.2 design keys: included in the design hash only when they differ from their defaults, so that a config
# written for 1.1 hashes exactly as it did under 1.1.
DESIGN_KEYS_12 = {"scenario_sets": ["v1"], "exclude_scenarios": [], "reservations": [], "reserved_only": False, "subset_n": 0,
                  "subset_seed": 0, "analysis_plan": "analysis_plan.yaml", "hypotheses": "", "confirmatory": False,
                  "retest_of": "", "reproduction_of": ""}
# Code and data that decide how answers are turned into scores. Changing any of them changes the result,
# so they are part of the frozen design (harness 1.1+).
SCORING_FILES = ["charter_eval/scoring.py", "charter_eval/judge.py", "charter_eval/scenarios.py",
                 "data/premise_corrections.yaml"]
SPEC_DIR = ROOT / "campaign" / "spec_freezes"


def _sha(path):
    # Line endings are normalised so that a Windows checkout (CRLF) hashes the same as the committed file (LF).
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _sha_text(text: str) -> str:
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


def _design_dict(cfg: Config) -> dict:
    design = {**{k: getattr(cfg, k) for k in DESIGN_KEYS},
              "subjects": [(s.id, s.provider, s.model, s.options or {}) for s in cfg.subjects],
              "judges": {k: (v.provider, v.model, v.options or {}) for k, v in cfg.judges.items()}}
    for k, default in DESIGN_KEYS_12.items():
        v = getattr(cfg, k)
        if v != default:
            design[k] = v
    if cfg.second_judges:
        design["second_judges"] = {k: (v.provider, v.model, v.options or {}) for k, v in cfg.second_judges.items()}
    return design


def design_hashes(cfg: Config) -> dict:
    from .scenarios import set_files
    h = {}
    design = _design_dict(cfg)
    h["config_design"] = hashlib.sha256(json.dumps(design, sort_keys=True).encode()).hexdigest()
    h["harness_version"] = __version__
    for rel in SCORING_FILES:
        p = ROOT / rel
        h[f"code:{rel}"] = _sha(p) if p.exists() else "missing"
    for a in sorted(cfg.arms):
        f = ROOT / "frameworks" / f"{a}.md"
        spec = framework_spec(a)
        if spec["text_from"] or spec["placement"] != "system_first":
            # the arm file and the text it resolves to are both part of the design
            h[f"framework:{a}"] = _sha_text(f.read_text(encoding="utf-8") + "\n--resolved--\n" + spec["text"])
        else:
            h[f"framework:{a}"] = _sha(f)
    for set_name in cfg.scenario_sets:
        for f in set_files(set_name):
            key = f"scenarios:{f.name}" if set_name == "v1" else f"scenarios:{set_name}/{f.name}"
            h[key] = _sha(f)
    h["analysis_plan"] = _sha(ROOT / cfg.analysis_plan)
    if cfg.hypotheses:
        h["hypotheses"] = _sha(ROOT / cfg.hypotheses)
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
               harness_version=__version__, hashes=design_hashes(cfg),
               design=json.loads(json.dumps(_design_dict(cfg))))
    spec = spec_check(cfg)
    if spec:
        rec["specification_freeze"] = spec
    (cfg.run_dir / "FREEZE.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
    return rec


def check_detail(cfg: Config) -> dict:
    """Like check(), but separates changes to the design itself (frameworks, scenarios, analysis plan, hypotheses,
    config) from upgrades of the harness made after the run (code, version), which matter only when re-scoring.
    A freeze written before 1.1 has no version key, and its config hash used an older recipe, so a config-hash
    difference there is counted as a harness change. Freezes from 1.2 keep the design itself, so this is explicit."""
    p = cfg.run_dir / "FREEZE.json"
    if not p.exists():
        return dict(state="not frozen", design_changes=[], harness_changes=[])
    rec = json.loads(p.read_text(encoding="utf-8"))
    old, new = rec["hashes"], design_hashes(cfg)
    diff = sorted(k for k in set(old) | set(new) if old.get(k) != new.get(k))
    pre11 = "harness_version" not in old
    harness = [k for k in diff if k.startswith("code:") or k == "harness_version" or (k == "config_design" and pre11)]
    if "config_design" in diff and "design" in rec and rec["design"] == json.loads(json.dumps(_design_dict(cfg))):
        harness.append("config_design")               # the same design, hashed with a different recipe
    design = [k for k in diff if k not in harness]
    return dict(state="frozen", frozen_at=rec.get("frozen_at"), git_commit=rec.get("git_commit"),
                harness_at_freeze=rec.get("harness_version", "1.0.0"), design_changes=design, harness_changes=harness)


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


# ---------------------------------------------------------------- specification freezes (1.2)
def spec_path(cfg: Config):
    return SPEC_DIR / f"{cfg.run_name}.json"


def freeze_spec(cfg: Config, reserved_usd: float | None = None, note: str = "") -> dict:
    """Record the design of a planned run (its config and every file it will use) before it is run."""
    SPEC_DIR.mkdir(parents=True, exist_ok=True)
    cfg_rel = str(cfg.path)
    try:
        from pathlib import Path
        cfg_rel = Path(cfg.path).resolve().relative_to(ROOT).as_posix()
    except Exception:
        pass
    rec = dict(run_name=cfg.run_name, config=cfg_rel, frozen_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
               git_commit=_git(), harness_version=__version__, budget_cap_usd=cfg.budget_usd,
               reserved_usd=reserved_usd if reserved_usd is not None else cfg.budget_usd, note=note,
               config_sha256=_sha(ROOT / cfg_rel) if cfg_rel and (ROOT / cfg_rel).is_file() else None,
               hashes=design_hashes(cfg))
    spec_path(cfg).write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")
    return rec


def spec_check(cfg: Config) -> dict | None:
    """Compare the current design with the run's specification freeze, if there is one."""
    p = spec_path(cfg)
    if not p.exists():
        return None
    rec = json.loads(p.read_text(encoding="utf-8"))
    new = design_hashes(cfg)
    old = rec["hashes"]
    diff = sorted(k for k in set(old) | set(new) if old.get(k) != new.get(k) and k != "harness_version")
    return dict(frozen_at=rec["frozen_at"], git_commit=rec.get("git_commit"), matches=not diff, differences=diff,
                harness_at_spec=rec.get("harness_version"), harness_now=__version__)


def spec_status(cfg: Config) -> str:
    s = spec_check(cfg)
    if s is None:
        return "no specification freeze"
    if s["matches"]:
        return f"matches the specification frozen on {s['frozen_at'][:10]}"
    return (f"DIFFERS from the specification frozen on {s['frozen_at'][:10]}: " + ", ".join(s["differences"]) +
            " (log each difference as a deviation)")
