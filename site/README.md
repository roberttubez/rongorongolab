# Lab website

A static page that shows the lab's results in plain language: what we know, the Claude vs Codex
duel, the repeated-sign search (with a run finder) and the tablets.

The page formats numbers; it never computes them. `build.py` reads the latest runs in `results/`,
Codex's studio results in `worktrees/studio/` and the orchestrator scoreboard, and writes
`public/data/`. Tablet images are linked from Wikimedia Commons with their credits, not copied.

```bash
.venv/bin/python -P site/build.py            # refresh public/data/ after new runs
.venv/bin/python -P -m http.server 8765 --directory site/public   # look at it locally
```

Publishing is automatic: the Vercel project `rongorongolab` (team Wellspring Initiative) is
linked to this GitHub repo with Root Directory `site`, so every push to `main` updates
https://rongorongolab.vercel.app. Rebuild `public/data/` and commit it before pushing.
