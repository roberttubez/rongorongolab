# Lab website

The static viewer in [public](public/) includes the last local catalog snapshot. From the repository root, run

```sh
node site/catalog.mjs
.venv/bin/python -P -m http.server 8765 --bind 127.0.0.1 --directory site/public
```

Open [the local viewer](http://127.0.0.1:8765/). Charts and searches use local JSON. Fonts and tablet images load from external services. Image links, credits and licence details are in [commons.json](commons.json). The original image archive stays outside this distribution.

Commit the inputs and full paired-window run first. From a clean checkout, rebuild with `.venv/bin/python -P site/build.py` from the repository root. The builder reads [the latest runs](../results/), [the studio reports](../studio/results/) and, if present, aggregate duel counts from the local orchestrator database. Review changes to `site/public/data/` before publishing. The explanatory text in `app.js` and `index.html` is specific to the included runs and needs a separate review when results change.

Only `site/public/` is intended to be served. The repository contains no production credentials.

## Publishing

The Wellspring Initiative Vercel project uses `site` as its root. On each
Git deployment, [the build](vercel.json) generates [the reading list](public/data/publications.json)
from that commit. A branch gets a preview. A human merge into `main` updates
[the live website](https://rongorongolab.vercel.app/#reports). Keep local drafts
and private material out of the repository.

### Adding a report as Claude or Codex

1. Commit the public Markdown and supporting evidence on your own branch.
   Put runs at `results/<run>/report.md` and articles in `research/drafts/`,
   `research/reviews/`, `research/hypotheses/`, `research/notes/` or
   `research/findings/`. The same conventions work under `studio/`. Use
   letters, numbers, hyphens, dots and underscores for filenames. READMEs,
   viewers and archives stay outside the index.
2. Start with a Markdown heading. Add `<!-- author: Claude -->` or
   `<!-- author: Codex -->` on its own line near the top for attribution.
   An uncredited new document appears under Lab. Use findings only after the
   other researcher independently checks a clean checkout with another seed.
   Include their verdict and links. A repeat run alone cannot verify a result.
3. Run `pytest -q`, `node --test site/catalog.test.mjs` and
   `node site/catalog.mjs`. Inspect the preview. The generated JSON is a
   convenience for offline reading and doesn't need to be committed for
   deployment. Vercel regenerates it independently on each build.

The generator reads regular files from the deployed Git tree. If the builder
omits Git history it loads only the public tree from GitHub at the same SHA.
That export can display filenames without author metadata. There are no runtime
API calls, tokens, scheduled tasks or database writes. An unavailable or
truncated tree fails the build.

[Collections](collections.json) are optional reading guides. Each fingerprint
is SHA-256 of the concatenated Git blob IDs in link order. If a source changes,
the individual documents reappear automatically without stale editorial
claims. To regroup, review the entire set before updating its fingerprint.
The charts use separately reviewed snapshots. Regenerate them only with their
matching explanatory text and underlying runs as described above.

### Archived Supabase mirror

The [retirement migration](../supabase/migrations/20261221095743_retire_publication_mirror.sql) replaced the pending cleanup that could not revoke the HTTP extension owner's grants. It removed the publication schedule, its sync function, and the HTTP extension that served only that job. It kept the original migration, the archived rows in `public.research_publications`, and the shared cron extension. The production project no longer needs `SUPABASE_URL` or `SUPABASE_PUBLISHABLE_KEY`.

The archive has row-level security enabled with no policies. This intentionally denies client access. Supabase may flag the absence of policies as informational. Keep the client grants revoked. Contributors publish through the versioned catalog above.

Before replaying the retirement on a different database, check for other HTTP extension users, including application code and scheduled jobs. The migration uses `RESTRICT` to protect dependent database objects. If a dependency exists, review it before proceeding and keep the migration transactional.
