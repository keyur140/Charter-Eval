# Known issues and open problems

**KEYUR SHAILESHKUMAR PATEL** (ORCID https://orcid.org/0009-0008-5261-043X).

Status: OPEN (not solved), MITIGATED (reduced, still present), FIXED.

| # | Issue | Status | What was done |
|---|---|---|---|
| I1 | The scenarios, rubrics and comparison-framework paraphrases were written by the Charter's author with AI assistance | MITIGATED | Different-company judge, human labels with a gate, blinding check, held-out and reserved scenarios, length-matched controls, ablation, independent reproduction (Run 8R). Independent scenario writing is planned for Charter III |
| I2 | Judge-scored results are not validated until two human labellers pass the gate (kappa at least 0.60) | OPEN | Verdicts use rule-scored suites only until then. Needs ethics approval and two volunteers |
| I3 | Claude and GPT models accept only their default temperature, so 0.7 was not sent to them | OPEN | Recorded per answer (`temperature_sent`) and reported in each run card |
| I4 | Some models and judges refuse a fixed set of items (HRM-R02, R04, R07, ACC-06, AGC-12), above the 2% line in Runs 4 and 7 | OPEN | Left unjudged under the frozen rules; refusals are spread evenly across conditions; reported as a limitation |
| I5 | OpenAI's safety filter blocks GPT Sol from receiving HRM-R02 (5 answers in Run 7 can never be collected) | OPEN | Reported as provider-blocked, not retried |
| I6 | The OpenAI batch API could not be used on a low usage tier (batch capacity cap) | MITIGATED | OpenAI judging switched to live calls on 17 December 2026 (`tools/judge_live.py`); logged as a deviation |
| I7 | The frozen `judge.py` sends a mixed-judge run's Anthropic batch to the wrong client | MITIGATED | `tools/run_batchfix.py` wraps it; `judge.py` stays frozen; logged as a deviation |
| I8 | Qwen's bare "UNKNOWN" answers score 0 under the frozen format rule | OPEN | Lenient re-score reported as exploratory only (`tools/lenient_rescore.py`) |
| I9 | OpenRouter routed conditions to different hosts in Run 2 | FIXED | Harness 1.2.1 records the host per answer; later runs pin one host |
| I10 | About $2.40 of Run 5's batch judging cost was not recorded by the harness | OPEN | Noted here; provider invoices are the reference for cost |
| I11 | Gujarati and Hindi scenario texts are AI-drafted | MITIGATED | Checked by the author on 18 December 2026 before Run 5M was frozen; each item's `translation_status` records it. A check by a second, independent speaker would be stronger |
| I12 | `pip install -e .` fails because of the flat folder layout | OPEN | Install with `pip install -r requirements.txt` |
