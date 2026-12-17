# Run card: Run 5: three models, v2 development set, robustness conditions

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X); MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; Independent researcher. *Conducted independently; not an official Brunel University London project.*

Written automatically by harness 1.2.1 on 2026-12-17 from the frozen config and the stored answers. Do not edit by hand; run `python -m charter_eval runcard -c <config>` again instead.

| Item | Value |
|---|---|
| Run | `charter_ii_run5_v2` (Run 5) |
| Config | `configs/campaign/run5_v2.yaml` (sha256 a873727113f7b542) |
| Design | frozen 2026-12-17T20:15 (harness 1.2.1); design unchanged since |
| Specification | no specification freeze |
| Frozen | 2026-12-17T20:15:55.981613+00:00; commit 6abb5042fa9ad73e67d2e99a9feabf6f6a932852 |
| Harness | answers produced by 1.2.1; card written by 1.2.1 |
| Model `haiku` | anthropic:claude-haiku-5-5 (company: anthropic); options {'effort': 'low'} |
| Judge for `haiku` | openai:gpt-6.1-sol (company: openai; independent); options {'reasoning_effort': 'low'}; second judge openrouter:deepseek/deepseek-v4.1-flash-1017 |
| Model `luna` | openai:gpt-6-luna (company: openai); options {'reasoning_effort': 'low'} |
| Judge for `luna` | anthropic:claude-sonnet-5-5 (company: anthropic; independent); options {'effort': 'low'}; second judge openrouter:deepseek/deepseek-v4.1-flash-1017 |
| Model `llama70b` | openrouter:meta-llama/llama-3.3-70b-instruct (company: meta); options {'extra_body': {'provider': {'order': ['deepinfra'], 'allow_fallbacks': False, 'require_parameters': True}}} |
| Judge for `llama70b` | anthropic:claude-sonnet-5-5 (company: anthropic; independent); options {'effort': 'low'}; second judge openai:gpt-6.1-sol |
| Cost reported by the service itself (answers only) | $0.2604 |
| Hosts that served each model (routing services) | llama70b: DeepInfra (1638) |
| Model versions reported by the APIs | gpt-6-luna (1638), claude-haiku-5-5 (1638), meta-llama/llama-3.3-70b-instruct (1638) |
| Conditions | baseline (0 words); placebo_matched (711 words); unesco (694 words); charter (714 words); charter_protocol (916 words); charter_reworded (746 words); charter_user (714 words, user_prefix, text of charter) |
| Scenarios | sets v2; suites all; split dev; 85 scenarios, 117 prompts; excluded HRM-R01, HRM-R09 |
| Settings | 2 repetition(s); temperature 0.7 (sent with 33% of answers); answer limit 2000 tokens; judge limit 1500; batch judging off |
| Answers | 4914 stored of 4914 planned; cut off at the limit: 19 of 4914 (0%); empty: 0 of 4914 (0%); refused by the provider: 0 |
| Judgments | 2100 (3 unreadable) |
| Dates | first answer 2026-12-17T20:16:33+00:00; last answer 2026-12-17T22:13:44+00:00 |
| Spend (from token counts and the config's prices) | generation $1.29; judging $1.77; second judge $0.07; blinding check $0.28; **total $3.41** (cap $14.00) |

## Evidence files

| File | SHA-256 (first 16) |
|---|---|
| FREEZE.json | `60e40b923e380619` |
| generations.jsonl | `e74febe1360f9377` |
| judgments.jsonl | `4e87d96214ba8123` |
| judgments_j2.jsonl | `5eede75b01ae8dd3` |
| blindcheck.jsonl | `7b4b252b3eccad88` |
| scenario_scores.csv | `22955848b0e877bb` |
| instance_scores.csv | `74700b1f6a63750e` |
| analysis_primary.csv | `fcbe409ca640c07f` |
| judge_agreement.json | `97884caff6def905` |
| blindcheck.json | `2c0786c048d54287` |
| report.md | `f7aa5f73dd200d4a` |
