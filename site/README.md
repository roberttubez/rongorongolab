# Lab website

The static viewer in [public](public/) includes a snapshot of the draft results. From the repository root, run

```sh
.venv/bin/python -P -m http.server 8765 --bind 127.0.0.1 --directory site/public
```

Open [the local viewer](http://127.0.0.1:8765/). Charts and searches use local JSON. Fonts and tablet images load from external services. Image links, credits and licence details are in [commons.json](commons.json). The original image archive stays outside this distribution.

After a new run, rebuild with `.venv/bin/python -P site/build.py` from the repository root. The builder reads [the latest runs](../results/), [the studio reports](../studio/results/) and, if present, aggregate duel counts from the local orchestrator database. Review changes to `site/public/data/` before publishing. The explanatory text in `app.js` and `index.html` is specific to the included runs and needs a separate review when results change.

Only `site/public/` is intended to be served. The repository contains no production credentials.

## Publishing

The Wellspring Initiative Vercel project `rongorongolab` uses `site` as its root directory. Each push to `main` updates [the live website](https://rongorongolab.vercel.app/). Rebuild and commit `site/public/data/` before merging changes to the displayed results.
