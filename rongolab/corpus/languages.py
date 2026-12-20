"""Comparison-language corpora: cleaning, phoneme tokenisation and syllabification.

Syllabification is deliberately simple and uniform across languages:

* Polynesian languages are segmented into morae: every vowel is its own unit, with at most one
  preceding consonant (CV / V). That is the standard assumption for a Polynesian syllabary.
* Other languages: one nucleus per vowel (or a long vowel / falling diphthong), one consonant of
  onset, remaining consonants go to the previous coda (CVC languages keep their closed syllables).
* Japanese is segmented into kana morae after romanising kanji with pykakasi.

All units are lower-case strings. Line structure follows the source (UDHR paragraphs, chant
verses).
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from functools import lru_cache

from ..paths import RONGOPY, UDHR
from . import Corpus

COMBINING = {
    "macron": "\u0304",
    "acute": "\u0301",
    "grave": "\u0300",
    "diaeresis": "\u0308",
    "tilde": "\u0303",
    "circumflex": "\u0302",
}
APOSTROPHES = "'’‘ʻʼ`´"


@dataclass(frozen=True)
class LangSpec:
    code: str
    name: str
    group: str  # polynesian | south_american | control
    source: str  # "udhr" | "rongopy_chants"
    vowels: str = "aeiou"
    digraphs: tuple[str, ...] = ()
    nucleus: str = "mora"  # "mora" (every vowel separate) | "diphthong"
    glides: str = "iu"  # second element of a falling diphthong in "diphthong" mode
    strip: tuple[str, ...] = ("macron", "acute", "grave", "circumflex")
    apostrophe_is_consonant: bool = True


QUECHUA_DIGRAPHS = ("chh", "ch'", "ch", "ph", "th", "kh", "qh", "p'", "t'", "k'", "q'", "ll", "sh")

LANGUAGES: dict[str, LangSpec] = {
    s.code: s
    for s in [
        # --- Polynesian baseline -------------------------------------------------------
        LangSpec("rap", "Rapa Nui (historical chants)", "polynesian", "rongopy_chants",
                 digraphs=("ng",)),
        LangSpec("mri", "Māori", "polynesian", "udhr", digraphs=("ng", "wh")),
        LangSpec("tah", "Tahitian", "polynesian", "udhr"),
        LangSpec("haw", "Hawaiian", "polynesian", "udhr"),
        LangSpec("rar", "Rarotongan", "polynesian", "udhr", digraphs=("ng",)),
        LangSpec("smo", "Samoan", "polynesian", "udhr"),
        LangSpec("ton", "Tongan", "polynesian", "udhr", digraphs=("ng",)),
        # --- South American candidates ---------------------------------------------------
        LangSpec("quz", "Cusco Quechua", "south_american", "udhr", digraphs=QUECHUA_DIGRAPHS,
                 nucleus="diphthong"),
        LangSpec("quy", "Ayacucho Quechua", "south_american", "udhr", digraphs=QUECHUA_DIGRAPHS,
                 nucleus="diphthong"),
        LangSpec("ayr", "Aymara", "south_american", "udhr", digraphs=QUECHUA_DIGRAPHS + ("jh",),
                 nucleus="diphthong", strip=("macron", "acute", "grave", "circumflex", "diaeresis")),
        LangSpec("arn", "Mapudungun", "south_american", "udhr", vowels="aeiouv",
                 digraphs=("ch", "tr", "ng", "ll"), nucleus="diphthong"),
        LangSpec("gug", "Paraguayan Guaraní", "south_american", "udhr", vowels="aeiouy",
                 digraphs=("ch", "rr", "mb", "nd", "ng", "nt"), nucleus="diphthong",
                 strip=("macron", "acute", "grave", "circumflex", "tilde", "diaeresis")),
        # --- Negative controls ---------------------------------------------------------------
        LangSpec("fin", "Finnish", "control", "udhr", vowels="aeiouyäö",
                 digraphs=("ng",), nucleus="diphthong", glides="iuy",
                 strip=("acute", "grave", "circumflex"), apostrophe_is_consonant=False),
        LangSpec("eus", "Basque", "control", "udhr", digraphs=("tx", "ts", "tz", "ll", "rr", "dd"),
                 nucleus="diphthong", apostrophe_is_consonant=False),
        LangSpec("tur", "Turkish", "control", "udhr", vowels="aeıioöuü", nucleus="diphthong",
                 glides="", strip=("acute", "grave"), apostrophe_is_consonant=False),
        LangSpec("jpn", "Japanese", "control", "udhr"),
    ]
}

GROUPS = ("polynesian", "south_american", "control")


# ----------------------------------------------------------------------------------------
# text cleaning
# ----------------------------------------------------------------------------------------

def _strip_marks(text: str, marks: tuple[str, ...]) -> str:
    drop = {COMBINING[m] for m in marks}
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if ch not in drop)
    return unicodedata.normalize("NFC", text)


def clean_line(line: str, spec: LangSpec) -> list[str]:
    """Return the words of a line, lower-cased, with loans in quotes/brackets removed."""
    line = re.sub(r"\[[^\]]*\]|\([^)]*\)|\"[^\"]*\"|«[^»]*»|“[^”]*”", " ", line)
    line = line.lower()
    for a in APOSTROPHES:
        line = line.replace(a, "'")
    line = _strip_marks(line, spec.strip)
    if not spec.apostrophe_is_consonant:
        line = line.replace("'", " ")
    words = re.findall(r"[^\W\d_]+(?:'[^\W\d_]*)*|'[^\W\d_]+", line)
    return [w.strip() for w in words if w.strip("'")]


def tokenize(word: str, spec: LangSpec) -> list[str]:
    """Greedy longest-match phoneme tokenisation using the language's digraphs."""
    digraphs = sorted(spec.digraphs, key=len, reverse=True)
    out, i = [], 0
    while i < len(word):
        for d in digraphs:
            if word.startswith(d, i):
                out.append(d)
                i += len(d)
                break
        else:
            out.append(word[i])
            i += 1
    return out


def syllabify(phonemes: list[str], spec: LangSpec) -> list[str]:
    vowels = set(spec.vowels)
    nuclei: list[tuple[int, int]] = []
    i = 0
    while i < len(phonemes):
        if phonemes[i] in vowels:
            j = i + 1
            if spec.nucleus == "diphthong" and j < len(phonemes) and phonemes[j] in vowels:
                if phonemes[j] == phonemes[i] or phonemes[j] in spec.glides:
                    j += 1
            nuclei.append((i, j))
            i = j
        else:
            i += 1
    if not nuclei:
        return []
    bounds = [0]
    for k in range(1, len(nuclei)):
        prev_end, start = nuclei[k - 1][1], nuclei[k][0]
        bounds.append(start - 1 if start - prev_end >= 1 else start)
    bounds.append(len(phonemes))
    return ["".join(phonemes[bounds[k]:bounds[k + 1]]) for k in range(len(nuclei))]


# ----------------------------------------------------------------------------------------
# Japanese
# ----------------------------------------------------------------------------------------

_SMALL = set("ゃゅょぁぃぅぇぉゎ")


@lru_cache(maxsize=1)
def _kakasi():
    import pykakasi

    return pykakasi.kakasi()


def _japanese_line(line: str, unit: str) -> list[tuple[str, ...]]:
    words = []
    for item in _kakasi().convert(line):
        if unit == "phoneme":
            roman = re.sub(r"[^a-z]", "", item["hepburn"].lower())
            if roman:
                words.append(tuple(roman))
            continue
        hira = "".join(ch for ch in item["hira"] if "\u3041" <= ch <= "\u309f" or ch == "ー")
        morae: list[str] = []
        for ch in hira:
            if ch in _SMALL and morae:
                morae[-1] += ch
            else:
                morae.append(ch)
        if morae:
            words.append(tuple(morae))
    return words


# ----------------------------------------------------------------------------------------
# loading
# ----------------------------------------------------------------------------------------

def _raw_lines(spec: LangSpec) -> list[str]:
    if spec.source == "rongopy_chants":
        text = (RONGOPY / "ga_lstm" / "language" / "corpus.txt").read_text(encoding="utf-8")
        return [l for l in text.splitlines() if l.strip()]
    text = (UDHR / f"{spec.code}.txt").read_text(encoding="utf-8")
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    return lines[1:]  # drop the title line


def line_words(raw: str, spec: LangSpec, unit: str = "syllable") -> list[tuple[str, ...]]:
    """One raw text line -> its words as tuples of units (the pipeline every language shares)."""
    words = []
    for w in clean_line(raw, spec):
        ph = tokenize(w, spec)
        units = syllabify(ph, spec) if unit == "syllable" else ph
        if units:
            words.append(tuple(units))
    return words


def load_language(code: str, unit: str = "syllable") -> Corpus:
    """Load a comparison language as lines of words of units ("syllable" or "phoneme")."""
    spec = LANGUAGES[code]
    lines: list[list[tuple[str, ...]]] = []
    for raw in _raw_lines(spec):
        words = _japanese_line(raw, unit) if code == "jpn" else line_words(raw, spec, unit)
        if words:
            lines.append(words)
    return Corpus(name=code, group=spec.group, lines=lines,
                  meta={"language": spec.name, "unit": unit, "source": spec.source})


def all_codes(groups: tuple[str, ...] = GROUPS) -> list[str]:
    return [c for c, s in LANGUAGES.items() if s.group in groups]
