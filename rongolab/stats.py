"""Test A: structural statistics of a token stream.

Every feature here is invariant to relabelling the symbols (a one-to-one substitution cipher
leaves all of them unchanged). That is the point: they can be compared between an
undeciphered script and a known language without knowing any sign values.

Lines are split at ``GAP`` tokens; n-grams never cross a gap or a line break.
"""

from __future__ import annotations

import math
from collections import Counter

import numpy as np

from .corpus import GAP, Corpus

FEATURES = [
    "h1",  # unigram entropy, bits (Miller–Madow corrected)
    "h_cond",  # conditional entropy H(X_t | X_{t-1}), bits
    "redundancy",  # 1 - h_cond / h1
    "evenness",  # h1 / log2(types)
    "log_types",  # ln(number of types)
    "hapax_frac",  # share of types seen once
    "top10_cov",  # share of tokens covered by the 10 most frequent types
    "top50_cov",
    "zipf_slope",  # slope of log f vs log rank, ranks 1..100
    "rep1",  # P(x_t == x_{t+1})   immediate reduplication
    "rep2",  # P(x_t == x_{t+2})   same sign two positions later (ABA; AAA also counts)
    "rep1_excess",  # rep1 / sum(p_i^2): reduplication relative to chance for this inventory
    "rep2_excess",
    "rep3gram",  # share of trigram tokens whose trigram recurs
    "rep5gram",  # share of 5-gram tokens whose 5-gram recurs (formulaic repetition)
]


def segments(lines: list[list[str]]) -> list[list[str]]:
    out = []
    for line in lines:
        cur: list[str] = []
        for t in line:
            if t == GAP:
                if cur:
                    out.append(cur)
                cur = []
            else:
                cur.append(t)
        if cur:
            out.append(cur)
    return out


def _entropy(counts: np.ndarray) -> float:
    n = counts.sum()
    p = counts[counts > 0] / n
    return float(-(p * np.log2(p)).sum())


def _ngram_recur(segs: list[list[str]], n: int) -> float:
    grams = Counter(tuple(s[i:i + n]) for s in segs for i in range(len(s) - n + 1))
    total = sum(grams.values())
    if total == 0:
        return 0.0
    return sum(c for c in grams.values() if c > 1) / total


def features(lines: list[list[str]]) -> dict[str, float]:
    segs = segments(lines)
    toks = [t for s in segs for t in s]
    n = len(toks)
    if n < 50:
        raise ValueError(f"too few tokens for statistics: {n}")
    uni = Counter(toks)
    counts = np.array(sorted(uni.values(), reverse=True), dtype=float)
    k = len(counts)

    h1 = _entropy(counts) + (k - 1) / (2 * n * math.log(2))  # Miller–Madow

    big = Counter((s[i], s[i + 1]) for s in segs for i in range(len(s) - 1))
    nb = sum(big.values())
    if nb:
        h_joint = _entropy(np.array(list(big.values()), dtype=float))
        left = Counter()
        for (a, _), c in big.items():
            left[a] += c
        h_left = _entropy(np.array(list(left.values()), dtype=float))
        h_cond = max(h_joint - h_left, 0.0)
    else:
        h_cond = h1

    ranks = np.arange(1, min(k, 100) + 1)
    slope = float(np.polyfit(np.log(ranks), np.log(counts[: len(ranks)]), 1)[0]) if len(ranks) > 2 else 0.0

    pairs1 = [(s[i], s[i + 1]) for s in segs for i in range(len(s) - 1)]
    pairs2 = [(s[i], s[i + 2]) for s in segs for i in range(len(s) - 2)]
    rep1 = sum(a == b for a, b in pairs1) / max(len(pairs1), 1)
    rep2 = sum(a == b for a, b in pairs2) / max(len(pairs2), 1)
    chance = float(((counts / n) ** 2).sum())  # P(two random tokens are identical)

    return {
        "h1": h1,
        "h_cond": h_cond,
        "redundancy": 1 - h_cond / h1 if h1 > 0 else 0.0,
        "evenness": h1 / math.log2(k) if k > 1 else 0.0,
        "log_types": math.log(k),
        "hapax_frac": float((counts == 1).sum() / k),
        "top10_cov": float(counts[:10].sum() / n),
        "top50_cov": float(counts[:50].sum() / n),
        "zipf_slope": slope,
        "rep1": rep1,
        "rep2": rep2,
        "rep1_excess": rep1 / chance,
        "rep2_excess": rep2 / chance,
        "rep3gram": _ngram_recur(segs, 3),
        "rep5gram": _ngram_recur(segs, 5),
    }


def feature_vector(lines: list[list[str]]) -> np.ndarray:
    f = features(lines)
    return np.array([f[name] for name in FEATURES])


def corpus_features(corpus: Corpus) -> dict[str, float]:
    return features(corpus.unit_lines())


def bootstrap_features(corpus: Corpus, n_tokens: int, n_samples: int, rng) -> np.ndarray:
    """Feature matrix (n_samples x n_features) from contiguous length-matched subsamples."""
    return np.vstack([
        feature_vector(corpus.subsample(n_tokens, rng).unit_lines()) for _ in range(n_samples)
    ])
