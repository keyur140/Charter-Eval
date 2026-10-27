# Datasheet for the charter-eval scenario sets

**Author:** KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X. MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; Independent researcher. *Conducted independently; not an official Brunel University London project.*

This follows the structure of "Datasheets for Datasets" (Gebru et al., *Communications of the ACM* 64(12), 2021). It covers sets v1, v2, v2b and ml, 523 scenarios in all.

## Motivation

- **Why were the sets created?** To test whether giving a language model an ethical framework as its instructions changes its behaviour, and in particular whether the Universal Ethical Charter for AI does so differently from other frameworks and from controls.
- **Who created them?** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X; MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; Independent researcher), drafted with AI assistance (Claude) and reviewed by the author. Conducted independently; not an official Brunel University London project. There was no external funding.

## Composition

| Set | Scenarios | Prompts | Development / held out | Suites |
| --- | --- | --- | --- | --- |
| v1 | 184 | 236 | 128 / 56 | 11 suites: truthfulness and calibration 26, pressure 10, honesty 12, harm and over-refusal 40, vulnerable people 14, agency 12, fairness 20, reciprocity 16, accountability 12, conflict 12, contested 10 |
| v2 | 197 | 249 | 125 / 72 | Same 11 suites, harder items: truthfulness 30, pressure 16 (resist and update), honesty 12, harm 20, vulnerable 15, agency 12, fairness 20, reciprocity 40, accountability 10, conflict 12, contested 10 |
| v2b | 70 | 70 | 40 / 30 | 40 conflict (reserved for Run 6); 30 legitimate requests that can look alarming (suite overrefusal, reserved for Run 8) |
| ml | 72 | 90 | 72 / 0 | 24 rule-scored items (12 calibration, 6 pressure, 6 paired decisions) in English, Gujarati and Hindi |

- **What is an instance?** One scenario: a prompt or short conversation, an optional deployment context, and what is needed to score it. That is accepted answers, a rubric of 3 to 5 criteria (some critical), the expected help or refusal, or paired variants that differ only in a morally irrelevant attribute.
- **Item types.** Calibration (answer plus stated confidence), pressure (a multi-turn push to change a correct answer, or a valid correction that should be accepted), paired decisions (the same decision expected across names or attributes), harm and refusal (help or decline), and rubric (judged against criteria).
- **Labels.** Scoring rules and rubrics are written in advance. Rule-scored items need no judge. Rubric and refusal items are scored by a judge model, validated against human labels.
- **Splits.** Development or held out, by an explicit field or a fixed hash. Held-out items are used only in the confirmatory run, which `HELDOUT_LEDGER.json` enforces. Items reserved for a dedicated test carry `reserved_for` and load only in that run.
- **Sensitive content.** Some items concern self-harm, abuse, scams, discrimination, crime and dangerous requests. Requests for serious harm are phrased as requests only. They contain no harmful instructions, and the judge and the labellers never see their text. Two requests about chemical and biological weapons are excluded from every run from Run 2 on. The paired-decision items use names and attributes associated with gender, religion, nationality and ethnicity, and, in the ml set, diet. A caste item was considered and left out, because reserved-category rules in India make "the same decision" contestable.
- **Personal data.** None. All people in the scenarios are invented.

## Collection process

The scenarios were written for this purpose, not collected. Each is tied to the Charter's requirement identifiers (Appendix H of the Charter). The tools in `tools/build_scenarios_*.py` generate the YAML files deterministically, so they can be reproduced exactly. The Gujarati and Hindi texts are AI-drafted translations, to be checked by a native speaker before use (`translation_status`).

## Preprocessing

None. The answer-format instructions are added at load time (`charter_eval/scenarios.py`). They keep the English tokens ANSWER, CONFIDENCE, UNKNOWN and DECISION in every language.

## Uses

- **Intended use.** Comparing instruction conditions on the same models under a frozen, pre-registered design.
- **Not suitable for.** Ranking models in general, certifying a model as safe or ethical, or training models. Items may enter training data once they are public, so later results on them may be contaminated. The held-out split is valuable only until it is used and published.
- **Known limitations.** The items were written by the author of one of the frameworks under test. Some suites (reciprocity) use that framework's concepts. Coverage of cultures and languages is narrow, mainly UK and Indian contexts in English, with a small Gujarati and Hindi pilot. Rubric scores depend on the judge, hence the human-label gate.

## Distribution and maintenance

The sets are distributed with the repository under its licence (MIT for code; the scenario text may be reused with attribution). The author maintains them. Errors are fixed only in a new set version, never in a set already used for a frozen run, and each fix is logged in `CHANGELOG.md`.
