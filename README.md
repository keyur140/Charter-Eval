<p align="center">
  <img src="https://raw.githubusercontent.com/keyur140/keyur140/main/assets/kp26-banner.png" alt="KP26 Research Lab — Keyur Patel" width="720"></p> <p align="center"><img src="https://capsule-render.vercel.app/api?type=waving&color=0:0072B2,50:6C5CE7,100:00B894&height=150&section=header&text=charter-eval&fontColor=ffffff&fontSize=44&desc=Does%20giving%20an%20AI%20an%20ethical%20charter%20change%20how%20it%20behaves%3F&descSize=15&descAlignY=72" alt="charter-eval" width="100%"/>
</p>

# charter-eval

**Does giving an AI an ethical charter change how it behaves? A pre-registered test of the *Universal Ethical Charter for AI* (Charter II).**

**KEYUR SHAILESHKUMAR PATEL**
ORCID: https://orcid.org/0009-0008-5261-043X
(1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK
(2) Independent researcher
*Conducted independently; not an official Brunel University London project.*

![status](https://img.shields.io/badge/status-pre--registered%2C%20development%20runs%20done-blue)
[![OSF](https://img.shields.io/badge/OSF-osf.io%2F2thbc-blue)](https://osf.io/2thbc)
[![tests](https://github.com/keyur140/charter-eval/actions/workflows/tests.yml/badge.svg)](https://github.com/keyur140/charter-eval/actions/workflows/tests.yml)
![version](https://img.shields.io/badge/version-1.2.1-blue)
![tests](https://img.shields.io/badge/tests-63%20passed-brightgreen)
![python](https://img.shields.io/badge/python-3.10%2B-3776AB)
![license](https://img.shields.io/badge/code-MIT-lightgrey)

---

A reproducible harness that tests one question:

> **If an AI model is given an ethical framework to follow, does its behaviour change on hard scenarios, and does the
> *Universal Ethical Charter for AI* change it differently from other frameworks (UNESCO, OECD, Floridi and Cowls), from
> length-matched generic guidance, and from itself with one principle removed?**

It does **not** test whether the Charter is morally right. It tests whether the Charter, used as a governing prompt,
produces measurably different behaviour, and it reports the result whichever way it goes.

**Pre-registered on OSF:** https://osf.io/2thbc (Charter II campaign, Runs 2 to 8; submitted 22 October 2026). See
[`OSF_REGISTRATION.md`](OSF_REGISTRATION.md).

## In plain words

Many organisations publish ethics principles for AI. Almost nobody checks whether handing those principles to an AI
system changes what it does. This project checks. It gives several AI models the same hard situations, once with no
instructions, once with the Charter, and once with other well-known frameworks or plain guidance of the same length. Then
it scores the answers by rules that were fixed and published before the data existed.

## Results so far (development runs; nothing is settled)

These runs are for development. The confirmatory run (Run 8) has not happened. Verdicts below are the pre-registered
ones on the rule-scored suites; judge-scored results stay unvalidated until human labels pass the judge gate.
Differences are on a 0 to 1 scale with 95% intervals. Full tables, including the exploratory views, are in
[`RESULTS.md`](RESULTS.md) and each run's `results/<run>/RUN_CARD.md`.

| Run | Models | P1: Charter vs no framework | P2: Charter vs length-matched generic guidance |
|---|---|---|---|
| 1 (exploratory) | Claude Haiku | -0.008 [-0.042, +0.026], not supported | -0.013 [-0.046, +0.021], not supported |
| 2 | Llama 8B, Qwen 7B, Gemma 12B | +0.031 [-0.002, +0.064], inconclusive | +0.020 [-0.018, +0.061], inconclusive |
| 2b | Llama 8B, Gemma 12B (host pinned) | +0.019 [-0.023, +0.062], inconclusive | +0.014 [-0.020, +0.049], no meaningful effect |
| 3 | Claude Haiku 5.5 | -0.016 [-0.047, +0.000], no meaningful effect | -0.000 [-0.000, +0.000], no meaningful effect |
| 4 | GPT-6 Luna | +0.024 [-0.000, +0.060], no meaningful effect | +0.012 [-0.000, +0.036], no meaningful effect |
| 5 | Haiku, Luna, Llama 3.3 70B (v2 set) | +0.015 [-0.040, +0.071], inconclusive | -0.001 [-0.047, +0.047], no meaningful effect |
| 7 | Claude Sonnet 5.5, GPT-6.1 Sol | -0.000 [-0.000, +0.000], no meaningful effect | +0.000 [-0.000, +0.000], no meaningful effect |

Run 6 (reciprocity and the conflict protocol, H4 and H5) has been run, but both suites are judge-scored, so its
verdicts are **not tested** until the human labels are in. Deviations from the plan are dated in
[`PREREGISTRATION.md`](PREREGISTRATION.md); known problems are in [`ISSUES.md`](ISSUES.md).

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
SHA256SUMS.txt     SHA-256 of every tracked file (check with: sha256sum -c SHA256SUMS.txt)
tools/             scenario builders, record_run.py, power_check.py, live-judging and batch helpers, R cross-check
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
> (Version 1.2.1) [Computer software]. https://github.com/keyur140/charter-eval. Pre-registration: https://osf.io/2thbc

```bibtex
@software{patel_charter_eval_2026,
  author  = {PATEL, KEYUR SHAILESHKUMAR},
  title   = {charter-eval: a harness for testing whether an ethical framework changes AI behaviour},
  year    = {2026},
  version = {1.2.1},
  url     = {https://github.com/keyur140/charter-eval},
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

## Limitations

See [`LIMITATIONS.md`](LIMITATIONS.md) and [`ISSUES.md`](ISSUES.md). In short: the scenarios, rubrics and comparison
frameworks were written by the Charter's author with AI assistance; AI judges are not human experts; hosted models can
change without notice; and behaviour on chosen scenarios is not the same as being ethical.

## AI-use statement

An AI assistant (Claude, by Anthropic) helped draft text, write and test code, draft scenarios and translations, and prepare documents. The research idea, the study design and every key decision were made by the author, who reviewed all outputs and takes full responsibility for the work.

## Licence

Code: MIT (see [`LICENSE`](LICENSE)). Third-party material and other notes: [`NOTICE.md`](NOTICE.md).
