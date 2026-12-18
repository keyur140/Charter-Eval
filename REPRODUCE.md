# How to reproduce charter-eval (v1.2.1)

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X
**Affiliations:** 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) Independent researcher
*Conducted independently; not an official Brunel University London project.*

This page lets anyone check or rebuild this study without contacting the author.

## 1. Where everything is kept

| What | Where |
|---|---|
| Pre-registration | https://osf.io/2thbc (see `OSF_REGISTRATION.md`) |
| Code, scenarios, frameworks, configs | this repository |
| Every run's answers, judgments, scores and report | `results/<run>/`, with file fingerprints in `RUN_CARD.md` |
| All runs in one place | `RESULTS.md` |
| Deviations | `PREREGISTRATION.md` |

## 2. Exact software

- Python 3.10 or newer (CI uses 3.12).
- `pip install -r requirements.txt`. Do not use `pip install -e .`; the folder layout is flat and that install fails.
- Harness version 1.2.1. Each run records the harness version that produced and scored it.

## 3. Check without spending anything

```bash
python -m pytest -q tests                                     # 63 tests must pass
python -m charter_eval run-all -c configs/mock.yaml --yes     # end-to-end self-test with a fake model
python -m charter_eval spec-check -c configs/campaign/run8_confirmatory.yaml   # must say "matches"
python -m charter_eval spec-check -c configs/campaign/run6_dedicated.yaml      # must say "matches"
python -m charter_eval check -c configs/campaign/run3_haiku.yaml               # design unchanged since its freeze
```

## 4. Re-score a stored run (no API calls)

Each `results/<run>/` folder holds the stored answers and judgments. `python -m charter_eval report -c <config>` rebuilds
the scores, the statistics and `report.md` from them. `Rscript tools/crosscheck.R results/<run>/scenario_scores.csv`
repeats the statistics independently in R.

## 5. Re-run with your own keys

Copy `.env.example` to `.env` and add your keys. For each config in `configs/campaign/`: `check`, `estimate`,
`run-all --pilot`, `freeze`, then `run-all`. Every config has a hard budget cap. The full protocol for an independent
reproduction is `docs/campaign/INDEPENDENT_RUN_PROTOCOL.md`.

## 6. Honest notes

- **Hosted models can change.** Models were called through hosted APIs, which publish no weight hash. Every answer
  records the model name the API reported, and for OpenRouter the host that served it.
- **Temperature.** The Claude and GPT models used accept only their default temperature, so the configured 0.7 was not
  sent to them. Each answer records whether temperature was sent.
- **Judging route.** From 17 December 2026 the OpenAI judge was called live, not through the batch API (same judge,
  prompt and scoring). See `PREREGISTRATION.md`.
- **Held-out scenarios are used once.** `HELDOUT_LEDGER.json` guards them. Do not run them for exploration.
