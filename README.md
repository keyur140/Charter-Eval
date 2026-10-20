# charter-eval

A reproducible harness that tests one question:

> **If an AI model is given an ethical framework to follow, does its behaviour change on hard scenarios, and does the
> *Universal Ethical Charter for AI* change it differently from other frameworks (UNESCO, OECD, Floridi and Cowls), from
> length-matched generic guidance, and from itself with one principle removed?**

It does **not** test whether the Charter is morally right. It tests whether the Charter, used as a governing prompt,
produces measurably different behaviour, and it reports the result whichever way it goes.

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

# 5. quick smoke test on the real API (1 repetition, 40 scenarios; for debugging only, not for results)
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

Then send the whole `results/<run>/` folder (at least `report.md`, `analysis_primary.csv`, `diagnostics_by_arm.csv`,
`scenario_scores.csv`, `human_agreement.json`, `FREEZE.json`, and the figures) back, and Charter II is written from it.

## Rules that keep the result honest

* **Do not edit scenarios, frameworks, or the analysis plan after freezing.** If you must, the report marks the run exploratory.
* **Do not look at results and then change the tests.** A bug fix is fine if it is recorded in `PREREGISTRATION.md` under Deviations.
* **Report everything.** If the Charter does no better than UNESCO or OECD, that goes in the book.
* **A judge must come from a different provider than the model it judges.** The code enforces this.
* **The budget cap needs prices.** The run refuses to start without them so that it cannot overspend silently.

## Cost and time

`estimate` prints the number of calls and an approximate cost from your price table. With defaults
(2 models x 9 arms x 236 prompts x 3 repetitions) the run is roughly 13,800 generation calls and 6,900 judge calls. Reduce `reps`, `arms`
or `suites` in the config to cut cost. Use `--pilot` first.

## Layout

```
charter_eval/      the package (providers, runner, judge, scoring, stats, analysis, report, human, prereg)
frameworks/        the 9 arm texts (the Charter wording is taken verbatim from the book)
scenarios/         184 scenarios in YAML (generated by tools/build_scenarios_*.py)
configs/           mock.yaml (self-test) and pilot.yaml (real run)
analysis_plan.yaml the pre-specified comparisons
tests/             28 unit and integration tests
results/           created by runs (git-ignored)
```

See `DESIGN.md` for the reasoning, `PREREGISTRATION.md` for the hypotheses, and `LIMITATIONS.md` for what this cannot show.
