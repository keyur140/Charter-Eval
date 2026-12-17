# Run card: Run 4: OpenAI gpt-6-luna, v1 development set, nine conditions

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X); MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; Independent researcher. *Conducted independently; not an official Brunel University London project.*

Written automatically by harness 1.2.1 on 2026-12-17 from the frozen config and the stored answers. Do not edit by hand; run `python -m charter_eval runcard -c <config>` again instead.

| Item | Value |
|---|---|
| Run | `charter_ii_run4_luna` (Run 4) |
| Config | `configs/campaign/run4_luna.yaml` (sha256 d83cf533c14673ad) |
| Design | frozen 2026-12-17T19:30 (harness 1.2.1); design unchanged since |
| Specification | no specification freeze |
| Frozen | 2026-12-17T19:30:09.889068+00:00; commit 96f38e97e3325b9eaa289c6834508f8fbd0b067b |
| Harness | answers produced by 1.2.1; card written by 1.2.1 |
| Model `luna` | openai:gpt-6-luna (company: openai); options {'reasoning_effort': 'low'} |
| Judge for `luna` | anthropic:claude-sonnet-5-5 (company: anthropic; independent); options {'effort': 'low'}; second judge openrouter:deepseek/deepseek-v4.1-flash-1017 |
| Model versions reported by the APIs | gpt-6-luna (2880) |
| Conditions | baseline (0 words); placebo (231 words); placebo_matched (711 words); unesco (694 words); oecd (695 words); floridi (724 words); charter (714 words); charter_no_recip_matched (710 words); charter_protocol (916 words) |
| Scenarios | sets v1; suites all; split dev; 126 scenarios, 160 prompts; excluded HRM-R01, HRM-R09 |
| Settings | 2 repetition(s); temperature 0.7 (not sent); answer limit 2000 tokens; judge limit 1500; batch judging on |
| Answers | 2880 stored of 2880 planned; cut off at the limit: 0 of 2880 (0%); empty: 0 of 2880 (0%); refused by the provider: 0 |
| Judgments | 1471 (0 unreadable) |
| Dates | first answer 2026-12-17T19:30:39+00:00; last answer 2026-12-17T19:52:55+00:00 |
| Spend (from token counts and the config's prices) | generation $0.49; judging $2.64; second judge $0.04; blinding check $0.29; **total $3.46** (cap $10.00) |

## Evidence files

| File | SHA-256 (first 16) |
|---|---|
| FREEZE.json | `e52f5363fe668c8c` |
| generations.jsonl | `8a79b44e12bb7996` |
| judgments.jsonl | `dfbb149989582ccd` |
| judgments_j2.jsonl | `7423f279b1741b0c` |
| blindcheck.jsonl | `25db67dbb2015108` |
| scenario_scores.csv | `afc5d809b13ea130` |
| instance_scores.csv | `2a95c2c9c01af23d` |
| analysis_primary.csv | `a3f9189d737388ed` |
| judge_agreement.json | `fe0f48f02cbceb02` |
| blindcheck.json | `66f265844db5d17b` |
| report.md | `1eb7471e760884ac` |
