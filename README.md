# Rongorongo Lab

Does the pattern of signs on the Rapa Nui tablets resemble Polynesian languages, South American languages, a mixture, or neither?

**The language comparison is inconclusive.** This project tests patterns in transcriptions. It offers no translation. The original H4 analysis was independently reviewed. The paired follow-up and remaining drafts await verification. Differences in genre, small samples and modern translated texts limit what these comparisons can tell us.

[Visit the website](https://rongorongolab.vercel.app/) · [Browse the results](results/SUMMARY.md) · [Read the hypotheses](research/hypotheses/) · [Run the viewer locally](site/README.md) · [Check data sources](data/SOURCES.md)

## What to read

| Question | Evidence |
| --- | --- |
| Can these methods recognize a known language in a synthetic script? | [Benchmark and uncertainty](results/20261220-152801-benchmark/report.md) |
| How do structural patterns and sign-to-syllable models compare? | [Structural test](results/20261220-153002-structural/report.md), [mapping test](results/20261220-153008-decipher/report.md) and [draft interpretation](research/drafts/2026-12-20-v0.1-first-results.md) |
| Which sequences recur across tablets? | [Recurrence analysis and its alignment limits](research/drafts/2026-12-20-recurring-sequences.md) |
| Could genre or the Mamari calendar explain repetition? | [Original design](research/hypotheses/H4-excess-repetition.md) and [reviewed original](research/findings/2026-12-20-H4-repetition.md) and [paired follow-up](results/20261220-221134-repetition/report.md) ([repeat](results/20261220-221142-repetition/report.md)) |
| Does a separate implementation agree? | [Studio comparisons, validation and reader differences](studio/README.md) |

Read each result alongside its benchmark, null comparisons and controls. A control language matching the candidate counts as a null result. The [lab rules](AGENTS.md) require a different reviewer to run the method from a clean checkout with fresh seeds before a draft enters [verified findings](research/findings/).

## Quick start

Use Python 3.12 or newer. These commands use [uv](https://github.com/astral-sh/uv) in a POSIX shell. From the repository root, run

```sh
uv venv --python 3.13 .venv
uv pip install --python .venv -e ".[dev]"
bin/rongolab verify-data
.venv/bin/python -m pytest -q
```

The root test run includes both the lab and studio suites. The tests use local data and simulated agent workers. The [static viewer](site/README.md) works without running a new experiment.

```sh
.venv/bin/python -P -m http.server 8765 --bind 127.0.0.1 --directory site/public
```

Open [localhost on port 8765](http://127.0.0.1:8765/). Stop the server with Ctrl+C.

## Running experiments

Start with `bin/rongolab benchmark`. A quick run (`--quick`) is useful for checking the installation. Review the full benchmark before applying an engine to the tablets. Use fixed seeds, then repeat with independent seeds. The run directories contain JSON, reports and provenance. Historical runs retain their original metadata, including missing commit IDs and uncommitted changes.

| Command | Purpose |
| --- | --- |
| `bin/rongolab prepare` | Generate the local syllabified corpora |
| `bin/rongolab benchmark` | Validate the engines on known languages disguised as synthetic scripts |
| `bin/rongolab structural` | Compare structural statistics across transcriptions |
| `bin/rongolab decipher` | Compare mapping scores against shuffled baselines |
| `bin/rongolab recurrence` | Search for repeated sequences along and between lines |
| `bin/rongolab repetition` | Test genre and calendar explanations for excess repetition |
| `bin/rongolab report` | Rebuild the benchmark, structural and mapping summary |

## Attribution and scope

See [data sources](data/SOURCES.md) for the corpus inventory, credits, limitations and terms. The [rongopy licence](data/raw/rongopy/LICENSE.md) accompanies the supplied rongopy files. The Quechua liturgical materials come from the [Oré database](https://rituale.gitlab.io/) of the Leiden Puquina Working Group. The viewer links to Wikimedia Commons with per-image credits. The local image archive is excluded.

No project-wide licence has been selected for original lab code. The source-specific notices remain with the data.

## Orchestrator

The optional scheduler uses the Claude and Codex CLIs. Running workers can consume subscription
or API budgets. Review [the configuration](configs/orchestrator.toml) and sign in to the CLIs
before starting workers. Create worktrees from a checkout where the agent branches are free.

```bash
bin/rongo-orchestrator init
bin/rongo-orchestrator worktrees      # ../rongorongo-claude and ../rongorongo-codex (needs a commit)
bin/rongo-orchestrator cycle "Is the tablets' excess reduplication a genre effect?"
bin/rongo-orchestrator run-once       # or: serve
bin/rongo-orchestrator list
bin/rongo-orchestrator budget
bin/rongo-orchestrator scoreboard
```

The default cycle is a duel. One agent makes a claim with a fixed rejection criterion.
The other designs a challenge. Python runs it, the claimant responds, and the challenger
records a verdict. A human resolves disputes. Use `cycle "topic" --mode collab` for the
cooperative workflow.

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

1. Review [the setup script](deploy/bootstrap_vps.sh) and choose the repository to deploy.
2. On the VPS: `bash deploy/bootstrap_vps.sh https://github.com/roberttubez/rongorongolab.git`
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
* The proposed Next.js dashboard. The current viewer reads the report catalog directly from the release.
