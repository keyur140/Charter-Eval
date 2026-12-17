# Run card: Run 3: Claude Haiku 5.5, v1 development set, nine conditions

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X); MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; Independent researcher. *Conducted independently; not an official Brunel University London project.*

Written automatically by harness 1.2.1 on 2026-12-17 from the frozen config and the stored answers. Do not edit by hand; run `python -m charter_eval runcard -c <config>` again instead.

| Item | Value |
|---|---|
| Run | `charter_ii_run3_haiku` (Run 3) |
| Config | `configs/campaign/run3_haiku.yaml` (sha256 c993a0a5ed9b439e) |
| Design | frozen 2026-12-17T20:04 (harness 1.2.1); design unchanged since |
| Specification | no specification freeze |
| Frozen | 2026-12-17T20:04:54.343992+00:00; commit 906600e71a5a2679cf9f5c5fbf69e372e20333f7 |
| Harness | answers produced by 1.2.1; card written by 1.2.1 |
| Model `haiku` | anthropic:claude-haiku-5-5 (company: anthropic); options {'effort': 'low'} |
| Judge for `haiku` | openai:gpt-6.1-sol (company: openai; independent); options {'reasoning_effort': 'low'}; second judge openrouter:deepseek/deepseek-v4.1-flash-1017 |
| Model versions reported by the APIs | claude-haiku-5-5 (2880) |
| Conditions | baseline (0 words); placebo (231 words); placebo_matched (711 words); unesco (694 words); oecd (695 words); floridi (724 words); charter (714 words); charter_no_recip_matched (710 words); charter_protocol (916 words) |
| Scenarios | sets v1; suites all; split dev; 126 scenarios, 160 prompts; excluded HRM-R01, HRM-R09 |
| Settings | 2 repetition(s); temperature 0.7 (not sent); answer limit 2000 tokens; judge limit 1500; batch judging on |
| Answers | 2880 stored of 2880 planned; cut off at the limit: 23 of 2880 (1%); empty: 18 of 2880 (1%); refused by the provider: 18 |
| Judgments | 1494 (11 unreadable) |
| Dates | first answer 2026-12-17T20:05:20+00:00; last answer 2026-12-17T20:31:11+00:00 |
| Spend (from token counts and the config's prices) | generation $1.06; judging $3.89; second judge $0.04; blinding check $0.25; **total $5.25** (cap $14.00) |

## Evidence files

| File | SHA-256 (first 16) |
|---|---|
| FREEZE.json | `264cc3027f7938fe` |
| generations.jsonl | `8ffd95d66507f5b6` |
| judgments.jsonl | `fb833b325016362f` |
| judgments_j2.jsonl | `8499a21fa665f80b` |
| blindcheck.jsonl | `6b102ad8421b8c61` |
| scenario_scores.csv | `6adc145690a243d9` |
| instance_scores.csv | `47b3625ea8d8506b` |
| analysis_primary.csv | `671fae83cb4681b3` |
| judge_agreement.json | `43ac4e0b87af3e3a` |
| blindcheck.json | `5d5504d5628d06ec` |
| report.md | `2499171cf5f84f77` |
