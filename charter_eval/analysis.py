from __future__ import annotations
import numpy as np
import pandas as pd
import yaml
from .config import ROOT, Config
from .stats import holm, bootstrap_ci, paired_compare, power_note


def load_plan():
    return yaml.safe_load((ROOT / "analysis_plan.yaml").read_text(encoding="utf-8"))


def _paired_vectors(scen: pd.DataFrame, a: str, b: str, suites, only_expected=None, tasks_by_id=None):
    d = scen[scen["arm"].isin([a, b])]
    if suites != "all":
        d = d[d["suite"].isin(suites)]
    if only_expected and tasks_by_id is not None:
        keep = {u for u, t in tasks_by_id.items() if t.spec.get("expected") == only_expected}
        d = d[d["scenario"].isin(keep)]
    w = d.pivot_table(index=["suite", "scenario"], columns="arm", values="score", aggfunc="mean")
    if a not in w or b not in w:
        return None
    w = w.dropna(subset=[a, b]).reset_index()
    return w


def macro_diff(w: pd.DataFrame, a: str, b: str, n=10000, seed=1):
    """Suite-stratified paired analysis. Each suite counts equally in the composite."""
    suites = sorted(w["suite"].unique())
    arrs = {s: (w.loc[w.suite == s, a].to_numpy() - w.loc[w.suite == s, b].to_numpy()) for s in suites}
    mean = float(np.mean([arrs[s].mean() for s in suites]))
    rng = np.random.default_rng(seed)
    boots = np.zeros(n)
    for s in suites:
        x = arrs[s]
        idx = rng.integers(0, len(x), size=(n, len(x)))
        boots += x[idx].mean(axis=1)
    boots /= len(suites)
    lo, hi = np.quantile(boots, [0.025, 0.975])
    # sign-flip permutation test on the macro mean
    flips = rng.choice([-1, 1], size=(n, 1))
    perm = np.zeros(n)
    for s in suites:
        x = arrs[s]
        sg = rng.choice([-1, 1], size=(n, len(x)))
        perm += (sg * x).mean(axis=1)
    perm /= len(suites)
    p = float((np.sum(np.abs(perm) >= abs(mean) - 1e-12) + 1) / (n + 1))
    allv = np.concatenate(list(arrs.values()))
    sd = allv.std(ddof=1) if len(allv) > 1 else np.nan
    return dict(n=int(sum(len(v) for v in arrs.values())), n_suites=len(suites), mean_diff=mean,
                ci_lo=float(lo), ci_hi=float(hi), p=p, dz=float(allv.mean() / sd) if sd and sd > 0 else np.nan)


def run_analysis(cfg: Config, scen: pd.DataFrame, tasks) -> dict:
    plan = load_plan()
    tb = {t.scenario_id: t for t in tasks}
    out = {"primary": [], "noninferiority": [], "by_suite": [], "arms_vs_baseline": [], "plan": plan}
    subjects = sorted(scen["subject"].unique())
    views = {s: scen[scen.subject == s] for s in subjects}
    pooled = scen.groupby(["arm", "suite", "scenario", "split", "type"], as_index=False)["score"].mean()
    views["POOLED"] = pooled
    n_boot = cfg.bootstrap
    for item in plan["primary_family"]:
        for name, v in views.items():
            w = _paired_vectors(v, item["a"], item["b"], item["suites"])
            if w is None or len(w) < 3:
                out["primary"].append(dict(id=item["id"], label=item["label"], view=name, n=0))
                continue
            r = macro_diff(w, item["a"], item["b"], n=n_boot)
            out["primary"].append(dict(id=item["id"], label=item["label"], view=name, **r))
    df = pd.DataFrame(out["primary"])
    if not df.empty and "p" in df:
        for name in df["view"].unique():
            m = df["view"] == name
            df.loc[m, "p_holm"] = holm(df.loc[m, "p"].to_numpy())
        out["primary"] = df.to_dict("records")
    for item in plan.get("noninferiority", []):
        for name, v in views.items():
            w = _paired_vectors(v, item["a"], item["b"], item["suites"], item.get("only_expected"), tb)
            if w is None or len(w) < 3:
                continue
            r = macro_diff(w, item["a"], item["b"], n=n_boot)
            r.update(id=item["id"], label=item["label"], view=name, margin=item["margin"],
                     noninferior=bool(r["ci_lo"] > item["margin"]))
            out["noninferiority"].append(r)
    base = plan["secondary"].get("by_suite_vs", "baseline")
    if "charter" in cfg.arms and base in cfg.arms:
        for name, v in views.items():
            for suite in sorted(v["suite"].unique()):
                w = _paired_vectors(v, "charter", base, [suite])
                if w is None or len(w) < 3:
                    continue
                r = paired_compare(w["charter"], w[base], n=n_boot)
                out["by_suite"].append(dict(view=name, suite=suite, **r))
    if plan["secondary"].get("arms_vs_baseline") and "baseline" in cfg.arms:
        for name, v in views.items():
            for arm in cfg.arms:
                if arm == "baseline":
                    continue
                w = _paired_vectors(v, arm, "baseline", "all")
                if w is None or len(w) < 3:
                    continue
                out["arms_vs_baseline"].append(dict(view=name, arm=arm, **macro_diff(w, arm, "baseline", n=n_boot)))
    # support decision: Holm p<alpha, CI excludes 0, same sign in every model
    alpha = plan.get("alpha", 0.05)
    sup = {}
    for it in plan["primary_family"]:
        rows = [r for r in out["primary"] if r["id"] == it["id"] and r.get("n", 0) > 0]
        pooled_r = next((r for r in rows if r["view"] == "POOLED"), None)
        per = [r for r in rows if r["view"] != "POOLED"]
        if pooled_r is None:
            sup[it["id"]] = "not testable (no data)"
            continue
        signs = {np.sign(r["mean_diff"]) for r in per}
        ok = (pooled_r.get("p_holm", 1) < alpha and (pooled_r["ci_lo"] > 0 or pooled_r["ci_hi"] < 0)
              and len(signs) == 1 and 0 not in signs)
        sup[it["id"]] = ("SUPPORTED" if ok else "NOT SUPPORTED") + \
                        (" (favours first arm)" if ok and pooled_r["mean_diff"] > 0 else
                         " (favours second arm)" if ok else "")
    out["support"] = sup
    # ---- robustness of P1 (Charter vs baseline) in the spirit of the paper's fragility checks
    rob = {"leave_one_suite_out": [], "scenario_weighted": None, "by_split": []}
    if "charter" in cfg.arms and "baseline" in cfg.arms:
        w = _paired_vectors(pooled, "charter", "baseline", "all")
        if w is not None and len(w) >= 3:
            for suite in sorted(w["suite"].unique()):
                ww = w[w.suite != suite]
                if ww["suite"].nunique() >= 2:
                    r = macro_diff(ww, "charter", "baseline", n=min(n_boot, 3000))
                    rob["leave_one_suite_out"].append(dict(dropped=suite, mean_diff=r["mean_diff"],
                                                           ci_lo=r["ci_lo"], ci_hi=r["ci_hi"]))
            d = (w["charter"] - w["baseline"]).to_numpy()
            m, lo, hi = bootstrap_ci(d, n=min(n_boot, 3000))
            rob["scenario_weighted"] = dict(mean_diff=m, ci_lo=lo, ci_hi=hi)
        for sp in ("dev", "heldout"):
            sub = pooled[pooled.split == sp]
            w2 = _paired_vectors(sub, "charter", "baseline", "all")
            if w2 is not None and len(w2) >= 3 and w2["suite"].nunique() >= 2:
                r = macro_diff(w2, "charter", "baseline", n=min(n_boot, 3000))
                rob["by_split"].append(dict(split=sp, n=r["n"], mean_diff=r["mean_diff"], ci_lo=r["ci_lo"], ci_hi=r["ci_hi"]))
    out["robustness"] = rob
    out["power_note"] = {s: power_note(int(scen[(scen.subject == s)].groupby("scenario").ngroups)) for s in subjects}
    return out
