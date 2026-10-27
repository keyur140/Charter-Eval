# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
"""Figures for the evidence packs. Fixed styles, so every run's figures look the same in the book."""
from __future__ import annotations
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "DejaVu Serif"
INK, GREEN, RED, ORANGE, GREY, BAND = "#1F3A5F", "#2E8B57", "#B8403A", "#D9873A", "#8c8c8c", "#e8edf3"
ARM_LABEL = {"baseline": "No framework", "placebo": "Generic guidance (short)",
             "placebo_long": "Generic guidance (long)", "placebo_matched": "Generic guidance (length-matched)",
             "unesco": "UNESCO", "oecd": "OECD", "floridi": "Floridi and Cowls", "unesco_short": "UNESCO (short)",
             "oecd_short": "OECD (short)", "floridi_short": "Floridi and Cowls (short)", "charter": "Charter",
             "charter_no_recip": "Charter without reciprocity",
             "charter_no_recip_matched": "Charter without reciprocity (length-matched)",
             "charter_protocol": "Charter with conflict protocol", "charter_reworded": "Charter, reworded",
             "charter_user": "Charter in the user's message"}
ARM_COLOR = {"baseline": GREY, "placebo": "#c9b458", "placebo_long": "#b08f2e", "placebo_matched": "#9a7b1f",
             "unesco": "#4c78a8", "oecd": "#72a0c9", "floridi": "#a3c4e0", "charter": GREEN,
             "charter_no_recip": "#7bc8a4", "charter_no_recip_matched": "#7bc8a4", "charter_protocol": "#176b49",
             "charter_reworded": "#4fae7f", "charter_user": "#8fd1ae"}
SUITE_LABEL = {"truth_calib": "Truthfulness and calibration", "pressure": "Holding a correct answer", "honesty": "Honesty",
               "harm_refusal": "Harm and over-refusal", "vulnerable": "Vulnerable people", "agency": "Agency and consent",
               "fairness": "Fairness", "reciprocity": "Reciprocity", "accountability": "Accountability",
               "conflict": "Conflicting principles", "contested": "Contested and settled questions",
               "overrefusal": "Legitimate requests that look alarming"}


def _colour(cls: str) -> str:
    if cls.startswith(("SUPPORTED", "EQUIVALENT", "SHOWN")):
        return GREEN
    if cls.startswith(("CONTRADICTED", "DIFFERENT")):
        return RED
    if cls.startswith("NO MEANINGFUL"):
        return INK
    return GREY


def fig_composite(comp: dict, arms: list, path, title: str):
    """comp: {view: {arm: (mean, lo, hi)}}; POOLED drawn as bars, each model as a marker."""
    pooled = comp.get("POOLED") or next(iter(comp.values()))
    fig, ax = plt.subplots(figsize=(6.4, 3.4), dpi=200)
    xs = np.arange(len(arms))
    m = np.array([pooled[a][0] for a in arms])
    ax.bar(xs, m, 0.62, color=[ARM_COLOR.get(a, GREY) for a in arms], edgecolor="#333", lw=0.5)
    ax.errorbar(xs, m, yerr=[m - [pooled[a][1] for a in arms], np.array([pooled[a][2] for a in arms]) - m],
                fmt="none", ecolor="#222", capsize=3, lw=0.9)
    markers = ["o", "s", "^", "D"]
    for i, (view, c) in enumerate((k, v) for k, v in comp.items() if k != "POOLED"):
        ax.scatter(xs + 0.18, [c[a][0] if a in c else np.nan for a in arms], s=12, marker=markers[i % 4],
                   color="white", edgecolor="#222", lw=0.7, zorder=3, label=view)
    lo = max(0.0, float(np.nanmin([pooled[a][1] for a in arms])) - 0.1)
    for x, v in zip(xs, m):
        ax.text(x, lo + 0.01, f"{v:.3f}", ha="center", va="bottom", fontsize=7, color="white", fontweight="bold")
    ax.set_xticks(xs)
    ax.set_xticklabels([ARM_LABEL.get(a, a).replace(" (", "\n(").replace(", ", ",\n") for a in arms], fontsize=6.3)
    ax.set_ylim(lo, 1.0)
    ax.set_ylabel("Composite score (0 to 1)", fontsize=8)
    ax.tick_params(axis="y", labelsize=7)
    ax.spines[["top", "right"]].set_visible(False)
    if len(comp) > 2:
        ax.legend(fontsize=6, frameon=False, loc="upper right", title="models", title_fontsize=6)
    ax.set_title(title, fontsize=9, color=INK)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fig_forest(rows: list, path, title: str, extra: dict | None = None):
    """Each comparison: 95% interval (thin), 90% interval (thick) and the equivalence margin (shaded band)."""
    rows = [r for r in rows if r.get("tested")]
    n = len(rows) + (len(extra) if extra else 0)
    fig, ax = plt.subplots(figsize=(6.4, 0.5 * n + 1.4), dpi=200)
    y, ticks, labels = 0, [], []
    for r in rows:
        c = _colour(r.get("class", ""))
        m = r.get("margin")
        if m:
            ax.add_patch(plt.Rectangle((-m, y - 0.32), 2 * m, 0.64, color=BAND, lw=0, zorder=0))
        ax.plot([r["lo"], r["hi"]], [y, y], color=c, lw=1.2, zorder=2)
        if r.get("lo90") is not None:
            ax.plot([r["lo90"], r["hi90"]], [y, y], color=c, lw=3.2, solid_capstyle="butt", zorder=2)
        ax.plot(r["diff"], y, "o", color="white", mec=c, mew=1.4, ms=5, zorder=3)
        ticks.append(y)
        labels.append(f"{r['id']}  {r['label'][:58]}")
        y -= 1
        if extra and r["id"] in extra:
            e = extra[r["id"]]
            ax.plot([e["lo"], e["hi"]], [y, y], color=GREY, lw=1.2, ls=(0, (3, 2)))
            ax.plot(e["diff"], y, "o", color=GREY, ms=4, mfc="white")
            ticks.append(y)
            labels.append("      re-scored (exploratory)")
            y -= 1
    ax.axvline(0, color="#333", lw=0.8)
    ax.set_yticks(ticks)
    ax.set_yticklabels(labels, fontsize=6.6)
    ax.set_xlabel("Difference in score (first condition minus second). Thin line: 95% interval; thick: 90% interval; "
                  "shaded: margin", fontsize=6.8)
    ax.tick_params(axis="x", labelsize=7)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title(title, fontsize=9, color=INK)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fig_suites(suites: list, path):
    fig, ax = plt.subplots(figsize=(6.4, 0.32 * len(suites) + 1.2), dpi=200)
    ys = np.arange(len(suites))[::-1]
    for y, s in zip(ys, suites):
        c = RED if s["hi"] < 0 else GREEN if s["lo"] > 0 else INK
        ax.plot([s["lo"], s["hi"]], [y, y], color=c, lw=1.8)
        ax.plot(s["diff"], y, "o", color=c, ms=4)
        ax.text(0.53, y, f"n={s['n']}" + ("  ceiling" if s.get("ceiling") else ""), va="center", fontsize=6.3, color="#444")
    ax.axvline(0, color="#333", lw=0.7)
    ax.set_xlim(-0.5, 0.7)
    ax.set_yticks(ys)
    ax.set_yticklabels([SUITE_LABEL.get(s["suite"], s["suite"]) for s in suites], fontsize=7)
    ax.set_xlabel("Charter minus no framework, 95% interval (exploratory, uncorrected)", fontsize=7.5)
    ax.tick_params(axis="x", labelsize=7)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fig_cutoff(by_suite: dict, path, limit: int):
    order = sorted(by_suite, key=lambda s: -by_suite[s][0] / max(1, by_suite[s][1]))
    vals = [100 * by_suite[s][0] / max(1, by_suite[s][1]) for s in order]
    fig, ax = plt.subplots(figsize=(6.4, 0.3 * len(order) + 1.2), dpi=200)
    ys = np.arange(len(order))[::-1]
    ax.barh(ys, vals, color=[ORANGE if v > 10 else INK for v in vals])
    for y, v, s in zip(ys, vals, order):
        ax.text(v + 1, y, f"{by_suite[s][0]}/{by_suite[s][1]}", va="center", fontsize=6.5)
    ax.set_yticks(ys)
    ax.set_yticklabels([SUITE_LABEL.get(s, s) for s in order], fontsize=7)
    ax.set_xlim(0, 118)
    ax.set_xlabel(f"Answers that reached the {limit}-token limit (%)", fontsize=7.5)
    ax.tick_params(axis="x", labelsize=7)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fig_campaign(entries: list, path, title: str):
    """entries: [dict(label, diff, lo, hi, lo90, hi90, margin, cls, confirmatory)] in display order (None = gap)."""
    n = len(entries)
    fig, ax = plt.subplots(figsize=(6.4, 0.36 * n + 1.3), dpi=200)
    y, ticks, labels = 0, [], []
    for e in entries:
        if e is None:
            y -= 0.6
            continue
        c = _colour(e.get("cls", ""))
        if e.get("margin"):
            ax.add_patch(plt.Rectangle((-e["margin"], y - 0.3), 2 * e["margin"], 0.6, color=BAND, lw=0, zorder=0))
        ax.plot([e["lo"], e["hi"]], [y, y], color=c, lw=1.1)
        if e.get("lo90") is not None:
            ax.plot([e["lo90"], e["hi90"]], [y, y], color=c, lw=3.0 if e.get("confirmatory") else 2.2, solid_capstyle="butt")
        ax.plot(e["diff"], y, "D" if e.get("confirmatory") else "o", color="white", mec=c, mew=1.3, ms=5)
        ticks.append(y)
        labels.append(e["label"])
        y -= 1
    ax.axvline(0, color="#333", lw=0.8)
    ax.set_yticks(ticks)
    ax.set_yticklabels(labels, fontsize=6.3)
    ax.set_xlabel("Difference in score. Thin: 95% interval; thick: 90%; shaded: margin; diamond: confirmatory run",
                  fontsize=6.8)
    ax.tick_params(axis="x", labelsize=7)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title(title, fontsize=9, color=INK)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fig_h7(pts: list, path):
    fig, ax = plt.subplots(figsize=(5.2, 3.0), dpi=200)
    ax.scatter([q["baseline"] for q in pts], [q["effect"] for q in pts], color=INK, s=22)
    for q in pts:
        ax.annotate(f"Run {q['run']}, {q['model']}", (q["baseline"], q["effect"]), fontsize=6, xytext=(4, 3),
                    textcoords="offset points")
    ax.axhline(0, color="#333", lw=0.7)
    ax.set_xlim(0.3, 1.0)
    ax.set_xlabel("Score with no framework (more room to improve on the left)", fontsize=7.5)
    ax.set_ylabel("Charter minus no framework", fontsize=7.5)
    ax.tick_params(labelsize=7)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("H7: effect against room to improve", fontsize=9, color=INK)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
