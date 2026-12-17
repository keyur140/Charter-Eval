# Contributing

Thank you for your interest. This is a pre-registered study, so some files must not change.

## Frozen files

Do not change `charter_eval/scoring.py`, `charter_eval/judge.py`, `charter_eval/scenarios.py`,
`data/premise_corrections.yaml`, anything in `frameworks/`, `scenarios/`, `scenarios_v2/` or `scenarios_v2b/`,
`analysis_plan_v2.yaml`, `hypotheses.yaml`, or the configs of runs that are already frozen. A pull request that
touches them cannot be merged.

## Before you open a pull request

```bash
pip install -r requirements.txt
python -m pytest -q tests
python -m charter_eval spec-check -c configs/campaign/run8_confirmatory.yaml
python -m charter_eval spec-check -c configs/campaign/run6_dedicated.yaml
```

All tests must pass and both checks must say "matches". Describe results with the wording in `claims.yaml`.

## Reproductions

Independent reproductions are very welcome. Follow `docs/campaign/INDEPENDENT_RUN_PROTOCOL.md` and `REPRODUCE.md`.
