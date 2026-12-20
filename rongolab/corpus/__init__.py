"""Corpora as lines of tokens.

A ``Corpus`` is a list of lines; each line is a list of words; each word is a tuple of
unit tokens (syllables for languages, glyphs for Rongorongo, where each glyph is its own "word"
because the script has no word dividers).

Statistics are computed on the *unit stream* of each line, ignoring word boundaries, because
Rongorongo gives us no word boundaries either. Word structure is kept only so the cipher
simulator can create logograms.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

GAP = "<gap>"  # illegible / unknown token: breaks n-grams


@dataclass
class Corpus:
    name: str
    group: str  # "rongorongo" | "polynesian" | "south_american" | "control"
    lines: list[list[tuple[str, ...]]]
    meta: dict = field(default_factory=dict)

    def unit_lines(self) -> list[list[str]]:
        return [[u for w in line for u in w] for line in self.lines]

    def n_tokens(self) -> int:
        return sum(len(l) for l in self.unit_lines())

    def subsample(self, n_tokens: int, rng: random.Random) -> "Corpus":
        """Contiguous block of whole lines (wrapping around) with about ``n_tokens`` units.

        Contiguous blocks keep local structure (repetition, formulae) intact, which random
        line sampling would understate.
        """
        lines = self.lines
        lens = [sum(len(w) for w in l) for l in lines]
        total = sum(lens)
        if n_tokens >= total:
            return Corpus(self.name, self.group, list(lines), dict(self.meta))
        start = rng.randrange(len(lines))
        out, got, i = [], 0, start
        while got < n_tokens:
            line = lines[i % len(lines)]
            take = sum(len(w) for w in line)
            if got + take > n_tokens and got > 0:
                # trim last line at a word boundary
                keep, c = [], 0
                for w in line:
                    if got + c + len(w) > n_tokens:
                        break
                    keep.append(w)
                    c += len(w)
                if keep:
                    out.append(keep)
                got += c
                break
            out.append(line)
            got += take
            i += 1
        return Corpus(self.name, self.group, out, dict(self.meta))

    def split_halves(self) -> tuple["Corpus", "Corpus"]:
        """Interleaved split into reference/test halves by blocks of 5 lines (limits leakage of
        local repetition while keeping both halves representative)."""
        a, b = [], []
        for i, line in enumerate(self.lines):
            (a if (i // 5) % 2 == 0 else b).append(line)
        return (
            Corpus(self.name, self.group, a, {**self.meta, "half": "ref"}),
            Corpus(self.name, self.group, b, {**self.meta, "half": "test"}),
        )
