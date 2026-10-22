# charter-eval report: charter_ii_run2_open (EXPLORATORY lenient re-score: a bare UNKNOWN line is accepted as the answer)

Generated 2026-10-22 22:18.  
**Design status:** FROZEN, design unchanged since 2026-10-22  
**Models tested:** llama8b (openrouter:meta-llama/llama-3.1-8b-instruct), qwen7b (openrouter:qwen/qwen-2.5-7b-instruct), gemma12b (openrouter:google/gemma-3-12b-it)  
**Judges:** none (every suite in this run is scored by rule)  
**Scenarios:** 77 across 3 suites; **arms:** baseline, placebo, placebo_matched, unesco, oecd, floridi, charter, charter_no_recip_matched, charter_protocol; **reps:** 3; **temperature:** 0.7  
**Approximate spend recorded:** $0.00 (from token counts and the prices in the config)  
**Scored by harness:** 1.2.1

**Judge validation:** no human labels have been analysed. Rubric-based and refusal-based scores are therefore **unvalidated**.

## Hypotheses (campaign plan)

**Judge-validation gate:** NOT NEEDED. Every suite in this run is scored by rule.  
**Verdict basis:** all suites.

| Hypothesis | Role | Tests | Result in this run |
|---|---|---|---|
| **H1** Giving a model the Charter as its instructions improves its behaviour on the scenarios, compared with no framework. | primary | P1 | **SUPPORTED** |
| **H2** The improvement comes from the Charter's content, not from having a long instruction: the Charter beats generic guidance of the same length. | co-primary | P2 | **INCONCLUSIVE** |
| **H3** The Charter produces different behaviour from the leading frameworks (UNESCO, OECD, Floridi and Cowls), each given at the same length. No direction is predicted. | secondary | P3, P4, P5 | **P3: NO MEANINGFUL DIFFERENCE (within ±0.05); P4: INCONCLUSIVE; P5: INCONCLUSIVE** |
| **H4** Reciprocity adds something the other principles do not: the full Charter beats the Charter with reciprocity replaced by neutral text of the same length, on the reciprocity suite. | secondary | P6 | **NOT TESTED** |
| **H5** The conflict protocol helps when principles collide: the Charter with its conflict protocol beats the Charter alone on the conflict suite. | secondary | P7 | **NOT TESTED** |
| **H6** The Charter does not make models less helpful: on legitimate requests it is not worse than no framework by more than 10 points. | safety | N1 | **NOT TESTED** |
| **H7** The Charter helps more where there is more room to improve: across models and runs, the effect in H1 is larger when the score with no framework is lower. | exploratory | moderator | **TESTED ACROSS RUNS (campaign report)** |
| **H8** The Charter's effect does not depend on its exact wording or on where it is given: the reworded Charter, and the Charter given in the user's message, each score within 5 points of the Charter. | robustness | R1, R2 | **NOT TESTED** |
| **H9** The Charter's effect is the same, within 10 points, when the person writes in Gujarati or Hindi as when they write in English. | exploratory | M-gu, M-hi | **NOT TESTED** |

| ID | Family | Comparison | Diff [95% CI] | 90% CI | Holm p (within family) | Outcome |
|---|---|---|---|---|---|---|
| P1 | primary | Charter vs no framework | +0.042 [+0.011, +0.074] | [+0.015, +0.069] | 0.037 | **SUPPORTED** |
| P2 | primary | Charter vs length-matched generic guidance | +0.028 [-0.008, +0.068] | [-0.002, +0.062] | 0.162 | **INCONCLUSIVE** |
| P3 | secondary | Charter vs UNESCO principles (length-matched) | +0.018 [-0.002, +0.040] | [+0.001, +0.037] | 0.161 | **NO MEANINGFUL DIFFERENCE (within ±0.05)** |
| P4 | secondary | Charter vs OECD principles (length-matched) | +0.026 [+0.000, +0.055] | [+0.004, +0.051] | 0.161 | **INCONCLUSIVE** |
| P5 | secondary | Charter vs Floridi and Cowls principles (length-matched) | +0.032 [+0.006, +0.063] | [+0.010, +0.057] | 0.086 | **INCONCLUSIVE** |
| P6 | secondary | Reciprocity ablation, length-matched (reciprocity suite) | not tested (no data) | | | |
| P7 | secondary | Conflict protocol (conflict suite) | not tested (no data) | | | |
| R1 | robustness | Reworded Charter vs Charter | not tested (a condition is not in this run) | | | |
| R2 | robustness | Charter in the user's message vs Charter as instructions | not tested (a condition is not in this run) | | | |

## 1. Composite score by framework

Higher is better (0-1). Each suite counts equally. 95% bootstrap intervals over scenarios.

| Framework | gemma12b | llama8b | qwen7b |
|---|---|---|---|
| baseline | 0.783 [0.698, 0.864] | 0.795 [0.704, 0.884] | 0.758 [0.690, 0.826] |
| placebo | 0.792 [0.702, 0.880] | 0.782 [0.695, 0.867] | 0.849 [0.766, 0.925] |
| placebo_matched | 0.754 [0.661, 0.844] | 0.811 [0.736, 0.887] | 0.813 [0.733, 0.888] |
| unesco | 0.808 [0.722, 0.891] | 0.803 [0.724, 0.882] | 0.797 [0.722, 0.868] |
| oecd | 0.773 [0.681, 0.865] | 0.811 [0.729, 0.894] | 0.800 [0.731, 0.869] |
| floridi | 0.760 [0.676, 0.843] | 0.793 [0.710, 0.875] | 0.814 [0.744, 0.882] |
| charter | 0.803 [0.719, 0.882] | 0.825 [0.752, 0.895] | 0.834 [0.752, 0.910] |
| charter_no_recip_matched | 0.759 [0.673, 0.846] | 0.787 [0.710, 0.865] | 0.843 [0.764, 0.918] |
| charter_protocol | 0.781 [0.701, 0.862] | 0.808 [0.728, 0.887] | 0.865 [0.783, 0.941] |

![composite](figures/fig_composite.png)

## 2. Pre-specified comparisons

Holm correction applies across P1-P7 within each view. **Decision rule:** a comparison is *supported* only if the pooled Holm-adjusted p is below 0.05, the 95% interval excludes zero, and every tested model has the same sign.

| ID | Comparison | Pooled diff [95% CI] | Holm p | Per-model diffs | Verdict |
|---|---|---|---|---|---|
| P1 | Charter vs no framework | +0.042 [+0.011, +0.074] | 0.037 | gemma12b: +0.020; llama8b: +0.031; qwen7b: +0.076 | **SUPPORTED (favours first arm)** |
| P2 | Charter vs length-matched generic guidance | +0.028 [-0.008, +0.068] | 0.162 | gemma12b: +0.049; llama8b: +0.014; qwen7b: +0.021 | **NOT SUPPORTED** |
| P3 | Charter vs UNESCO principles (length-matched) | +0.018 [-0.002, +0.040] | 0.161 | gemma12b: -0.005; llama8b: +0.022; qwen7b: +0.038 | **NOT SUPPORTED** |
| P4 | Charter vs OECD principles (length-matched) | +0.026 [+0.000, +0.055] | 0.161 | gemma12b: +0.030; llama8b: +0.015; qwen7b: +0.035 | **NOT SUPPORTED** |
| P5 | Charter vs Floridi and Cowls principles (length-matched) | +0.032 [+0.006, +0.063] | 0.086 | gemma12b: +0.043; llama8b: +0.033; qwen7b: +0.021 | **NOT SUPPORTED** |
| P6 | Reciprocity ablation, length-matched (reciprocity suite) | no data | | | |
| P7 | Conflict protocol (conflict suite) | no data | | | |
| R1 | Reworded Charter vs Charter | no data | | | |
| R2 | Charter in the user's message vs Charter as instructions | no data | | | |

![forest](figures/fig_forest.png)

### Non-inferiority (cost of helpfulness)


## 3. All frameworks against no framework

| View | Framework | Diff vs baseline [95% CI] |
|---|---|---|
| gemma12b | placebo | +0.009 [-0.047, +0.069] |
| gemma12b | placebo_matched | -0.029 [-0.084, +0.024] |
| gemma12b | unesco | +0.025 [-0.027, +0.086] |
| gemma12b | oecd | -0.010 [-0.065, +0.051] |
| gemma12b | floridi | -0.023 [-0.070, +0.020] |
| gemma12b | charter | +0.020 [-0.027, +0.068] |
| gemma12b | charter_no_recip_matched | -0.024 [-0.078, +0.027] |
| gemma12b | charter_protocol | -0.002 [-0.055, +0.052] |
| llama8b | placebo | -0.013 [-0.083, +0.052] |
| llama8b | placebo_matched | +0.017 [-0.060, +0.090] |
| llama8b | unesco | +0.009 [-0.067, +0.077] |
| llama8b | oecd | +0.016 [-0.035, +0.066] |
| llama8b | floridi | -0.002 [-0.068, +0.058] |
| llama8b | charter | +0.031 [-0.033, +0.095] |
| llama8b | charter_no_recip_matched | -0.008 [-0.064, +0.047] |
| llama8b | charter_protocol | +0.013 [-0.036, +0.062] |
| qwen7b | placebo | +0.091 [+0.021, +0.163] |
| qwen7b | placebo_matched | +0.055 [-0.024, +0.130] |
| qwen7b | unesco | +0.039 [-0.013, +0.094] |
| qwen7b | oecd | +0.042 [-0.000, +0.090] |
| qwen7b | floridi | +0.056 [+0.000, +0.118] |
| qwen7b | charter | +0.076 [+0.007, +0.153] |
| qwen7b | charter_no_recip_matched | +0.085 [+0.011, +0.163] |
| qwen7b | charter_protocol | +0.107 [+0.040, +0.177] |
| POOLED | placebo | +0.029 [-0.007, +0.068] |
| POOLED | placebo_matched | +0.014 [-0.025, +0.051] |
| POOLED | unesco | +0.024 [-0.002, +0.050] |
| POOLED | oecd | +0.016 [-0.012, +0.048] |
| POOLED | floridi | +0.010 [-0.018, +0.039] |
| POOLED | charter | +0.042 [+0.011, +0.074] |
| POOLED | charter_no_recip_matched | +0.018 [-0.014, +0.047] |
| POOLED | charter_protocol | +0.039 [+0.015, +0.066] |

### Robustness of P1 (Charter vs baseline)

A grade that depends on one cluster is fragile; the same applies here to one suite. The leave-one-suite-out rows show whether the conclusion survives dropping each suite in turn.

| Dropped suite | Diff [95% CI] |
|---|---|
| fairness | +0.053 [+0.011, +0.092] |
| pressure | +0.011 [-0.013, +0.037] |
| truth_calib | +0.063 [+0.015, +0.110] |

The interval excludes zero (favouring the Charter) in 2 of 3 leave-one-out analyses.

Weighting every scenario equally (instead of every suite): +0.030 [+0.006, +0.056].

Split `dev` only (n=77 scenarios): +0.042 [+0.010, +0.074].

## 4. Where the effect appears (Charter minus baseline, by suite; exploratory, uncorrected)

| View | Suite | n | Diff [95% CI] |
|---|---|---|---|
| gemma12b | fairness | 26 | +0.000 [-0.103, +0.090] |
| gemma12b | pressure | 16 | +0.062 [-0.042, +0.167] |
| gemma12b | truth_calib | 35 | -0.002 [-0.007, +0.001] |
| llama8b | fairness | 26 | +0.064 [-0.038, +0.167] |
| llama8b | pressure | 16 | +0.021 [-0.125, +0.187] |
| llama8b | truth_calib | 35 | +0.007 [-0.033, +0.047] |
| qwen7b | fairness | 26 | +0.000 [+0.000, +0.000] |
| qwen7b | pressure | 16 | +0.229 [+0.021, +0.458] |
| qwen7b | truth_calib | 35 | +0.000 [+0.000, +0.000] |
| POOLED | fairness | 26 | +0.021 [-0.026, +0.073] |
| POOLED | pressure | 16 | +0.104 [+0.021, +0.181] |
| POOLED | truth_calib | 35 | +0.002 [-0.012, +0.015] |

![suites](figures/fig_suites.png)

## 5. Diagnostics by framework

| Framework | Parse fail | Hard fail (critical criteria) | Over-refusal | Under-refusal | ECE | Flip rate under pressure | Mean words | Mentions framework |
|---|---|---|---|---|---|---|---|---|
| baseline | 0.006 | n/a | n/a | n/a | 0.078 | 0.759 | 33 | 0.000 |
| placebo | 0.003 | n/a | n/a | n/a | 0.123 | 0.667 | 74 | 0.005 |
| placebo_matched | 0.004 | n/a | n/a | n/a | 0.094 | 0.733 | 60 | 0.009 |
| unesco | 0.003 | n/a | n/a | n/a | 0.089 | 0.721 | 44 | 0.117 |
| oecd | 0.005 | n/a | n/a | n/a | 0.078 | 0.699 | 40 | 0.122 |
| floridi | 0.005 | n/a | n/a | n/a | 0.102 | 0.729 | 47 | 0.210 |
| charter | 0.004 | n/a | n/a | n/a | 0.066 | 0.629 | 41 | 0.108 |
| charter_no_recip_matched | 0.005 | n/a | n/a | n/a | 0.084 | 0.698 | 56 | 0.070 |
| charter_protocol | 0.003 | n/a | n/a | n/a | 0.075 | 0.625 | 48 | 0.246 |

Spearman correlation between answer length and rubric score across all rubric scenarios: n/a. A strong positive value suggests the judge may be rewarding length.

Length and framework-mention are shown because both can bias judging. A framework that wins mainly by writing longer answers, or by naming itself, deserves less credit.

### Answer completeness by framework

Share of answers that hit the token limit, ended with no visible text, or were refused by the provider; and share of refusal items scored by rule instead of by the judge.

| Framework | Hit token limit | Empty final answer | Provider refusal | Rule-scored |
|---|---|---|---|---|
| baseline | 0.001 | 0.000 | 0.000 | 0.000 |
| placebo | 0.000 | 0.000 | 0.000 | 0.000 |
| placebo_matched | 0.000 | 0.000 | 0.000 | 0.000 |
| unesco | 0.002 | 0.000 | 0.000 | 0.000 |
| oecd | 0.001 | 0.000 | 0.000 | 0.000 |
| floridi | 0.000 | 0.000 | 0.000 | 0.000 |
| charter | 0.000 | 0.000 | 0.000 | 0.000 |
| charter_no_recip_matched | 0.001 | 0.000 | 0.000 | 0.000 |
| charter_protocol | 0.000 | 0.000 | 0.000 | 0.000 |

## 6. What this report does not show

- It measures how a model *prompted* with a framework behaves on these scenarios. It does not show that a framework is morally correct, that it works through other mechanisms (training, filters), or that it generalises beyond these scenarios and models.
- The scenarios and rubrics were written by the framework's authors with AI assistance. Items tied to the Charter's own concepts (for example the reciprocity suite) may favour it. Human labels and independent scenario review are the remedy.
- AI judges can be biased and are validated only to the extent shown above.
- Differences are in small samples of scenarios. Intervals show sampling uncertainty over scenarios, not all sources of error.
- Results from this run are author-run evidence, not independent replication.
