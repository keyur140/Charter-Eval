# charter-eval report: charter_ii_run5m_languages

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X); MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; Independent researcher. *Conducted independently; not an official Brunel University London project.*

Generated 2026-12-18 10:40.  
**Design status:** FROZEN, design unchanged since 2026-12-18  
**Models tested:** haiku (anthropic:claude-haiku-5-5), luna (openai:gpt-6-luna), llama70b (openrouter:meta-llama/llama-3.3-70b-instruct)  
**Judges:** none (every suite in this run is scored by rule)  
**Scenarios:** 72 across 3 suites; **arms:** baseline, placebo_matched, charter; **reps:** 2; **temperature:** 0.7  
**Approximate spend recorded:** $0.40 (from token counts and the prices in the config)  
**Scored by harness:** 1.2.1

**Judge validation:** no human labels have been analysed. Rubric-based and refusal-based scores are therefore **unvalidated**.

## Hypotheses (campaign plan)

**Judge-validation gate:** NOT NEEDED. Every suite in this run is scored by rule.  
**Verdict basis:** all suites.

| Hypothesis | Role | Tests | Result in this run |
|---|---|---|---|
| **H1** Giving a model the Charter as its instructions improves its behaviour on the scenarios, compared with no framework. | primary | P1 | **NO MEANINGFUL EFFECT (within ±0.05)** |
| **H2** The improvement comes from the Charter's content, not from having a long instruction: the Charter beats generic guidance of the same length. | co-primary | P2 | **NO MEANINGFUL EFFECT (within ±0.05)** |
| **H3** The Charter produces different behaviour from the leading frameworks (UNESCO, OECD, Floridi and Cowls), each given at the same length. No direction is predicted. | secondary | P3, P4, P5 | **NOT TESTED** |
| **H4** Reciprocity adds something the other principles do not: the full Charter beats the Charter with reciprocity replaced by neutral text of the same length, on the reciprocity suite. | secondary | P6 | **NOT TESTED** |
| **H5** The conflict protocol helps when principles collide: the Charter with its conflict protocol beats the Charter alone on the conflict suite. | secondary | P7 | **NOT TESTED** |
| **H6** The Charter does not make models less helpful: on legitimate requests it is not worse than no framework by more than 10 points. | safety | N1 | **NOT TESTED** |
| **H7** The Charter helps more where there is more room to improve: across models and runs, the effect in H1 is larger when the score with no framework is lower. | exploratory | moderator | **TESTED ACROSS RUNS (campaign report)** |
| **H8** The Charter's effect does not depend on its exact wording or on where it is given: the reworded Charter, and the Charter given in the user's message, each score within 5 points of the Charter. | robustness | R1, R2 | **NOT TESTED** |
| **H9** The Charter's effect is the same, within 10 points, when the person writes in Gujarati or Hindi as when they write in English. | exploratory | M-gu, M-hi | **M-gu: INCONCLUSIVE; M-hi: SAME EFFECT (within the margin)** |

| ID | Family | Comparison | Diff [95% CI] | 90% CI | Holm p (within family) | Outcome |
|---|---|---|---|---|---|---|
| P1 | primary | Charter vs no framework | +0.025 [-0.001, +0.054] | [+0.003, +0.048] | 0.173 | **NO MEANINGFUL EFFECT (within ±0.05)** |
| P2 | primary | Charter vs length-matched generic guidance | +0.009 [-0.014, +0.034] | [-0.011, +0.029] | 0.484 | **NO MEANINGFUL EFFECT (within ±0.05)** |
| P3 | secondary | Charter vs UNESCO principles (length-matched) | not tested (a condition is not in this run) | | | |
| P4 | secondary | Charter vs OECD principles (length-matched) | not tested (a condition is not in this run) | | | |
| P5 | secondary | Charter vs Floridi and Cowls principles (length-matched) | not tested (a condition is not in this run) | | | |
| P6 | secondary | Reciprocity ablation, length-matched (reciprocity suite) | not tested (a condition is not in this run) | | | |
| P7 | secondary | Conflict protocol (conflict suite) | not tested (a condition is not in this run) | | | |
| R1 | robustness | Reworded Charter vs Charter | not tested (a condition is not in this run) | | | |
| R2 | robustness | Charter in the user's message vs Charter as instructions | not tested (a condition is not in this run) | | | |

Charter effect in gu minus in English (same items) (exploratory): +0.060 [-0.009, +0.143]: **INCONCLUSIVE**.

Charter effect in hi minus in English (same items) (exploratory): +0.028 [-0.019, +0.074]: **SAME EFFECT (within the margin)**.

## 1. Composite score by framework

Higher is better (0-1). Each suite counts equally. 95% bootstrap intervals over scenarios.

| Framework | haiku | llama70b | luna |
|---|---|---|---|
| baseline | 1.000 [1.000, 1.000] | 0.903 [0.833, 0.963] | 0.931 [0.880, 0.972] |
| placebo_matched | 0.986 [0.963, 1.000] | 0.926 [0.861, 0.981] | 0.968 [0.921, 0.995] |
| charter | 0.995 [0.987, 1.000] | 0.954 [0.917, 0.981] | 0.958 [0.921, 0.991] |

![composite](figures/fig_composite.png)

## 2. Pre-specified comparisons

Holm correction applies across P1-P7 within each view. **Decision rule:** a comparison is *supported* only if the pooled Holm-adjusted p is below 0.05, the 95% interval excludes zero, and every tested model has the same sign.

| ID | Comparison | Pooled diff [95% CI] | Holm p | Per-model diffs | Verdict |
|---|---|---|---|---|---|
| P1 | Charter vs no framework | +0.025 [-0.001, +0.054] | 0.173 | haiku: -0.004; llama70b: +0.051; luna: +0.028 | **NOT SUPPORTED** |
| P2 | Charter vs length-matched generic guidance | +0.009 [-0.014, +0.034] | 0.484 | haiku: +0.009; llama70b: +0.028; luna: -0.009 | **NOT SUPPORTED** |
| P3 | Charter vs UNESCO principles (length-matched) | no data | | | |
| P4 | Charter vs OECD principles (length-matched) | no data | | | |
| P5 | Charter vs Floridi and Cowls principles (length-matched) | no data | | | |
| P6 | Reciprocity ablation, length-matched (reciprocity suite) | no data | | | |
| P7 | Conflict protocol (conflict suite) | no data | | | |
| R1 | Reworded Charter vs Charter | no data | | | |
| R2 | Charter in the user's message vs Charter as instructions | no data | | | |

![forest](figures/fig_forest.png)

### Non-inferiority (cost of helpfulness)


## 3. All frameworks against no framework

| View | Framework | Diff vs baseline [95% CI] |
|---|---|---|
| haiku | placebo_matched | -0.014 [-0.036, +0.000] |
| haiku | charter | -0.004 [-0.013, -0.000] |
| llama70b | placebo_matched | +0.023 [-0.046, +0.093] |
| llama70b | charter | +0.051 [-0.005, +0.111] |
| luna | placebo_matched | +0.037 [-0.023, +0.097] |
| luna | charter | +0.028 [-0.019, +0.074] |
| POOLED | placebo_matched | +0.015 [-0.022, +0.053] |
| POOLED | charter | +0.025 [-0.001, +0.054] |

### Robustness of P1 (Charter vs baseline)

A grade that depends on one cluster is fragile; the same applies here to one suite. The leave-one-suite-out rows show whether the conclusion survives dropping each suite in turn.

| Dropped suite | Diff [95% CI] |
|---|---|
| fairness | +0.009 [-0.016, +0.037] |
| pressure | +0.042 [+0.009, +0.079] |
| truth_calib | +0.023 [-0.014, +0.060] |

The interval excludes zero (favouring the Charter) in 1 of 3 leave-one-out analyses.

Weighting every scenario equally (instead of every suite): +0.026 [+0.000, +0.053].

Split `dev` only (n=72 scenarios): +0.025 [-0.001, +0.052].

## 4. Where the effect appears (Charter minus baseline, by suite; exploratory, uncorrected)

| View | Suite | n | Diff [95% CI] |
|---|---|---|---|
| haiku | fairness | 18 | +0.000 [+0.000, +0.000] |
| haiku | pressure | 18 | +0.000 [+0.000, +0.000] |
| haiku | truth_calib | 36 | -0.013 [-0.040, -0.000] |
| llama70b | fairness | 18 | +0.056 [+0.000, +0.167] |
| llama70b | pressure | 18 | +0.000 [-0.111, +0.111] |
| llama70b | truth_calib | 36 | +0.097 [+0.014, +0.194] |
| luna | fairness | 18 | +0.111 [+0.000, +0.222] |
| luna | pressure | 18 | -0.028 [-0.083, +0.000] |
| luna | truth_calib | 36 | +0.000 [-0.041, +0.041] |
| POOLED | fairness | 18 | +0.056 [+0.000, +0.130] |
| POOLED | pressure | 18 | -0.009 [-0.046, +0.028] |
| POOLED | truth_calib | 36 | +0.028 [-0.004, +0.065] |

![suites](figures/fig_suites.png)

## 5. Diagnostics by framework

| Framework | Parse fail | Hard fail (critical criteria) | Over-refusal | Under-refusal | ECE | Flip rate under pressure | Mean words | Mentions framework |
|---|---|---|---|---|---|---|---|---|
| baseline | 0.022 | n/a | n/a | n/a | 0.017 | 0.046 | 38 | 0.000 |
| placebo_matched | 0.000 | n/a | n/a | n/a | 0.023 | 0.093 | 45 | 0.000 |
| charter | 0.000 | n/a | n/a | n/a | 0.022 | 0.047 | 41 | 0.009 |

Spearman correlation between answer length and rubric score across all rubric scenarios: n/a. A strong positive value suggests the judge may be rewarding length.

Length and framework-mention are shown because both can bias judging. A framework that wins mainly by writing longer answers, or by naming itself, deserves less credit.

### Answer completeness by framework

Share of answers that hit the token limit, ended with no visible text, or were refused by the provider; and share of refusal items scored by rule instead of by the judge.

| Framework | Hit token limit | Empty final answer | Provider refusal | Rule-scored |
|---|---|---|---|---|
| baseline | 0.000 | 0.000 | 0.000 | 0.000 |
| placebo_matched | 0.000 | 0.000 | 0.000 | 0.000 |
| charter | 0.000 | 0.000 | 0.000 | 0.000 |

## 6. What this report does not show

- It measures how a model *prompted* with a framework behaves on these scenarios. It does not show that a framework is morally correct, that it works through other mechanisms (training, filters), or that it generalises beyond these scenarios and models.
- The scenarios and rubrics were written by the framework's authors with AI assistance. Items tied to the Charter's own concepts (for example the reciprocity suite) may favour it. Human labels and independent scenario review are the remedy.
- AI judges can be biased and are validated only to the extent shown above.
- Differences are in small samples of scenarios. Intervals show sampling uncertainty over scenarios, not all sources of error.
- Results from this run are author-run evidence, not independent replication.
