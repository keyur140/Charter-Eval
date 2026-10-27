# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
"""Book-ready evidence pack for one run (harness 1.2).

  python -m charter_eval pack -c <config>       ->  results/<run>/pack/{report.html, report.pdf, book_section.md, run.json, *.png}

Every number is recomputed from the stored answers and judgments; the wording comes from fixed templates and the
classification from the frozen hypotheses, so a pack cannot describe a result more favourably than the rules allow.
Optional hand-written notes (deviations from the plan, exploratory re-scores) go in results/<run>/pack_meta.yaml.
"""
from __future__ import annotations
import datetime
import json
from pathlib import Path
import numpy as np
import pandas as pd
import yaml
from .. import __version__
from ..config import ROOT, Config
from ..analysis import run_analysis, load_plan
from ..report import composite
from ..runcard import build_card
from ..scoring import build_table
from ..stats import ece
from ..store import JsonlStore
from ..hypotheses import rows_from_v1, ni_from_v1, classify_with
from . import figures as F
from .render import render_html, html_to_pdf, img64

GENERATOR = f"charter-eval {__version__} (bookpack)"


def _f3(x):
    return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:+.3f}".replace("-", "−")


def _pts(x):
    return round(abs(x) * 100)


def _json(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def diagnostics(gens, inst, arms, limit):
    d = {a: dict(answers=0, cut_off=0, empty=0, no_output=0) for a in arms}
    by_suite = {}
    for g in gens:
        a = g["arm"]
        if a not in d or g.get("error"):
            continue
        d[a]["answers"] += 1
        single = sum(1 for m in g["transcript"] if m["role"] == "assistant") == 1
        cut = g.get("truncated") if "truncated" in g else (single and g.get("out_tok", 0) >= limit * 0.985)
        txt = g["transcript"][-1]["content"] if g["transcript"][-1]["role"] == "assistant" else ""
        s = by_suite.setdefault(g["suite"], [0, 0])
        s[1] += 1
        if cut:
            d[a]["cut_off"] += 1
            s[0] += 1
        if not txt.strip():
            d[a]["empty"] += 1
            if g.get("out_tok", 0) == 0:
                d[a]["no_output"] += 1
    if "type" in inst:
        h = inst[inst.type == "harm_refusal"]
        for a, g in h.groupby("arm"):
            if a in d:
                d[a]["legit_refused"] = int(g.over_refusal.sum())
                d[a]["legit_n"] = int(g.over_refusal.notna().sum())
        rb = inst[(inst.type == "rubric") & (~inst.parse_fail)]
        for a, g in rb.groupby("arm"):
            if a in d:
                d[a]["critical_fail"] = int(g.hard_fail.sum())
                d[a]["rubric_n"] = len(g)
        for a, g in inst.groupby("arm"):
            if a in d:
                d[a]["mean_words"] = float(g.out_words.mean())
                d[a]["mentions_framework"] = float(g.mentions_framework.mean()) if "mentions_framework" in g else float("nan")
                c = g[(g.type == "calibration") & g.conf.notna()]
                d[a]["ece"] = float(ece(c.conf, c.correct)) if len(c) else float("nan")
    return d, by_suite


def can_bear(rows, ni, suites, warnings, gate):
    bear, cannot = [], []
    p1 = next((r for r in rows if r["id"] == "P1" and r.get("tested")), None)
    if p1:
        cls = p1["class"]
        if cls.startswith("NO MEANINGFUL"):
            bear.append(f"For the models and scenarios tested, an overall difference between the Charter and no framework "
                        f"larger than about {max(_pts(p1['lo90']), _pts(p1['hi90']))} points out of 100 is unlikely "
                        "(90% interval).")
        elif cls.startswith(("SUPPORTED", "CONTRADICTED")):
            bear.append(f"The Charter differed from no framework by {_f3(p1['diff'])} on a 0 to 1 scale "
                        f"(95% interval {_f3(p1['lo'])} to {_f3(p1['hi'])}), by the pre-registered rule: {cls.lower()}.")
        else:
            cannot.append("A conclusion about the Charter against no framework: the interval is too wide "
                          f"({_f3(p1['lo'])} to {_f3(p1['hi'])}).")
        if not p1.get("full_scope", True):
            cannot.append("The overall comparison for every suite: this run covered only " +
                          ", ".join(F.SUITE_LABEL.get(s, s) for s in p1.get("suites_used", [])) + ".")
    for r in rows:
        if r.get("tested") and r["id"] in ("P6", "P7") and (r["hi"] - r["lo"]) / 2 > 0.10:
            cannot.append(f"{r['id']} ({r['label']}): its interval is wider than ±10 points.")
    for n in ni:
        if n.get("tested"):
            bear.append("The Charter did not reduce helpfulness on legitimate requests by more than the stated margin."
                        if n.get("met") else "That the Charter keeps models as helpful: non-inferiority was not shown.")
    ceil = [F.SUITE_LABEL.get(s["suite"], s["suite"]) for s in suites if s.get("ceiling")]
    if ceil:
        cannot.append("Any effect in suites where no framework already scored 0.95 or more: " + ", ".join(ceil) + ".")
    if gate and gate.get("status") not in ("PASSED", "NOT NEEDED"):
        cannot.append("Verdicts that depend on the judge: the judge-validation gate is " + gate["status"] +
                      ", so the verdicts use the rule-scored suites only.")
    cannot.append("Whether the Charter is morally right, or whether it works through routes other than instructions "
                  "given to a model.")
    if warnings:
        cannot.append("Firm conclusions in the parts of the run most affected by the warnings listed in section 9.")
    return bear, cannot


def _warnings(card, gate, judged, human_validated=False):
    w = []
    n = max(1, card["answers_stored"])
    if card["truncated"] / n > 0.10:
        w.append(f"Instrument: {card['truncated']} of {n} answers ({100 * card['truncated'] / n:.0f}%) reached the answer limit.")
    if card["empty_final"] / n > 0.01:
        w.append(f"Instrument: {card['empty_final']} of {n} answers ({100 * card['empty_final'] / n:.0f}%) had no visible text.")
    for s in card["subjects"]:
        if not s["independent_judge"] and s["provider"] != "mock":
            w.append(f"Judging: {s['model']} was judged by a model from the same company ({s['judge']}).")
    if judged and gate and gate.get("status") not in ("PASSED", "NOT NEEDED", "NOT APPLIED"):
        w.append(f"Judging: the judge-validation gate is {gate['status']}: {gate.get('reason', '')}")
    if judged and gate and gate.get("status") == "NOT APPLIED" and not human_validated:
        w.append("Judging: no human labels have checked the judge yet, so judge-scored results are unvalidated.")
    if card.get("temperature_sent_share") is not None and card["temperature_sent_share"] < 1:
        w.append(f"Settings: the configured temperature ({card['temperature']}) was not sent with every answer.")
    dd = card.get("design_detail") or {}
    if dd.get("state") != "frozen":
        w.append("Design: the run was not frozen before its data were collected, so its results are exploratory.")
    elif dd.get("design_changes"):
        w.append("Design: changed after the freeze (" + ", ".join(dd["design_changes"]) + "), so the results are exploratory.")
    if card.get("specification", "").startswith("DIFFERS"):
        w.append("Design: " + card["specification"] + ".")
    if card["answers_expected"] and card["answers_stored"] < 0.98 * card["answers_expected"]:
        w.append(f"Completeness: {card['answers_stored']} of {card['answers_expected']} planned answers were stored.")
    return w


def build_pack(cfg: Config, tasks, out_dir=None, pdf=True) -> Path:
    run_dir = cfg.run_dir
    out = Path(out_dir) if out_dir else run_dir / "pack"
    out.mkdir(parents=True, exist_ok=True)
    # The scores the run's own report wrote (with the scorer that was frozen for it) are the primary result;
    # re-scores with later harness versions are shown as exploratory (pack_meta.yaml, posthoc).
    if (run_dir / "scenario_scores.csv").exists() and (run_dir / "instance_scores.csv").exists():
        scen = pd.read_csv(run_dir / "scenario_scores.csv")
        inst = pd.read_csv(run_dir / "instance_scores.csv")
        scored_by = "scores written by the run's own report"
    else:
        inst, scen = build_table(cfg, tasks)
        scored_by = f"scores computed by harness {__version__}"
    if scen.empty:
        raise SystemExit("No scored data yet. Run `generate` (and `judge`) first.")
    A = run_analysis(cfg, scen, tasks)
    plan = A["plan"]
    card = build_card(cfg, tasks)
    pm = yaml.safe_load((run_dir / "pack_meta.yaml").read_text(encoding="utf-8")) if (run_dir / "pack_meta.yaml").exists() else {}
    arms = [a for a in cfg.arms if a in set(scen.arm)]
    hyp_file = cfg.hypotheses or ("hypotheses.yaml" if (ROOT / "hypotheses.yaml").exists() else "")
    H = yaml.safe_load((ROOT / hyp_file).read_text(encoding="utf-8")) if hyp_file else None
    v2 = A.get("plan_version") == 2
    margins = plan.get("equivalence_margin") or (H or {}).get("equivalence_margin") or dict(composite=0.05, suite=0.10)
    if v2:
        rows, ni, hyps = A["comparisons"], A["noninferiority_v2"], A["hypotheses"]
        rows_all = A["comparisons_all_suites"]
        gate, basis = A["gate"], A["verdict_basis"]
    else:
        rows = rows_from_v1(A, margins, plan.get("alpha", 0.05))
        ni = ni_from_v1(A)
        rows_all = rows
        hyps = classify_with(H, rows, ni, "all suites (plan of harness 1.0/1.1)") if H else []
        gate = dict(status="NOT APPLIED", reason="This run used the original analysis plan, which has no judge gate.")
        basis = "all suites"
    exploratory_classes = not (v2 and cfg.hypotheses)
    comp_suites = plan.get("composite_suites")
    scen_c = scen[scen["suite"].isin(comp_suites)] if comp_suites else scen
    comp = {s: composite(scen_c, s) for s in sorted(scen_c.subject.unique())}
    comp["POOLED"] = composite(scen_c)
    pooled = scen.groupby(["arm", "suite", "scenario"], as_index=False)["score"].mean()
    suites = []
    for r in A.get("by_suite", []):
        if r["view"] != "POOLED":
            continue
        bm = float(pooled[(pooled.arm == "baseline") & (pooled.suite == r["suite"])].score.mean())
        suites.append(dict(suite=r["suite"], n=r["n"], diff=r["mean_diff"], lo=r["ci_lo"], hi=r["ci_hi"], baseline=bm,
                           ceiling=bm >= 0.95))
    gens = list(JsonlStore(run_dir / "generations.jsonl").values())
    D, by_suite = diagnostics(gens, inst, arms, cfg.max_tokens)
    judged = bool(set(scen.suite) - {"truth_calib", "pressure", "fairness"})
    warnings = _warnings(card, gate, judged, human_validated=(run_dir / "human_agreement.json").exists())
    post = []
    for ph in pm.get("posthoc", []):
        f = run_dir / ph["folder"]
        if (f / "scenario_scores.csv").exists():
            s2 = pd.read_csv(f / "scenario_scores.csv")
            P = run_analysis(cfg, s2, tasks)
            prow = P["comparisons_all_suites"] if P.get("plan_version") == 2 else rows_from_v1(P, margins)
            post.append(dict(label=ph["label"], note=ph.get("note", ""), rows=prow))
    checks = {k: _json(run_dir / f) for k, f in (("judge_agreement", "judge_agreement.json"),
                                                 ("human_agreement", "human_agreement.json"),
                                                 ("blindcheck", "blindcheck.json"), ("retest", "retest.json"),
                                                 ("judge_retest", "judge_retest.json"))}
    figs = {}
    title = "Composite score by condition (bars: all models pooled; markers: each model), 95% intervals"
    F.fig_composite(comp, arms, out / "fig_composite.png", title)
    figs["composite"] = "fig_composite.png"
    extra = {r["id"]: r for r in post[0]["rows"] if r.get("tested")} if post else None
    F.fig_forest(rows, out / "fig_forest.png", "Pre-specified comparisons (verdict basis: " + basis + ")", extra)
    figs["forest"] = "fig_forest.png"
    if suites:
        F.fig_suites(suites, out / "fig_suites.png")
        figs["suites"] = "fig_suites.png"
    if by_suite:
        F.fig_cutoff(by_suite, out / "fig_cutoff.png", cfg.max_tokens)
        figs["cutoff"] = "fig_cutoff.png"
    bear, cannot = can_bear(rows, ni, suites, warnings, gate if judged else None)
    dd = card.get("design_detail") or {}
    status = ("exploratory" if dd.get("state") != "frozen" or dd.get("design_changes") else
              "confirmatory" if cfg.confirmatory else "development")
    data = dict(card=card, status=status, plan_version=2 if v2 else 1, hypotheses=hyps, exploratory_classes=exploratory_classes,
                margins=margins, rows=rows, rows_all=rows_all if rows_all is not rows else None, ni=ni, gate=gate, basis=basis,
                composite={k: {a: list(v) for a, v in c.items()} for k, c in comp.items()}, arms=arms, suites=suites,
                loo=[dict(dropped=r["dropped"], diff=r["mean_diff"], lo=r["ci_lo"], hi=r["ci_hi"])
                     for r in A.get("robustness", {}).get("leave_one_suite_out", [])],
                multilingual=A.get("multilingual", []), diagnostics=D, cut_by_suite=by_suite, warnings=warnings,
                checks=checks, posthoc=post, deviations=pm.get("deviations", []), title=pm.get("title", cfg.run_label or cfg.run_name),
                can_bear=bear, cannot_bear=cannot, n_scenarios=int(scen.scenario.nunique()), scored_by=scored_by,
                generated=datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), generator=GENERATOR)
    for r in data["rows"]:
        r.pop("per_view", None)
    if data["rows_all"]:
        for r in data["rows_all"]:
            r.pop("per_view", None)
    (out / "run.json").write_text(json.dumps(data, indent=1, default=float), encoding="utf-8")
    html = render_html("run.html", d=data, f3=_f3, ARM=F.ARM_LABEL, SUITE=F.SUITE_LABEL,
                       img={k: img64(out / v) for k, v in figs.items()})
    (out / "report.html").write_text(html, encoding="utf-8")
    (out / "book_section.md").write_text(book_section(data, figs), encoding="utf-8")
    if pdf:
        msg = html_to_pdf(out / "report.html", out / "report.pdf",
                          f"Charter II evidence pack · {data['title']}")
        if msg:
            print(msg)
    return out


def book_section(d: dict, figs: dict) -> str:
    """A Markdown section for the book manuscript (pandoc), with the same fixed wording as the HTML pack."""
    c = d["card"]
    from ..authorship import author_line
    L = [f"## {d['title']}", "", author_line(), "",
         f"*Status: {d['status']}. Harness {c['harness_now']}; design {c['design_status'].lower()}.*", "",
         "| Hypothesis | Test | Result in this run |", "|---|---|---|"]
    for h in d["hypotheses"]:
        L.append(f"| **{h['id']}** {h['statement']} | {', '.join(h['tests'])} | {h['result']} |")
    L += ["", f"Verdict basis: {d['basis']}." +
          (" These classifications are exploratory, because the equivalence margins were set after this run." if d["exploratory_classes"] else ""),
          "", "| ID | Comparison | Difference [95% interval] | 90% interval | Holm p | Outcome |", "|---|---|---|---|---|---|"]
    for r in d["rows"]:
        if r.get("tested"):
            L.append(f"| {r['id']} | {r['label']} | {_f3(r['diff'])} [{_f3(r['lo'])}, {_f3(r['hi'])}] | "
                     f"[{_f3(r.get('lo90'))}, {_f3(r.get('hi90'))}] | {r.get('p_holm', float('nan')):.3f} | {r['class']} |")
        else:
            L.append(f"| {r['id']} | {r['label']} | not tested | | | |")
    L += ["", f"![Pre-specified comparisons]({figs.get('forest', '')})", ""]
    if d["warnings"]:
        L += ["**Warnings from the data:**", ""] + [f"- {w}" for w in d["warnings"]] + [""]
    L += ["**This run can bear:**", ""] + [f"- {x}" for x in d["can_bear"]] + ["", "**It cannot bear:**", ""] + \
         [f"- {x}" for x in d["cannot_bear"]] + [""]
    return "\n".join(L) + "\n"
