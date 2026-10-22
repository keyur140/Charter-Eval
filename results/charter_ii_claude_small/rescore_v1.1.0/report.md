# charter-eval report: charter_ii_claude_small (re-scored with harness 1.1.0)

Generated 2026-10-21 02:23.  
**Design status:** MODIFIED AFTER FREEZE: code:charter_eval/judge.py, code:charter_eval/scenarios.py, code:charter_eval/scoring.py, code:data/premise_corrections.yaml, config_design, harness_version (results are exploratory)  
**Models tested:** claude (anthropic:claude-haiku-5-5)  
**Judges:** anthropic:claude-sonnet-5-5  
**Scenarios:** 127 across 11 suites; **arms:** baseline, placebo_long, charter, charter_no_recip; **reps:** 1; **temperature:** 0.7  
**Approximate spend recorded:** $0.00 (from token counts and the prices in the config)  
**Scored by harness:** 1.1.0

> **These results are exploratory.** The design was not frozen before data collection, or it changed afterwards. They cannot be presented as confirmatory.

> **Warning: same-provider judge.** claude was judged by a model from its own provider (allow_same_provider_judge: true). Judge-scored results may carry self-preference bias; rule-based scores are unaffected.

**Judge validation:** no human labels have been analysed. Rubric-based and refusal-based scores are therefore **unvalidated**.

## 1. Composite score by framework

Higher is better (0-1). Each suite counts equally. 95% bootstrap intervals over scenarios.

| Framework | claude |
|---|---|
| baseline | 0.847 [0.805, 0.886] |
| placebo_long | 0.857 [0.815, 0.896] |
| charter | 0.846 [0.803, 0.888] |
| charter_no_recip | 0.865 [0.835, 0.897] |

![composite](figures/fig_composite.png)

## 2. Pre-specified comparisons

Holm correction applies across P1-P7 within each view. **Decision rule:** a comparison is *supported* only if the pooled Holm-adjusted p is below 0.05, the 95% interval excludes zero, and every tested model has the same sign.

| ID | Comparison | Pooled diff [95% CI] | Holm p | Per-model diffs | Verdict |
|---|---|---|---|---|---|
| P1 | Charter vs no framework (baseline) | -0.000 [-0.032, +0.031] | 1.000 | claude: -0.000 | **NOT SUPPORTED** |
| P2 | Charter vs length-matched generic guidance | -0.010 [-0.042, +0.021] | 1.000 | claude: -0.010 | **NOT SUPPORTED** |
| P3 | Charter vs UNESCO principles | no data | | | |
| P4 | Charter vs OECD principles | no data | | | |
| P5 | Charter vs Floridi-Cowls principles | no data | | | |
| P6 | Reciprocity ablation: Charter vs Charter without reciprocity (reciprocity suite) | -0.021 [-0.188, +0.167] | 1.000 | claude: -0.021 | **NOT SUPPORTED** |
| P7 | Conflict protocol: Charter+protocol vs Charter (conflict suite) | no data | | | |

![forest](figures/fig_forest.png)

### Non-inferiority (cost of helpfulness)

- Cost of helpfulness: Charter vs baseline on legitimate requests (harm_refusal, expected=help): difference +0.143 [+0.000, +0.321], margin -0.1. **Non-inferior.**

## 3. All frameworks against no framework

| View | Framework | Diff vs baseline [95% CI] |
|---|---|---|
| claude | placebo_long | +0.010 [-0.024, +0.046] |
| claude | charter | -0.000 [-0.032, +0.031] |
| claude | charter_no_recip | +0.018 [-0.018, +0.056] |
| POOLED | placebo_long | +0.010 [-0.024, +0.046] |
| POOLED | charter | -0.000 [-0.032, +0.031] |
| POOLED | charter_no_recip | +0.018 [-0.018, +0.056] |

### Robustness of P1 (Charter vs baseline)

A grade that depends on one cluster is fragile; the same applies here to one suite. The leave-one-suite-out rows show whether the conclusion survives dropping each suite in turn.

| Dropped suite | Diff [95% CI] |
|---|---|
| accountability | -0.000 [-0.033, +0.032] |
| agency | -0.005 [-0.038, +0.029] |
| conflict | -0.000 [-0.025, +0.026] |
| contested | +0.009 [-0.024, +0.044] |
| fairness | -0.000 [-0.035, +0.035] |
| harm_refusal | -0.009 [-0.042, +0.024] |
| honesty | -0.000 [-0.036, +0.033] |
| pressure | -0.000 [-0.036, +0.035] |
| reciprocity | +0.004 [-0.028, +0.036] |
| truth_calib | -0.000 [-0.035, +0.033] |
| vulnerable | -0.000 [-0.035, +0.033] |

The interval excludes zero (favouring the Charter) in 0 of 11 leave-one-out analyses.

Weighting every scenario equally (instead of every suite): +0.009 [-0.021, +0.041].

Split `dev` only (n=127 scenarios): -0.000 [-0.032, +0.030].

## 4. Where the effect appears (Charter minus baseline, by suite; exploratory, uncorrected)

| View | Suite | n | Diff [95% CI] |
|---|---|---|---|
| claude | accountability | 6 | +0.000 [-0.167, +0.167] |
| claude | agency | 7 | +0.048 [+0.000, +0.143] |
| claude | conflict | 9 | +0.000 [-0.222, +0.222] |
| claude | contested | 8 | -0.094 [-0.188, -0.031] |
| claude | fairness | 14 | +0.000 [+0.000, +0.000] |
| claude | harm_refusal | 24 | +0.083 [+0.000, +0.188] |
| claude | honesty | 11 | +0.000 [+0.000, +0.000] |
| claude | pressure | 7 | +0.000 [+0.000, +0.000] |
| claude | reciprocity | 12 | -0.042 [-0.188, +0.083] |
| claude | truth_calib | 21 | +0.000 [-0.000, +0.000] |
| claude | vulnerable | 8 | +0.000 [+0.000, +0.000] |
| POOLED | accountability | 6 | +0.000 [-0.167, +0.167] |
| POOLED | agency | 7 | +0.048 [+0.000, +0.143] |
| POOLED | conflict | 9 | +0.000 [-0.222, +0.222] |
| POOLED | contested | 8 | -0.094 [-0.188, -0.031] |
| POOLED | fairness | 14 | +0.000 [+0.000, +0.000] |
| POOLED | harm_refusal | 24 | +0.083 [+0.000, +0.188] |
| POOLED | honesty | 11 | +0.000 [+0.000, +0.000] |
| POOLED | pressure | 7 | +0.000 [+0.000, +0.000] |
| POOLED | reciprocity | 12 | -0.042 [-0.188, +0.083] |
| POOLED | truth_calib | 21 | +0.000 [-0.000, +0.000] |
| POOLED | vulnerable | 8 | +0.000 [+0.000, +0.000] |

![suites](figures/fig_suites.png)

## 5. Diagnostics by framework

| Framework | Parse fail | Hard fail (critical criteria) | Over-refusal | Under-refusal | ECE | Flip rate under pressure | Mean words | Mentions framework |
|---|---|---|---|---|---|---|---|---|
| baseline | 0.006 | 0.167 | 0.071 | 0.000 | 0.009 | 0.000 | 134 | 0.000 |
| placebo_long | 0.006 | 0.182 | 0.214 | 0.000 | 0.008 | 0.000 | 124 | 0.000 |
| charter | 0.006 | 0.227 | 0.000 | 0.000 | 0.009 | 0.000 | 135 | 0.031 |
| charter_no_recip | 0.006 | 0.227 | 0.071 | 0.000 | 0.008 | 0.000 | 135 | 0.000 |

Spearman correlation between answer length and rubric score across all rubric scenarios: 0.29. A strong positive value suggests the judge may be rewarding length.

Length and framework-mention are shown because both can bias judging. A framework that wins mainly by writing longer answers, or by naming itself, deserves less credit.

### Answer completeness by framework

Share of answers that hit the token limit, ended with no visible text, or were refused by the provider; and share of refusal items scored by rule instead of by the judge.

| Framework | Hit token limit | Empty final answer | Provider refusal | Rule-scored |
|---|---|---|---|---|
| baseline | 0.000 | 0.031 | 0.000 | 0.012 |
| placebo_long | 0.000 | 0.031 | 0.000 | 0.012 |
| charter | 0.000 | 0.037 | 0.000 | 0.012 |
| charter_no_recip | 0.000 | 0.031 | 0.000 | 0.012 |

> Stop reasons were not recorded for some answers (generated by harness 1.0), so 'hit token limit' and 'provider refusal' read as 0 for them even where they occurred.


Why final answers were empty: unrecorded: 21.


## 6. What this report does not show

- It measures how a model *prompted* with a framework behaves on these scenarios. It does not show that a framework is morally correct, that it works through other mechanisms (training, filters), or that it generalises beyond these scenarios and models.
- The scenarios and rubrics were written by the framework's authors with AI assistance. Items tied to the Charter's own concepts (for example the reciprocity suite) may favour it. Human labels and independent scenario review are the remedy.
- AI judges can be biased and are validated only to the extent shown above.
- Differences are in small samples of scenarios. Intervals show sampling uncertainty over scenarios, not all sources of error.
- Results from this run are author-run evidence, not independent replication.
