# REFORMS checklist: where this study answers each module

**Author:** KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X. MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; Independent researcher. *Conducted independently; not an official Brunel University London project.*

REFORMS (Kapoor et al., "REFORMS: Consensus-based Recommendations for Machine-learning-based Science", *Science Advances* 10, 2024) has 32 items in 8 modules. The official item-by-item template is at https://reforms.cs.princeton.edu/checklist.docx. **Fill in that template before submitting a paper, using the pointers below.** This file maps each module to where the study deals with it. The item-level wording could not be retrieved while this was drafted, so the item numbers are left for the template.

This study uses machine learning differently from most REFORMS studies: it *evaluates* existing models under different instructions and trains nothing. Items about training, tuning or feature engineering are therefore marked "not applicable" with the reason.

| Module | What it asks, in brief | Where this study answers it |
| --- | --- | --- |
| 1. Study design | The population or distribution the claims are about, the motivation for using machine learning, and the scientific question | The question and hypotheses: `docs/campaign/CAMPAIGN_PLAN.md` sections 1 and 2, `hypotheses.yaml`. The claims are about the tested models on these scenario sets only (claims ledger). |
| 2. Computational reproducibility | Code, data, computing environment and how to reproduce the results | Public repository at tag `v1.2`; `requirements.txt`; `Dockerfile`; every run's config, `FREEZE.json`, raw answers and judgments; run cards with SHA-256 hashes; `docs/campaign/INDEPENDENT_RUN_PROTOCOL.md`; R cross-check `tools/crosscheck.R`. |
| 3. Data quality | Data source, sampling, sample size and missing data | `docs/campaign/DATASHEET_SCENARIOS.md`; power table in plan section 6; missing data and exclusions in `docs/campaign/OSF_PREREGISTRATION.md`. |
| 4. Data preprocessing | Exclusions and transformations | Scenario exclusions (HRM-R01, HRM-R09) in every config; no preprocessing (datasheet). |
| 5. Modeling | Models used, how they were chosen and tuned, and baselines | Model choice and settings in `configs/campaign/*.yaml` and the run cards. No training or tuning (not applicable). Baselines: no framework, generic guidance, and three established frameworks at matched length. |
| 6. Data leakage | Separation of development and test data | Held-out split used only in Run 8 and enforced by `HELDOUT_LEDGER.json`; reserved items for Run 6; Run 8 specified and frozen before Run 2 (`campaign/spec_freezes/`). Contamination risk: datasheet, "Uses". |
| 7. Metrics and uncertainty quantification | Metrics, uncertainty and statistical tests | `scoring.py` and `analysis_plan_v2.yaml`: suite-stratified bootstrap intervals (95% and 90%), sign-flip permutation, Holm within families, TOST equivalence, non-inferiority; judge-validation gate; second judge; blinding check; test-retest. |
| 8. Generalizability and limitations | External validity and limits | Plan sections 8 and 9; `LIMITATIONS.md`; multilingual pilot (H9); several model families and capability levels (Runs 2 to 7); each evidence pack's "can and cannot bear" section. |
