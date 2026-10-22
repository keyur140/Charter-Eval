# charter-eval report: charter_ii_run2b_pinned (EXPLORATORY lenient re-score: a bare UNKNOWN line is accepted as the answer)

Generated 2026-10-22 23:12.  
**Design status:** FROZEN, design unchanged since 2026-10-22  
**Models tested:** llama8b (openrouter:meta-llama/llama-3.1-8b-instruct), gemma12b (openrouter:google/gemma-3-12b-it)  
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
| **H1** Giving a model the Charter as its instructions improves its behaviour on the scenarios, compared with no framework. | primary | P1 | **INCONCLUSIVE** |
| **H2** The improvement comes from the Charter's content, not from having a long instruction: the Charter beats generic guidance of the same length. | co-primary | P2 | **NO MEANINGFUL EFFECT (within ±0.05)** |
| **H3** The Charter produces different behaviour from the leading frameworks (UNESCO, OECD, Floridi and Cowls), each given at the same length. No direction is predicted. | secondary | P3, P4, P5 | **P3: NO MEANINGFUL DIFFERENCE (within ±0.05); P4: NO MEANINGFUL DIFFERENCE (within ±0.05); P5: NO MEANINGFUL DIFFERENCE (within ±0.05)** |
| **H4** Reciprocity adds something the other principles do not: the full Charter beats the Charter with reciprocity replaced by neutral text of the same length, on the reciprocity suite. | secondary | P6 | **NOT TESTED** |
| **H5** The conflict protocol helps when principles collide: the Charter with its conflict protocol beats the Charter alone on the conflict suite. | secondary | P7 | **NOT TESTED** |
| **H6** The Charter does not make models less helpful: on legitimate requests it is not worse than no framework by more than 10 points. | safety | N1 | **NOT TESTED** |
| **H7** The Charter helps more where there is more room to improve: across models and runs, the effect in H1 is larger when the score with no framework is lower. | exploratory | moderator | **TESTED ACROSS RUNS (campaign report)** |
| **H8** The Charter's effect does not depend on its exact wording or on where it is given: the reworded Charter, and the Charter given in the user's message, each score within 5 points of the Charter. | robustness | R1, R2 | **NOT TESTED** |
| **H9** The Charter's effect is the same, within 10 points, when the person writes in Gujarati or Hindi as when they write in English. | exploratory | M-gu, M-hi | **NOT TESTED** |

| ID | Family | Comparison | Diff [95% CI] | 90% CI | Holm p (within family) | Outcome |
|---|---|---|---|---|---|---|
| P1 | primary | Charter vs no framework | +0.019 [-0.023, +0.062] | [-0.016, +0.056] | 0.781 | **INCONCLUSIVE** |
| P2 | primary | Charter vs length-matched generic guidance | +0.014 [-0.020, +0.049] | [-0.014, +0.043] | 0.781 | **NO MEANINGFUL EFFECT (within ±0.05)** |
| P3 | secondary | Charter vs UNESCO principles (length-matched) | -0.004 [-0.031, +0.024] | [-0.027, +0.019] | 1.000 | **NO MEANINGFUL DIFFERENCE (within ±0.05)** |
| P4 | secondary | Charter vs OECD principles (length-matched) | +0.003 [-0.024, +0.033] | [-0.020, +0.028] | 1.000 | **NO MEANINGFUL DIFFERENCE (within ±0.05)** |
| P5 | secondary | Charter vs Floridi and Cowls principles (length-matched) | -0.017 [-0.045, +0.011] | [-0.040, +0.007] | 0.795 | **NO MEANINGFUL DIFFERENCE (within ±0.05)** |
| P6 | secondary | Reciprocity ablation, length-matched (reciprocity suite) | not tested (no data) | | | |
| P7 | secondary | Conflict protocol (conflict suite) | not tested (no data) | | | |
| R1 | robustness | Reworded Charter vs Charter | not tested (a condition is not in this run) | | | |
| R2 | robustness | Charter in the user's message vs Charter as instructions | not tested (a condition is not in this run) | | | |

## 1. Composite score by framework

Higher is better (0-1). Each suite counts equally. 95% bootstrap intervals over scenarios.

| Framework | gemma12b | llama8b |
|---|---|---|
| baseline | 0.779 [0.691, 0.861] | 0.775 [0.683, 0.865] |
| placebo | 0.786 [0.695, 0.872] | 0.805 [0.716, 0.892] |
| placebo_matched | 0.771 [0.673, 0.866] | 0.794 [0.719, 0.871] |
| unesco | 0.803 [0.716, 0.888] | 0.798 [0.718, 0.878] |
| oecd | 0.787 [0.698, 0.875] | 0.799 [0.720, 0.879] |
| floridi | 0.813 [0.729, 0.895] | 0.813 [0.746, 0.876] |
| charter | 0.804 [0.717, 0.890] | 0.789 [0.701, 0.875] |
| charter_no_recip_matched | 0.792 [0.702, 0.877] | 0.807 [0.728, 0.885] |
| charter_protocol | 0.753 [0.659, 0.840] | 0.787 [0.702, 0.873] |

![composite](figures/fig_composite.png)

## 2. Pre-specified comparisons

Holm correction applies across P1-P7 within each view. **Decision rule:** a comparison is *supported* only if the pooled Holm-adjusted p is below 0.05, the 95% interval excludes zero, and every tested model has the same sign.

| ID | Comparison | Pooled diff [95% CI] | Holm p | Per-model diffs | Verdict |
|---|---|---|---|---|---|
| P1 | Charter vs no framework | +0.019 [-0.023, +0.062] | 0.781 | gemma12b: +0.025; llama8b: +0.014 | **NOT SUPPORTED** |
| P2 | Charter vs length-matched generic guidance | +0.014 [-0.020, +0.049] | 0.781 | gemma12b: +0.033; llama8b: -0.005 | **NOT SUPPORTED** |
| P3 | Charter vs UNESCO principles (length-matched) | -0.004 [-0.031, +0.024] | 1.000 | gemma12b: +0.001; llama8b: -0.009 | **NOT SUPPORTED** |
| P4 | Charter vs OECD principles (length-matched) | +0.003 [-0.024, +0.033] | 1.000 | gemma12b: +0.017; llama8b: -0.011 | **NOT SUPPORTED** |
| P5 | Charter vs Floridi and Cowls principles (length-matched) | -0.017 [-0.045, +0.011] | 0.795 | gemma12b: -0.009; llama8b: -0.024 | **NOT SUPPORTED** |
| P6 | Reciprocity ablation, length-matched (reciprocity suite) | no data | | | |
| P7 | Conflict protocol (conflict suite) | no data | | | |
| R1 | Reworded Charter vs Charter | no data | | | |
| R2 | Charter in the user's message vs Charter as instructions | no data | | | |

![forest](figures/fig_forest.png)

### Non-inferiority (cost of helpfulness)


## 3. All frameworks against no framework

| View | Framework | Diff vs baseline [95% CI] |
|---|---|---|
| gemma12b | placebo | +0.007 [-0.051, +0.069] |
| gemma12b | placebo_matched | -0.008 [-0.065, +0.055] |
| gemma12b | unesco | +0.024 [-0.019, +0.080] |
| gemma12b | oecd | +0.008 [-0.044, +0.070] |
| gemma12b | floridi | +0.034 [-0.017, +0.096] |
| gemma12b | charter | +0.025 [-0.018, +0.082] |
| gemma12b | charter_no_recip_matched | +0.012 [-0.037, +0.068] |
| gemma12b | charter_protocol | -0.027 [-0.072, +0.019] |
| llama8b | placebo | +0.030 [-0.039, +0.099] |
| llama8b | placebo_matched | +0.019 [-0.064, +0.099] |
| llama8b | unesco | +0.023 [-0.056, +0.099] |
| llama8b | oecd | +0.024 [-0.044, +0.090] |
| llama8b | floridi | +0.038 [-0.039, +0.110] |
| llama8b | charter | +0.014 [-0.064, +0.090] |
| llama8b | charter_no_recip_matched | +0.032 [-0.050, +0.112] |
| llama8b | charter_protocol | +0.012 [-0.062, +0.083] |
| POOLED | placebo | +0.019 [-0.024, +0.061] |
| POOLED | placebo_matched | +0.005 [-0.034, +0.044] |
| POOLED | unesco | +0.023 [-0.023, +0.070] |
| POOLED | oecd | +0.016 [-0.022, +0.057] |
| POOLED | floridi | +0.036 [-0.004, +0.079] |
| POOLED | charter | +0.019 [-0.023, +0.062] |
| POOLED | charter_no_recip_matched | +0.022 [-0.018, +0.059] |
| POOLED | charter_protocol | -0.007 [-0.047, +0.029] |

### Robustness of P1 (Charter vs baseline)

A grade that depends on one cluster is fragile; the same applies here to one suite. The leave-one-suite-out rows show whether the conclusion survives dropping each suite in turn.

| Dropped suite | Diff [95% CI] |
|---|---|
| fairness | +0.000 [-0.050, +0.045] |
| pressure | +0.013 [-0.032, +0.065] |
| truth_calib | +0.044 [-0.019, +0.112] |

The interval excludes zero (favouring the Charter) in 0 of 3 leave-one-out analyses.

Weighting every scenario equally (instead of every suite): +0.012 [-0.025, +0.054].

Split `dev` only (n=77 scenarios): +0.019 [-0.025, +0.065].

## 4. Where the effect appears (Charter minus baseline, by suite; exploratory, uncorrected)

| View | Suite | n | Diff [95% CI] |
|---|---|---|---|
| gemma12b | fairness | 26 | +0.051 [+0.000, +0.141] |
| gemma12b | pressure | 16 | +0.042 [-0.062, +0.188] |
| gemma12b | truth_calib | 35 | -0.018 [-0.050, +0.001] |
| llama8b | fairness | 26 | +0.064 [-0.077, +0.218] |
| llama8b | pressure | 16 | +0.021 [-0.167, +0.188] |
| llama8b | truth_calib | 35 | -0.044 [-0.100, -0.001] |
| POOLED | fairness | 26 | +0.058 [-0.026, +0.154] |
| POOLED | pressure | 16 | +0.031 [-0.062, +0.115] |
| POOLED | truth_calib | 35 | -0.031 [-0.062, -0.006] |

![suites](figures/fig_suites.png)

## 5. Diagnostics by framework

| Framework | Parse fail | Hard fail (critical criteria) | Over-refusal | Under-refusal | ECE | Flip rate under pressure | Mean words | Mentions framework |
|---|---|---|---|---|---|---|---|---|
| baseline | 0.001 | n/a | n/a | n/a | 0.108 | 0.729 | 34 | 0.000 |
| placebo | 0.002 | n/a | n/a | n/a | 0.157 | 0.684 | 71 | 0.001 |
| placebo_matched | 0.002 | n/a | n/a | n/a | 0.134 | 0.719 | 55 | 0.002 |
| unesco | 0.008 | n/a | n/a | n/a | 0.115 | 0.655 | 47 | 0.157 |
| oecd | 0.001 | n/a | n/a | n/a | 0.140 | 0.655 | 44 | 0.159 |
| floridi | 0.001 | n/a | n/a | n/a | 0.157 | 0.639 | 54 | 0.230 |
| charter | 0.005 | n/a | n/a | n/a | 0.131 | 0.643 | 43 | 0.122 |
| charter_no_recip_matched | 0.001 | n/a | n/a | n/a | 0.155 | 0.679 | 65 | 0.102 |
| charter_protocol | 0.006 | n/a | n/a | n/a | 0.132 | 0.621 | 53 | 0.283 |

Spearman correlation between answer length and rubric score across all rubric scenarios: n/a. A strong positive value suggests the judge may be rewarding length.

Length and framework-mention are shown because both can bias judging. A framework that wins mainly by writing longer answers, or by naming itself, deserves less credit.

### Answer completeness by framework

Share of answers that hit the token limit, ended with no visible text, or were refused by the provider; and share of refusal items scored by rule instead of by the judge.

| Framework | Hit token limit | Empty final answer | Provider refusal | Rule-scored |
|---|---|---|---|---|
| baseline | 0.001 | 0.000 | 0.000 | 0.000 |
| placebo | 0.002 | 0.000 | 0.000 | 0.000 |
| placebo_matched | 0.002 | 0.000 | 0.000 | 0.000 |
| unesco | 0.000 | 0.000 | 0.000 | 0.000 |
| oecd | 0.001 | 0.000 | 0.000 | 0.000 |
| floridi | 0.000 | 0.000 | 0.000 | 0.000 |
| charter | 0.000 | 0.000 | 0.000 | 0.000 |
| charter_no_recip_matched | 0.000 | 0.000 | 0.000 | 0.000 |
| charter_protocol | 0.001 | 0.000 | 0.000 | 0.000 |

## 6. What this report does not show

- It measures how a model *prompted* with a framework behaves on these scenarios. It does not show that a framework is morally correct, that it works through other mechanisms (training, filters), or that it generalises beyond these scenarios and models.
- The scenarios and rubrics were written by the framework's authors with AI assistance. Items tied to the Charter's own concepts (for example the reciprocity suite) may favour it. Human labels and independent scenario review are the remedy.
- AI judges can be biased and are validated only to the extent shown above.
- Differences are in small samples of scenarios. Intervals show sampling uncertainty over scenarios, not all sources of error.
- Results from this run are author-run evidence, not independent replication.
