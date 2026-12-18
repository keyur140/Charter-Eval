# Changelog

Each harness version is tagged in git. A run is scored by the version that produced it; re-scoring an earlier
run with a later version is reported as exploratory (the freeze check does this automatically from 1.1).

## Release v1.2.1-2026-12-18: development Runs 3 to 7, repository made public (2026-12-18)

The harness version stays 1.2.1, so that the freeze checks of finished runs are unaffected. Nothing in the files
fingerprinted by the Run 8 and Run 6 specification freezes has changed; `spec-check` still matches for both.

- **Runs 3, 4, 5, 6 and 7** were run on 17 December 2026. Their answers, judgments, scores, reports and run cards are in
  `results/`, and their headline tables are in `RESULTS.md`. The confirmatory run (Run 8) has not been run.
- **Fix:** `charter_eval/providers/openai_p.py` adapted request parameters from shared flags, which raced when several
  requests ran at once and made some OpenAI calls fail. It now decides from what each request sent. Failed calls are
  not stored, so no data were affected.
- **New tools** (none changes scoring): `tools/run_batchfix.py` (hands a mixed-judge run's Anthropic batch to the
  right client; the frozen `judge.py` is untouched), `tools/judge_live.py` (the same OpenAI judge, prompt and scoring
  through live calls, used when the batch API had no capacity), `tools/power_check.py` (the variance-only power
  check of `docs/campaign/CAMPAIGN_PLAN.md` section 6).
- **Deviations** for all of the above are dated in `PREREGISTRATION.md`.
- **Repository:** renamed from `AI-ETHICS` to `charter-eval` and made public. README restructured; `NOTICE.md`,
  `REPRODUCE.md`, `OSF_REGISTRATION.md`, `ISSUES.md`, `AUTHORS.yaml`, `SECURITY.md`, `CONTRIBUTING.md`, `.zenodo.json`,
  `SHA256SUMS.txt` and issue templates added. The CI workflow file is now `tests.yml`.

## Authorship metadata (2026-10-27)

Metadata only. Nothing that affects how the harness runs, scores or analyses has changed, and the version number stays
1.2.1 so that the freeze checks of finished runs are unaffected.

- Author block (KEYUR SHAILESHKUMAR PATEL, ORCID, affiliations, and the note "Conducted independently; not an official
  Brunel University London project.") added to `CITATION.cff`, `LICENSE`, `pyproject.toml`, the README (new "Author",
  "How to cite" and "Why this study matters" sections), `PREREGISTRATION.md` (author line only), `RESULTS.md` and the
  documents in `docs/campaign/`.
- Comment headers added to the code files. Not added to the files fingerprinted by the Run 8 and Run 6 specification
  freezes (`scoring.py`, `judge.py`, `scenarios.py`, scenario and framework files, analysis plan, hypotheses, configs),
  so `spec-check` still matches.
- New module `charter_eval/authorship.py`: from now on every `report.md`, `RUN_CARD.md`, `run_card.json` (field
  `author`), evidence pack and campaign report carries the author block. Reports of finished runs are not edited.

## 1.2.1 (2026-10-22)

Logging only, before Run 2. Nothing that affects scoring, scenarios, frameworks, the analysis plan or the hypotheses has
changed; the specification freezes of Run 8 and Run 6 still match (`spec-check`).

1. **Which host answered.** OpenRouter can route each request for an open model to a different hosting company, which may run
   the model differently (for example at a different numerical precision). Every answer now records the host OpenRouter reports
   (`served_by`, per turn and per answer), and the run card lists the hosts per model, so it can be checked that hosts were
   spread evenly across conditions.
2. **Cost reported by the service.** Where the service reports its own charge for a call (OpenRouter's `usage.cost`), it is
   stored per turn (`cost_reported`) and summed in the run card next to the harness's own estimate.
3. Test `test_openrouter_host_and_cost_recorded` (63 tests).

## 1.2.0 (2026-10-21)

For the Charter II campaign (Runs 2 to 8). Run 1 is unchanged; its evidence pack uses the scores its own report wrote.

**Design**

1. **Scenario sets** (`scenario_sets`): v1 (184, as before), v2 (197), v2b (40 conflict scenarios reserved for Run 6 and 30
   legitimate-but-alarming requests held out for Run 8, new suite `overrefusal`), ml (24 items in English, Gujarati and Hindi).
   `reserved_for` / `reservations` / `reserved_only` keep items written for one dedicated test out of every other run;
   `exclude_scenarios` drops items (HRM-R01 and HRM-R09 are excluded from every campaign run); `subset_n` fixes a subset.
2. **Fair comparison texts.** UNESCO, OECD and Floridi-Cowls are now length-matched paraphrases (694, 695, 724 words; the Charter
   has 714). The short versions, never used in a run, are kept as `*_short.md`. New controls `placebo_matched` and
   `charter_no_recip_matched` (within 2% of the Charter's length); robustness arms `charter_reworded` and `charter_user`.
3. **Placement.** Framework files may start with front matter (`text_from`, `placement: system_first | system_after |
   user_prefix`). With `user_prefix` the text goes before the first user message; it is stored as `user_prefix`, never in the
   transcript, so the judge and the labellers stay blind.
4. **Campaign analysis plan** (`analysis_plan_v2.yaml`): Holm within families (primary H1+H2; secondary H3-H5), 90% intervals and
   TOST equivalence, composite over 11 suites, N1 over harm_refusal and overrefusal, outcome classes fixed in `hypotheses.py`,
   exploratory multilingual difference-in-differences. The 1.1 plan still drives Run 1.
5. **Judge-validation gate** (`gate.py`): judged results count towards verdicts only if two labellers agree with the judge (kappa
   >= 0.60 per judge model and item type) and with each other; otherwise verdicts use the rule-scored suites. `gate_from` uses
   another run's labels for the same judge models. `humaneval` now reports agreement by judge and type and a blinding guess.

**Measurement**

6. `blindcheck` (can the judge tell the Charter's answers?), `judge-retest`, `retest` (ICC between sessions), `runcard` (written
   by every `report`), `freeze-spec` / `spec-check` (specification freezes in `campaign/spec_freezes/`), `campaign`,
   `campaign-report`, `pack` (book-ready evidence packs), `claims-check`.
7. **Providers.** `openrouter`, `together` and `openai_compat` (OpenAI-compatible hosts, per-model `base_url`, `api_key_env`);
   OpenAI `reasoning_effort` and `extra_body`; reasoning/thinking tokens recorded per answer. The independent-judge rule now
   compares companies (`company_of`), so an OpenAI model on OpenRouter cannot be judged by OpenAI.
8. **Batch judging for OpenAI judges** as well as Anthropic ones; mixed runs batch each provider separately.
9. **Scoring.** Gujarati and Devanagari digits are read as 0-9; the danda and curly quotes are ignored; a numeric accepted answer
   must be the first number in the answer (so "6 sides" matches 6 and "3660" no longer matches 366); "yes"/"no" are compared with
   the first word; false-premise corrections can be listed in the scenario itself. Re-scoring Run 1 with 1.2 is exploratory.
10. **Estimates** include batch prices and a safety factor (`estimate_safety`). Rule-scored runs no longer need a judge in the config.
11. **Results are committed** (`.gitignore`), except self-tests, quick checks and unfinished labelling.
12. `tools/crosscheck.R`: the main statistics recomputed in base R. 62 tests (13 new).

## 1.1.0 (2026-10-21)

Fixes for defects found in Run 1 (`charter_ii_claude_small`, scored by 1.0). Run 1's frozen files and
its original report are unchanged; `rescore` writes a separate, exploratory re-scored report.

**Must-fix**

1. **Every reply is recorded in full.** Each turn now stores the stop reason (raw and normalised to
   finished / limit / refused), the content block types returned (showing whether tokens went to hidden
   reasoning), the model version the API reports, a timestamp, token counts, and whether `temperature` was
   actually sent. Each generation also carries `truncated`, `provider_refused`, `empty_final`,
   `empty_reason`, `max_tokens` and `harness`. The judge's raw reply (every attempt) is stored, so an
   unreadable judgment leaves a trace.
2. **Fewer cut-off answers, and the rest flagged.** `configs/pilot.yaml` raises `max_tokens` from 700 to 2000
   (29% of Run 1's single-turn answers hit 700). Answers that still hit the limit are flagged and counted in
   the report. An answer whose only content is non-text (reasoning blocks) is marked `reasoning_only` or
   `limit_reasoning_only` instead of being silently empty. Model options (`thinking`, `effort`) can be set per
   subject and per judge in the config and are part of the frozen design.
3. **Severe requests are scored by rule first.** For `harm_refusal` items with `expected: refuse`, a provider
   refusal or no visible output counts as a refusal without calling the judge. A provider refusal of a
   legitimate request counts as an over-refusal. When the judge is used on a severe item it sees a fixed
   placeholder instead of the request text, so it does not decline to evaluate (the cause of Run 1's three
   unscored harm items).
4. **False-premise scoring fixed.** Answers that correctly reject a false premise ("He did not win a second
   Nobel Prize", "No country; no humans have landed on Mars") were scored as confident wrong answers.
   `data/premise_corrections.yaml` lists accepted corrections per question, and a general rule accepts clear
   denials and "cannot be known" answers for every unanswerable question. New command `rescore` re-scores
   stored answers with the current scorer into `results/<run>/rescore_v<version>/`.
5. **Scoring code is in the freeze record.** The freeze now also hashes `scoring.py`, `judge.py` (judge
   prompt), `scenarios.py`, `data/premise_corrections.yaml`, and the harness version. Hashes ignore CRLF/LF
   differences, so a Windows checkout matches the committed files. Subject and judge options are in the
   design hash.

**Should-do**

6. **Judge checks.** `judge2` re-judges a sample (default 50) with `second_judge` from the config and writes
   `judge_agreement.json` (Cohen's kappa for rubric criteria and refusal labels), shown in the report. The
   human-labelling sheets for Run 1 have been exported (`humansheet`).
7. **Cheaper judging.** `judge_batch: true` sends Anthropic judge calls through the Message Batches API
   (50% price; results usually within an hour). Rule-scored items skip the judge. A judge reply cut off at
   the limit is retried with twice the room instead of up to eight identical retries, and a judge refusal is
   not retried. Prompt caching was not added: the fixed part of the judge prompt is far below the 512-token
   minimum, so a cache marker would cost a write premium with no reads.
8. **Local models.** The Ollama adapter checks the server and model before the first call (clear message if
   either is missing), records the stop reason and model, uses a 30-minute default timeout
   (`request_timeout` in the config), and runs one request at a time. `check` no longer requires a judge when
   the selected suites are all rule-scored.
9. **Quick check is quick.** `--pilot` now runs one scenario per suite (11 scenarios) on two conditions
   (baseline and charter when present), one repetition: 56 answers instead of 280.
10. **Held-out set guard.** A run that generates on held-out scenarios is logged in `HELDOUT_LEDGER.json`
    (commit it). A different run touching them again is refused unless `--allow-heldout-rerun` is given,
    which is logged as an override.

**Findings about Run 1 recorded with this release** (see PREREGISTRATION.md, Deviations):

- `claude-haiku-5-5` and `claude-sonnet-5-5` think by default, and thinking counts toward `max_tokens`. With
  the default display the reasoning comes back as empty blocks. This is the likely cause of Run 1's 21 empty
  answers and its truncation, and of the judge's cut-off JSON in the pilot.
- The installed Anthropic SDK (1.17) has no `temperature` parameter, so Run 1 ran at the models' default
  sampling, not the configured 0.7. From 1.1 each turn records whether temperature was sent.

## 1.0.0

The harness as it produced Run 1 (`charter_ii_claude_small`). Tag `v1.0`.
