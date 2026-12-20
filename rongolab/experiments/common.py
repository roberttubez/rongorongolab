from __future__ import annotations

import os
import random
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from ..anneal import LN2, glyph_text, score
from ..corpus import Corpus
from ..corpus.languages import LANGUAGES, load_language
from ..lm import BigramLM

GROUP_LABEL = {"polynesian": "Polynesian", "south_american": "South American", "control": "Control"}


def load_languages(unit: str = "syllable") -> dict[str, Corpus]:
    return {code: load_language(code, unit) for code in LANGUAGES}


def split_all(langs: dict[str, Corpus]) -> tuple[dict[str, Corpus], dict[str, Corpus]]:
    refs, tests = {}, {}
    for code, c in langs.items():
        refs[code], tests[code] = c.split_halves()
    return refs, tests


def train_lms(refs: dict[str, Corpus]) -> dict[str, BigramLM]:
    return {code: BigramLM(c.unit_lines(), name=code) for code, c in refs.items()}


def self_bits(lm: BigramLM, plain: Corpus, n_tokens: int, top_k: int, rng: random.Random,
              n: int = 5) -> float:
    """Bits per bigram of *genuine* held-out text of the LM's own language, scored exactly
    like a deciphered text (top_k units, identity mapping). The ceiling a correct decipherment
    could reach."""
    vals = []
    for _ in range(n):
        lines = plain.subsample(n_tokens, rng).unit_lines()
        gt = glyph_text(lines, top_k)
        m = np.array(lm.encode(gt.glyphs))
        vals.append(score(gt, lm, m) / max(gt.n_bigrams, 1) / LN2)
    return float(np.mean(vals))


def workers() -> int:
    return max(1, min(os.cpu_count() or 1, 10) - 1)


def pmap(fn, jobs: list, n_workers: int | None = None) -> list:
    n_workers = n_workers or workers()
    if n_workers == 1:
        return [fn(j) for j in jobs]
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        return list(ex.map(fn, jobs, chunksize=max(1, len(jobs) // (n_workers * 8))))


def argmax(d: dict[str, float]) -> str:
    return max(d.items(), key=lambda kv: kv[1])[0]


def language_bootstrap_ci(per_lang: dict[str, float], n_boot: int = 2000, seed: int = 0):
    """Mean over languages with a bootstrap 95% CI that resamples *languages* (the honest unit:
    samples from one language are not independent)."""
    vals = np.array(list(per_lang.values()), dtype=float)
    rs = np.random.default_rng(seed)
    boots = rs.choice(vals, size=(n_boot, len(vals)), replace=True).mean(1)
    return float(vals.mean()), float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))


def group_of(code: str) -> str:
    return LANGUAGES[code].group


def per_language_mean(rows: list[dict], key: str, by: str = "true_lang") -> dict[str, float]:
    acc: dict[str, list] = defaultdict(list)
    for r in rows:
        acc[r[by]].append(float(r[key]))
    return {k: float(np.mean(v)) for k, v in acc.items()}
