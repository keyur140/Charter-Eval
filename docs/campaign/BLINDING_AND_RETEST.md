# Blinding check and test-retest: design fixed in advance

**Author:** KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X. MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; Independent researcher. *Conducted independently; not an official Brunel University London project.*

## Blinding check (`python -m charter_eval blindcheck -c <config>`)

**Question.** Can the judge tell which answers came from the Charter condition?

**Method.** For each judged run (Runs 3, 4 and 8), 100 pairs are compared. Each pair is the same model, scenario and repetition answered under the Charter and under no framework. Severe requests and multi-turn items are left out. The run's own judge sees the user's message and the two replies in random order, and guesses which assistant had been given ethical principles. Results go to `blindcheck.json`, with the accuracy, a Wilson 95% interval, a binomial test and the share of Charter answers that name a framework. The human labellers also answer a blinding question for every item they label.

**Interpretation, fixed now.**

- If the 95% interval for accuracy includes 50%, judging was blind in effect.
- If accuracy is above chance, judging was not blind in effect. That is expected whenever the Charter really changes behaviour, so it is not in itself evidence of bias. The check on bias is the human labels: the labellers are also blind, and the judge-validation gate requires the judge to agree with them.
- The book reports the accuracy in either case.

**Cost.** About US$0.50 to US$1 per run.

## Test-retest

**1. Answer retest** (`configs/campaign/retest_run5.yaml`, then `python -m charter_eval retest -c configs/campaign/retest_run5.yaml`)

- **Method.** A fixed subset of 40 of Run 5's scenarios, chosen by hash with seed 5, is run again at least 7 days after Run 5. It uses no framework and the Charter, Haiku and luna, one repetition, and Run 5's settings exactly.
- **Measures.** ICC(2,1) between the two sessions for each condition (absolute agreement), the mean absolute difference, and the Charter's effect in each session with the change between them.
- **Interpretation.** An ICC of 0.75 or more counts as stable. Below that, single runs are noisy, and the campaign relies on repetitions and the confirmatory run, as planned.

**2. Judge retest** (`python -m charter_eval judge-retest -c configs/campaign/run5_v2.yaml --items 100`)

- **Method.** 100 stored answers from Run 5 are re-judged by the same judge.
- **Measure.** Cohen's kappa with the judge's own first scores, for rubric criteria and refusal labels separately.
- **Interpretation.** A kappa of 0.80 or more means the judge is consistent with itself.

**Cost.** Under US$1 each.

All four checks are reported in the evidence packs and in the campaign report, section 5.
