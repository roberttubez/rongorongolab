"""Synthetic-cipher validation (plan section 6).

Known languages are split into a reference half and a test half. Test halves are written in
fake scripts (plain substitution, or with random logograms / ligatures / allographs / damage)
and the engines must say which language, and which language *group*, produced them.

Two settings:

* in-set: the true language is among the references (can we identify it?).
* leave-one-language-out (LOLO): the true language is removed from the references; can we still
  assign the right group? This is the setting that matters for Rongorongo if the true language
  (e.g. an unattested South American or an older Rapa Nui) is not in our reference set.
"""

from __future__ import annotations

import random
from collections import Counter, defaultdict

import numpy as np

from ..anneal import decipher_gain, frequency_init, glyph_text, mapping_accuracy
from ..cipher import Distortion, encipher
from ..classify import build_reference, knn_votes, sample_features
from ..corpus.languages import GROUPS
from ..results import mark_latest, new_run, save
from .common import (GROUP_LABEL, argmax, group_of, language_bootstrap_ci, load_languages,
                     per_language_mean, pmap, self_bits, split_all, train_lms)

CONDITIONS = {
    "plain": lambda rng: Distortion(),
    "distorted": lambda rng: Distortion.sample(rng, p_none=0.0),
}


# ------------------------------------------------------------------------------------------
# Test A: structural classifier
# ------------------------------------------------------------------------------------------

def structural_benchmark(seed: int = 0, n_tokens: int = 1500, n_ref: int = 120,
                         n_test: int = 40, k: int = 25) -> dict:
    rng = random.Random(seed)
    refs, tests = split_all(load_languages())
    cloud = build_reference(refs, n_tokens, n_ref, rng, distort=True)
    rows = []
    for cond in CONDITIONS:
        for code, test in tests.items():
            for _ in range(n_test):
                x = sample_features(test, n_tokens, rng, distort=(cond == "distorted"), p_none=0.0)
                lv, gv, _ = knn_votes(cloud, x, k)
                _, gv_lo, _ = knn_votes(cloud, x, k, exclude={code})
                rows.append({
                    "condition": cond, "true_lang": code, "true_group": group_of(code),
                    "pred_lang": argmax(lv), "pred_group": argmax(gv),
                    "pred_group_lolo": argmax(gv_lo),
                    "lang_ok": argmax(lv) == code,
                    "group_ok": argmax(gv) == group_of(code),
                    "group_ok_lolo": argmax(gv_lo) == group_of(code),
                })
    return {"rows": rows, "summary": _summarise(rows, ["lang_ok", "group_ok", "group_ok_lolo"]),
            "config": {"seed": seed, "n_tokens": n_tokens, "n_ref": n_ref, "n_test": n_test, "k": k}}


# ------------------------------------------------------------------------------------------
# Test B: annealing decipherment
# ------------------------------------------------------------------------------------------

def _decipher_job(job: dict) -> dict:
    g = decipher_gain(job["lines"], job["lm"], seed=job["seed"], top_k=job["top_k"],
                      restarts=job["restarts"], n_iter=job["n_iter"])
    out = {k: job[k] for k in ("condition", "true_lang", "rep", "lm_lang")}
    out.update(real=g.real_bits, shuffled=g.shuffled_bits, gain=g.gain)
    if job["lm_lang"] == job["true_lang"]:
        counts = Counter(t for l in job["lines"] for t in l)
        out["map_acc"] = mapping_accuracy(g.mapping, job["key"], counts)
        gt = glyph_text(job["lines"], job["top_k"])
        f0 = frequency_init(gt, job["lm"])
        out["map_acc_freq_baseline"] = mapping_accuracy(
            {gl: job["lm"].vocab[int(s)] for gl, s in zip(gt.glyphs, f0)}, job["key"], counts)
    return out


def decipher_benchmark(seed: int = 0, n_tokens: int = 1500, n_rep: int = 2, top_k: int = 60,
                       restarts: int = 2, n_iter: int = 30000, n_workers: int | None = None) -> dict:
    rng = random.Random(seed)
    refs, tests = split_all(load_languages())
    lms = train_lms(refs)
    ceilings = {c: self_bits(lms[c], tests[c], n_tokens, top_k, rng) for c in lms}
    jobs = []
    for cond, make in CONDITIONS.items():
        for code, test in tests.items():
            for rep in range(n_rep):
                ciph = encipher(test.subsample(n_tokens, rng), rng, make(rng))
                lines = ciph.corpus.unit_lines()
                for lm_code, lm in lms.items():
                    jobs.append({"condition": cond, "true_lang": code, "rep": rep, "lm_lang": lm_code,
                                 "lines": lines, "lm": lm, "key": ciph.key,
                                 "seed": rng.randrange(2**31), "top_k": top_k,
                                 "restarts": restarts, "n_iter": n_iter})
    raw = pmap(_decipher_job, jobs, n_workers)
    cfg = {"seed": seed, "n_tokens": n_tokens, "n_rep": n_rep, "top_k": top_k,
           "restarts": restarts, "n_iter": n_iter}
    return summarise_decipher(raw, ceilings, cfg)


STATS = ("gain", "zgain", "deficit")


def calibration(raw: list[dict], condition: str = "distorted",
                exclude_text_lang: str | None = None) -> dict[str, tuple[float, float]]:
    """Per language model: mean and sd of its gain on texts from *other* languages.

    Some models give a high gain to any text (a flexible, high-entropy model fits noise well).
    z-scoring against texts the model should *not* explain removes that offset.
    ``exclude_text_lang`` additionally drops the text under test, so calibration never sees it.
    """
    vals: dict[str, list[float]] = defaultdict(list)
    for r in raw:
        if r["condition"] != condition or r["true_lang"] == r["lm_lang"]:
            continue
        if exclude_text_lang and r["true_lang"] == exclude_text_lang:
            continue
        vals[r["lm_lang"]].append(r["gain"])
    return {l: (float(np.mean(v)), float(np.std(v)) or 1.0) for l, v in vals.items()}


def summarise_decipher(raw: list[dict], ceilings: dict, cfg: dict) -> dict:
    for r in raw:
        r["deficit"] = r["real"] - ceilings[r["lm_lang"]]
    cal_cache: dict[tuple, dict] = {}
    for r in raw:
        key = (r["condition"], r["true_lang"])
        if key not in cal_cache:
            cal_cache[key] = calibration(raw, r["condition"], exclude_text_lang=r["true_lang"])
        mu, sd = cal_cache[key][r["lm_lang"]]
        r["zgain"] = (r["gain"] - mu) / sd

    # one decision per enciphered text
    by_text: dict[tuple, list[dict]] = defaultdict(list)
    for r in raw:
        by_text[(r["condition"], r["true_lang"], r["rep"])].append(r)
    rows = []
    for (cond, code, rep), rs in by_text.items():
        row = {"condition": cond, "true_lang": code, "true_group": group_of(code), "rep": rep}
        for stat in STATS:
            vals = {r["lm_lang"]: r[stat] for r in rs}
            lolo = {l: v for l, v in vals.items() if l != code}
            row[f"{stat}_pred_lang"] = argmax(vals)
            row[f"{stat}_lang_ok"] = argmax(vals) == code
            row[f"{stat}_group_ok"] = group_of(argmax(vals)) == group_of(code)
            row[f"{stat}_group_ok_lolo"] = group_of(argmax(lolo)) == group_of(code)
            gmeans = {g: np.mean([v for l, v in lolo.items() if group_of(l) == g]) for g in GROUPS}
            row[f"{stat}_groupmean_ok_lolo"] = argmax(gmeans) == group_of(code)
        own = next(r for r in rs if r["lm_lang"] == code)
        row["map_acc"] = own["map_acc"]
        row["map_acc_freq_baseline"] = own["map_acc_freq_baseline"]
        rows.append(row)
    keys = [f"{s}_{m}" for s in STATS
            for m in ("lang_ok", "group_ok", "group_ok_lolo", "groupmean_ok_lolo")]
    return {"rows": rows, "raw": raw, "ceilings": ceilings,
            "calibration": {c: calibration(raw, c) for c in CONDITIONS},
            "summary": _summarise(rows, keys + ["map_acc", "map_acc_freq_baseline"]),
            "config": cfg}


# ------------------------------------------------------------------------------------------

def _summarise(rows: list[dict], keys: list[str]) -> dict:
    out = {}
    for cond in CONDITIONS:
        rs = [r for r in rows if r["condition"] == cond]
        out[cond] = {}
        for key in keys:
            mean, lo, hi = language_bootstrap_ci(per_language_mean(rs, key))
            by_group = {g: float(np.mean([r[key] for r in rs if r["true_group"] == g])) for g in GROUPS}
            out[cond][key] = {"mean": mean, "ci95": [lo, hi], "by_group": by_group,
                              "by_language": per_language_mean(rs, key)}
    return out


CHANCE = {"lang_ok": 1 / 16, "group_ok": 1 / 3, "group_ok_lolo": 1 / 3, "groupmean_ok_lolo": 1 / 3}


def _fmt(cell: dict) -> str:
    return f"{cell['mean']:.2f} [{cell['ci95'][0]:.2f}, {cell['ci95'][1]:.2f}]"


def report(structural: dict | None, decipher: dict | None) -> str:
    md = ["# Synthetic-cipher benchmark", "",
          "Known languages, held-out halves, written in fake scripts. Accuracy is the mean over "
          "languages with a 95% bootstrap interval over languages. `plain` = one sign per "
          "syllable; `distorted` = random logograms, ligatures, allographs and damage.", ""]
    if structural:
        s = structural["summary"]
        md += ["## Test A: structural nearest-neighbour classifier", "",
               "| Measure | Chance | plain | distorted |", "|---|---|---|---|"]
        for key, label in [("lang_ok", "Language identified"), ("group_ok", "Group identified (in-set)"),
                           ("group_ok_lolo", "Group identified, own language removed (LOLO)")]:
            md.append(f"| {label} | {CHANCE[key]:.2f} | {_fmt(s['plain'][key])} | {_fmt(s['distorted'][key])} |")
        md += ["", "LOLO group accuracy by true group (distorted):", ""]
        for g, v in s["distorted"]["group_ok_lolo"]["by_group"].items():
            md.append(f"* {GROUP_LABEL[g]}: {v:.2f}")
        conf: dict[str, Counter] = defaultdict(Counter)
        for r in structural["rows"]:
            if r["condition"] == "distorted":
                conf[r["true_lang"]][r["pred_group_lolo"]] += 1
        md += ["", "Where each language goes when it is removed from the references (distorted):", "",
               "| Language | " + " | ".join(GROUP_LABEL[g] for g in GROUPS) + " |",
               "|---|" + "---|" * len(GROUPS)]
        for lang, c in conf.items():
            n = sum(c.values())
            md.append(f"| {lang} | " + " | ".join(f"{c[g] / n:.2f}" for g in GROUPS) + " |")
        md += ["", "**Read this before interpreting Test A on Rongorongo.** The features see sound "
               "*pattern*, not ancestry: an unrelated language with open CV syllables and a small "
               "inventory (Japanese) is put with the Polynesian group, and Basque with the South "
               "American group. A Polynesian vote therefore means \"structured like a CV-syllabary "
               "of a Polynesian-type language\", not \"genealogically Polynesian\".", ""]
    if decipher:
        s = decipher["summary"]
        md += ["## Test B: annealing decipherment", "",
               "`gain` = fit of the real text minus fit of the same text shuffled. "
               "`zgain` = gain z-scored against the same model's gains on other languages' texts "
               "(removes models that fit anything well). "
               "`deficit` = fit of the deciphered text minus fit of genuine text in that language.", "",
               "| Statistic | Measure | Chance | plain | distorted |", "|---|---|---|---|---|"]
        for stat in STATS:
            for key, label in [("lang_ok", "Language identified"), ("group_ok", "Group (in-set)"),
                               ("group_ok_lolo", "Group, LOLO, best language"),
                               ("groupmean_ok_lolo", "Group, LOLO, group mean")]:
                k = f"{stat}_{key}"
                md.append(f"| {stat} | {label} | {CHANCE[key]:.2f} | {_fmt(s['plain'][k])} | {_fmt(s['distorted'][k])} |")
        md += ["", "| Sign values recovered (true language model) | plain | distorted |", "|---|---|---|",
               f"| Annealing | {_fmt(s['plain']['map_acc'])} | {_fmt(s['distorted']['map_acc'])} |",
               f"| Frequency-rank baseline | {_fmt(s['plain']['map_acc_freq_baseline'])} | "
               f"{_fmt(s['distorted']['map_acc_freq_baseline'])} |", ""]
    return "\n".join(md)


def run_benchmark(engines: str = "all", seed: int = 0, quick: bool = False) -> str:
    if engines == "plain-rates":  # H5's gate has its own rules, report and run folder
        from .plain_rates import benchmark_engine
        return benchmark_engine(seed=seed, quick=quick)
    cfg = {"engines": engines, "seed": seed, "quick": quick}
    run = new_run("benchmark", cfg)
    st = dc = None
    if engines in ("all", "structural"):
        st = structural_benchmark(seed=seed, n_ref=40 if quick else 120, n_test=10 if quick else 40)
        save(run, "structural.json", st)
    if engines in ("all", "decipher"):
        dc = decipher_benchmark(seed=seed, n_rep=1 if quick else 2, n_iter=8000 if quick else 30000,
                                restarts=1 if quick else 2)
        save(run, "decipher.json", dc)
    save(run, "report.md", report(st, dc))
    if not quick:
        mark_latest(run, "benchmark")
    return str(run)
