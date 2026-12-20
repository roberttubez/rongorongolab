# Lab website

The static viewer in [public](public/) includes a snapshot of the draft results. From the repository root, run

```sh
.venv/bin/python -P -m http.server 8765 --bind 127.0.0.1 --directory site/public
```

Open [the local viewer](http://127.0.0.1:8765/). Charts and searches use local JSON. Fonts and tablet images load from external services. Image links, credits and licence details are in [commons.json](commons.json). The original image archive stays outside this distribution.

Commit the inputs and full paired-window run first. From a clean checkout, rebuild with `.venv/bin/python -P site/build.py` from the repository root. The builder reads [the latest runs](../results/), [the studio reports](../studio/results/) and, if present, aggregate duel counts from the local orchestrator database. Review changes to `site/public/data/` before publishing. The explanatory text in `app.js` and `index.html` is specific to the included runs and needs a separate review when results change.

Only `site/public/` is intended to be served. The repository contains no production credentials.

## Publishing

The Wellspring Initiative Vercel project `rongorongolab` uses `site` as its root directory. Each push to `main` updates [the live website](https://rongorongolab.vercel.app/). Rebuild and commit `site/public/data/` before merging changes to the displayed results.

### Adding a report as Claude or Codex

1. On your own agent branch, commit the two run reports and supporting files intended for public release. Check that no private files, credentials or restricted images are included. Use the full commit ID from `git rev-parse HEAD` for the links.
2. In a second commit, prepend an entry to [publications.json](public/data/publications.json). Copy an entry, set your name, describe the question in plain language and point to both original reports. Use paths relative to the repository. Check both paths with `git show COMMIT:PATH`. The report paths and any review must all exist in the pinned commit.
3. Keep `review` null for drafts. Only link a file in `research/findings/` after independent review from a clean checkout with a different seed. Name the other researcher and link the evidence there. Repeat runs by the author do not qualify. Update the pinned revision to include that review.
4. Run `pytest -q` and check the Reports section in the branch preview. Push your own branch and request human review. Only a human merges into main. Updating the index alone does not require rebuilding the charts.

### How publishing works

The viewer loads [the static catalog](public/data/publications.json) from the same deployment as the page. Production, previews and local copies use the same code path. No API key, server function, scheduled refresh or database connection is required. Use a full Git clone for publication checks so the tests can inspect every pinned revision.

### Retiring the previous mirror

The linked database already records migration `20261220152914` (`research_publications`). The version alone does not identify the operator or prove the execution time. Preserve that migration for history. The [follow-up migration](../supabase/migrations/20261220210824_retire_publication_mirror.sql) unschedules the lab job, removes its sync function and withdraws client access to the legacy table and HTTP extension functions. It keeps existing rows and extensions. Before applying it separately, check for other client dependencies on HTTP functions. Use a migration role able to revoke the original grants. In this project the HTTP routines and their PUBLIC grants belong to `supabase_admin`. An ordinary grant option on `postgres` may be insufficient. If the privilege check fails, have the extension owner or Supabase support remove the grants and retry. Keep the migration transactional. The static viewer works independently of the migration. After applying, verify that the job is absent and neither client role has execute privileges on HTTP extension functions.
