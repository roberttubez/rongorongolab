"""Synthetic undeciphered scripts made from known languages.

``encipher`` writes a syllabified text in a fake script. On top of a plain one-sign-per-syllable
substitution it can add the messiness a real script like Rongorongo probably has:

* logograms: a frequent word is sometimes written with a single sign,
* ligatures: a frequent syllable pair is sometimes fused into one sign,
* allographs: a syllable is sometimes written with a variant sign,
* damage: some signs are illegible (``GAP``).

The key records, for every fake glyph, the syllables it stands for, so decipherment engines
can be scored against the truth.
"""

from __future__ import annotations

import random
from collections import Counter
from dataclasses import asdict, dataclass

from .corpus import GAP, Corpus


@dataclass(frozen=True)
class Distortion:
    allograph_rate: float = 0.0
    n_allographs: int = 2
    ligature_rate: float = 0.0
    n_ligatures: int = 20
    logogram_rate: float = 0.0
    n_logograms: int = 30
    damage: float = 0.0

    @classmethod
    def sample(cls, rng: random.Random, p_none: float = 0.25, scale: float = 1.0) -> "Distortion":
        """Draw from the prior over script conventions used by the benchmark."""
        if rng.random() < p_none:
            return cls()
        return cls(
            allograph_rate=rng.uniform(0, 0.5 * scale),
            n_allographs=rng.choice([2, 3]),
            ligature_rate=rng.uniform(0, 0.5 * scale),
            n_ligatures=rng.randint(10, 40),
            logogram_rate=rng.uniform(0, 0.6 * scale),
            n_logograms=rng.randint(10, 50),
            damage=rng.uniform(0, 0.05 * scale),
        )

    def as_dict(self) -> dict:
        return asdict(self)


@dataclass
class Cipher:
    corpus: Corpus
    key: dict[str, tuple[str, ...]]  # glyph -> syllables it writes
    distortion: Distortion


def encipher(corpus: Corpus, rng: random.Random, distortion: Distortion = Distortion()) -> Cipher:
    d = distortion

    # 1. logograms ---------------------------------------------------------------------------
    word_counts = Counter(w for line in corpus.lines for w in line if len(w) >= 2)
    logo_words = {w for w, _ in word_counts.most_common(d.n_logograms)} if d.logogram_rate else set()
    sign_lines: list[list[str]] = []
    meaning: dict[str, tuple[str, ...]] = {}
    for line in corpus.lines:
        signs = []
        for w in line:
            if w in logo_words and rng.random() < d.logogram_rate:
                s = "w|" + ".".join(w)
                meaning[s] = w
                signs.append(s)
            else:
                for syl in w:
                    s = "s|" + syl
                    meaning[s] = (syl,)
                    signs.append(s)
        sign_lines.append(signs)

    # 2. ligatures ---------------------------------------------------------------------------
    if d.ligature_rate:
        big = Counter(
            (a, b) for l in sign_lines for a, b in zip(l, l[1:]) if a[0] == "s" and b[0] == "s"
        )
        lig_pairs = {p for p, _ in big.most_common(d.n_ligatures)}
        fused_lines = []
        for l in sign_lines:
            out, i = [], 0
            while i < len(l):
                if i + 1 < len(l) and (l[i], l[i + 1]) in lig_pairs and rng.random() < d.ligature_rate:
                    s = "g|" + l[i][2:] + "+" + l[i + 1][2:]
                    meaning[s] = meaning[l[i]] + meaning[l[i + 1]]
                    out.append(s)
                    i += 2
                else:
                    out.append(l[i])
                    i += 1
            fused_lines.append(out)
        sign_lines = fused_lines

    # 3. allographs --------------------------------------------------------------------------
    if d.allograph_rate:
        var_lines = []
        for l in sign_lines:
            out = []
            for s in l:
                if s[0] == "s" and rng.random() < d.allograph_rate:
                    v = rng.randint(1, d.n_allographs - 1)
                    sv = f"{s}#{v}"
                    meaning[sv] = meaning[s]
                    out.append(sv)
                else:
                    out.append(s)
            var_lines.append(out)
        sign_lines = var_lines

    # 4. relabel to opaque glyph ids, 5. damage -----------------------------------------------
    types = sorted({s for l in sign_lines for s in l})
    ids = list(range(1, len(types) + 1))
    rng.shuffle(ids)
    relabel = {s: f"G{i:04d}" for s, i in zip(types, ids)}
    key = {relabel[s]: meaning[s] for s in types}
    glyph_lines = []
    for l in sign_lines:
        glyph_lines.append([(GAP if rng.random() < d.damage else relabel[s],) for s in l])

    return Cipher(
        corpus=Corpus(f"cipher[{corpus.name}]", corpus.group, glyph_lines,
                      {**corpus.meta, "source_language": corpus.name}),
        key=key,
        distortion=d,
    )
