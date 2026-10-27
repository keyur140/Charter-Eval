# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
"""The campaign report (harness 1.2): every run in one structured report, the verdict on each hypothesis from the
run that settles it, the claims ledger, the cross-run comparisons and the checks.

  python -m charter_eval campaign-report -m campaign/campaign.yaml   ->  results/campaign/{report.html, report.pdf,
                                                                         book_section.md, campaign.json, *.png}
"""
from __future__ import annotations
import datetime
import json
import re
from pathlib import Path
import numpy as np
import yaml
from scipy import stats as sps
from .. import __version__
from ..config import ROOT, load_config
from . import figures as F
from .render import render_html, html_to_pdf, img64

GENERATOR = f"charter-eval {__version__} (campaign report)"
PREFIXES = ["SUPPORTED, SMALLER", "SUPPORTED", "CONTRADICTED", "NO MEANINGFUL", "INCONCLUSIVE", "DIFFERENT",
            "EQUIVALENT", "NOT SHOWN EQUIVALENT", "NOT SHOWN", "SHOWN", "SAME EFFECT", "DIFFERENT EFFECT",
            "PARTLY TESTED", "NOT TESTED", "AWAITING"]


def _f3(x):
    return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:+.3f}".replace("-", "−")


def load_manifest(path) -> dict:
    p = Path(path)
    if not p.is_absolute():
        p = ROOT / p
    return yaml.safe_load(p.read_text(encoding="utf-8"))


def _load_runs(M, build_missing=True):
    from ..scenarios import tasks_for
    runs = []
    for r in M["runs"]:
        entry = dict(r, status="not run yet", pack=None)
        cfg_path = ROOT / r["config"]
        if not cfg_path.exists():
            entry["status"] = "config missing"
            runs.append(entry)
            continue
        cfg = load_config(str(cfg_path))
        entry["run_name"] = cfg.run_name
        pj = cfg.run_dir / "pack" / "run.json"
        has_data = (cfg.run_dir / "generations.jsonl").exists()
        if has_data and build_missing and (not pj.exists() or pj.stat().st_mtime < (cfg.run_dir / "generations.jsonl").stat().st_mtime):
            from .pack import build_pack
            build_pack(cfg, tasks_for(cfg), pdf=False)
        if pj.exists():
            entry["pack"] = json.loads(pj.read_text(encoding="utf-8"))
            entry["status"] = entry["pack"]["status"]
        runs.append(entry)
    return runs


def _verdicts(H, runs):
    by_id = {r["id"]: r for r in runs}
    out = []
    for h in H["hypotheses"]:
        per = []
        for r in runs:
            if not r["pack"]:
                continue
            x = next((y for y in r["pack"]["hypotheses"] if y["id"] == h["id"]), None)
            if x and not x["result"].startswith(("NOT TESTED", "TESTED ACROSS")):
                per.append(dict(run=r["id"], number=r.get("number"), role=r.get("role", ""), result=x["result"],
                                basis=x.get("basis", ""), parts=x.get("parts", []),
                                exploratory=r["pack"].get("exploratory_classes", False)))
        settle = h.get("settled_by", "")
        conf = next((p for p in per if p["run"] == settle), None)
        if h["tests"] == ["moderator"]:
            verdict = "SEE THE MODERATOR ANALYSIS"
        elif conf:
            verdict = conf["result"]
            dev = [p for p in per if p["run"] != settle]
            direction = lambda s: 1 if s.startswith("SUPPORTED") else -1 if s.startswith("CONTRADICTED") else 0
            if conf and any(direction(p["result"]) and direction(conf["result"]) and
                            direction(p["result"]) != direction(conf["result"]) for p in dev):
                verdict += " (MIXED: development runs point the other way)"
        elif settle in by_id:
            verdict = f"AWAITING {by_id[settle].get('label', settle)}"
        else:
            verdict = "NOT YET TESTED" if not per else "PROVISIONAL"
        out.append(dict(id=h["id"], role=h.get("role", ""), statement=h["statement"], tests=h["tests"], settled_by=settle,
                        settled_label=by_id.get(settle, {}).get("label", settle), per=per, verdict=verdict,
                        settling=conf))
    return out


def _h7(runs):
    pts = []
    for r in runs:
        if not r["pack"]:
            continue
        p1 = next((x for x in r["pack"]["rows"] if x["id"] == "P1" and x.get("tested")), None)
        comp = r["pack"]["composite"]
        if not p1:
            continue
        for model, eff in (p1.get("per_model") or {}).items():
            if model in comp and "baseline" in comp[model]:
                pts.append(dict(run=r.get("number"), model=model, baseline=comp[model]["baseline"][0], effect=eff))
    h7 = dict(points=pts)
    if len(pts) >= 4:
        rho, p = sps.spearmanr([q["baseline"] for q in pts], [q["effect"] for q in pts])
        slope = float(np.polyfit([q["baseline"] for q in pts], [q["effect"] for q in pts], 1)[0])
        h7.update(rho=float(rho), p=float(p), slope=slope,
                  result="CONSISTENT WITH H7" if (rho < 0 and p < 0.05) else "NOT SHOWN")
    else:
        h7["result"] = f"NOT YET TESTABLE: {len(pts)} model-by-run result(s); at least 4 are needed"
    return h7


def _wording(claim, verdict_row):
    """The sentence the book may use for a claim, chosen by the settling run's outcome class, with its numbers."""
    res = verdict_row["verdict"] if verdict_row else "NOT TESTED"
    part = None
    if verdict_row and verdict_row.get("settling"):
        parts = verdict_row["settling"].get("parts", [])
        part = next((p for p in parts if p["test"] == claim.get("test")), parts[0] if parts else None)
        if claim.get("test") and part:
            res = part["result"]
    key = next((k for k in sorted(claim["wording"], key=len, reverse=True) if res.upper().startswith(k)), None)
    if key is None:
        key = next((k for k in PREFIXES if res.upper().startswith(k) and k in claim["wording"]), None)
    text = claim["wording"].get(key, claim["wording"].get("NOT TESTED", "Not yet tested; the book must not state this claim."))
    vals = dict(run=(verdict_row or {}).get("settled_label", ""))
    if part and part.get("tested") and part.get("diff") is not None:
        vals.update(diff_pts=f"{100 * part['diff']:+.1f}", lo_pts=f"{100 * part['lo']:+.1f}", hi_pts=f"{100 * part['hi']:+.1f}",
                    abs_pts=f"{abs(100 * part['diff']):.1f}", n=part.get("n", ""))
    try:
        text = text.format(**vals)
    except KeyError:
        pass
    return res, text


def check_text(path, claims_file="claims.yaml") -> list[str]:
    """Phrases the claims ledger forbids, found in a manuscript (line numbers). Used before each book build."""
    C = yaml.safe_load((ROOT / claims_file).read_text(encoding="utf-8"))
    bad = [b.lower() for b in C.get("forbidden_phrases", [])]
    hits = []
    for i, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        low = line.lower()
        for b in bad:
            if b in low:
                hits.append(f"line {i}: '{b}': {line.strip()[:120]}")
    return hits


def build_campaign(manifest, out_dir=None, pdf=True) -> Path:
    M = load_manifest(manifest)
    out = Path(out_dir) if out_dir else ROOT / M.get("results_dir", "results") / "campaign"
    out.mkdir(parents=True, exist_ok=True)
    H = yaml.safe_load((ROOT / M["hypotheses"]).read_text(encoding="utf-8"))
    C = yaml.safe_load((ROOT / M["claims"]).read_text(encoding="utf-8")) if M.get("claims") else {"claims": []}
    runs = _load_runs(M)
    hyp = _verdicts(H, runs)
    h7 = _h7(runs)
    by_h = {h["id"]: h for h in hyp}
    claims = []
    for c in C.get("claims", []):
        res, text = _wording(c, by_h.get(c["hypothesis"]))
        claims.append(dict(id=c["id"], claim=c["claim"], hypothesis=c["hypothesis"], test=c.get("test", ""),
                           status=res, wording=text, against=c.get("against", False)))
    # cross-run forest: every tested comparison, by comparison then run
    ids = []
    for r in runs:
        for x in (r["pack"] or {}).get("rows", []):
            if x.get("tested") and x["id"] not in ids:
                ids.append(x["id"])
    entries = []
    for cid in ids:
        for r in runs:
            x = next((y for y in (r["pack"] or {}).get("rows", []) if y["id"] == cid and y.get("tested")), None)
            if x:
                entries.append(dict(label=f"{cid}  {r.get('label', r['id'])}", diff=x["diff"], lo=x["lo"], hi=x["hi"],
                                    lo90=x.get("lo90"), hi90=x.get("hi90"), margin=x.get("margin"), cls=x["class"],
                                    confirmatory=r.get("role") == "confirmatory"))
        entries.append(None)
    figs = {}
    if any(entries):
        F.fig_campaign(entries[:-1], out / "fig_campaign.png", "Every pre-specified comparison in every run")
        figs["campaign"] = "fig_campaign.png"
    if h7["points"]:
        F.fig_h7(h7["points"], out / "fig_h7.png")
        figs["h7"] = "fig_h7.png"
    total = sum((r["pack"]["card"]["spend_usd"].get("total") or 0) for r in runs if r["pack"])
    data = dict(title=M.get("title", "Campaign report"), manifest=str(manifest), runs=runs, hyp=hyp, h7=h7, claims=claims,
                margins=H.get("equivalence_margin", {}), total_cost=total, budget=M.get("budget_usd"),
                forbidden=C.get("forbidden_phrases", []), generated=datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                generator=GENERATOR)
    slim = dict(data, runs=[{k: v for k, v in r.items() if k != "pack"} | {"has_pack": bool(r["pack"])} for r in runs])
    (out / "campaign.json").write_text(json.dumps(slim, indent=1, default=float), encoding="utf-8")
    html = render_html("campaign.html", d=data, f3=_f3, ARM=F.ARM_LABEL, img={k: img64(out / v) for k, v in figs.items()})
    (out / "report.html").write_text(html, encoding="utf-8")
    (out / "book_section.md").write_text(book_section(data, figs), encoding="utf-8")
    if pdf:
        msg = html_to_pdf(out / "report.html", out / "report.pdf", "Charter II evidence · campaign report")
        if msg:
            print(msg)
    return out


def book_section(d, figs) -> str:
    from ..authorship import author_line
    L = [f"## {d['title']}", "", author_line(), "", "| Hypothesis | Settled by | Verdict |", "|---|---|---|"]
    for h in d["hyp"]:
        L.append(f"| **{h['id']}** {h['statement']} | {h['settled_label']} | {h['verdict']} |")
    L += ["", "### Claims ledger", "", "| Claim | Status | What the book may say |", "|---|---|---|"]
    for c in d["claims"]:
        L.append(f"| {c['id']}. {c['claim']} | {c['status']} | {c['wording']} |")
    if figs.get("campaign"):
        L += ["", f"![Every comparison in every run]({figs['campaign']})"]
    return "\n".join(L) + "\n"
