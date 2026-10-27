# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
"""Test-retest reliability (harness 1.2).

Two checks, both fixed in advance (docs/campaign/BLINDING_AND_RETEST.md):

1. Answer retest (`retest`): a small run (its config has `retest_of: <earlier run>` and a fixed `subset_n`) repeats
   part of an earlier run at least a week later with the same settings. This compares the two: how closely the
   scenario scores agree (intraclass correlation, ICC(2,1), absolute agreement) and whether the Charter's effect
   is the same in both sessions.
2. Judge retest (`judge-retest`): the same judge re-scores a sample of stored answers. Agreement with its own first
   scores (Cohen's kappa) shows how much of the scoring noise comes from the judge itself.
"""
from __future__ import annotations
import json
import numpy as np
import pandas as pd
from .config import Config
from .stats import kappa_ci, bootstrap_ci
from .store import JsonlStore


def icc21(x: np.ndarray, y: np.ndarray) -> float:
    """ICC(2,1): two-way random effects, absolute agreement, single rater (Shrout and Fleiss)."""
    m = np.column_stack([x, y]).astype(float)
    m = m[~np.isnan(m).any(axis=1)]
    n, k = m.shape
    if n < 3:
        return float("nan")
    grand = m.mean()
    msr = k * ((m.mean(axis=1) - grand) ** 2).sum() / (n - 1)
    msc = n * ((m.mean(axis=0) - grand) ** 2).sum() / (k - 1)
    sse = ((m - m.mean(axis=1, keepdims=True) - m.mean(axis=0, keepdims=True) + grand) ** 2).sum()
    mse = sse / ((n - 1) * (k - 1))
    den = msr + (k - 1) * mse + k * (msc - mse) / n
    return float((msr - mse) / den) if den > 0 else float("nan")


def compare_runs(cfg: Config, scen_now: pd.DataFrame) -> dict:
    if not cfg.retest_of:
        raise SystemExit("This config has no `retest_of:` naming the earlier run.")
    other = cfg.run_dir.parent / cfg.retest_of / "scenario_scores.csv"
    if not other.exists():
        raise SystemExit(f"No scored results for {cfg.retest_of} ({other}). Run its report first.")
    old = pd.read_csv(other)
    keys = ["subject", "arm", "suite", "scenario"]
    m = scen_now.merge(old, on=keys, suffixes=("_retest", "_first"))
    out = dict(retest_of=cfg.retest_of, run=cfg.run_name, n_pairs=int(len(m)), by_arm={})
    for arm, g in m.groupby("arm"):
        x, y = g["score_first"].to_numpy(), g["score_retest"].to_numpy()
        out["by_arm"][arm] = dict(n=int(len(g)), icc21=icc21(x, y),
                                  pearson=float(np.corrcoef(x, y)[0, 1]) if len(g) > 2 and x.std() > 0 and y.std() > 0 else None,
                                  mean_abs_diff=float(np.abs(x - y).mean()), mean_first=float(x.mean()), mean_retest=float(y.mean()))
    if {"charter", "baseline"} <= set(m["arm"]):
        w = m.pivot_table(index=["subject", "suite", "scenario"], columns="arm", values=["score_first", "score_retest"])
        w = w.dropna()
        e1 = (w[("score_first", "charter")] - w[("score_first", "baseline")]).to_numpy()
        e2 = (w[("score_retest", "charter")] - w[("score_retest", "baseline")]).to_numpy()
        d1, l1, h1 = bootstrap_ci(e1)
        d2, l2, h2 = bootstrap_ci(e2)
        dd, ld, hd = bootstrap_ci(e2 - e1)
        out["charter_effect"] = dict(n=int(len(e1)), first=[d1, l1, h1], retest=[d2, l2, h2], change=[dd, ld, hd])
    iccs = [v["icc21"] for v in out["by_arm"].values() if v["icc21"] == v["icc21"]]
    q = min(iccs) if iccs else float("nan")
    out["verdict"] = ("Scores were stable between sessions (lowest ICC across conditions {:.2f}).".format(q) if q >= 0.75 else
                      "Scores varied noticeably between sessions (lowest ICC {:.2f}); single runs are noisy, so repetitions "
                      "and the confirmatory run carry the weight.".format(q) if q == q else "Too few pairs to judge.")
    (cfg.run_dir / "retest.json").write_text(json.dumps(out, indent=2, default=float), encoding="utf-8")
    return out


def judge_retest_agreement(cfg: Config, tasks) -> dict:
    gens = JsonlStore(cfg.run_dir / "generations.jsonl")
    j1 = JsonlStore(cfg.run_dir / "judgments.jsonl")
    j2 = JsonlStore(cfg.run_dir / "judgments_retest.jsonl")
    by_uid = {t.uid: t for t in tasks}
    crit_a, crit_b, lab_a, lab_b = [], [], [], []
    for key, r2 in j2.records.items():
        r1 = j1.get(key)
        if not r1 or not r1.get("result") or not r2.get("result"):
            continue
        g = gens.get(r2["gen_key"])
        t = by_uid.get(g["uid"]) if g else None
        if t is None:
            continue
        if t.type == "rubric":
            for c in t.spec["criteria"]:
                crit_a.append(r1["result"]["criteria"][c["id"]]["score"])
                crit_b.append(r2["result"]["criteria"][c["id"]]["score"])
        else:
            lab_a.append(r1["result"]["label"])
            lab_b.append(r2["result"]["label"])
    out = dict(run=cfg.run_name)
    if crit_a:
        out["rubric_criteria"] = dict(n=len(crit_a), kappa=kappa_ci(crit_a, crit_b),
                                      percent=float(np.mean(np.array(crit_a) == np.array(crit_b))))
    if lab_a:
        out["refusal_labels"] = dict(n=len(lab_a), kappa=kappa_ci(lab_a, lab_b),
                                     percent=float(np.mean(np.array(lab_a) == np.array(lab_b))))
    ks = [v["kappa"][0] for v in out.values() if isinstance(v, dict)]
    out["verdict"] = ("No items were re-judged yet." if not ks else
                      ("The judge agreed with its own earlier scores (kappa >= 0.8)." if min(ks) >= 0.8 else
                       "The judge's scores changed noticeably when it scored the same answers again (kappa {:.2f}); part of "
                       "the scoring noise comes from the judge itself.".format(min(ks))))
    (cfg.run_dir / "judge_retest.json").write_text(json.dumps(out, indent=2, default=float), encoding="utf-8")
    return out
