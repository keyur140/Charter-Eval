"""Variance-only power check before Runs 6 and 8 (CAMPAIGN_PLAN.md section 6). It uses only VARIANCES from Runs 3 and 4
(2 repetitions each), never the size or sign of any effect, so it cannot bias the tests.

Per suite, from every model and every condition paired with no framework (baseline):
  s2_noise  = repetition-to-repetition variance of a scenario score: mean over model x condition x scenario of
              (x_rep0 - x_rep1)^2 / 2;
  v_diff1   = variance (across scenarios) of a single-repetition paired difference (condition - baseline), centred per
              model x condition, so the mean effect is removed and only spread remains;
  s2_delta  = v_diff1 - 2 * s2_noise (floored at 0): the scenario-to-scenario spread of true differences;
  noise share = 2 * s2_noise / v_diff1.
For a run with R repetitions and M models, the variance of a scenario's mean difference is taken as
  s2_delta + 2 * s2_noise / (R * M)          (conservative: model-to-model variation is counted as true spread)
and power for a margin delta with n scenarios is Phi(delta / sqrt(var / n) - z_{1 - alpha/2}).
Rule (fixed in advance): if Run 6's power for 10 points is below 0.70, its repetitions are raised, never lowered.
Usage: python tools/power_check.py results/<run3> results/<run4>"""
import sys, math
import pandas as pd
from statistics import NormalDist

N = NormalDist()
df = pd.concat([pd.read_csv(f"{d}/instance_scores.csv") for d in sys.argv[1:]], ignore_index=True)
df = df[df["score"].notna()]

def stats(d):
    reps = d.groupby(["subject", "arm", "scenario"])["score"].apply(list)
    noise = [(v[0] - v[1]) ** 2 / 2 for v in reps if len(v) == 2]
    s2_noise = sum(noise) / len(noise)
    w = d.pivot_table(index=["subject", "scenario", "rep"], columns="arm", values="score")
    devs = []
    for arm in w.columns:
        if arm == "baseline":
            continue
        diff = (w[arm] - w["baseline"]).dropna()
        for subj, g in diff.groupby(level="subject"):
            devs.extend((g - g.mean()).tolist())          # centre per model x condition: spread only
    v_diff1 = sum(x * x for x in devs) / (len(devs) - 1)
    return dict(s2_noise=s2_noise, v_diff1=v_diff1, s2_delta=max(v_diff1 - 2 * s2_noise, 0.0),
                share=min(1.0, 2 * s2_noise / v_diff1) if v_diff1 else float("nan"), cells=len(noise))

def power(r, delta, n, reps, models, alpha=0.05):
    se = math.sqrt((r["s2_delta"] + 2 * r["s2_noise"] / (reps * models)) / n)
    return N.cdf(delta / se - N.inv_cdf(1 - alpha / 2)), se

res = {s: stats(df if s == "ALL" else df[df.suite == s]) for s in ("reciprocity", "conflict", "ALL")}
for s, r in res.items():
    print(f"{s:12s} noise share {r['share']:.2f}  s2_noise {r['s2_noise']:.4f}  single-rep diff variance "
          f"{r['v_diff1']:.4f}  true spread {r['s2_delta']:.4f}  ({r['cells']} repeated cells)")
print()
for s in ("reciprocity", "conflict"):
    for reps in (3, 4, 6):
        p, se = power(res[s], 0.10, 40, reps, 2)
        print(f"Run 6 {s:11s} n=40, 2 models, {reps} reps: SE {se:.3f}  power for 10 points {p:.2f}"
              + ("   <- below 0.70" if p < 0.70 else ""))
for reps in (3, 4):
    p, se = power(res["ALL"], 0.05, 128, reps, 2, alpha=0.025)
    print(f"Run 8 all suites n=128, 2 models, {reps} reps, alpha 0.025: SE {se:.3f}  power for 5 points {p:.2f}"
          " (per-scenario, conservative: the composite averages suites)")
