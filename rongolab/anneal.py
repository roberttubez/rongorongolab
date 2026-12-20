"""Test B: search for a glyph -> syllable mapping by simulated annealing.

Model: each glyph writes one syllable; several glyphs may write the same syllable (homophony,
allographs). The score of a mapping ``m`` is the log-likelihood of the glyph text under

    P(glyphs) = P_LM(m(g_1) ... m(g_n)) * prod_t P(g_t | m(g_t))

with the channel P(g | s) estimated by maximum likelihood (= n_g / N_s). The channel term makes
homophony cost something, so the search cannot collapse every glyph onto one syllable.

Only the ``top_k`` most frequent glyphs are mapped; any other glyph breaks the sequence, like a
gap. Scores are reported in bits per mapped bigram.

**A single score means nothing.** Any text, even shuffled, can be fitted to any language to
some degree. ``decipher_gain`` reports the score of the real text minus the score of the same
text shuffled within lines (same glyph frequencies, no sequential structure), both optimised
the same way. Only that gain is compared across languages, and only after the synthetic-cipher
benchmark shows the gain identifies known languages.
"""

from __future__ import annotations

import math
import random
from collections import Counter
from dataclasses import dataclass

import numpy as np

from .lm import BigramLM
from .stats import segments

LN2 = math.log(2)


@dataclass
class GlyphText:
    glyphs: list[str]  # the top_k glyphs, by frequency
    C: np.ndarray  # K x K bigram counts (within segments, both glyphs mapped)
    start: np.ndarray  # K: count of mapped runs starting with this glyph
    n: np.ndarray  # K: unigram counts
    n_bigrams: int


def glyph_text(lines: list[list[str]], top_k: int = 60) -> GlyphText:
    segs = segments(lines)
    counts = Counter(t for s in segs for t in s)
    glyphs = [g for g, _ in counts.most_common(top_k)]
    idx = {g: i for i, g in enumerate(glyphs)}
    K = len(glyphs)
    C = np.zeros((K, K))
    start = np.zeros(K)
    n = np.zeros(K)
    for s in segs:
        prev = None
        for t in s:
            i = idx.get(t)
            if i is None:
                prev = None
                continue
            n[i] += 1
            if prev is None:
                start[i] += 1
            else:
                C[prev, i] += 1
            prev = i
    return GlyphText(glyphs, C, start, n, int(C.sum()))


def _xlogx(x: float) -> float:
    return x * math.log(x) if x > 0 else 0.0


def score(gt: GlyphText, lm: BigramLM, m: np.ndarray) -> float:
    """Total log-likelihood (nats) of the mapped glyph text under mapping ``m``."""
    lm_term = float((gt.C * lm.logp[np.ix_(m, m)]).sum() + gt.start @ lm.log_uni[m])
    N = np.bincount(m, weights=gt.n, minlength=len(lm))
    channel = sum(_xlogx(x) for x in gt.n) - sum(_xlogx(x) for x in N)
    return lm_term + channel


class _State:
    """Pre-computed pieces for O(K) incremental score updates."""

    def __init__(self, gt: GlyphText, lm: BigramLM, m: np.ndarray):
        self.gt, self.lm, self.m = gt, lm, m
        self.N = np.bincount(m, weights=gt.n, minlength=len(lm)).astype(float)
        self.diag = np.diag(gt.C).copy()
        self.rows = gt.C.copy()
        np.fill_diagonal(self.rows, 0.0)
        self.cols = self.rows.T.copy()  # cols[g] = C[:, g] without the diagonal

    def local(self, g: int, s: int) -> float:
        """LM terms that involve glyph g if it were mapped to syllable s."""
        logp, m = self.lm.logp, self.m
        return (self.rows[g] @ logp[s, m] + self.cols[g] @ logp[m, s] + self.diag[g] * logp[s, s]
                + self.gt.start[g] * self.lm.log_uni[s])

    def delta(self, g: int, s_new: int) -> float:
        """Exact change in ``score`` if glyph g is re-mapped to s_new."""
        s_old = int(self.m[g])
        if s_new == s_old:
            return 0.0
        ng, N = self.gt.n[g], self.N
        d_ch = -(_xlogx(N[s_old] - ng) + _xlogx(N[s_new] + ng) - _xlogx(N[s_old]) - _xlogx(N[s_new]))
        return self.local(g, s_new) - self.local(g, s_old) + d_ch

    def apply(self, g: int, s_new: int) -> None:
        s_old = int(self.m[g])
        self.m[g] = s_new
        self.N[s_old] -= self.gt.n[g]
        self.N[s_new] += self.gt.n[g]


def anneal(gt: GlyphText, lm: BigramLM, rng: np.random.Generator, n_iter: int = 30000,
           init: np.ndarray | None = None, p_swap: float = 0.3) -> tuple[np.ndarray, float]:
    """Simulated annealing over mappings. Moves: re-map one glyph, or (with ``p_swap``)
    exchange the syllables of two glyphs, which escapes the local optima where two glyphs
    hold each other's values."""
    K, V = len(gt.glyphs), len(lm)
    m = init.copy() if init is not None else rng.integers(0, V, size=K)
    st = _State(gt, lm, m)
    # temperature from the scale of typical moves
    probe = [abs(st.delta(int(rng.integers(K)), int(rng.integers(V)))) for _ in range(200)]
    t0 = max(float(np.median(probe)), 1e-3)
    t1 = t0 / 1000
    cur = score(gt, lm, m)
    best, best_m = cur, m.copy()
    gs = rng.integers(0, K, size=n_iter)
    hs = rng.integers(0, K, size=n_iter)
    ss = rng.integers(0, V, size=n_iter)
    us = rng.random(n_iter)
    swap = rng.random(n_iter) < p_swap
    for it in range(n_iter):
        temp = t0 * (t1 / t0) ** (it / n_iter)
        g = int(gs[it])
        if swap[it]:
            h = int(hs[it])
            sg, sh = int(m[g]), int(m[h])
            if sg == sh:
                continue
            d1 = st.delta(g, sh)
            st.apply(g, sh)
            delta = d1 + st.delta(h, sg)
            if delta >= 0 or us[it] < math.exp(delta / temp):
                st.apply(h, sg)
                cur += delta
                if cur > best:
                    best, best_m = cur, m.copy()
            else:
                st.apply(g, sg)  # revert
            continue
        s_new = int(ss[it])
        if s_new == int(m[g]):
            continue
        delta = st.delta(g, s_new)
        if delta >= 0 or us[it] < math.exp(delta / temp):
            st.apply(g, s_new)
            cur += delta
            if cur > best:
                best, best_m = cur, m.copy()
    return best_m, score(gt, lm, best_m)


def frequency_init(gt: GlyphText, lm: BigramLM) -> np.ndarray:
    """Map the r-th most frequent glyph to the r-th most frequent syllable."""
    order = np.argsort(-np.exp(lm.log_uni[:-1]))  # exclude <other>
    return np.array([order[i % len(order)] for i in range(len(gt.glyphs))])


def best_mapping(gt: GlyphText, lm: BigramLM, seed: int, restarts: int = 2,
                 n_iter: int = 30000) -> tuple[np.ndarray, float]:
    rng = np.random.default_rng(seed)
    best_m, best = None, -np.inf
    for r in range(restarts):
        init = frequency_init(gt, lm) if r == 0 else None
        m, sc = anneal(gt, lm, rng, n_iter=n_iter, init=init)
        if sc > best:
            best_m, best = m, sc
    return best_m, best


def shuffle_within_lines(lines: list[list[str]], rng: random.Random) -> list[list[str]]:
    """Destroy order but keep glyph frequencies, line lengths and gap positions."""
    out = []
    for s in lines:
        toks = list(s)
        rng.shuffle(toks)
        out.append(toks)
    return out


@dataclass
class GainResult:
    real_bits: float  # bits per bigram, real text
    shuffled_bits: float  # bits per bigram, shuffled text (mean over shuffles)
    gain: float  # real - shuffled
    mapping: dict[str, str]


def decipher_gain(lines: list[list[str]], lm: BigramLM, seed: int, top_k: int = 60,
                  restarts: int = 2, n_iter: int = 30000, n_shuffles: int = 1) -> GainResult:
    gt = glyph_text(lines, top_k)
    m, sc = best_mapping(gt, lm, seed, restarts, n_iter)
    real = sc / max(gt.n_bigrams, 1) / LN2
    shuf = []
    rng = random.Random(seed + 1)
    for i in range(n_shuffles):
        gts = glyph_text(shuffle_within_lines(lines, rng), top_k)
        _, ssc = best_mapping(gts, lm, seed + 100 + i, restarts, n_iter)
        shuf.append(ssc / max(gts.n_bigrams, 1) / LN2)
    shuffled = float(np.mean(shuf))
    return GainResult(real, shuffled, real - shuffled,
                      {g: lm.vocab[int(s)] for g, s in zip(gt.glyphs, m)})


def mapping_accuracy(mapping: dict[str, str], key: dict[str, tuple[str, ...]],
                     counts: Counter) -> float:
    """Token-weighted share of mapped glyphs whose syllable is correct (single-syllable signs)."""
    good = total = 0
    for g, syl in mapping.items():
        truth = key.get(g)
        if truth is None or len(truth) != 1:
            continue
        total += counts[g]
        good += counts[g] * (truth[0] == syl)
    return good / total if total else 0.0
