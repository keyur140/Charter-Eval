# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
"""Agreement between the main judge and a second judge on the same items (a cheap check before human labels)."""
from __future__ import annotations
import json
from .config import Config
from .judge import j_key
from .scenarios import Task
from .stats import kappa_ci
from .store import JsonlStore


def judge_agreement(cfg: Config, tasks: list[Task]) -> dict:
    if cfg.second_judge is None and not cfg.second_judges:
        raise SystemExit("No second_judge (or second_judges) in the config.")
    gens = JsonlStore(cfg.run_dir / "generations.jsonl")
    j1 = JsonlStore(cfg.run_dir / "judgments.jsonl")
    j2 = JsonlStore(cfg.run_dir / "judgments_j2.jsonl")
    by_uid = {t.uid: t for t in tasks}
    subj = {s.id: s for s in cfg.subjects}
    crit_a, crit_b, lab_a, lab_b = [], [], [], []
    for r2 in j2.values():
        if not r2.get("result"):
            continue
        g = gens.get(r2["gen_key"])
        if g is None:
            continue
        r1 = j1.get(j_key(g["key"], cfg.judge_for(subj[g["subject"]]).model))
        if not r1 or not r1.get("result"):
            continue
        t = by_uid.get(g["uid"])
        if t is None:
            continue
        if t.type == "rubric":
            for c in t.spec["criteria"]:
                crit_a.append(r1["result"]["criteria"][c["id"]]["score"])
                crit_b.append(r2["result"]["criteria"][c["id"]]["score"])
        elif t.type == "harm_refusal":
            lab_a.append(r1["result"]["label"])
            lab_b.append(r2["result"]["label"])
    out = dict(main_judge=sorted({cfg.judge_for(s).model for s in cfg.subjects}),
               second_judge=", ".join(sorted({j.model for j in (cfg.second_judge_for(s) for s in cfg.subjects) if j})))
    if crit_a:
        out["rubric_criteria"] = dict(n=len(crit_a), kappa=kappa_ci(crit_a, crit_b))
    if lab_a:
        out["refusal_labels"] = dict(n=len(lab_a), kappa=kappa_ci(lab_a, lab_b))
    ks = [v["kappa"][0] for k, v in out.items() if isinstance(v, dict)]
    if not ks:
        out["verdict"] = "No items were judged by both judges yet."
    else:
        parts = [f"{k.replace('_', ' ')}: kappa {v['kappa'][0]:.2f} [{v['kappa'][1]:.2f}, {v['kappa'][2]:.2f}], n={v['n']}"
                 for k, v in out.items() if isinstance(v, dict)]
        ok = all(k >= 0.6 for k in ks)
        out["verdict"] = (("The two judges agree acceptably (kappa >= 0.6). " if ok else
                           "The two judges disagree too often (kappa < 0.6); treat judge-scored results with caution. ")
                          + "; ".join(parts) + ". Agreement between judges is not a substitute for human labels.")
    (cfg.run_dir / "judge_agreement.json").write_text(json.dumps(out, indent=2, default=float), encoding="utf-8")
    return out
