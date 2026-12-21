"""Post hoc look at doubled pairs (ABAB, as in rongo-rongo). Not a registered test.

Written after H6's catalogue showed far more ABAB on the tablets than in shuffled copies. For every
text it asks: how often is a pair of signs said twice in a row, is that more than chance, does one phrase
cause it, and is it still visible in a fake script?
"""

from __future__ import annotations

import random
from collections import Counter
from dataclasses import replace

import numpy as np

from ..cipher import Distortion, encipher
from ..corpus import Corpus
from ..corpus.genre import GENRES, load_genre
from ..corpus.languages import LANGUAGES, _raw_lines, line_words, load_language
from ..corpus.rongorongo import VERSIONS, load_corpus
from ..results import mark_latest, new_run, save
from .common import pmap
from .influence import N_TOKENS, doubled, shuffles, stretches

CUTS = ("mora", "diphthong")


def load(code: str, cut: str) -> Corpus:
    if code in VERSIONS:
        return load_corpus(code)
    if code in GENRES:
        return load_genre(code)
    if code == "jpn":
        return load_language(code)
    spec = replace(LANGUAGES[code], nucleus=cut)
    lines = [line_words(raw, spec) for raw in _raw_lines(spec)]
    return Corpus(code, spec.group, [l for l in lines if l], {})


def pair_stats(lines: list[list[str]], rng: np.random.Generator, n_null: int = 20) -> dict[str, float]:
    """ABAB per 1,000 signs; the same with every pair counted once; both relative to shuffled copies."""
    x, seg, _ = stretches(lines)
    null = shuffles(x, seg, n_null, rng)

    def counts(rows: np.ndarray) -> tuple[float, float]:
        r, i = np.nonzero(doubled(rows, seg, 2))
        # AB AB and BA BA are the same doubled pair read from another start
        a, b = rows[r, i], rows[r, i + 1]
        distinct = len(set(zip(r.tolist(), np.minimum(a, b).tolist(), np.maximum(a, b).tolist())))
        return len(r) / len(rows), distinct / len(rows)

    (c, d), (c0, d0) = counts(x[None]), counts(null)
    return {"rate": 1000 * c / len(x), "distinct": 1000 * d / len(x),
            "excess": float(np.log2((c + 0.5) / (c0 + 0.5))),
            "distinct_excess": float(np.log2((d + 0.5) / (d0 + 0.5)))}


def _job(job: dict) -> dict:
    code, cut, how = job["code"], job["cut"], job["how"]
    rng = random.Random(f"pairs:{job['seed']}:{code}:{cut}:{how}")
    nrng = np.random.default_rng(rng.getrandbits(64))
    c = load(code, cut)
    rows = []
    for _ in range(job["n"]):
        s = c.subsample(N_TOKENS, rng)
        if how == "fake script":
            s = encipher(s, rng, Distortion.sample(rng, p_none=0.0)).corpus
        lines = s.unit_lines()
        if how == "shuffled":
            x, seg, _ = stretches(lines)
            y = shuffles(x, seg, 1, nrng)[0]
            lines = [y[seg == g].astype(str).tolist() for g in np.unique(seg)]
        rows.append(pair_stats(lines, nrng))
    lines = c.unit_lines()
    x, seg, place = stretches(lines)
    found = Counter()
    for i in np.flatnonzero(doubled(x[None], seg, 2)[0]):
        li, k = place[i]
        found["-".join(lines[li][k:k + 2])] += 1
    return {**{k: job[k] for k in ("code", "cut", "how")}, "group": c.group, "n_units": len(x),
            "count": sum(found.values()), "distinct_pairs": len(found), "top": found.most_common(8),
            **{m: [float(np.median(v)), *map(float, np.percentile(v, [2.5, 97.5]))]
               for m in rows[0] for v in [[r[m] for r in rows]]}}


def run_pairs(seed: int = 0, n: int = 200) -> str:
    cfg = dict(seed=seed, n=n, n_tokens=N_TOKENS, post_hoc=True)
    run = new_run("pairs", cfg)
    known = [(c, cut) for c in LANGUAGES for cut in CUTS if not (c == "jpn" and cut == "diphthong")]
    known += [(c, "own") for c in GENRES]
    jobs = [(c, cut, how) for c, cut in known for how in ("plain", "fake script")]
    jobs += [(v, "signs", how) for v in VERSIONS for how in ("plain", "shuffled")]
    rows = pmap(_job, [dict(seed=seed, n=n, code=c, cut=cut, how=how) for c, cut, how in jobs])
    save(run, "pairs.json", rows)
    save(run, "report.md", report(rows, cfg))
    mark_latest(run, "pairs")
    return str(run)


def report(rows: list[dict], cfg: dict) -> str:
    def f(v):
        return f"{v[0]:.1f} [{v[1]:.1f}, {v[2]:.1f}]"
    md = ["# Doubled pairs (ABAB): a post hoc look", "",
          f"**Not a registered test.** Seed {cfg['seed']}, {cfg['n']} samples of {cfg['n_tokens']} units, median and "
          "95% range. Excess is log2(real / shuffled): 0 is chance, 1 is twice, 3 is eight times.", ""]
    for how in ("plain", "fake script"):
        md += [f"## {how.capitalize()}", "", "| Text | Cut | Group | ABAB per 1,000 | Excess | Excess, each pair once |",
               "|---|---|---|---|---|---|"]
        for r in rows:
            if r["how"] == how or (r["group"] == "rongorongo" and how == "plain"):
                name = r["code"] + (" SHUFFLED" if r["how"] == "shuffled" else "")
                md.append(f"| {name} | {r['cut']} | {r['group']} | {f(r['rate'])} | {f(r['excess'])} | "
                          f"{f(r['distinct_excess'])} |")
        md.append("")
    md += ["## Which pairs (whole texts)", ""]
    for r in rows:
        if r["how"] == "plain":
            md.append(f"* {r['code']} ({r['cut']}): {r['count']} doubled, {r['distinct_pairs']} different: "
                      + ", ".join(f"{b} x{n}" for b, n in r["top"]))
    return "\n".join(md + [""])
