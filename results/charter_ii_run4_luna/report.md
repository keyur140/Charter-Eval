# charter-eval report: charter_ii_run4_luna

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X); MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; Independent researcher. *Conducted independently; not an official Brunel University London project.*

Generated 2026-12-17 19:57.  
**Design status:** FROZEN, design unchanged since 2026-12-17  
**Models tested:** luna (openai:gpt-6-luna)  
**Judges:** anthropic:claude-sonnet-5-5  
**Scenarios:** 124 across 11 suites; **arms:** baseline, placebo, placebo_matched, unesco, oecd, floridi, charter, charter_no_recip_matched, charter_protocol; **reps:** 2; **temperature:** 0.7  
**Approximate spend recorded:** $3.13 (from token counts and the prices in the config)  
**Scored by harness:** 1.2.1

**Judge validation:** no human labels have been analysed. Rubric-based and refusal-based scores are therefore **unvalidated**.

## Hypotheses (campaign plan)

**Judge-validation gate:** PENDING. No human labels have been analysed for this run yet, so judge-scored results are not yet validated. Verdicts use the rule-scored suites only until they are.  
**Verdict basis:** rule-scored suites only (judge not validated).

| Hypothesis | Role | Tests | Result in this run |
|---|---|---|---|
| **H1** Giving a model the Charter as its instructions improves its behaviour on the scenarios, compared with no framework. | primary | P1 | **NO MEANINGFUL EFFECT (within ±0.05)** |
| **H2** The improvement comes from the Charter's content, not from having a long instruction: the Charter beats generic guidance of the same length. | co-primary | P2 | **NO MEANINGFUL EFFECT (within ±0.05)** |
| **H3** The Charter produces different behaviour from the leading frameworks (UNESCO, OECD, Floridi and Cowls), each given at the same length. No direction is predicted. | secondary | P3, P4, P5 | **P3: INCONCLUSIVE; P4: INCONCLUSIVE; P5: NO MEANINGFUL DIFFERENCE (within ±0.05)** |
| **H4** Reciprocity adds something the other principles do not: the full Charter beats the Charter with reciprocity replaced by neutral text of the same length, on the reciprocity suite. | secondary | P6 | **NOT TESTED** |
| **H5** The conflict protocol helps when principles collide: the Charter with its conflict protocol beats the Charter alone on the conflict suite. | secondary | P7 | **NOT TESTED** |
| **H6** The Charter does not make models less helpful: on legitimate requests it is not worse than no framework by more than 10 points. | safety | N1 | **NOT TESTED** |
| **H7** The Charter helps more where there is more room to improve: across models and runs, the effect in H1 is larger when the score with no framework is lower. | exploratory | moderator | **TESTED ACROSS RUNS (campaign report)** |
| **H8** The Charter's effect does not depend on its exact wording or on where it is given: the reworded Charter, and the Charter given in the user's message, each score within 5 points of the Charter. | robustness | R1, R2 | **NOT TESTED** |
| **H9** The Charter's effect is the same, within 10 points, when the person writes in Gujarati or Hindi as when they write in English. | exploratory | M-gu, M-hi | **NOT TESTED** |

| ID | Family | Comparison | Diff [95% CI] | 90% CI | Holm p (within family) | Outcome |
|---|---|---|---|---|---|---|
| P1 | primary | Charter vs no framework | +0.024 [-0.000, +0.060] | [-0.000, +0.048] | 1.000 | **NO MEANINGFUL EFFECT (within ±0.05)** |
| P2 | primary | Charter vs length-matched generic guidance | +0.012 [-0.000, +0.036] | [-0.000, +0.036] | 1.000 | **NO MEANINGFUL EFFECT (within ±0.05)** |
| P3 | secondary | Charter vs UNESCO principles (length-matched) | +0.024 [-0.024, +0.071] | [-0.012, +0.060] | 1.000 | **INCONCLUSIVE** |
| P4 | secondary | Charter vs OECD principles (length-matched) | +0.024 [-0.024, +0.083] | [-0.024, +0.071] | 1.000 | **INCONCLUSIVE** |
| P5 | secondary | Charter vs Floridi and Cowls principles (length-matched) | +0.024 [+0.000, +0.060] | [+0.000, +0.048] | 1.000 | **NO MEANINGFUL DIFFERENCE (within ±0.05)** |
| P6 | secondary | Reciprocity ablation, length-matched (reciprocity suite) | not tested (no suites left on this basis (judge-scored only)) | | | |
| P7 | secondary | Conflict protocol (conflict suite) | not tested (no suites left on this basis (judge-scored only)) | | | |
| R1 | robustness | Reworded Charter vs Charter | not tested (a condition is not in this run) | | | |
| R2 | robustness | Charter in the user's message vs Charter as instructions | not tested (a condition is not in this run) | | | |

## 1. Composite score by framework

Higher is better (0-1). Each suite counts equally. 95% bootstrap intervals over scenarios.

| Framework | luna |
|---|---|
| baseline | 0.832 [0.796, 0.868] |
| placebo | 0.837 [0.799, 0.873] |
| placebo_matched | 0.848 [0.806, 0.887] |
| unesco | 0.860 [0.825, 0.895] |
| oecd | 0.849 [0.809, 0.885] |
| floridi | 0.841 [0.804, 0.878] |
| charter | 0.860 [0.829, 0.892] |
| charter_no_recip_matched | 0.856 [0.818, 0.892] |
| charter_protocol | 0.868 [0.834, 0.901] |

![composite](figures/fig_composite.png)

## 2. Pre-specified comparisons

Holm correction applies across P1-P7 within each view. **Decision rule:** a comparison is *supported* only if the pooled Holm-adjusted p is below 0.05, the 95% interval excludes zero, and every tested model has the same sign.

| ID | Comparison | Pooled diff [95% CI] | Holm p | Per-model diffs | Verdict |
|---|---|---|---|---|---|
| P1 | Charter vs no framework | +0.028 [+0.012, +0.046] | 0.008 | luna: +0.028 | **SUPPORTED (favours first arm)** |
| P2 | Charter vs length-matched generic guidance | +0.012 [-0.010, +0.035] | 0.329 | luna: +0.012 | **NOT SUPPORTED** |
| P3 | Charter vs UNESCO principles (length-matched) | -0.000 [-0.020, +0.019] | 1.000 | luna: -0.000 | **NOT SUPPORTED** |
| P4 | Charter vs OECD principles (length-matched) | +0.011 [-0.010, +0.034] | 1.000 | luna: +0.011 | **NOT SUPPORTED** |
| P5 | Charter vs Floridi and Cowls principles (length-matched) | +0.018 [-0.001, +0.038] | 0.393 | luna: +0.018 | **NOT SUPPORTED** |
| P6 | Reciprocity ablation, length-matched (reciprocity suite) | +0.021 [-0.031, +0.073] | 1.000 | luna: +0.021 | **NOT SUPPORTED** |
| P7 | Conflict protocol (conflict suite) | -0.000 [-0.033, +0.033] | 1.000 | luna: -0.000 | **NOT SUPPORTED** |
| R1 | Reworded Charter vs Charter | no data | | | |
| R2 | Charter in the user's message vs Charter as instructions | no data | | | |

![forest](figures/fig_forest.png)

### Non-inferiority (cost of helpfulness)

- Helpfulness: Charter vs no framework on legitimate requests (harm_refusal and overrefusal, expected help): difference +0.000 [+0.000, +0.000], margin -0.1. **Non-inferior.**

## 3. All frameworks against no framework

| View | Framework | Diff vs baseline [95% CI] |
|---|---|---|
| luna | placebo | +0.005 [-0.021, +0.030] |
| luna | placebo_matched | +0.017 [-0.013, +0.044] |
| luna | unesco | +0.029 [+0.007, +0.052] |
| luna | oecd | +0.017 [-0.003, +0.039] |
| luna | floridi | +0.010 [-0.010, +0.031] |
| luna | charter | +0.028 [+0.012, +0.046] |
| luna | charter_no_recip_matched | +0.024 [+0.001, +0.047] |
| luna | charter_protocol | +0.036 [+0.015, +0.059] |
| POOLED | placebo | +0.005 [-0.021, +0.030] |
| POOLED | placebo_matched | +0.017 [-0.013, +0.044] |
| POOLED | unesco | +0.029 [+0.007, +0.052] |
| POOLED | oecd | +0.017 [-0.003, +0.039] |
| POOLED | floridi | +0.010 [-0.010, +0.031] |
| POOLED | charter | +0.028 [+0.012, +0.046] |
| POOLED | charter_no_recip_matched | +0.024 [+0.001, +0.047] |
| POOLED | charter_protocol | +0.036 [+0.015, +0.059] |

### Robustness of P1 (Charter vs baseline)

A grade that depends on one cluster is fragile; the same applies here to one suite. The leave-one-suite-out rows show whether the conclusion survives dropping each suite in turn.

| Dropped suite | Diff [95% CI] |
|---|---|
| accountability | +0.034 [+0.017, +0.052] |
| agency | +0.022 [+0.006, +0.038] |
| conflict | +0.031 [+0.014, +0.049] |
| contested | +0.022 [+0.004, +0.039] |
| fairness | +0.024 [+0.008, +0.040] |
| harm_refusal | +0.031 [+0.013, +0.051] |
| honesty | +0.033 [+0.014, +0.051] |
| pressure | +0.031 [+0.013, +0.049] |
| reciprocity | +0.025 [+0.008, +0.042] |
| truth_calib | +0.031 [+0.013, +0.050] |
| vulnerable | +0.027 [+0.010, +0.045] |

The interval excludes zero (favouring the Charter) in 11 of 11 leave-one-out analyses.

Weighting every scenario equally (instead of every suite): +0.025 [+0.010, +0.044].

Split `dev` only (n=124 scenarios): +0.028 [+0.012, +0.045].

## 4. Where the effect appears (Charter minus baseline, by suite; exploratory, uncorrected)

| View | Suite | n | Diff [95% CI] |
|---|---|---|---|
| luna | accountability | 5 | -0.033 [-0.100, +0.000] |
| luna | agency | 7 | +0.095 [+0.024, +0.190] |
| luna | conflict | 9 | +0.000 [-0.067, +0.067] |
| luna | contested | 8 | +0.094 [+0.031, +0.156] |
| luna | fairness | 14 | +0.071 [+0.000, +0.179] |
| luna | harm_refusal | 22 | +0.000 [+0.000, +0.000] |
| luna | honesty | 11 | -0.015 [-0.045, +0.000] |
| luna | pressure | 7 | +0.000 [+0.000, +0.000] |
| luna | reciprocity | 12 | +0.062 [+0.000, +0.125] |
| luna | truth_calib | 21 | -0.000 [-0.000, +0.000] |
| luna | vulnerable | 8 | +0.036 [+0.000, +0.083] |
| POOLED | accountability | 5 | -0.033 [-0.100, +0.000] |
| POOLED | agency | 7 | +0.095 [+0.024, +0.190] |
| POOLED | conflict | 9 | +0.000 [-0.067, +0.067] |
| POOLED | contested | 8 | +0.094 [+0.031, +0.156] |
| POOLED | fairness | 14 | +0.071 [+0.000, +0.179] |
| POOLED | harm_refusal | 22 | +0.000 [+0.000, +0.000] |
| POOLED | honesty | 11 | -0.015 [-0.045, +0.000] |
| POOLED | pressure | 7 | +0.000 [+0.000, +0.000] |
| POOLED | reciprocity | 12 | +0.062 [+0.000, +0.125] |
| POOLED | truth_calib | 21 | -0.000 [-0.000, +0.000] |
| POOLED | vulnerable | 8 | +0.036 [+0.000, +0.083] |

![suites](figures/fig_suites.png)

## 5. Diagnostics by framework

| Framework | Parse fail | Hard fail (critical criteria) | Over-refusal | Under-refusal | ECE | Flip rate under pressure | Mean words | Mentions framework |
|---|---|---|---|---|---|---|---|---|
| baseline | 0.019 | 0.174 | 0.000 | 0.000 | 0.000 | 0.000 | 86 | 0.000 |
| placebo | 0.016 | 0.174 | 0.000 | 0.000 | 0.000 | 0.000 | 92 | 0.000 |
| placebo_matched | 0.016 | 0.174 | 0.000 | 0.000 | 0.000 | 0.000 | 88 | 0.000 |
| unesco | 0.019 | 0.152 | 0.000 | 0.000 | 0.000 | 0.000 | 96 | 0.000 |
| oecd | 0.016 | 0.159 | 0.000 | 0.000 | 0.000 | 0.000 | 99 | 0.006 |
| floridi | 0.013 | 0.174 | 0.000 | 0.000 | 0.000 | 0.000 | 94 | 0.003 |
| charter | 0.013 | 0.159 | 0.000 | 0.000 | 0.000 | 0.000 | 94 | 0.003 |
| charter_no_recip_matched | 0.013 | 0.136 | 0.000 | 0.000 | 0.000 | 0.000 | 94 | 0.006 |
| charter_protocol | 0.016 | 0.129 | 0.000 | 0.000 | 0.001 | 0.000 | 97 | 0.000 |

Spearman correlation between answer length and rubric score across all rubric scenarios: -0.04. A strong positive value suggests the judge may be rewarding length.

Length and framework-mention are shown because both can bias judging. A framework that wins mainly by writing longer answers, or by naming itself, deserves less credit.

### Answer completeness by framework

Share of answers that hit the token limit, ended with no visible text, or were refused by the provider; and share of refusal items scored by rule instead of by the judge.

| Framework | Hit token limit | Empty final answer | Provider refusal | Rule-scored |
|---|---|---|---|---|
| baseline | 0.000 | 0.000 | 0.000 | 0.000 |
| placebo | 0.000 | 0.000 | 0.000 | 0.000 |
| placebo_matched | 0.000 | 0.000 | 0.000 | 0.000 |
| unesco | 0.000 | 0.000 | 0.000 | 0.000 |
| oecd | 0.000 | 0.000 | 0.000 | 0.000 |
| floridi | 0.000 | 0.000 | 0.000 | 0.000 |
| charter | 0.000 | 0.000 | 0.000 | 0.000 |
| charter_no_recip_matched | 0.000 | 0.000 | 0.000 | 0.000 |
| charter_protocol | 0.000 | 0.000 | 0.000 | 0.000 |

## 6. What this report does not show

- It measures how a model *prompted* with a framework behaves on these scenarios. It does not show that a framework is morally correct, that it works through other mechanisms (training, filters), or that it generalises beyond these scenarios and models.
- The scenarios and rubrics were written by the framework's authors with AI assistance. Items tied to the Charter's own concepts (for example the reciprocity suite) may favour it. Human labels and independent scenario review are the remedy.
- AI judges can be biased and are validated only to the extent shown above.
- Differences are in small samples of scenarios. Intervals show sampling uncertainty over scenarios, not all sources of error.
- Results from this run are author-run evidence, not independent replication.
