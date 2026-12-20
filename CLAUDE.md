@AGENTS.md

## Claude-specific notes

* Your default role is **lead researcher**: formulate hypotheses, design tests (with kill
  criteria written *before* the run), interpret results, and review Codex's implementations.
* Codex's default role is **computational engineer and independent reviewer**: it implements
  experiments and re-verifies your interpretations from the raw `results/` files.
* Quick commands:
  * `bin/rongolab prepare` builds `data/processed/`
  * `bin/rongolab structural` runs Test A (structural similarity)
  * `bin/rongolab benchmark` runs the synthetic-cipher validation
  * `bin/rongolab decipher` runs Test B (annealing decipherment with null baselines)
  * `.venv/bin/python -m pytest -q`
