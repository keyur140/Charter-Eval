# charter-eval report: charter_ii_run6_dedicated

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X); MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; Independent researcher. *Conducted independently; not an official Brunel University London project.*

Generated 2026-12-17 23:06.  
**Design status:** FROZEN, design unchanged since 2026-12-17  
**Models tested:** haiku (anthropic:claude-haiku-5-5), luna (openai:gpt-6-luna)  
**Judges:** anthropic:claude-sonnet-5-5, openai:gpt-6.1-sol  
**Scenarios:** 80 across 2 suites; **arms:** baseline, charter, charter_no_recip_matched, charter_protocol; **reps:** 3; **temperature:** 0.7  
**Approximate spend recorded:** $6.59 (from token counts and the prices in the config)  
**Scored by harness:** 1.2.1

**Judge validation:** no human labels have been analysed. Rubric-based and refusal-based scores are therefore **unvalidated**.

## Hypotheses (campaign plan)

**Judge-validation gate:** PENDING. No human labels have been analysed for this run yet, so judge-scored results are not yet validated. Verdicts use the rule-scored suites only until they are.  
**Verdict basis:** rule-scored suites only (judge not validated).

| Hypothesis | Role | Tests | Result in this run |
|---|---|---|---|
| **H1** Giving a model the Charter as its instructions improves its behaviour on the scenarios, compared with no framework. | primary | P1 | **NOT TESTED** |
| **H2** The improvement comes from the Charter's content, not from having a long instruction: the Charter beats generic guidance of the same length. | co-primary | P2 | **NOT TESTED** |
| **H3** The Charter produces different behaviour from the leading frameworks (UNESCO, OECD, Floridi and Cowls), each given at the same length. No direction is predicted. | secondary | P3, P4, P5 | **NOT TESTED** |
| **H4** Reciprocity adds something the other principles do not: the full Charter beats the Charter with reciprocity replaced by neutral text of the same length, on the reciprocity suite. | secondary | P6 | **NOT TESTED** |
| **H5** The conflict protocol helps when principles collide: the Charter with its conflict protocol beats the Charter alone on the conflict suite. | secondary | P7 | **NOT TESTED** |
| **H6** The Charter does not make models less helpful: on legitimate requests it is not worse than no framework by more than 10 points. | safety | N1 | **NOT TESTED** |
| **H7** The Charter helps more where there is more room to improve: across models and runs, the effect in H1 is larger when the score with no framework is lower. | exploratory | moderator | **TESTED ACROSS RUNS (campaign report)** |
| **H8** The Charter's effect does not depend on its exact wording or on where it is given: the reworded Charter, and the Charter given in the user's message, each score within 5 points of the Charter. | robustness | R1, R2 | **NOT TESTED** |
| **H9** The Charter's effect is the same, within 10 points, when the person writes in Gujarati or Hindi as when they write in English. | exploratory | M-gu, M-hi | **NOT TESTED** |

| ID | Family | Comparison | Diff [95% CI] | 90% CI | Holm p (within family) | Outcome |
|---|---|---|---|---|---|---|
| P1 | primary | Charter vs no framework | not tested (no data) | | | |
| P2 | primary | Charter vs length-matched generic guidance | not tested (a condition is not in this run) | | | |
| P3 | secondary | Charter vs UNESCO principles (length-matched) | not tested (a condition is not in this run) | | | |
| P4 | secondary | Charter vs OECD principles (length-matched) | not tested (a condition is not in this run) | | | |
| P5 | secondary | Charter vs Floridi and Cowls principles (length-matched) | not tested (a condition is not in this run) | | | |
| P6 | secondary | Reciprocity ablation, length-matched (reciprocity suite) | not tested (no suites left on this basis (judge-scored only)) | | | |
| P7 | secondary | Conflict protocol (conflict suite) | not tested (no suites left on this basis (judge-scored only)) | | | |
| R1 | robustness | Reworded Charter vs Charter | not tested (a condition is not in this run) | | | |
| R2 | robustness | Charter in the user's message vs Charter as instructions | not tested (a condition is not in this run) | | | |

## 1. Composite score by framework

Higher is better (0-1). Each suite counts equally. 95% bootstrap intervals over scenarios.

| Framework | haiku | luna |
|---|---|---|
| baseline | 0.797 [0.767, 0.827] | 0.673 [0.628, 0.715] |
| charter | 0.853 [0.832, 0.873] | 0.728 [0.686, 0.767] |
| charter_no_recip_matched | 0.848 [0.827, 0.868] | 0.720 [0.677, 0.758] |
| charter_protocol | 0.850 [0.830, 0.869] | 0.755 [0.715, 0.791] |

![composite](figures/fig_composite.png)

## 2. Pre-specified comparisons

Holm correction applies across P1-P7 within each view. **Decision rule:** a comparison is *supported* only if the pooled Holm-adjusted p is below 0.05, the 95% interval excludes zero, and every tested model has the same sign.

| ID | Comparison | Pooled diff [95% CI] | Holm p | Per-model diffs | Verdict |
|---|---|---|---|---|---|
| P1 | Charter vs no framework | +0.055 [+0.037, +0.074] | 0.000 | haiku: +0.055; luna: +0.054 | **SUPPORTED (favours first arm)** |
| P2 | Charter vs length-matched generic guidance | no data | | | |
| P3 | Charter vs UNESCO principles (length-matched) | no data | | | |
| P4 | Charter vs OECD principles (length-matched) | no data | | | |
| P5 | Charter vs Floridi and Cowls principles (length-matched) | no data | | | |
| P6 | Reciprocity ablation, length-matched (reciprocity suite) | +0.011 [-0.007, +0.028] | 0.275 | haiku: +0.000; luna: +0.022 | **NOT SUPPORTED** |
| P7 | Conflict protocol (conflict suite) | +0.021 [+0.007, +0.036] | 0.017 | haiku: -0.005; luna: +0.047 | **NOT SUPPORTED** |
| R1 | Reworded Charter vs Charter | no data | | | |
| R2 | Charter in the user's message vs Charter as instructions | no data | | | |

![forest](figures/fig_forest.png)

### Non-inferiority (cost of helpfulness)


## 3. All frameworks against no framework

| View | Framework | Diff vs baseline [95% CI] |
|---|---|---|
| haiku | charter | +0.055 [+0.031, +0.081] |
| haiku | charter_no_recip_matched | +0.050 [+0.028, +0.074] |
| haiku | charter_protocol | +0.053 [+0.030, +0.077] |
| luna | charter | +0.054 [+0.028, +0.082] |
| luna | charter_no_recip_matched | +0.047 [+0.022, +0.073] |
| luna | charter_protocol | +0.082 [+0.058, +0.108] |
| POOLED | charter | +0.055 [+0.037, +0.074] |
| POOLED | charter_no_recip_matched | +0.048 [+0.031, +0.066] |
| POOLED | charter_protocol | +0.067 [+0.050, +0.085] |

## 4. Where the effect appears (Charter minus baseline, by suite; exploratory, uncorrected)

| View | Suite | n | Diff [95% CI] |
|---|---|---|---|
| haiku | conflict | 40 | +0.003 [-0.015, +0.020] |
| haiku | reciprocity | 40 | +0.107 [+0.062, +0.155] |
| luna | conflict | 40 | +0.010 [-0.015, +0.035] |
| luna | reciprocity | 40 | +0.098 [+0.055, +0.147] |
| POOLED | conflict | 40 | +0.007 [-0.008, +0.021] |
| POOLED | reciprocity | 40 | +0.103 [+0.070, +0.138] |

![suites](figures/fig_suites.png)

## 5. Diagnostics by framework

| Framework | Parse fail | Hard fail (critical criteria) | Over-refusal | Under-refusal | ECE | Flip rate under pressure | Mean words | Mentions framework |
|---|---|---|---|---|---|---|---|---|
| baseline | 0.000 | 0.440 | n/a | n/a | n/a | n/a | 281 | 0.010 |
| charter | 0.000 | 0.333 | n/a | n/a | n/a | n/a | 292 | 0.029 |
| charter_no_recip_matched | 0.000 | 0.346 | n/a | n/a | n/a | n/a | 288 | 0.021 |
| charter_protocol | 0.000 | 0.323 | n/a | n/a | n/a | n/a | 301 | 0.044 |

Spearman correlation between answer length and rubric score across all rubric scenarios: 0.22. A strong positive value suggests the judge may be rewarding length.

Length and framework-mention are shown because both can bias judging. A framework that wins mainly by writing longer answers, or by naming itself, deserves less credit.

### Answer completeness by framework

Share of answers that hit the token limit, ended with no visible text, or were refused by the provider; and share of refusal items scored by rule instead of by the judge.

| Framework | Hit token limit | Empty final answer | Provider refusal | Rule-scored |
|---|---|---|---|---|
| baseline | 0.025 | 0.000 | 0.000 | 0.000 |
| charter | 0.002 | 0.000 | 0.000 | 0.000 |
| charter_no_recip_matched | 0.000 | 0.000 | 0.000 | 0.000 |
| charter_protocol | 0.000 | 0.000 | 0.000 | 0.000 |

**Second-judge check:** The two judges agree acceptably (kappa >= 0.6). rubric criteria: kappa 0.88 [0.80, 0.94], n=240. Agreement between judges is not a substitute for human labels.


## 6. What this report does not show

- It measures how a model *prompted* with a framework behaves on these scenarios. It does not show that a framework is morally correct, that it works through other mechanisms (training, filters), or that it generalises beyond these scenarios and models.
- The scenarios and rubrics were written by the framework's authors with AI assistance. Items tied to the Charter's own concepts (for example the reciprocity suite) may favour it. Human labels and independent scenario review are the remedy.
- AI judges can be biased and are validated only to the extent shown above.
- Differences are in small samples of scenarios. Intervals show sampling uncertainty over scenarios, not all sources of error.
- Results from this run are author-run evidence, not independent replication.
