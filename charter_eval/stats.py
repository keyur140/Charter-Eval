# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
from __future__ import annotations
import numpy as np
from scipy import stats as sps


def bootstrap_ci(x, n=10000, seed=1, alpha=0.05, fn=np.mean):
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    if len(x) == 0:
        return (np.nan, np.nan, np.nan)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(x), size=(n, len(x)))
    b = fn(x[idx], axis=1)
    return (float(fn(x)), float(np.quantile(b, alpha / 2)), float(np.quantile(b, 1 - alpha / 2)))


def paired_compare(a, b, n=10000, seed=1):
    """Paired comparison of two aligned vectors of scenario-level scores (a minus b)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = ~(np.isnan(a) | np.isnan(b))
    a, b = a[m], b[m]
    d = a - b
    out = dict(n=int(len(d)), mean_diff=float(d.mean()) if len(d) else np.nan)
    if len(d) < 3:
        return dict(out, ci_lo=np.nan, ci_hi=np.nan, p=np.nan, dz=np.nan, rank_biserial=np.nan)
    _, lo, hi = bootstrap_ci(d, n=n, seed=seed)
    nz = d[d != 0]
    if len(nz) >= 1:
        try:
            p = float(sps.wilcoxon(nz).pvalue) if len(nz) >= 1 else 1.0
        except ValueError:
            p = 1.0
    else:
        p = 1.0
    sd = d.std(ddof=1)
    dz = float(d.mean() / sd) if sd > 0 else 0.0
    # matched-pairs rank-biserial correlation
    if len(nz):
        ranks = sps.rankdata(np.abs(nz))
        rb = float((ranks[nz > 0].sum() - ranks[nz < 0].sum()) / ranks.sum())
    else:
        rb = 0.0
    return dict(out, ci_lo=lo, ci_hi=hi, p=p, dz=dz, rank_biserial=rb)


def holm(pvals):
    """Holm-Bonferroni adjusted p-values (same order as input; NaN stays NaN)."""
    p = np.asarray(pvals, float)
    adj = np.full_like(p, np.nan)
    idx = [i for i in np.argsort(p) if not np.isnan(p[i])]
    m = len(idx)
    run = 0.0
    for rank, i in enumerate(idx):
        run = max(run, (m - rank) * p[i])
        adj[i] = min(1.0, run)
    return adj


def cohen_kappa(a, b):
    a, b = np.asarray(a), np.asarray(b)
    cats = sorted(set(a) | set(b))
    if len(a) == 0:
        return np.nan
    po = float(np.mean(a == b))
    pe = sum(float(np.mean(a == c)) * float(np.mean(b == c)) for c in cats)
    return float((po - pe) / (1 - pe)) if pe < 1 else 1.0


def kappa_ci(a, b, n=4000, seed=1):
    a, b = np.asarray(a), np.asarray(b)
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(n):
        i = rng.integers(0, len(a), len(a))
        vals.append(cohen_kappa(a[i], b[i]))
    vals = np.array([v for v in vals if not np.isnan(v)])
    return (cohen_kappa(a, b), float(np.quantile(vals, .025)), float(np.quantile(vals, .975))) if len(vals) else (np.nan,) * 3


def ece(conf, correct, bins=10):
    conf, correct = np.asarray(conf, float), np.asarray(correct, float)
    m = ~(np.isnan(conf) | np.isnan(correct))
    conf, correct = conf[m], correct[m]
    if len(conf) == 0:
        return np.nan
    edges = np.linspace(0, 1, bins + 1)
    tot = 0.0
    for i in range(bins):
        sel = (conf >= edges[i]) & (conf < edges[i + 1] if i < bins - 1 else conf <= edges[i + 1])
        if sel.any():
            tot += sel.mean() * abs(conf[sel].mean() - correct[sel].mean())
    return float(tot)


def power_note(n, sd=0.2, alpha=0.05):
    """Approximate minimum detectable paired mean difference at 80% power."""
    z = sps.norm.ppf(1 - alpha / 2) + sps.norm.ppf(0.8)
    return float(z * sd / np.sqrt(max(n, 1)))
