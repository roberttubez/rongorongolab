"""Where do the same glyph sequences recur? Horizontal, vertical and vertical-vs-horizontal.

For every transcription this lists every sequence of 2, 3, 4, ... adjacent glyphs that occurs in
two or more places, with each place, and compares the number of recurring sequences of each
length with null texts:

* horizontal (reading order): glyphs shuffled within each line, gaps kept in place;
* vertical (estimated column neighbours) and vertical-found-horizontally: the line alignment
  is randomised (each line displaced by a random fraction of its length), text kept intact.

Two corpora are summarised: all 13 tablets, and one tablet per group of known parallel texts
(H/P/Q -> P, G/K -> G), because parallel texts trivially share very long sequences.
"""

from __future__ import annotations

import json
import random

import numpy as np

from ..corpus.rongorongo import ALL_TABLETS, DEFAULT_SUBSET, PARALLEL_GROUPS, VERSIONS, load_tablets
from ..results import mark_latest, new_run, save
from .common import pmap, workers
from ..sequences import (all_ngrams, horizontal_succ, maximal, nodes_of, random_shifts,
                         repeated_ngrams, scope_of, shuffle_within_lines, tablets_of,
                         vertical_succ)

CORPORA = {"all_tablets": ALL_TABLETS, "one_per_parallel_group": DEFAULT_SUBSET}
LIST_ALL_UP_TO = 6  # longer than this, only maximal repeats are listed (counts stay complete)


def _counts(rep: dict[int, dict]) -> dict[int, dict[str, int]]:
    return {n: {"distinct": len(d), "occurrences": sum(len(v) for v in d.values())}
            for n, d in rep.items()}


def _hsets(nodes, hsucc, n_max: int = 12) -> dict[int, dict]:
    """Horizontal n-grams -> start locations, computed once (the vertical null keeps the text)."""
    return {n: {k: set(v) for k, v in all_ngrams(nodes, hsucc, n).items()}
            for n in range(2, n_max + 1)}


def _elsewhere(hstarts: set, vstarts: list) -> set:
    """Horizontal occurrences that do not start where the vertical one does.

    At a reverse-boustrophedon turn the last glyph of a line sits directly above the first
    glyph of the next, so that pair is both a vertical and a horizontal neighbour: a vertical
    sequence would "match" itself. Only matches in other places count.
    """
    return hstarts - set(vstarts)


def _cross(nodes, vsucc, hsets: dict[int, dict]) -> dict[int, int]:
    """Number of distinct vertical n-grams that also occur horizontally somewhere else."""
    out = {}
    for n in sorted(hsets):
        v = all_ngrams(nodes, vsucc, n)
        k = sum(1 for key, vst in v.items() if key in hsets[n] and _elsewhere(hsets[n][key], vst))
        if k == 0:
            break
        out[n] = k
    return out


def _summary(obs: dict[int, int], null: list[dict[int, int]]) -> list[dict]:
    rows = []
    n_top = max([*obs, *(n for d in null for n in d)], default=1)
    for n in range(2, n_top + 1):
        o = obs.get(n, 0)
        z = np.array([d.get(n, 0) for d in null], float)
        rows.append({
            "n": n, "observed": o, "null_mean": float(z.mean()),
            "null_ci95": [float(np.percentile(z, 2.5)), float(np.percentile(z, 97.5))],
            # one-sided permutation p: how often does a null text reach the observed count?
            "p": float((1 + (z >= o).sum()) / (1 + len(z))),
        })
    return rows


def _listing(rep: dict[int, dict], keep: set) -> list[dict]:
    items = []
    for n, d in sorted(rep.items()):
        for key, locs in d.items():
            is_max = key in keep
            if n > LIST_ALL_UP_TO and not is_max:
                continue
            items.append({
                "n": n, "glyphs": list(key), "count": len(locs),
                "at": [f"{lid}:{i}" for lid, i in locs],
                "tablets": tablets_of(locs), "scope": scope_of(locs, PARALLEL_GROUPS),
                "maximal": is_max,
            })
    return items


def analyse(job: tuple) -> dict:
    """One transcription x one corpus: observed recurrences, null texts, optional listing."""
    version, cname, seed, n_null = job
    all_tabs = load_tablets(version)
    tablets = {t: all_tabs[t] for t in CORPORA[cname]}
    rng = random.Random(seed)
    nodes = nodes_of(tablets)
    hs, vs = horizontal_succ(tablets), vertical_succ(tablets)
    rh, rv = repeated_ngrams(nodes, hs), repeated_ngrams(nodes, vs, merge_converging=True)
    hsets = _hsets(nodes, hs)
    cross = _cross(nodes, vs, hsets)

    null_h, null_v, null_x = [], [], []
    for _ in range(n_null):
        sh = shuffle_within_lines(tablets, rng)
        null_h.append({n: len(d) for n, d in
                       repeated_ngrams(nodes_of(sh), horizontal_succ(sh)).items()})
        vs0 = vertical_succ(tablets, random_shifts(tablets, rng))
        null_v.append({n: len(d) for n, d in repeated_ngrams(nodes, vs0, merge_converging=True).items()})
        null_x.append(_cross(nodes, vs0, hsets))

    out = {
        "version": version, "corpus": cname, "tokens": len(nodes),
        "horizontal": {"counts": _counts(rh),
                       "vs_null": _summary({n: len(d) for n, d in rh.items()}, null_h),
                       "longest": max(rh, default=0)},
        "vertical": {"counts": _counts(rv),
                     "vs_null": _summary({n: len(d) for n, d in rv.items()}, null_v),
                     "longest": max(rv, default=0)},
        "vertical_found_horizontally": {"vs_null": _summary(cross, null_x)},
    }
    if cname == "all_tablets":
        hcross = []
        for n in sorted(hsets):
            v, h = all_ngrams(nodes, vs, n), hsets[n]
            hits = [(k, v[k], sorted(_elsewhere(h[k], v[k]))) for k in v if k in h]
            hits = [x for x in hits if x[2]]
            if not hits:
                break
            hcross += [{"n": n, "glyphs": list(k), "vertical_at": [f"{a}:{i}" for a, i in va],
                        "horizontal_at": [f"{a}:{i}" for a, i in ha]} for k, va, ha in hits]
        listing = {
            "version": version,
            "lines": {lid: gl for t in ALL_TABLETS for lid, gl in all_tabs[t].items()},
            "horizontal": _listing(rh, maximal(rh)),
            "vertical": _listing(rv, maximal(rv)),
            "vertical_found_horizontally": hcross,
            "vertical_links": {f"{a}:{i}": f"{b}:{j}" for (a, i), (b, j) in vs.items()},
        }
        out["top_cross_tablet"] = sorted(
            (x for x in listing["horizontal"] if x["scope"] == "different tablets" and x["maximal"]),
            key=lambda x: (-x["n"], -x["count"]))[:25]
        out["_listing"] = listing
    return out


def run_recurrence(seed: int = 0, n_null: int = 200) -> str:
    cfg = dict(seed=seed, n_null=n_null, list_all_up_to=LIST_ALL_UP_TO,
               corpora={k: v for k, v in CORPORA.items()})
    run = new_run("recurrence", cfg)
    jobs = [(v, c, seed + 1000 * vi + ci, n_null)
            for vi, v in enumerate(VERSIONS) for ci, c in enumerate(CORPORA)]
    summary: dict = {"config": cfg, "versions": {v: {} for v in VERSIONS}}
    for res in pmap(analyse, jobs, n_workers=min(len(jobs), workers())):
        listing = res.pop("_listing", None)
        if listing is not None:
            (run / f"sequences-{res['version']}.json").write_text(
                json.dumps(listing, separators=(",", ":"), ensure_ascii=False))
        summary["versions"][res["version"]][res["corpus"]] = res
    save(run, "recurrence.json", summary)
    save(run, "report.md", report(summary))
    mark_latest(run, "recurrence")
    return str(run)


def _table(rows: list[dict], limit: int = 12) -> list[str]:
    out = ["| length | observed | null mean | null 95% | p |", "|---:|---:|---:|---|---:|"]
    for r in rows[:limit]:
        lo, hi = r["null_ci95"]
        out.append(f"| {r['n']} | {r['observed']} | {r['null_mean']:.1f} | "
                   f"[{lo:.0f}, {hi:.0f}] | {r['p']:.3f} |")
    return out


def report(s: dict) -> str:
    cfg = s["config"]
    md = ["# Recurring glyph sequences (horizontal and vertical)", "",
          f"Seed {cfg['seed']}, {cfg['n_null']} null texts per comparison. Counts are *distinct* "
          "sequences that occur in two or more places. Horizontal null: glyphs shuffled within "
          "lines. Vertical null: line alignment randomised. Vertical neighbours are estimated "
          "from proportional positions (no glyph coordinates exist), so vertical results are "
          "approximate.", "",
          "Not a language-identification method, so no synthetic-cipher benchmark applies. "
          "Known confounds: parallel texts (H/P/Q, G/K) share long passages; the Mamari "
          "calendar (C) and lists repeat by design; transcriptions differ in how they split "
          "and merge glyphs.", ""]
    for version, corp in s["versions"].items():
        md.append(f"## {version}")
        for cname, r in corp.items():
            md += ["", f"### {cname.replace('_', ' ')} ({r['tokens']} glyphs)", "",
                   f"Horizontal: longest recurring sequence {r['horizontal']['longest']} glyphs.", ""]
            md += _table(r["horizontal"]["vs_null"])
            md += ["", f"Vertical (estimated): longest {r['vertical']['longest']} glyphs.", ""]
            md += _table(r["vertical"]["vs_null"])
            md += ["", "Vertical sequences that also occur horizontally:", ""]
            md += _table(r["vertical_found_horizontally"]["vs_null"])
            if "top_cross_tablet" in r:
                md += ["", "Longest sequences shared by unrelated tablets (maximal only):", "",
                       "| length | times | tablets | glyphs |", "|---:|---:|---|---|"]
                for x in r["top_cross_tablet"][:10]:
                    md.append(f"| {x['n']} | {x['count']} | {' '.join(x['tablets'])} | "
                              f"{'-'.join(x['glyphs'])} |")
        md.append("")
    return "\n".join(md) + "\n"
