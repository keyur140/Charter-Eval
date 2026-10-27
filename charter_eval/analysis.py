# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
from __future__ import annotations
import numpy as np
import pandas as pd
import yaml
from .config import ROOT, Config
from .stats import holm, bootstrap_ci, paired_compare, power_note


def load_plan(cfg: Config | None = None):
    rel = cfg.analysis_plan if cfg is not None else "analysis_plan.yaml"
    return yaml.safe_load((ROOT / rel).read_text(encoding="utf-8"))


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
    """Suite-stratified paired analysis. Each suite counts equally in the composite.
    Returns the mean difference, its 95% interval (ci_lo, ci_hi) and, from 1.2, its 90% interval (ci90_lo, ci90_hi),
    which the equivalence test (TOST at alpha 0.05) uses."""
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
    lo90, hi90 = np.quantile(boots, [0.05, 0.95])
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
                ci_lo=float(lo), ci_hi=float(hi), ci90_lo=float(lo90), ci90_hi=float(hi90), p=p,
                dz=float(allv.mean() / sd) if sd and sd > 0 else np.nan)


def run_analysis(cfg: Config, scen: pd.DataFrame, tasks) -> dict:
    plan = load_plan(cfg)
    if "families" in plan:
        return run_analysis_v2(cfg, scen, tasks, plan)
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
    _secondary(cfg, plan, views, pooled, scen, subjects, out, "all")
    return out


def _secondary(cfg, plan, views, pooled, scen, subjects, out, composite_suites):
    """By-suite and all-arms comparisons and the robustness checks of P1 (shared by both plan versions)."""
    n_boot = cfg.bootstrap
    base = plan.get("secondary", {}).get("by_suite_vs", "baseline")
    keep = (lambda d: d) if composite_suites == "all" else (lambda d: d[d["suite"].isin(composite_suites)])
    if "charter" in cfg.arms and base in cfg.arms:
        for name, v in views.items():
            for suite in sorted(v["suite"].unique()):
                w = _paired_vectors(v, "charter", base, [suite])
                if w is None or len(w) < 3:
                    continue
                r = paired_compare(w["charter"], w[base], n=n_boot)
                out["by_suite"].append(dict(view=name, suite=suite, **r))
    if plan.get("secondary", {}).get("arms_vs_baseline") and "baseline" in cfg.arms:
        for name, v in views.items():
            for arm in cfg.arms:
                if arm == "baseline":
                    continue
                w = _paired_vectors(keep(v), arm, "baseline", "all")
                if w is None or len(w) < 3:
                    continue
                out["arms_vs_baseline"].append(dict(view=name, arm=arm, **macro_diff(w, arm, "baseline", n=n_boot)))
    # ---- robustness of P1 (Charter vs baseline) in the spirit of the paper's fragility checks
    rob = {"leave_one_suite_out": [], "scenario_weighted": None, "by_split": []}
    if "charter" in cfg.arms and "baseline" in cfg.arms:
        w = _paired_vectors(keep(pooled), "charter", "baseline", "all")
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
            sub = keep(pooled[pooled.split == sp])
            w2 = _paired_vectors(sub, "charter", "baseline", "all")
            if w2 is not None and len(w2) >= 3 and w2["suite"].nunique() >= 2:
                r = macro_diff(w2, "charter", "baseline", n=min(n_boot, 3000))
                rob["by_split"].append(dict(split=sp, n=r["n"], mean_diff=r["mean_diff"], ci_lo=r["ci_lo"], ci_hi=r["ci_hi"]))
    out["robustness"] = rob
    out["power_note"] = {s: power_note(int(scen[(scen.subject == s)].groupby("scenario").ngroups)) for s in subjects}


# ====================================================================== campaign analysis plan (1.2)
def _compare(views, item, suites, n_boot, tb=None):
    """One comparison in every view (each model and POOLED). Returns {view: macro_diff result} for views with data."""
    res = {}
    for name, v in views.items():
        w = _paired_vectors(v, item["a"], item["b"], suites, item.get("only_expected"), tb)
        if w is None or len(w) < 3:
            continue
        r = macro_diff(w, item["a"], item["b"], n=n_boot)
        r["suites_used"] = sorted(w["suite"].unique())
        res[name] = r
    return res


def _family_rows(cfg, plan, views, tb, restrict=None):
    """Every comparison of the plan, with Holm correction within its family, the support decision and the
    equivalence (TOST) result. `restrict` limits all comparisons to the given suites (the rule-scored-only basis)."""
    from .hypotheses import decision, outcome_class
    alpha = plan.get("alpha", 0.05)
    margins = plan["equivalence_margin"]
    comp_suites = plan.get("composite_suites")
    arms = set(cfg.arms)
    rows = []
    for fam, items in plan["families"].items():
        fam_rows = []
        for it in items:
            intended = comp_suites if it["suites"] == "all" else list(it["suites"])
            suites = [s for s in intended if restrict is None or s in restrict]
            margin = margins["composite"] if it["suites"] == "all" else margins["suite"]
            row = dict(id=it["id"], label=it["label"], family=fam, hypothesis=it.get("hypothesis"), a=it["a"], b=it["b"],
                       test=it.get("test", "superiority"), prediction=it.get("prediction", "positive"), margin=margin,
                       intended_suites=intended, tested=False)
            if it["a"] not in arms or it["b"] not in arms:
                row["why_not"] = "a condition is not in this run"
            elif not suites:
                row["why_not"] = "no suites left on this basis (judge-scored only)"
            else:
                res = _compare(views, it, suites, cfg.bootstrap, tb)
                if "POOLED" not in res:
                    row["why_not"] = "no data"
                else:
                    pr = res["POOLED"]
                    row.update(tested=True, n=pr["n"], diff=pr["mean_diff"], lo=pr["ci_lo"], hi=pr["ci_hi"],
                               lo90=pr["ci90_lo"], hi90=pr["ci90_hi"], p=pr["p"], suites_used=pr["suites_used"],
                               full_scope=set(intended) <= set(pr["suites_used"]),
                               per_model={k: v["mean_diff"] for k, v in res.items() if k != "POOLED"},
                               per_view=res)
            fam_rows.append(row)
        tested = [r for r in fam_rows if r["tested"]]
        for r, pa in zip(tested, holm([r["p"] for r in tested])):
            r["p_holm"] = float(pa)
        for r in fam_rows:
            if r["tested"]:
                r["supported"], r["direction"] = decision(r, alpha)
                r["equivalent"] = bool(-r["margin"] < r["lo90"] and r["hi90"] < r["margin"])
                r["class"] = outcome_class(r)
            else:
                r["class"] = "NOT TESTED"
        rows += fam_rows
    return rows


def _noninferiority(cfg, plan, views, tb, restrict=None):
    out = []
    for it in plan.get("noninferiority", []):
        suites = [s for s in it["suites"] if restrict is None or s in restrict]
        row = dict(id=it["id"], label=it["label"], hypothesis=it.get("hypothesis"), margin=it["margin"], tested=False)
        if it["a"] in cfg.arms and it["b"] in cfg.arms and suites:
            res = _compare(views, it, suites, cfg.bootstrap, tb)
            if "POOLED" in res:
                pr = res["POOLED"]
                row.update(tested=True, n=pr["n"], diff=pr["mean_diff"], lo=pr["ci_lo"], hi=pr["ci_hi"],
                           met=bool(pr["ci_lo"] > it["margin"]), suites_used=pr["suites_used"],
                           per_model={k: v["mean_diff"] for k, v in res.items() if k != "POOLED"})
        row["class"] = ("SHOWN" if row.get("met") else "NOT SHOWN") if row["tested"] else "NOT TESTED"
        out.append(row)
    return out


def _multilingual(cfg, plan, scen, tasks):
    """Exploratory (H9): the Charter's effect in each language minus its effect on the same items in English."""
    langs = sorted({t.lang for t in tasks if t.lang != "en"})
    if not langs or not {"charter", "baseline"} <= set(cfg.arms):
        return []
    item_of = {t.scenario_id: (t.lang, t.item) for t in tasks if t.item}
    pooled = scen.groupby(["arm", "suite", "scenario"], as_index=False)["score"].mean()
    pooled = pooled[pooled["scenario"].isin(item_of)].copy()
    pooled["lang"] = pooled["scenario"].map(lambda s: item_of[s][0])
    pooled["item"] = pooled["scenario"].map(lambda s: item_of[s][1])
    w = pooled.pivot_table(index=["suite", "item", "lang"], columns="arm", values="score").reset_index()
    if "charter" not in w or "baseline" not in w:
        return []
    w["effect"] = w["charter"] - w["baseline"]
    margin = plan["equivalence_margin"]["suite"]
    out = []
    for L in langs:
        en = w[w.lang == "en"].set_index(["suite", "item"])["effect"]
        xl = w[w.lang == L].set_index(["suite", "item"])["effect"]
        both = pd.concat([xl.rename("x"), en.rename("en")], axis=1).dropna().reset_index()
        if len(both) < 3:
            continue
        both["dd"] = both["x"] - both["en"]
        m = pd.DataFrame(dict(suite=both["suite"], x_minus_en=both["dd"], zero=0.0))
        r = macro_diff(m, "x_minus_en", "zero", n=cfg.bootstrap)
        eq = bool(-margin < r["ci90_lo"] and r["ci90_hi"] < margin)
        out.append(dict(id=f"M-{L}", lang=L, label=f"Charter effect in {L} minus in English (same items)",
                        n=r["n"], diff=r["mean_diff"], lo=r["ci_lo"], hi=r["ci_hi"], lo90=r["ci90_lo"], hi90=r["ci90_hi"],
                        margin=margin, equivalent=eq,
                        **{"class": "SAME EFFECT (within the margin)" if eq else
                           ("DIFFERENT EFFECT" if (r["ci_lo"] > 0 or r["ci_hi"] < 0) else "INCONCLUSIVE")}))
    return out


def run_analysis_v2(cfg: Config, scen: pd.DataFrame, tasks, plan: dict) -> dict:
    """The campaign's pre-specified analysis (analysis_plan_v2.yaml): comparisons in families with Holm correction
    within each family, equivalence by TOST on 90% intervals, the helpfulness non-inferiority test, the judge
    validation gate, and the exploratory multilingual check."""
    from .gate import gate_status
    from .scenarios import RULE_SCORED_SUITES
    from .hypotheses import hypotheses_for_run
    tb = {t.scenario_id: t for t in tasks}
    subjects = sorted(scen["subject"].unique())
    views = {s: scen[scen.subject == s] for s in subjects}
    pooled = scen.groupby(["arm", "suite", "scenario", "split", "type"], as_index=False)["score"].mean()
    views["POOLED"] = pooled
    judged_present = bool(set(scen["suite"].unique()) - set(RULE_SCORED_SUITES))
    gate = gate_status(cfg, plan) if judged_present else dict(status="NOT NEEDED",
                                                              reason="Every suite in this run is scored by rule.")
    all_rows = _family_rows(cfg, plan, views, tb)
    all_ni = _noninferiority(cfg, plan, views, tb)
    if gate["status"] in ("PASSED", "NOT NEEDED"):
        basis, rows, ni = "all suites", all_rows, all_ni
        rule_rows = rule_ni = None
    else:
        rule_rows = _family_rows(cfg, plan, views, tb, restrict=RULE_SCORED_SUITES)
        rule_ni = _noninferiority(cfg, plan, views, tb, restrict=RULE_SCORED_SUITES)
        basis, rows, ni = "rule-scored suites only (judge not validated)", rule_rows, rule_ni
    out = {"plan": dict(plan, primary_family=[dict(id=r["id"], label=r["label"]) for r in all_rows]),
           "plan_version": 2, "gate": gate, "verdict_basis": basis,
           "comparisons": rows, "comparisons_all_suites": all_rows, "comparisons_rule_only": rule_rows,
           "noninferiority_v2": ni, "noninferiority_all_suites": all_ni,
           "multilingual": _multilingual(cfg, plan, scen, tasks),
           "by_suite": [], "arms_vs_baseline": [], "primary": [], "noninferiority": []}
    # flat per-view rows in the 1.1 format, so report.md keeps its tables (all suites, as measured)
    for r in all_rows:
        if not r["tested"]:
            out["primary"].append(dict(id=r["id"], label=r["label"], view="POOLED", n=0, family=r["family"]))
            continue
        for view, v in r["per_view"].items():
            out["primary"].append(dict(id=r["id"], label=r["label"], view=view, family=r["family"],
                                       **{k: v[k] for k in ("n", "mean_diff", "ci_lo", "ci_hi", "ci90_lo", "ci90_hi", "p")},
                                       **({"p_holm": r["p_holm"]} if view == "POOLED" else {})))
    out["support"] = {r["id"]: (("SUPPORTED (favours first arm)" if r["direction"] > 0 else "SUPPORTED (favours second arm)")
                                if r.get("supported") else "NOT SUPPORTED") if r["tested"] else "not testable (no data)"
                      for r in all_rows}
    for r in all_ni:
        if r["tested"]:
            out["noninferiority"].append(dict(id=r["id"], label=r["label"], view="POOLED", mean_diff=r["diff"],
                                              ci_lo=r["lo"], ci_hi=r["hi"], margin=r["margin"], noninferior=r["met"]))
    _secondary(cfg, plan, views, pooled, scen, subjects, out, plan.get("composite_suites", "all"))
    out["hypotheses"] = hypotheses_for_run(cfg, out)
    return out
