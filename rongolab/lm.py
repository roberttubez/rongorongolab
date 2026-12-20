"""Smoothed bigram language model over syllables (used as the decipherment fitness)."""

from __future__ import annotations

from collections import Counter

import numpy as np

from .stats import segments

OTHER = "<other>"


class BigramLM:
    """Interpolated add-k bigram model, natural-log probabilities.

    The vocabulary is the ``vocab_size`` most frequent units plus ``<other>`` for the rest, so a
    language with a large syllable inventory (Quechua, Finnish) is not penalised for rare types.
    """

    def __init__(self, lines: list[list[str]], vocab_size: int = 120, lam: float = 0.8,
                 k: float = 0.1, name: str = ""):
        segs = segments(lines)
        counts = Counter(t for s in segs for t in s)
        self.name = name
        self.vocab = [t for t, _ in counts.most_common(vocab_size)] + [OTHER]
        index = {t: i for i, t in enumerate(self.vocab)}
        other = len(self.vocab) - 1
        V = len(self.vocab)
        uni = np.zeros(V)
        big = np.zeros((V, V))
        for s in segs:
            ids = [index.get(t, other) for t in s]
            for i in ids:
                uni[i] += 1
            for a, b in zip(ids, ids[1:]):
                big[a, b] += 1
        p_uni = (uni + k) / (uni.sum() + k * V)
        rows = big.sum(1, keepdims=True)
        p_big = np.where(rows > 0, (big + k) / (rows + k * V), p_uni[None, :])
        self.log_uni = np.log(p_uni)
        self.logp = np.log(lam * p_big + (1 - lam) * p_uni[None, :])
        self.index = index

    def __len__(self) -> int:
        return len(self.vocab)

    def encode(self, tokens: list[str]) -> list[int]:
        other = len(self.vocab) - 1
        return [self.index.get(t, other) for t in tokens]

    def bits_per_token(self, lines: list[list[str]]) -> float:
        """Cross-entropy of a plain-text corpus under the model (lower = more predictable)."""
        total, n = 0.0, 0
        for s in segments(lines):
            ids = self.encode(s)
            total += self.log_uni[ids[0]]
            for a, b in zip(ids, ids[1:]):
                total += self.logp[a, b]
            n += len(ids)
        return -total / n / np.log(2)
