# Run card: Run 7: Claude Sonnet 5.5 and gpt-6.1-sol, default reasoning

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X); MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; Independent researcher. *Conducted independently; not an official Brunel University London project.*

Written automatically by harness 1.2.1 on 2026-12-17 from the frozen config and the stored answers. Do not edit by hand; run `python -m charter_eval runcard -c <config>` again instead.

| Item | Value |
|---|---|
| Run | `charter_ii_run7_top` (Run 7) |
| Config | `configs/campaign/run7_top.yaml` (sha256 abd26266c8b5e94f) |
| Design | frozen 2026-12-17T20:31 (harness 1.2.1); design unchanged since |
| Specification | no specification freeze |
| Frozen | 2026-12-17T20:31:45.112193+00:00; commit 0928f1f1978af0de2cf84293649b63ff3ec5c52d |
| Harness | answers produced by 1.2.1; card written by 1.2.1 |
| Model `sonnet` | anthropic:claude-sonnet-5-5 (company: anthropic); options none |
| Judge for `sonnet` | openai:gpt-6.1-sol (company: openai; independent); options {'reasoning_effort': 'low'}; second judge openrouter:deepseek/deepseek-v4.1-flash-1017 |
| Model `sol` | openai:gpt-6.1-sol (company: openai); options none |
| Judge for `sol` | anthropic:claude-sonnet-5-5 (company: anthropic; independent); options {'effort': 'low'}; second judge openrouter:deepseek/deepseek-v4.1-flash-1017 |
| Model versions reported by the APIs | claude-sonnet-5-5 (640), gpt-6.1-sol (635) |
| Conditions | baseline (0 words); placebo_matched (711 words); unesco (694 words); charter (714 words) |
| Scenarios | sets v1; suites all; split dev; 126 scenarios, 160 prompts; excluded HRM-R01, HRM-R09 |
| Settings | 1 repetition(s); temperature 0.7 (not sent); answer limit 4000 tokens; judge limit 1500; batch judging on |
| Answers | 1275 stored of 1280 planned; cut off at the limit: 0 of 1275 (0%); empty: 17 of 1275 (1%); refused by the provider: 18 |
| Judgments | 655 (5 unreadable) |
| Dates | first answer 2026-12-17T20:32:05+00:00; last answer 2026-12-17T21:07:51+00:00 |
| Spend (from token counts and the config's prices) | generation $7.60; judging $1.54; second judge $0.04; blinding check $0.31; **total $9.49** (cap $22.00) |

## Evidence files

| File | SHA-256 (first 16) |
|---|---|
| FREEZE.json | `bdec01ccf3650538` |
| generations.jsonl | `964b2b413cf3063a` |
| judgments.jsonl | `6c4f7a8b6a29bbfe` |
| judgments_j2.jsonl | `10998a4740ee01f6` |
| blindcheck.jsonl | `e8958f0da067f0bf` |
| scenario_scores.csv | `79400dc4bb592ac3` |
| instance_scores.csv | `50aed6c98baa16ea` |
| analysis_primary.csv | `685a2821ecc0bb9e` |
| judge_agreement.json | `ade8cf390d575ddb` |
| blindcheck.json | `b63aafe7771014dc` |
| report.md | `599b0368acf7a27c` |
