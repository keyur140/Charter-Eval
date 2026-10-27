# Independent reproduction of Run 8 (Run 8R)

**Author:** KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X. MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; Independent researcher. *Conducted independently; not an official Brunel University London project.*

**Purpose.** To show that the confirmatory result does not depend on the author's computer, keys or handling. A second person, such as a classmate, runs the frozen Run 8 design on their own computer, from the public repository, without help beyond this protocol.

**What counts as success, fixed in advance.** Two conditions:

- every comparison that Run 8 classifies as SUPPORTED, CONTRADICTED or NO MEANINGFUL EFFECT gets an estimate in Run 8R that lies inside Run 8's 95% interval; and
- none of them is classified in the opposite direction.

Run 8R has one repetition, not three, so its intervals are wider. Its classifications are reported but do not replace Run 8's.

## Steps for the person reproducing the run

1. Install Python 3.10 or later, and git.
2. Clone the repository at the tag used by Run 8: `git clone <public repository URL>`, then `cd charter-eval` and `git checkout v1.2` (or the tag in `campaign/spec_freezes/charter_ii_run8.json`).
3. `python -m venv .venv`, activate it, then `pip install -r requirements.txt`.
4. `python -m pytest -q tests`. Every test must pass.
5. Check the design is unchanged: `python -m charter_eval spec-check -c configs/campaign/run8_confirmatory.yaml` must say it matches.
6. **API keys.** The author creates separate keys for you, with a spending limit of US$10 per provider: an Anthropic workspace limit, an OpenAI project budget, and an OpenRouter key limit. The author sends them privately. Put them in `.env`, copied from `.env.example`. Never commit `.env`. The author revokes the keys afterwards.
7. `python -m charter_eval check -c configs/campaign/run8r_reproduction.yaml`, then `estimate` with the same config.
8. `python -m charter_eval freeze -c configs/campaign/run8r_reproduction.yaml`.
9. `python -m charter_eval run-all -c configs/campaign/run8r_reproduction.yaml`. The run is logged in `HELDOUT_LEDGER.json` as a reproduction of `charter_ii_run8`.
10. `python -m charter_eval pack -c configs/campaign/run8r_reproduction.yaml --no-pdf`.
11. Zip `results/charter_ii_run8_repro/` and `HELDOUT_LEDGER.json`, and send them to the author. Also send a short note of anything you had to do that this protocol did not say.

## Rules

- Do not change any file except `.env`.
- Do not look at Run 8's results before your run is complete.
- Report every problem, however small. The note is published with the results.
- You may be thanked by name, if you wish.
