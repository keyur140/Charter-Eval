# Run card: Run 2b: llama8b and gemma12b, each pinned to one host

Written automatically by harness 1.2.1 on 2026-10-22 from the frozen config and the stored answers. Do not edit by hand; run `python -m charter_eval runcard -c <config>` again instead.

| Item | Value |
|---|---|
| Run | `charter_ii_run2b_pinned` (Run 2b) |
| Config | `configs/campaign/run2b_pinned.yaml` (sha256 1b856c57f9d09666) |
| Design | frozen 2026-10-22T21:10 (harness 1.2.1); design unchanged since |
| Specification | no specification freeze |
| Frozen | 2026-10-22T21:10:26.889469+00:00; commit a2837cd34c5f0e7bc5a1598a862dea0547c00a03 |
| Harness | answers produced by 1.2.1; card written by 1.2.1 |
| Model `llama8b` | openrouter:meta-llama/llama-3.1-8b-instruct (company: meta); options {'extra_body': {'provider': {'order': ['deepinfra'], 'allow_fallbacks': False, 'require_parameters': True}}} |
| Judge for `llama8b` | none (rule-scored suites only) (company: -; independent); options none |
| Model `gemma12b` | openrouter:google/gemma-3-12b-it (company: google); options {'extra_body': {'provider': {'order': ['deepinfra'], 'allow_fallbacks': False, 'require_parameters': True}}} |
| Judge for `gemma12b` | none (rule-scored suites only) (company: -; independent); options none |
| Cost reported by the service itself (answers only) | $0.3374 |
| Hosts that served each model (routing services) | gemma12b: DeepInfra (3861); llama8b: DeepInfra (3861) |
| Model versions reported by the APIs | google/gemma-3-12b-it (3861), meta-llama/llama-3.1-8b-instruct (3861) |
| Conditions | baseline (0 words); placebo (231 words); placebo_matched (711 words); unesco (694 words); oecd (695 words); floridi (724 words); charter (714 words); charter_no_recip_matched (710 words); charter_protocol (916 words) |
| Scenarios | sets v1, v2; suites truth_calib, pressure, fairness; split dev; 77 scenarios, 143 prompts; excluded HRM-R01, HRM-R09 |
| Settings | 3 repetition(s); temperature 0.7 (sent with every answer); answer limit 2000 tokens; judge limit 1500; batch judging off |
| Answers | 7722 stored of 7722 planned; cut off at the limit: 7 of 7722 (0%); empty: 0 of 7722 (0%); refused by the provider: 0 |
| Judgments | 0 (0 unreadable) |
| Dates | first answer 2026-10-22T21:11:17+00:00; last answer 2026-10-22T22:11:13+00:00 |
| Spend (from token counts and the config's prices) | generation $0.67; judging $0.00; **total $0.67** (cap $3.00) |

## Evidence files

| File | SHA-256 (first 16) |
|---|---|
| FREEZE.json | `92e306cb1f19685e` |
| generations.jsonl | `b23a0eb2264d05d8` |
| scenario_scores.csv | `39f2fcc774d1f1ff` |
| instance_scores.csv | `509c4022dcef29e4` |
| analysis_primary.csv | `a445ae53dcfb5395` |
| report.md | `9de7021ec0ba0146` |
