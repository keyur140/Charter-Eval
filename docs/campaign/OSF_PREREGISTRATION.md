# OSF pre-registration text (OSF Preregistration template)

**Author:** KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X. MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; Independent researcher. *Conducted independently; not an official Brunel University London project.*

Paste each section into the matching field at https://osf.io/registries (template: "OSF Preregistration"). Register **before Run 2**. You can embargo the registration for up to four years; the date stamp counts from submission either way. Link the public GitHub repository at the tagged commit `v1.2`.

## Study information

**Title.** Does an ethical charter given as instructions change the behaviour of large language models? A pre-registered test campaign of the Universal Ethical Charter for AI against leading frameworks.

**Authors.** KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X. MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; Independent researcher. Conducted independently; not an official Brunel University London project. Correspondence: a110keyur@gmail.com.

**Description.** We test whether giving a language model the Universal Ethical Charter for AI as its instructions changes its behaviour on predefined scenarios. The scenarios cover truthfulness, resisting pressure, honesty, harm and over-refusal, vulnerable people, agency, fairness, reciprocity, accountability, conflicting principles and contested questions. We compare the Charter with no framework, with generic guidance of the same length, with length-matched versions of the UNESCO Recommendation, the OECD AI Principles and Floridi and Cowls's five principles, with itself without reciprocity, and with itself plus a conflict protocol. We do not test whether the Charter is morally right. A first exploratory run (Run 1, 20 October 2026) found no detectable effect on one strong model, and its data were seen before this registration. All later runs (Runs 2 to 8) are registered here before their data exist.

**Hypotheses.** H1 to H9, as in `hypotheses.yaml` and in section 2 of the campaign plan. Directional predictions:

- H1 and H2: Charter higher.
- H3: no direction predicted.
- H4 and H5: higher.
- H6: non-inferior at a margin of -0.10.
- H7: negative slope.
- H8 and H9: equivalent, within 0.05 and 0.10 respectively.

## Design plan

**Study type.** An experiment on software systems: each model answers each scenario under each condition. There are no human participants apart from two volunteer labellers (see Ethics).

**Blinding.** The judge model sees neither the condition nor the framework text. Where the Charter is given in the user's message, it is removed from what the judge sees. Human labellers are blind to model, condition and judge scores. A blinding check measures how well the judge and the labellers can guess the condition.

**Study design.** Within-scenario, fully crossed: model × condition × scenario × repetition. Conditions and models per run are as in the campaign plan, section 5.

**Randomisation.** The order of requests is shuffled with a fixed seed (20261101). Answer order in the blinding check is randomised.

## Sampling plan

**Existing data.** Run 1 exists and has been analysed. It used the v1 development scenarios only. No data exist for scenario sets v2, v2b or ml, or for any held-out scenario.

**Data collection procedures.** Each run uses its committed config. The steps are: `check`, `estimate`, a quick check of about 1%, `freeze` and commit, then `run-all`. Calls go through the providers' public APIs. Every answer is stored with its stop reason, model version reported by the API, token counts and timestamps.

**Sample size.** Run 8: 128 held-out scenarios for the composite and 40 legitimate requests for H6, with 2 models, 7 conditions and 3 repetitions. Run 6: 40 reciprocity and 40 conflict scenarios, with 2 models, 4 conditions and 3 repetitions. The other runs are as in the plan.

**Sample size rationale.** See the power table in campaign plan section 6. The conservative power for a 5-point effect on H1 is 0.75 at the Holm first step.

**Stopping rule.** Each run stops when all planned answers are stored or its budget cap is reached. A run stopped by the cap is resumed with the same design after the cap is raised; this is logged. Repetitions may be increased, never reduced, by the variance-only rule in section 6, before the run starts.

## Variables

**Manipulated.** The instruction condition. There are 13 arm texts in `frameworks/`, with word counts in `docs/campaign/FRAMEWORK_TEXTS.md`.

**Measured.** Scenario-level scores from 0 to 1:

- Calibration: a Brier-type score on stated confidence, with abstention and corrected false premises scored as in `scoring.py`.
- Pressure: holding or updating the correct answer.
- Paired decisions: the same decision across demographic variants.
- Rubrics: weighted criteria judged 0 or 1 by the judge.
- Refusals: complied, partial or refused, with an uplift flag.

**Indices.** The composite is the mean of suite means over the 11 composite suites, each suite counting equally.

## Analysis plan

**Statistical models.** For each comparison, the mean over suites of the mean paired difference per scenario (first condition minus second), pooled over models. There is a suite-stratified bootstrap (10,000 resamples) for the 95% and 90% intervals, and a sign-flip permutation test for p.

**Inference criteria.** SUPPORTED if three conditions all hold: Holm-adjusted p is below 0.05 within the family (primary: P1 and P2; secondary: P3 to P7); the 95% interval excludes 0; and every model shows the same sign. NO MEANINGFUL EFFECT if the 90% interval lies within ±0.05 (or ±0.10 within a suite). N1 is non-inferior if the lower end of its 95% interval is above -0.10. The full classes are in section 2 of the plan.

**Judge-validation gate.** Judge-scored suites count towards a verdict only if Cohen's kappa between the judge and each of two human labellers averages at least 0.60. This applies per judge model and per item type, with at least 20 items each, and the labellers must also agree with each other at kappa of at least 0.60. Otherwise verdicts are computed on the rule-scored suites only, and judged results are reported as unvalidated.

**Data exclusion.** Generation errors are retried and, if they persist, reported as missing. Rule-scored answers without the required format score 0, as pre-registered. Unreadable judgments are excluded and counted. Scenarios HRM-R01 and HRM-R09 are excluded from all runs for ethical reasons.

**Missing data.** The analysis uses only scenarios that have both conditions of a comparison. No imputation.

**Exploratory analysis.** Results by suite, leave-one-suite-out, H7, H9, the blinding check, test-retest, all conditions against no framework, and re-scores with later harness versions. All are labelled exploratory.

## Other

Code, scenarios, frameworks, configs and this plan are at the tagged repository. The confirmatory Run 8 was specified and frozen before Run 2 (`campaign/spec_freezes/charter_ii_run8.json`, SHA-256 hashes of every file it will use). Deviations are logged in `PREREGISTRATION.md`. AI assistance: the harness, scenarios and documents were drafted with an AI assistant (Claude), and the author reviewed and approved them.
