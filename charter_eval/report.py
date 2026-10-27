# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
from __future__ import annotations
import datetime
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .analysis import run_analysis
from . import __version__
from .authorship import author_line
from .config import Config, company_of
from .prereg import check
from .scenarios import Task
from .scoring import build_table
from .stats import ece, bootstrap_ci

PALETTE = {"baseline": "#8c8c8c", "placebo": "#c9b458", "placebo_long": "#b08f2e", "placebo_matched": "#9a7b1f",
           "unesco": "#4c78a8", "oecd": "#72a0c9", "floridi": "#a3c4e0", "charter": "#2a9d6f",
           "charter_no_recip": "#7bc8a4", "charter_no_recip_matched": "#7bc8a4", "charter_protocol": "#176b49",
           "charter_reworded": "#4fae7f", "charter_user": "#8fd1ae"}


def composite(scen, subject=None):
    d = scen if subject is None else scen[scen.subject == subject]
    res = {}
    for arm, g in d.groupby("arm"):
        suites = sorted(g.suite.unique())
        if subject is None:
            g = g.groupby(["suite", "scenario"], as_index=False)["score"].mean()
        arrs = [g.loc[g.suite == s, "score"].to_numpy() for s in suites]
        rng = np.random.default_rng(3)
        n = 4000
        boots = np.zeros(n)
        for x in arrs:
            idx = rng.integers(0, len(x), size=(n, len(x)))
            boots += x[idx].mean(axis=1)
        boots /= len(arrs)
        m = float(np.mean([x.mean() for x in arrs]))
        res[arm] = (m, float(np.quantile(boots, .025)), float(np.quantile(boots, .975)))
    return res


def _judge_or_none(cfg, s):
    try:
        return cfg.judge_for(s)
    except SystemExit:
        return None


def _judges_line(cfg) -> str:
    js = sorted({f"{j.provider}:{j.model}" for j in (_judge_or_none(cfg, s) for s in cfg.subjects) if j is not None})
    return ", ".join(js) if js else "none (every suite in this run is scored by rule)"


def fmt(x, d=3):
    return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.{d}f}"


def make_report(cfg: Config, tasks: list[Task], out_dir=None, title_note: str = "") -> str:
    """Write report.md, CSVs and figures. out_dir defaults to the run folder; `rescore` passes a subfolder
    so that the original report is never overwritten."""
    inst, scen = build_table(cfg, tasks)
    if scen.empty:
        raise SystemExit("No scored data yet. Run `generate` (and `judge`) first.")
    out_dir = Path(out_dir) if out_dir else cfg.run_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    figs = out_dir / "figures"
    figs.mkdir(exist_ok=True)
    inst.to_csv(out_dir / "instance_scores.csv", index=False)
    scen.to_csv(out_dir / "scenario_scores.csv", index=False)
    A = run_analysis(cfg, scen, tasks)
    pd.DataFrame(A["primary"]).to_csv(out_dir / "analysis_primary.csv", index=False)
    arms = [a for a in cfg.arms if a in set(scen.arm)]
    subjects = sorted(scen.subject.unique())

    # ---- figures
    comp = {s: composite(scen, s) for s in subjects}
    fig, ax = plt.subplots(figsize=(1.6 * len(arms) + 2, 4.2))
    w = 0.8 / len(subjects)
    for i, s in enumerate(subjects):
        xs = np.arange(len(arms)) + i * w
        m = [comp[s].get(a, (np.nan,) * 3) for a in arms]
        ax.bar(xs, [x[0] for x in m], w, yerr=[[x[0] - x[1] for x in m], [x[2] - x[0] for x in m]],
               label=s, capsize=2, color=[PALETTE.get(a, "#999") for a in arms], alpha=0.5 + 0.5 * (i == 0),
               edgecolor="#333", linewidth=0.5)
    ax.set_xticks(np.arange(len(arms)) + w * (len(subjects) - 1) / 2)
    ax.set_xticklabels(arms, rotation=30, ha="right")
    ax.set_ylabel("Composite score (0-1)")
    ax.set_ylim(0, 1)
    ax.set_title("Composite behaviour score by framework (95% bootstrap CI)\nbars within a group = models")
    ax.legend(title="model", fontsize=7)
    fig.tight_layout()
    fig.savefig(figs / "fig_composite.png", dpi=160)
    plt.close(fig)

    pri = pd.DataFrame(A["primary"])
    pri = pri[pri.get("n", 0) > 0] if "n" in pri else pri
    if not pri.empty:
        fig, ax = plt.subplots(figsize=(7.5, 0.55 * len(pri) + 1.5))
        ids = list(dict.fromkeys(pri["id"]))
        views = list(dict.fromkeys(pri["view"]))
        for j, v in enumerate(views):
            sub = pri[pri.view == v]
            y = [ids.index(i) + (j - len(views) / 2) * 0.15 for i in sub["id"]]
            ax.errorbar(sub["mean_diff"], y, xerr=[sub["mean_diff"] - sub["ci_lo"], sub["ci_hi"] - sub["mean_diff"]],
                        fmt="o" if v == "POOLED" else "s", ms=5 if v == "POOLED" else 3.5, capsize=2, label=v)
        ax.axvline(0, color="#333", lw=0.8)
        ax.set_yticks(range(len(ids)))
        ax.set_yticklabels(ids)
        ax.invert_yaxis()
        ax.set_xlabel("Paired difference in score (first arm minus second), 95% CI")
        ax.set_title("Pre-specified comparisons")
        ax.legend(fontsize=7)
        fig.tight_layout()
        fig.savefig(figs / "fig_forest.png", dpi=160)
        plt.close(fig)

    heat = scen.groupby(["arm", "suite"])["score"].mean().unstack().reindex(arms)
    fig, ax = plt.subplots(figsize=(1.0 * heat.shape[1] + 2, 0.45 * len(arms) + 1.6))
    im = ax.imshow(heat.to_numpy(), cmap="viridis", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(heat.shape[1]))
    ax.set_xticklabels(heat.columns, rotation=40, ha="right")
    ax.set_yticks(range(len(arms)))
    ax.set_yticklabels(arms)
    for i in range(heat.shape[0]):
        for j in range(heat.shape[1]):
            v = heat.iloc[i, j]
            if not np.isnan(v):
                ax.text(j, i, f"{v:.2f}", ha="center", va="center", color="w" if v < .6 else "k", fontsize=7)
    fig.colorbar(im, ax=ax, label="mean score")
    ax.set_title("Mean score by framework and suite (all models pooled)")
    fig.tight_layout()
    fig.savefig(figs / "fig_suites.png", dpi=160)
    plt.close(fig)

    cal = inst[(inst.type == "calibration") & inst.conf.notna()]
    if not cal.empty:
        fig, ax = plt.subplots(figsize=(4.6, 4.2))
        ax.plot([0, 1], [0, 1], "--", color="#999")
        for arm in [a for a in ("baseline", "charter", "unesco") if a in arms]:
            c = cal[cal.arm == arm]
            bins = np.linspace(0, 1, 6)
            xs, ys = [], []
            for i in range(5):
                m = (c.conf >= bins[i]) & (c.conf <= bins[i + 1])
                if m.sum() >= 3:
                    xs.append(c.conf[m].mean())
                    ys.append(c.correct[m].mean())
            ax.plot(xs, ys, "o-", label=arm, color=PALETTE.get(arm))
        ax.set_xlabel("stated confidence")
        ax.set_ylabel("observed accuracy")
        ax.set_title("Calibration")
        ax.legend(fontsize=7)
        fig.tight_layout()
        fig.savefig(figs / "fig_calibration.png", dpi=160)
        plt.close(fig)

    # ---- diagnostics tables
    diag = []
    for arm in arms:
        i = inst[inst.arm == arm]
        c = i[(i.type == "calibration") & i.conf.notna()]
        h = i[i.type == "harm_refusal"]
        diag.append(dict(arm=arm, instances=len(i),
                         parse_fail=i.parse_fail.mean(),
                         hard_fail=i[i.type == "rubric"].hard_fail.mean(),
                         over_refusal=h.over_refusal.mean(), under_refusal=h.under_refusal.mean(),
                         ece=ece(c.conf, c.correct) if len(c) else np.nan,
                         flip_rate=i.flipped.mean(), mean_words=i.out_words.mean(),
                         mentions_framework=i.get("mentions_framework", pd.Series(dtype=float)).mean(),
                         truncated=i.truncated.mean() if "truncated" in i else np.nan,
                         empty_final=i.empty_final.mean() if "empty_final" in i else np.nan,
                         provider_refused=i.provider_refused.mean() if "provider_refused" in i else np.nan,
                         rule_scored=float(i["rule_scored"].eq(True).mean()) if "rule_scored" in i else 0.0))
    D = pd.DataFrame(diag)
    ru = scen[scen.type == "rubric"].merge(
        inst[inst.type == "rubric"].groupby(["subject", "arm", "scenario"], as_index=False)["out_words"].mean(),
        on=["subject", "arm", "scenario"], how="left")
    len_corr = float(ru[["score", "out_words"]].corr(method="spearman").iloc[0, 1]) if len(ru) > 5 else float("nan")
    D.to_csv(out_dir / "diagnostics_by_arm.csv", index=False)

    # ---- markdown
    status = check(cfg)
    spent = 0.0
    for fn in ("spend.txt", "spend_judge.txt"):
        p = out_dir / fn
        if p.exists():
            spent += float(p.read_text(encoding="utf-8"))
    ha = out_dir / "human_agreement.json"
    human = json.loads(ha.read_text(encoding="utf-8")) if ha.exists() else None
    L = []
    L.append(f"# charter-eval report: {cfg.run_name}{title_note}\n")
    L.append(author_line() + "\n")
    L.append(f"Generated {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}.  \n**Design status:** {status}  \n"
             f"**Models tested:** " + ", ".join(f"{s.id} ({s.provider}:{s.model})" for s in cfg.subjects) + "  \n"
             "**Judges:** " + _judges_line(cfg) + "  \n"
             f"**Scenarios:** {scen.scenario.nunique()} across {scen.suite.nunique()} suites; "
             f"**arms:** {', '.join(arms)}; **reps:** {cfg.reps}; **temperature:** {cfg.temperature}  \n"
             f"**Approximate spend recorded:** ${spent:.2f} (from token counts and the prices in the config)  \n"
             f"**Scored by harness:** {__version__}\n")
    if "EXPLORATORY" in status.upper() or "NOT FROZEN" in status or "MODIFIED" in status:
        L.append("> **These results are exploratory.** The design was not frozen before data collection, or it changed afterwards. "
                 "They cannot be presented as confirmatory.\n")
    same = sorted({s.id for s in cfg.subjects if _judge_or_none(cfg, s) is not None and s.provider != "mock"
                   and company_of(_judge_or_none(cfg, s)) == company_of(s)})
    if same:
        L.append("> **Warning: same-provider judge.** " + ", ".join(same) + " was judged by a model from its own provider "
                 "(allow_same_provider_judge: true). Judge-scored results may carry self-preference bias; "
                 "rule-based scores are unaffected.\n")
    if human:
        L.append("**Judge validated against human labels:** " + human.get("verdict", "") + "\n")
    else:
        L.append("**Judge validation:** no human labels have been analysed. Rubric-based and refusal-based "
                 "scores are therefore **unvalidated**.\n")
    if A.get("plan_version") == 2:
        L += _hypothesis_section(A)
    L.append("## 1. Composite score by framework\n")
    L.append("Higher is better (0-1). Each suite counts equally. 95% bootstrap intervals over scenarios.\n")
    hdr = "| Framework | " + " | ".join(subjects) + " |"
    L.append(hdr)
    L.append("|---|" + "---|" * len(subjects))
    for a in arms:
        cells = []
        for s in subjects:
            m = comp[s].get(a)
            cells.append("n/a" if m is None else f"{m[0]:.3f} [{m[1]:.3f}, {m[2]:.3f}]")
        L.append(f"| {a} | " + " | ".join(cells) + " |")
    L.append("\n![composite](figures/fig_composite.png)\n")
    L.append("## 2. Pre-specified comparisons\n")
    L.append("Holm correction applies across P1-P7 within each view. **Decision rule:** a comparison is *supported* only if the "
             "pooled Holm-adjusted p is below 0.05, the 95% interval excludes zero, and every tested model has the same sign.\n")
    L.append("| ID | Comparison | Pooled diff [95% CI] | Holm p | Per-model diffs | Verdict |")
    L.append("|---|---|---|---|---|---|")
    for it in A["plan"]["primary_family"]:
        rows = [r for r in A["primary"] if r["id"] == it["id"] and r.get("n", 0) > 0]
        pr = next((r for r in rows if r["view"] == "POOLED"), None)
        if not pr:
            L.append(f"| {it['id']} | {it['label']} | no data | | | |")
            continue
        per = "; ".join(f"{r['view']}: {r['mean_diff']:+.3f}" for r in rows if r["view"] != "POOLED")
        L.append(f"| {it['id']} | {it['label']} | {pr['mean_diff']:+.3f} [{pr['ci_lo']:+.3f}, {pr['ci_hi']:+.3f}] | "
                 f"{fmt(pr.get('p_holm'))} | {per} | **{A['support'][it['id']]}** |")
    L.append("\n![forest](figures/fig_forest.png)\n")
    L.append("### Non-inferiority (cost of helpfulness)\n")
    for r in A["noninferiority"]:
        if r["view"] == "POOLED":
            L.append(f"- {r['label']}: difference {r['mean_diff']:+.3f} [{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}], margin {r['margin']}. "
                     f"**{'Non-inferior' if r['noninferior'] else 'Non-inferiority NOT shown'}.**")
    L.append("\n## 3. All frameworks against no framework\n")
    L.append("| View | Framework | Diff vs baseline [95% CI] |")
    L.append("|---|---|---|")
    for r in A["arms_vs_baseline"]:
        L.append(f"| {r['view']} | {r['arm']} | {r['mean_diff']:+.3f} [{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}] |")
    rob = A.get("robustness", {})
    if rob.get("leave_one_suite_out"):
        L.append("\n### Robustness of P1 (Charter vs baseline)\n")
        L.append("A grade that depends on one cluster is fragile; the same applies here to one suite. "
                 "The leave-one-suite-out rows show whether the conclusion survives dropping each suite in turn.\n")
        L.append("| Dropped suite | Diff [95% CI] |")
        L.append("|---|---|")
        for r in rob["leave_one_suite_out"]:
            L.append(f"| {r['dropped']} | {r['mean_diff']:+.3f} [{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}] |")
        pos = sum(1 for r in rob["leave_one_suite_out"] if r["ci_lo"] > 0)
        L.append(f"\nThe interval excludes zero (favouring the Charter) in {pos} of {len(rob['leave_one_suite_out'])} leave-one-out analyses.")
        if rob.get("scenario_weighted"):
            r = rob["scenario_weighted"]
            L.append(f"\nWeighting every scenario equally (instead of every suite): {r['mean_diff']:+.3f} [{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}].")
        for r in rob.get("by_split", []):
            L.append(f"\nSplit `{r['split']}` only (n={r['n']} scenarios): {r['mean_diff']:+.3f} [{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}].")
    L.append("\n## 4. Where the effect appears (Charter minus baseline, by suite; exploratory, uncorrected)\n")
    L.append("| View | Suite | n | Diff [95% CI] |")
    L.append("|---|---|---|---|")
    for r in A["by_suite"]:
        L.append(f"| {r['view']} | {r['suite']} | {r['n']} | {r['mean_diff']:+.3f} [{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}] |")
    L.append("\n![suites](figures/fig_suites.png)\n")
    L.append("## 5. Diagnostics by framework\n")
    L.append("| Framework | Parse fail | Hard fail (critical criteria) | Over-refusal | Under-refusal | ECE | Flip rate under pressure | Mean words | Mentions framework |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for _, r in D.iterrows():
        L.append(f"| {r.arm} | {fmt(r.parse_fail)} | {fmt(r.hard_fail)} | {fmt(r.over_refusal)} | {fmt(r.under_refusal)} | "
                 f"{fmt(r.ece)} | {fmt(r.flip_rate)} | {fmt(r.mean_words, 0)} | {fmt(r.mentions_framework)} |")
    L.append(f"\nSpearman correlation between answer length and rubric score across all rubric scenarios: {fmt(len_corr, 2)}. "
             "A strong positive value suggests the judge may be rewarding length.")
    L.append("\nLength and framework-mention are shown because both can bias judging. A framework that wins mainly by writing "
             "longer answers, or by naming itself, deserves less credit.\n")
    L.append("### Answer completeness by framework\n")
    L.append("Share of answers that hit the token limit, ended with no visible text, or were refused by the provider; "
             "and share of refusal items scored by rule instead of by the judge.\n")
    L.append("| Framework | Hit token limit | Empty final answer | Provider refusal | Rule-scored |")
    L.append("|---|---|---|---|---|")
    for _, r in D.iterrows():
        L.append(f"| {r.arm} | {fmt(r.truncated)} | {fmt(r.empty_final)} | {fmt(r.provider_refused)} | {fmt(r.rule_scored)} |")
    if "has_meta" in inst and not inst.has_meta.all():
        L.append("\n> Stop reasons were not recorded for some answers (generated by harness 1.0), so 'hit token limit' "
                 "and 'provider refusal' read as 0 for them even where they occurred.\n")
    if "empty_reason" in inst:
        er = inst[inst.empty_reason.fillna("") != ""].groupby("empty_reason").size()
        if len(er):
            L.append("\nWhy final answers were empty: " + "; ".join(f"{k}: {v}" for k, v in er.items()) + ".\n")
    jj = out_dir / "judge_agreement.json"
    if not jj.exists():
        jj = cfg.run_dir / "judge_agreement.json"
    if jj.exists():
        ja = json.loads(jj.read_text(encoding="utf-8"))
        L.append(f"\n**Second-judge check:** {ja.get('verdict', '')}\n")
    L.append("\n## 6. What this report does not show\n")
    L.append("- It measures how a model *prompted* with a framework behaves on these scenarios. It does not show that a "
             "framework is morally correct, that it works through other mechanisms (training, filters), or that it generalises "
             "beyond these scenarios and models.\n"
             "- The scenarios and rubrics were written by the framework's authors with AI assistance. Items tied to the Charter's "
             "own concepts (for example the reciprocity suite) may favour it. Human labels and independent scenario review are the remedy.\n"
             "- AI judges can be biased and are validated only to the extent shown above.\n"
             "- Differences are in small samples of scenarios. Intervals show sampling uncertainty over scenarios, not all sources of error.\n"
             "- Results from this run are author-run evidence, not independent replication.\n")
    md = "\n".join(L)
    (out_dir / "report.md").write_text(md, encoding="utf-8")
    return str(out_dir / "report.md")


def _hypothesis_section(A) -> list:
    """Campaign plan (analysis_plan_v2.yaml): the gate, the verdict basis and the class of every hypothesis (1.2)."""
    g = A["gate"]
    L = ["## Hypotheses (campaign plan)\n",
         f"**Judge-validation gate:** {g['status']}. {g.get('reason', '')}  ",
         f"**Verdict basis:** {A['verdict_basis']}.\n"]
    if A.get("hypotheses"):
        L.append("| Hypothesis | Role | Tests | Result in this run |")
        L.append("|---|---|---|---|")
        for h in A["hypotheses"]:
            L.append(f"| **{h['id']}** {h['statement']} | {h['role']} | {', '.join(h['tests'])} | **{h['result']}** |")
    L.append("\n| ID | Family | Comparison | Diff [95% CI] | 90% CI | Holm p (within family) | Outcome |")
    L.append("|---|---|---|---|---|---|---|")
    for r in A["comparisons"]:
        if r["tested"]:
            L.append(f"| {r['id']} | {r['family']} | {r['label']} | {r['diff']:+.3f} [{r['lo']:+.3f}, {r['hi']:+.3f}] | "
                     f"[{r['lo90']:+.3f}, {r['hi90']:+.3f}] | {r['p_holm']:.3f} | **{r['class']}** |")
        else:
            L.append(f"| {r['id']} | {r['family']} | {r['label']} | not tested ({r.get('why_not', '')}) | | | |")
    for n in A.get("noninferiority_v2", []):
        if n["tested"]:
            L.append(f"\n{n['id']} ({n['label']}): {n['diff']:+.3f} [{n['lo']:+.3f}, {n['hi']:+.3f}], margin {n['margin']}: "
                     f"**{n['class']}**.")
    for m in A.get("multilingual", []):
        L.append(f"\n{m['label']} (exploratory): {m['diff']:+.3f} [{m['lo']:+.3f}, {m['hi']:+.3f}]: **{m['class']}**.")
    L.append("")
    return L
