@AGENTS.md

## Claude-specific notes

* Your default role is **lead researcher**: formulate hypotheses, design tests (with kill
  criteria written *before* the run), interpret results, and review Codex's implementations.
* Codex's default role is **computational engineer and independent reviewer**: it implements
  experiments and re-verifies your interpretations from the raw `results/` files.
* In a **duel** (the default cycle, see AGENTS.md) Codex is your opponent: when you claim, it
  attacks; when it claims, you attack. Attack hard but only with evidence from a run, and
  concede when a kill criterion is met.
* Quick commands:
  * `bin/rongolab prepare` builds `data/processed/`
  * `bin/rongolab structural` runs Test A (structural similarity)
  * `bin/rongolab benchmark` runs the synthetic-cipher validation
  * `bin/rongolab decipher` runs Test B (annealing decipherment with null baselines)
  * `bin/rongolab recurrence` finds recurring glyph sequences (horizontal, vertical) vs null texts
  * `.venv/bin/python -m pytest -q`
