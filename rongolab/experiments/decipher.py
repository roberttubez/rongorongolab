"""Test B applied to Rongorongo: which language model can best explain the order of glyphs?

For every transcription and every language, the tablets are fitted by annealing a glyph ->
syllable mapping, and the fit is compared with the fit of the same glyphs shuffled. Language
models are trained on the *reference halves* only, exactly as in the benchmark, so the numbers
are directly comparable with the benchmark's.

This produces no translation, and none should be read into the mappings: they are saved only
so the reproducibility agent can check them.
"""

from __future__ import annotations

import json
import random
from collections import defaultdict

import numpy as np

from ..corpus.languages import GROUPS
from ..corpus.rongorongo import VERSIONS, load_corpus
from ..results import latest, mark_latest, new_run, save
from .common import (GROUP_LABEL, group_of, load_languages, pmap, self_bits, split_all,
                     train_lms)
from ..anneal import decipher_gain


def _job(job: dict) -> dict:
    g = decipher_gain(job["lines"], job["lm"], seed=job["seed"], top_k=job["top_k"],
                      restarts=job["restarts"], n_iter=job["n_iter"])
    return {"version": job["version"], "sub": job["sub"], "lm_lang": job["lm_lang"],
            "real": g.real_bits, "shuffled": g.shuffled_bits, "gain": g.gain,
            "mapping": g.mapping}


def run_decipher(seed: int = 0, n_tokens: int = 1500, n_sub: int = 4, top_k: int = 60,
                 restarts: int = 2, n_iter: int = 30000, n_workers: int | None = None) -> str:
    cfg = dict(seed=seed, n_tokens=n_tokens, n_sub=n_sub, top_k=top_k, restarts=restarts, n_iter=n_iter)
    run = new_run("decipher", cfg)
    rng = random.Random(seed)
    refs, tests = split_all(load_languages())
    lms = train_lms(refs)
    ceilings = {c: self_bits(lms[c], tests[c], n_tokens, top_k, rng) for c in lms}
    jobs = []
    for v in VERSIONS:
        corpus = load_corpus(v)
        for sub in range(n_sub):
            lines = corpus.subsample(n_tokens, rng).unit_lines()
            for code, lm in lms.items():
                jobs.append({"version": v, "sub": sub, "lm_lang": code, "lines": lines, "lm": lm,
                             "seed": rng.randrange(2**31), "top_k": top_k, "restarts": restarts,
                             "n_iter": n_iter})
    raw = pmap(_job, jobs, n_workers)
    cal = _calibration()
    for r in raw:
        r["deficit"] = r["real"] - ceilings[r["lm_lang"]]
        mu, sd = cal.get(r["lm_lang"], (0.0, 1.0))
        r["zgain"] = (r["gain"] - mu) / sd

    table: dict = {}
    for v in VERSIONS:
        table[v] = {}
        for stat in STATS:
            per_lang = defaultdict(list)
            for r in raw:
                if r["version"] == v:
                    per_lang[r["lm_lang"]].append(r[stat])
            langs = {l: {"mean": float(np.mean(x)), "sd": float(np.std(x))} for l, x in per_lang.items()}
            groups = {g: float(np.mean([d["mean"] for l, d in langs.items() if group_of(l) == g]))
                      for g in GROUPS}
            table[v][stat] = {"languages": langs, "groups": groups,
                              "ranking": sorted(langs, key=lambda l: -langs[l]["mean"])}
    out = {"table": table, "ceilings": ceilings, "calibration": cal, "raw": raw}
    save(run, "decipher.json", out)
    save(run, "report.md", report(out, cfg))
    mark_latest(run, "decipher")
    return str(run)


STATS = ("gain", "zgain", "deficit")


def _calibration() -> dict[str, tuple[float, float]]:
    """Per-model gain offsets measured on the benchmark's distorted ciphers (no Rongorongo data)."""
    b = latest("benchmark")
    if not b or not (b / "decipher.json").exists():
        return {}
    cal = json.loads((b / "decipher.json").read_text()).get("calibration", {}).get("distorted", {})
    return {k: tuple(v) for k, v in cal.items()}


def _benchmark_lines() -> list[str]:
    b = latest("benchmark")
    if not b or not (b / "decipher.json").exists():
        return ["> **No validated benchmark found.** Run `rongolab benchmark` first; until then "
                "these numbers have no known reliability."]
    s = json.loads((b / "decipher.json").read_text())["summary"]["distorted"]
    out = [f"> Validation (`{b.name}`, distorted scripts, chance 0.33 for groups, 0.06 for languages):"]
    for stat in STATS:
        if f"{stat}_groupmean_ok_lolo" not in s:
            continue
        lo = s[f"{stat}_groupmean_ok_lolo"]
        out.append(f"> * `{stat}`: language {s[f'{stat}_lang_ok']['mean']:.2f}, group with own language "
                   f"removed {lo['mean']:.2f} [{lo['ci95'][0]:.2f}, {lo['ci95'][1]:.2f}]")
    return out


def report(out: dict, cfg: dict) -> str:
    md = ["# Test B: annealing decipherment against each language", ""] + _benchmark_lines() + [
        "", f"{cfg['n_sub']} subsamples of {cfg['n_tokens']} glyphs per transcription; "
        f"top {cfg['top_k']} glyphs mapped; {cfg['restarts']} restarts × {cfg['n_iter']} steps.",
        "Values are bits per bigram (higher = better fit), mean over subsamples.", ""]
    for stat, expl in [("gain", "real − shuffled: how much glyph *order* the language explains"),
                       ("zgain", "gain z-scored against what that model gives unrelated texts"),
                       ("deficit", "real − genuine text: distance from a real text in that language")]:
        md += [f"## `{stat}`: {expl}", "",
               "| Transcription | Polynesian | South American | Control | Best three languages |",
               "|---|---|---|---|---|"]
        for v, t in out["table"].items():
            s = t[stat]
            best = ", ".join(f"{l} {s['languages'][l]['mean']:.3f}" for l in s["ranking"][:3])
            md.append(f"| {v} | " + " | ".join(f"{s['groups'][g]:.3f}" for g in GROUPS) + f" | {best} |")
        md.append("")
    md += ["## All languages (`zgain`, mean ± sd over subsamples)", "",
           "| Language | Group | " + " | ".join(out["table"]) + " |", "|---|---|" + "---|" * len(out["table"])]
    langs = next(iter(out["table"].values()))["gain"]["languages"]
    for l in sorted(langs, key=lambda x: (group_of(x), x)):
        cells = [f"{out['table'][v]['zgain']['languages'][l]['mean']:.2f} ± {out['table'][v]['zgain']['languages'][l]['sd']:.2f}"
                 for v in out["table"]]
        md.append(f"| {l} | {GROUP_LABEL[group_of(l)]} | " + " | ".join(cells) + " |")
    md.append("")
    return "\n".join(md)
