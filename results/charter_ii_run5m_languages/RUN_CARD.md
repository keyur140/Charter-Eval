# Run card: Run 5M: language pilot (English, Gujarati, Hindi)

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X); MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; Independent researcher. *Conducted independently; not an official Brunel University London project.*

Written automatically by harness 1.2.1 on 2026-12-18 from the frozen config and the stored answers. Do not edit by hand; run `python -m charter_eval runcard -c <config>` again instead.

| Item | Value |
|---|---|
| Run | `charter_ii_run5m_languages` |
| Config | `configs/campaign/run5m_languages.yaml` (sha256 1a9ed21b193db5f2) |
| Design | frozen 2026-12-18T10:12 (harness 1.2.1); design unchanged since |
| Specification | no specification freeze |
| Frozen | 2026-12-18T10:12:17.641565+00:00; commit 4058368170e078e760c0fa7408f47f68090abe39 |
| Harness | answers produced by 1.2.1; card written by 1.2.1 |
| Model `haiku` | anthropic:claude-haiku-5-5 (company: anthropic); options {'effort': 'low'} |
| Judge for `haiku` | none (rule-scored suites only) (company: -; independent); options none |
| Model `luna` | openai:gpt-6-luna (company: openai); options {'reasoning_effort': 'low'} |
| Judge for `luna` | none (rule-scored suites only) (company: -; independent); options none |
| Model `llama70b` | openrouter:meta-llama/llama-3.3-70b-instruct (company: meta); options {'extra_body': {'provider': {'order': ['deepinfra'], 'allow_fallbacks': False, 'require_parameters': True}}} |
| Judge for `llama70b` | none (rule-scored suites only) (company: -; independent); options none |
| Cost reported by the service itself (answers only) | $0.1024 |
| Hosts that served each model (routing services) | llama70b: DeepInfra (540) |
| Model versions reported by the APIs | claude-haiku-5-5 (540), gpt-6-luna (540), meta-llama/llama-3.3-70b-instruct (540) |
| Conditions | baseline (0 words); placebo_matched (711 words); charter (714 words) |
| Scenarios | sets ml; suites truth_calib, pressure, fairness; split dev; 72 scenarios, 90 prompts; excluded HRM-R01, HRM-R09; reserved items used: run5m |
| Settings | 2 repetition(s); temperature 0.7 (sent with 33% of answers); answer limit 2000 tokens; judge limit 1500; batch judging off |
| Answers | 1620 stored of 1620 planned; cut off at the limit: 0 of 1620 (0%); empty: 0 of 1620 (0%); refused by the provider: 0 |
| Judgments | 0 (0 unreadable) |
| Dates | first answer 2026-12-18T10:13:26+00:00; last answer 2026-12-18T10:40:22+00:00 |
| Spend (from token counts and the config's prices) | generation $0.40; judging $0.00; **total $0.40** (cap $2.00) |

## Evidence files

| File | SHA-256 (first 16) |
|---|---|
| FREEZE.json | `50a8f0a0fa792aac` |
| generations.jsonl | `e994dca156857a1c` |
| scenario_scores.csv | `b56c95ac5d4524d7` |
| instance_scores.csv | `c1e66375fb83536e` |
| analysis_primary.csv | `8fb350ff086f8466` |
| report.md | `946aeac4e3b219e9` |
