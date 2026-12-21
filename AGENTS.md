# Rongorongo Lab: rules for every agent

This file is read by Codex (`AGENTS.md`) and imported by Claude Code (`CLAUDE.md`).
Both agents work under the same rules.

## Production safeguards

**HTTP hold.** Keep Supabase `http` disabled pending a reply from Supabase
support and a fresh explicit user decision. Do not replay the old migration
or restart publication sync. A support reply alone does not authorize changes.

**One production operator.** All chats and checkouts share a single lock.
Before a production handoff, read `~/.local/state/rongorongolab/PRODUCTION.md`
and run `~/.local/state/rongorongolab/production-guard status`. If unavailable,
busy, or uncertain about any pending operation, keep production read-only.
Claim the current generation for the exact approved scope. Check ownership
before each step and keep the claim through verification. Stop on conflicting
instructions. Reconcile outstanding requests before releasing a claim.
Never work around a blocked tool via another client, shell, browser or agent.
A human handles production changes and merges. Local tests, branch work and
review can proceed independently.

## The question

> Does Rongorongo show linguistic structure that is statistically more consistent with
> Polynesian languages, South American languages, a mixture, or none of them?

We do **not** try to produce a translation. A fluent-looking "translation" is not evidence.

## Scientific rules (non-negotiable)

1. **Numbers come from code, not from a model.** An LLM may propose, critique, and interpret. Every
   quantitative claim must come from code in `rongolab/` run by the experiment runner, with its
   output saved under `results/`.
2. **No self-certification.** The agent that proposes a result never verifies it. The reviewer
   re-runs it from a clean checkout with a different seed.
3. **Validate on known scripts first.** A method may only be applied to Rongorongo after it has
   passed the synthetic-cipher benchmark (`rongolab benchmark`): known languages, enciphered
   into fake glyphs, must be identified above chance. Report the benchmark accuracy next to every
   Rongorongo result produced by that method.
4. **Always report the null.** Every score is reported against shuffled text, random mappings,
   and the negative-control languages (Finnish, Basque, Turkish, Japanese). If a control language
   scores as well as the favoured hypothesis, the result is a null result. Say so.
5. **Penalise flexibility.** A model with more free parameters (hybrid, homophonic, logographic)
   must beat a simpler model by more than its extra freedom buys on shuffled text.
6. **Three transcriptions.** Run every Rongorongo experiment on `raw`, `clean` and `simple`.
   A result that holds for only one transcription is reported as transcription-dependent.
7. **No leakage.** Parallel texts (H/P/Q, G/K) never appear on both sides of a train/test split.
   Hold out whole tablets, not lines.
8. **Uncertainty always.** Bootstrap or permutation intervals for every comparison. Fix and record
   seeds. Never report a single run.
9. **Negative results are results.** Write them up in `research/findings/` the same way as
   positive ones.
10. **Known confounds** (see `data/SOURCES.md`): genre (Rapa Nui = chants, others = UDHR),
    modern translated text, small corpora. Name the relevant ones in every finding.

## Claude vs Codex: the duel

Claude and Codex work **against each other**. Each research cycle is a duel by default
(`rongo-orchestrator cycle "topic"`). One agent makes a claim and the other tries to break it.
The sides swap every cycle: Claude claims in odd cycles, Codex in even ones.

1. **claim** (claimant): one claim the existing `results/` support, with exact numbers,
   intervals, the run directory, the method's benchmark accuracy and a kill criterion.
2. **attack** (attacker): break it with your own code in your own worktree: an independent
   re-implementation, a bug, leakage, a confound, a control language that does as well, a seed
   or transcription where it fails. You must name an experiment; an attack without one does not count.
3. **run** (Python): the attacker's experiment, in the attacker's worktree.
4. **defend** (claimant): concede if the kill criterion was met, otherwise rebut with numbers
   from `results/`. The kill criterion cannot be moved after the claim.
5. **verify** (attacker): verdict `survived` or `broken`.
6. **record**: `survived` scores a point for the claimant. `broken` with a concession scores
   for the attacker. `broken` without a concession is **disputed** and a human decides.
   `rongo-orchestrator scoreboard` shows the points.

Rules of engagement: attack the claim, not the agent. Never edit the opponent's branch. Never
report a number you did not get from a run. Conceding a broken claim is the honest move, and the
lab rewards it: it keeps the duel from going to a human.

## Where things go

| Path | Content |
|---|---|
| `rongolab/` | Research code. Pure, deterministic, seeded. No network access at run time. |
| `rongolab/experiments/` | One module per experiment family; each writes JSON + Markdown to `results/<run-id>/`. |
| `research/hypotheses/` | One Markdown file per hypothesis: claim, prediction, test, kill criterion. |
| `research/findings/` | Verified results only, each linking to its `results/<run-id>/` and reviewer. |
| `data/raw/` | Downloaded sources, never edited. `data/processed/` is generated. |
| `orchestrator/` | Task queue, budgets, Claude/Codex workers. Agents do not edit it unless the task says so. |
| `tests/` | `pytest`. Every new metric or engine needs a test on synthetic data with a known answer. |

## Engineering rules

* Python ≥ 3.12, numpy/scipy only unless a task explicitly approves a dependency.
* Run `pytest -q` before reporting a task done. Do not commit if tests fail.
* Work only inside your own git worktree and branch (`agent/claude` or `agent/codex`).
  Never push to `main`, never force-push, never rewrite history.
* No network access from experiments. No secrets in code, logs or results.
* Commit messages: `<area>: <what changed>` and the task id, e.g. `stats: add Zipf slope (task 42)`.

## How to report a task

End every task with a JSON block the orchestrator can parse:

```json
{"status": "done|failed|needs_review", "summary": "...", "files_changed": ["..."],
 "result_paths": ["results/..."], "follow_up_tasks": [{"title": "...", "assigned_to": "codex|claude", "kind": "implement|review|propose|interpret"}]}
```

Step-specific fields:

* `implement` must add `"experiment": {"command": "benchmark|structural|decipher|...", "args": ["--seed", "1"]}`
  naming exactly what the experiment runner should execute (whitelisted `rongolab` subcommands only).
* `verify` must add `"verdict": "confirm|revise|reject"` (in a duel: `"survived|broken"`).
* `attack` (duel) must add `"experiment"` exactly like `implement`.
* `defend` (duel) must add `"concede": true|false`.

Suggested `follow_up_tasks` are queued **for human approval**; they never run on their own.
Agents never merge into `main`: a human reviews the agent branches and merges.
