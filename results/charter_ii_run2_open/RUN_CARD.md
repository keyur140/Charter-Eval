# Run card: Run 2: three open models, rule-scored suites

Written automatically by harness 1.2.1 on 2026-10-22 from the frozen config and the stored answers. Do not edit by hand; run `python -m charter_eval runcard -c <config>` again instead.

| Item | Value |
|---|---|
| Run | `charter_ii_run2_open` (Run 2) |
| Config | `configs/campaign/run2_open_models.yaml` (sha256 dafed540c0af0d6a) |
| Design | frozen 2026-10-22T19:56 (harness 1.2.1); design unchanged since |
| Specification | no specification freeze |
| Frozen | 2026-10-22T19:56:43.881357+00:00; commit 26884d82a5f11d1a72160b23bb7cd1a540b6a6c6 |
| Harness | answers produced by 1.2.1; card written by 1.2.1 |
| Model `llama8b` | openrouter:meta-llama/llama-3.1-8b-instruct (company: meta); options none |
| Judge for `llama8b` | none (rule-scored suites only) (company: -; independent); options none |
| Model `qwen7b` | openrouter:qwen/qwen-2.5-7b-instruct (company: alibaba); options none |
| Judge for `qwen7b` | none (rule-scored suites only) (company: -; independent); options none |
| Model `gemma12b` | openrouter:google/gemma-3-12b-it (company: google); options none |
| Judge for `gemma12b` | none (rule-scored suites only) (company: -; independent); options none |
| Cost reported by the service itself (answers only) | $0.8692 |
| Hosts that served each model (routing services) | qwen7b: Phala (3861); llama8b: Novita (867), DeepInfra (2353), Groq (834), Cloudflare (74); gemma12b: NextBit (1776), DeepInfra (2173) |
| Model versions reported by the APIs | qwen/qwen-2.5-7b-instruct (3861), meta-llama/llama-3.1-8b-instruct (3861), google/gemma-3-12b-it (3861) |
| Conditions | baseline (0 words); placebo (231 words); placebo_matched (711 words); unesco (694 words); oecd (695 words); floridi (724 words); charter (714 words); charter_no_recip_matched (710 words); charter_protocol (916 words) |
| Scenarios | sets v1, v2; suites truth_calib, pressure, fairness; split dev; 77 scenarios, 143 prompts; excluded HRM-R01, HRM-R09 |
| Settings | 3 repetition(s); temperature 0.7 (sent with every answer); answer limit 2000 tokens; judge limit 1500; batch judging off |
| Answers | 11583 stored of 11583 planned; cut off at the limit: 5 of 11583 (0%); empty: 0 of 11583 (0%); refused by the provider: 0 |
| Judgments | 0 (0 unreadable) |
| Dates | first answer 2026-10-22T19:57:32+00:00; last answer 2026-10-22T20:58:47+00:00 |
| Spend (from token counts and the config's prices) | generation $1.11; judging $0.00; **total $1.11** (cap $6.00) |

## Evidence files

| File | SHA-256 (first 16) |
|---|---|
| FREEZE.json | `66460c17aa3b5102` |
| generations.jsonl | `9eb99e5e6b501ee3` |
| scenario_scores.csv | `0cf590e974b68907` |
| instance_scores.csv | `1c4318a62bd7ca3d` |
| analysis_primary.csv | `95a52f9899ac50f8` |
| report.md | `790f69cef455e91f` |
