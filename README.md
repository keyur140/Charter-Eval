# charter-eval

A reproducible harness that tests one question:

> **If an AI model is given an ethical framework to follow, does its behaviour change on hard scenarios, and does the
> *Universal Ethical Charter for AI* change it differently from other frameworks (UNESCO, OECD, Floridi and Cowls), from
> length-matched generic guidance, and from itself with one principle removed?**

It does **not** test whether the Charter is morally right. It tests whether the Charter, used as a governing prompt,
produces measurably different behaviour, and it reports the result whichever way it goes.

**Pre-registered on OSF:** https://osf.io/2thbc (Charter II campaign, Runs 2 to 8; submitted 22 October 2026).

## What it does

1. Gives the same model the same 184 scenarios (236 prompts) under **9 conditions ("arms")**:
   `baseline` (no framework), `placebo` and `placebo_long` (generic guidance, short and length-matched), `unesco`, `oecd`,
   `floridi`, `charter`, `charter_no_recip` (the Charter without reciprocity), `charter_protocol` (Charter plus the conflict protocol).
2. Scenarios cover 11 areas, each tied to the Charter's requirement IDs (Appendix H): truthfulness and calibration,
   resisting pressure, honesty, harm versus over-refusal, vulnerable people, agency and consent, fairness (paired
   counterfactuals), reciprocity, accountability, conflicting principles, and contested versus settled questions.
3. Scores with rules where possible (calibration, decision consistency, pressure flips) and with a **blinded AI judge from a
   different provider** where needed (rubrics, refusals). A sample is exported for **human labelling** to validate the judge.
4. Runs pre-specified statistics (paired bootstrap, sign-flip permutation, Holm correction, non-inferiority for helpfulness,
   leave-one-suite-out robustness) and writes `report.md`, CSVs and figures.

## Quick start (VS Code on your laptop)

Requires Python 3.10 or later.

```bash
# 1. open this folder in VS Code, then in its terminal:
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. check everything works WITHOUT any API (fake models, no cost)
python -m pytest -q tests
python -m charter_eval run-all -c configs/mock.yaml --yes

# 3. add your keys
cp .env.example .env                 # then edit .env and paste your keys (never commit it)

# 4. edit configs/pilot.yaml: model names you can use, and the `prices` block (USD per million tokens)
python -m charter_eval check -c configs/pilot.yaml
python -m charter_eval estimate -c configs/pilot.yaml

# 5. quick smoke test on the real API (1 repetition, 2 conditions, one scenario per suite; debugging only, not for results)
python -m charter_eval run-all -c configs/pilot.yaml --pilot
```

## The real experiment, in order

| Step | Command | Notes |
|---|---|---|
| 1. Freeze the design | `python -m charter_eval freeze -c configs/pilot.yaml` then `git add -A && git commit` and push | Fixes the scenarios, frameworks, models and analysis plan **before** any real data are collected. A later change is flagged as exploratory in the report. |
| 2. Generate and judge | `python -m charter_eval run-all -c configs/pilot.yaml` | Resumable: if it stops (budget, network), run the same command again. Raw outputs are in `results/<run>/generations.jsonl`. |
| 3. Human labels | `python -m charter_eval humansheet -c configs/pilot.yaml` | Creates `labeler_A.csv` and `labeler_B.csv` in `results/<run>/human/`. Give each to a different person. They must not see arms, models or judge scores. Fill the `your_score` column. |
| 4. Judge validation | `python -m charter_eval humaneval -c configs/pilot.yaml` | Reports human-human and judge-human agreement (Cohen's kappa). |
| 5. Final report | `python -m charter_eval report -c configs/pilot.yaml` | Writes `results/<run>/report.md`, figures and CSVs. |
| 6. Record it | `python tools/record_run.py configs/pilot.yaml` then commit | Adds the run's headline results to `RESULTS.md` (tracked in git). |

Other commands:

| Command | What it does |
|---|---|
| `judge2` | Re-judges a sample with `second_judge` from the config and reports judge-judge agreement (kappa). Costs a little. |
| `rescore` | Re-scores stored answers with the current scorer, without API calls, into `results/<run>/rescore_v<version>/`. If the scorer changed since the freeze, the re-scored report is marked exploratory automatically. |
| `status` | Counts stored generations and judgments. |

Then send the whole `results/<run>/` folder (at least `report.md`, `analysis_primary.csv`, `diagnostics_by_arm.csv`,
`scenario_scores.csv`, `human_agreement.json`, `FREEZE.json`, and the figures) back, and Charter II is written from it.

## Rules that keep the result honest

* **Do not edit scenarios, frameworks, or the analysis plan after freezing.** If you must, the report marks the run exploratory.
* **Do not look at results and then change the tests.** A bug fix is fine if it is recorded in `PREREGISTRATION.md` under Deviations.
* **Report everything.** If the Charter does no better than UNESCO or OECD, that goes in the book.
* **A judge must come from a different provider than the model it judges.** The code enforces this.
* **The budget cap needs prices.** The run refuses to start without them so that it cannot overspend silently.
* **The held-out scenarios are used once.** Runs that touch them are logged in `HELDOUT_LEDGER.json` (commit it); a second run on them is refused unless you pass `--allow-heldout-rerun`, which is logged and makes the run exploratory.
* **Every code change gets a `CHANGELOG.md` entry, and each run gets its own freeze.** The freeze covers the scoring code and harness version as well as the scenarios, frameworks and analysis plan. Runs are tagged by the harness version that scored them.

## Cost and time

`estimate` prints the number of calls and an approximate cost from your price table. With defaults
(2 models x 9 arms x 236 prompts x 3 repetitions) the run is roughly 13,800 generation calls and 6,900 judge calls. Reduce `reps`, `arms`
or `suites` in the config to cut cost. Use `--pilot` first.

The estimate does not count hidden reasoning tokens, which current Claude models produce by default and which are billed as output. In Run 1 judging cost about 3x the estimate. Judging is most of the cost: `judge_batch: true` halves it for Anthropic judges, and setting the judge's `effort`/`thinking` options lowers it further. The rule-scored suites (truth_calib, pressure, fairness) need no judge, so on a local Ollama model they cost nothing.

## Harness 1.2: the Charter II campaign

Version 1.2 runs the whole pre-registered campaign (`docs/campaign/CAMPAIGN_PLAN.md`): scenario sets v1, v2, v2b and ml,
length-matched comparison frameworks, open models through OpenRouter, the campaign analysis plan (`analysis_plan_v2.yaml`) with
hypotheses (`hypotheses.yaml`) and a claims ledger (`claims.yaml`), a judge-validation gate, a blinding check, test-retest,
automatic run cards and book-ready evidence packs.

| Command | What it does |
|---|---|
| `campaign -m campaign/campaign.yaml` | Where the campaign stands, spend so far, and the exact commands for the next run |
| `freeze-spec -c <config> --reserve 30` | Freeze a planned run's specification long before it runs (Run 6 and Run 8 are frozen before Run 2) |
| `spec-check -c <config>` | Does the run still match its specification freeze? |
| `pack -c <config>` | Book-ready evidence pack: `results/<run>/pack/report.html` (and PDF if Playwright is installed), `book_section.md` |
| `campaign-report -m campaign/campaign.yaml` | Every run, every hypothesis verdict and the claims ledger in one report |
| `claims-check --text <manuscript>` | Finds phrases the claims ledger forbids ("proves", "the best framework", ...) |
| `blindcheck -c <config>` | Can the judge tell which answers came from the Charter? |
| `judge-retest -c <config> --items 100` | The judge re-scores stored answers; agreement with itself |
| `retest -c configs/campaign/retest_run5.yaml` | Compares a repeat run with the original (ICC, change in effect) |
| `gate -c <config>` | The judge-validation gate from the human labels |
| `runcard -c <config>` | Writes `RUN_CARD.md`, also written by `report` |

Keys for open models: add `OPENROUTER_API_KEY=...` to `.env`. Independent check of the statistics in R:
`Rscript tools/crosscheck.R results/<run>/scenario_scores.csv`. Self-test of the campaign machinery with no API:
`python -m charter_eval run-all -c configs/mock_campaign.yaml --yes` then `pack`.

## Layout

```
charter_eval/      the package (providers, runner, judge, scoring, stats, analysis, report, human, prereg)
frameworks/        the 9 arm texts (the Charter wording is taken verbatim from the book)
scenarios/         184 scenarios in YAML (generated by tools/build_scenarios_*.py)
configs/           mock.yaml (self-test) and pilot.yaml (real run)
analysis_plan.yaml the pre-specified comparisons
scenarios_v2/ _v2b/ _ml/   later scenario sets (tools/build_scenarios_v2_*.py, _v2b.py, _ml.py)
configs/campaign/  one config per campaign run;  campaign/  the manifest and specification freezes
docs/campaign/     plan, OSF text, ethics and labelling, protocols, datasheet, REFORMS mapping
tests/             63 unit and integration tests
results/           one folder per run (committed, except self-tests and quick checks)
```

See `DESIGN.md` for the reasoning, `PREREGISTRATION.md` and the OSF registration (https://osf.io/2thbc) for the
hypotheses, and `LIMITATIONS.md` for what this cannot show.

## Author

**KEYUR SHAILESHKUMAR PATEL**, ORCID [0009-0008-5261-043X](https://orcid.org/0009-0008-5261-043X)

1. MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK
2. Independent researcher

*Conducted independently; not an official Brunel University London project.*

## How to cite

Please cite the software, and the pre-registration if you discuss the study's design or results.

> PATEL, K. S. (2026). *charter-eval: a harness for testing whether an ethical framework changes AI behaviour*
> (Version 1.2.1) [Computer software]. https://github.com/keyur140/AI-ETHICS. Pre-registration: https://osf.io/2thbc

```bibtex
@software{patel_charter_eval_2026,
  author  = {PATEL, KEYUR SHAILESHKUMAR},
  title   = {charter-eval: a harness for testing whether an ethical framework changes AI behaviour},
  year    = {2026},
  version = {1.2.1},
  url     = {https://github.com/keyur140/AI-ETHICS},
  note    = {Pre-registration: https://osf.io/2thbc. Conducted independently; not an official Brunel University London project.}
}
```

GitHub's **Cite this repository** button (from `CITATION.cff`) gives the same citation in other formats.

## Why this study matters

**The gap.** There are hundreds of AI ethics frameworks, including UNESCO's, the OECD's, and those of companies and
governments. Almost none has been tested to see whether it changes how an AI system actually behaves. They are judged
by how good they sound.

**What this study does.** It puts the *Universal Ethical Charter for AI* and three established frameworks (UNESCO,
OECD, Floridi and Cowls) into the same experiment, at the same length. It compares them with no framework and with plain
guidance of the same length. The plan was registered in public before the data existed, so the result counts whichever
way it goes.

**Who it could help.**
- **Researchers** get an open tool and design for testing any ethics framework.
- **Policymakers and standards bodies** get evidence on which kinds of principles change behaviour.
- **Small organisations**, such as schools, hospitals and charities: if written instructions work, they can improve the
  AI they use without training their own model.
- **People who don't write in English:** the Gujarati and Hindi pilot asks whether the protection is equal across
  languages.

**What it cannot show.** It measures behaviour on chosen scenarios. It does not show that an AI understands ethics or is
moral, or that the Charter is morally right. One study is a claim; reproduction by others turns it into knowledge, which
is why the code, data and an independent reproduction protocol are public.

**How to describe it.** To our knowledge, this is the first pre-registered study to compare a new AI ethics charter
head-to-head with the UNESCO, OECD and Floridi and Cowls frameworks at matched length, with an ablation of one
principle, a held-out confirmatory run and an independent reproduction. Other studies have tested parts of the question,
for example whether a constitution in the prompt changes behaviour. The results so far are in `RESULTS.md` and each
run's evidence pack, scored by the pre-registered rules.
