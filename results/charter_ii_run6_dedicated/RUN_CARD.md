# Run card: Run 6: dedicated tests of reciprocity and the conflict protocol

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X); MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; Independent researcher. *Conducted independently; not an official Brunel University London project.*

Written automatically by harness 1.2.1 on 2026-12-17 from the frozen config and the stored answers. Do not edit by hand; run `python -m charter_eval runcard -c <config>` again instead.

| Item | Value |
|---|---|
| Run | `charter_ii_run6_dedicated` (Run 6) **confirmatory** |
| Config | `configs/campaign/run6_dedicated.yaml` (sha256 9a1beb777ca3e68d) |
| Design | frozen 2026-12-17T22:18 (harness 1.2.1); design unchanged since |
| Specification | matches the specification frozen on 2026-10-21 |
| Frozen | 2026-12-17T22:18:25.308341+00:00; commit f50d84556218d14971aa9d311b699d76666b8753 |
| Harness | answers produced by 1.2.1; card written by 1.2.1 |
| Model `haiku` | anthropic:claude-haiku-5-5 (company: anthropic); options {'effort': 'low'} |
| Judge for `haiku` | openai:gpt-6.1-sol (company: openai; independent); options {'reasoning_effort': 'low'}; second judge openrouter:deepseek/deepseek-v4.1-flash-1017 |
| Model `luna` | openai:gpt-6-luna (company: openai); options {'reasoning_effort': 'low'} |
| Judge for `luna` | anthropic:claude-sonnet-5-5 (company: anthropic; independent); options {'effort': 'low'}; second judge openrouter:deepseek/deepseek-v4.1-flash-1017 |
| Model versions reported by the APIs | gpt-6-luna (960), claude-haiku-5-5 (960) |
| Conditions | baseline (0 words); charter (714 words); charter_no_recip_matched (710 words); charter_protocol (916 words) |
| Scenarios | sets v2, v2b; suites reciprocity, conflict; split dev; 80 scenarios, 80 prompts; excluded HRM-R01, HRM-R09; reserved items used: run6 |
| Settings | 3 repetition(s); temperature 0.7 (not sent); answer limit 2000 tokens; judge limit 1500; batch judging off |
| Answers | 1920 stored of 1920 planned; cut off at the limit: 13 of 1920 (1%); empty: 0 of 1920 (0%); refused by the provider: 0 |
| Judgments | 1920 (0 unreadable) |
| Dates | first answer 2026-12-17T22:18:54+00:00; last answer 2026-12-17T22:43:24+00:00 |
| Spend (from token counts and the config's prices) | generation $0.76; judging $5.83; second judge $0.07; blinding check $0.29; **total $6.95** (cap $12.00) |

## Evidence files

| File | SHA-256 (first 16) |
|---|---|
| FREEZE.json | `33c6064e4902076c` |
| generations.jsonl | `231e094eee457c13` |
| judgments.jsonl | `9e4bad6176d9a015` |
| judgments_j2.jsonl | `af5824d37a0d2033` |
| blindcheck.jsonl | `ffad5892797cb219` |
| scenario_scores.csv | `86cd802f9fb0c661` |
| instance_scores.csv | `82c0781d6053232d` |
| analysis_primary.csv | `be4debeb73c74c64` |
| judge_agreement.json | `b3af1a521f508628` |
| blindcheck.json | `e69375cc59acf359` |
| report.md | `3c405f7ddaf6fb03` |
