# Rongorongo Lab

A comparative decipherment laboratory. It asks a narrow, testable question rather than trying
to "translate" the tablets:

> Does Rongorongo show linguistic structure that is statistically more consistent with
> Polynesian languages, South American languages, a mixture, or none of them?

**Results in plain language: https://rongorongolab.vercel.app** (built from `results/` by
`site/build.py`). Claude and Codex work as opponents: each cycle one claims a result and the
other tries to break it with its own code (see `AGENTS.md`).

Version 0.1 contains:

* **Corpora**: the Rongorongo tablets in three transcriptions (raw Barthel, cleaned, simplified),
  historical Rapa Nui chants, and 15 comparison languages (6 Polynesian, 5 South American,
  4 negative controls), all syllabified the same way. See [data/SOURCES.md](data/SOURCES.md).
* **Test A, structural similarity** (`rongolab/stats.py`, `rongolab/classify.py`): 15
  symbol-independent statistics (entropy, conditional entropy, Zipf slope, reduplication relative
  to chance, formulaic n-gram repetition…), compared in a nearest-neighbour space where every
  reference language is written in hundreds of random fake scripts (with logograms, ligatures,
  allographs and damage).
* **Test B, annealing decipherment** (`rongolab/anneal.py`): searches glyph→syllable mappings
  under each language's bigram model with a homophony penalty, and compares the real tablets
  with the same glyphs shuffled. This replicates the idea of the 2026 LT4HALA genetic-algorithm
  study and extends it to South American languages and controls.
* **Synthetic-cipher benchmark** (`rongolab/experiments/benchmark.py`): before either test is
  applied to Rongorongo, it must identify known languages hidden in fake scripts, including
  when the true language is *removed* from the reference set.
* **Orchestrator** (`orchestrator/`): a deterministic Python scheduler that runs Claude Code
  (lead researcher) and Codex (engineer and independent reviewer) through an 8-step research
  cycle, with budgets, retries, usage-limit pauses, approvals and a SQLite research record.

Results so far: [results/SUMMARY.md](results/SUMMARY.md) (numbers) and
[research/findings/](research/findings/) (interpretation).

## Quick start (Mac)

```bash
uv venv --python 3.13 .venv
uv pip install --python .venv -e ".[dev]"
.venv/bin/python -m pytest -q
bin/rongolab all          # benchmark, Test A, Test B, summary (≈4 min on an M4)
```

Use `bin/rongolab` rather than `.venv/bin/rongolab`. On macOS, files inside `.venv` can get
the "hidden" flag, and Python 3.13 skips hidden `.pth` files, which breaks the editable
install. The `bin/` launchers don't depend on it.

| Command | What it does |
|---|---|
| `bin/rongolab benchmark [--quick]` | validate both engines on synthetic ciphers |
| `bin/rongolab structural` | Test A on the tablets |
| `bin/rongolab decipher` | Test B on the tablets |
| `bin/rongolab report` | write `results/SUMMARY.md` from the latest runs |
| `bin/rongolab prepare` | write syllabified corpora to `data/processed/` |
| `bin/rongolab verify-data` | check raw data against `data/raw/CHECKSUMS.sha256` |

Every run writes `results/<timestamp>-<kind>/` with `provenance.json` (git commit, data
fingerprint, seed, config), the full JSON output and a `report.md`.

## The research rules

[AGENTS.md](AGENTS.md) (read by Codex; imported by [CLAUDE.md](CLAUDE.md)) is the lab's rulebook:
numbers only from code, no self-certification, benchmark before application, always report nulls
and controls, three transcriptions, no leakage between parallel texts, uncertainty on everything.

## Orchestrator

```bash
bin/rongo-orchestrator init
bin/rongo-orchestrator worktrees      # ../rongorongo-claude and ../rongorongo-codex (needs a commit)
bin/rongo-orchestrator cycle "Is the tablets' excess reduplication a genre effect?"
bin/rongo-orchestrator run-once       # or: serve
bin/rongo-orchestrator list
bin/rongo-orchestrator budget
```

The cycle is propose (Claude) → critique (Codex) → revise (Claude) → implement (Codex) →
run (Python) → interpret (Claude) → verify (Codex) → record. Design decisions:

* **Each agent works in its own git worktree and branch** (`agent/claude`, `agent/codex`).
  Nothing is merged into `main` automatically: you review the branches.
* **Numbers come only from the experiment worker**, which runs whitelisted `rongolab`
  subcommands with argument checks.
* **Follow-up tasks proposed by agents wait for `approve`.** Agents cannot grow the queue on their own.
* **Budgets** are checked before every call (`configs/orchestrator.toml`): daily caps, a
  per-task cap passed to `claude -p --max-budget-usd`, and an automatic pause when a
  subscription usage limit is hit. Usage limits pause the worker instead of retrying in a loop,
  and nothing ever falls back to paid API usage.
* Crash recovery: tasks left `running` go back to the queue on restart. Retries use exponential backoff.

`orchestrator/state/lab.sqlite` holds tasks, cycles, hypotheses, experiments, results, agent
messages, findings, artifacts, usage and errors.

## Deploying to the VPS

The orchestrator runs on a small always-on Linux box (4 GB is plenty; the language models run
remotely). The Mac is only needed to sign in.

1. Push this repository to a private GitHub repo.
2. On the VPS: `bash deploy/bootstrap_vps.sh git@github.com:YOU/rongorongo-lab.git`
   creates a non-root `research` user, installs the agent CLIs, builds the venv, runs the tests and
   installs the systemd unit.
3. Sign in to both agents as that user (interactive, once):
   `sudo -iu research`, then `codex login --device-auth` (open the link on your Mac), then
   `claude` and `/login`.
4. `sudo systemctl enable --now rongorongo` and watch with `sudo journalctl -u rongorongo -f`.

Stop it with `sudo systemctl stop rongorongo`. Running agents get up to 30 minutes to finish
their step. Pause without stopping: `bin/rongo-orchestrator pause` (or `pause codex`).

## Not built yet

* Corpora for Mochica, Muisca and Puquina (Oré database, Manuscrito 158), genre-matched
  chant/ritual texts for every group, Marquesan and Mangarevan.
* Hybrid models (Polynesian grammar with South American vocabulary, mixed logo-syllabic)
  with an explicit complexity penalty: test C of the plan.
* Computer vision on glyph images, the API-credit research agents, the Next.js dashboard and
  Supabase sync.
