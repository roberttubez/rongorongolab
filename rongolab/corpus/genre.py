"""Genre-matched reference texts (chants, liturgy) for the H4 repetition test.

Each text is written in a language that also has a UDHR version in ``languages.py``, so the
genre effect can be measured within a language. Every source needs its own extraction:

* ``mri_chant``: Grey (1853) *Ko nga moteatea*, archive.org OCR. Only lines whose every word is a
  well-formed Māori word (open syllables, Māori letters) are kept, which drops the English preface,
  notes and most OCR garbage.
* ``haw_chant``: Emerson (1909) *Unwritten Literature of Hawaii*, Project Gutenberg. The book
  prints each mele in Hawaiian and then in English; only lines whose every word is a well-formed
  Hawaiian word are kept.
* ``quz_ritual``: Quechua texts of the 1607 *Rituale seu Manuale Peruanum* (Oré database,
  Leiden Puquina Working Group 2009), extracted from the PDFs (see data/SOURCES.md). Only the first
  ("as in the Oré") representation of each text is used: the chunked second copy would duplicate it.
  Spanish and Latin rubrics are dropped, and the colonial spelling is normalised (``ore_normalise``).
* ``fin_chant``: Lönnrot's *Kalevala* (1849), Project Gutenberg.

``rap`` (the rongopy Rapa Nui chants) is loaded by ``languages.load_language``.

Lines: a corpus line is a maximal run of kept text lines. Blank lines do not end it (OCR and the
editions space verses inconsistently); a dropped line (heading, page header, translation, rubric)
does. Lines are therefore stanzas, songs or paragraphs, like the UDHR paragraphs.

H4 registered blank lines as line ends, and Codex's review found that this module ignores them and
that two kinds of slips remain in the Quechua. The defaults keep the text the H4 runs used;
``blank_breaks`` and ``fix_cleaning`` give the corrected versions that H4b compares with it.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from functools import lru_cache

from ..paths import EMERSON, GREY, KALEVALA, ORE
from . import Corpus
from .languages import LANGUAGES, _strip_marks, line_words


@dataclass(frozen=True)
class GenreSpec:
    code: str
    base: str  # language code in LANGUAGES (UDHR counterpart)
    name: str
    genre: str


GENRES: dict[str, GenreSpec] = {
    s.code: s
    for s in [
        GenreSpec("mri_chant", "mri", "Māori chants (Grey 1853)", "chant"),
        GenreSpec("haw_chant", "haw", "Hawaiian mele (Emerson 1909)", "chant"),
        GenreSpec("quz_ritual", "quz", "Quechua liturgy (Rituale 1607, Oré database)", "liturgy"),
        GenreSpec("fin_chant", "fin", "Finnish Kalevala (1849)", "chant"),
    ]
}

# UDHR language paired with each genre-matched text; rap has no UDHR counterpart.
PAIRS = {"mri_chant": "mri", "haw_chant": "haw", "quz_ritual": "quz", "fin_chant": "fin"}


def _runs(items: list[str | None], blank_breaks: bool = False) -> list[str]:
    """Join kept lines into corpus lines; ``None`` marks a dropped line (ends a run), ``""`` a
    blank line (ignored, unless ``blank_breaks``)."""
    out, cur = [], []
    for it in items:
        if it is None or (blank_breaks and not it.strip()):
            if cur:
                out.append(" ".join(cur))
            cur = []
        elif it.strip():
            cur.append(it.strip())
    if cur:
        out.append(" ".join(cur))
    return out


def _gutenberg_body(text: str) -> list[str]:
    lines = text.splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith("*** START OF"))
    end = next(i for i, l in enumerate(lines) if l.startswith("*** END OF"))
    return lines[start + 1:end]


# ------------------------------------------------------------------------------------------
# Māori (Grey 1853)
# ------------------------------------------------------------------------------------------

_MRI_WORD = re.compile(r"^(?:(?:ng|wh|[hkmnprtw])?[aeiou])+$")
_HAW_WORD = re.compile(r"^(?:[hklmnpw']?[aeiou])+$")  # ' is the glottal stop (ʻokina)


def _is_polynesian_line(line: str, word_re: re.Pattern, keep_apostrophe: bool) -> bool:
    """True if the line has at least two words and every word is a well-formed word of a
    language with open (C)V syllables. English, notes and most OCR noise fail this test."""
    if re.search(r"\d", line):
        return False
    letters = [c for c in line if c.isalpha()]
    if not letters or all(c.isupper() for c in letters):  # headings
        return False
    text = _strip_marks(line.lower(), ("macron", "acute", "grave", "circumflex", "diaeresis"))
    text = re.sub(r"[’‘ʻʼ`´']", "'" if keep_apostrophe else "", text)
    words = re.findall(r"[^\W\d_]+(?:'[^\W\d_]+)*|'[^\W\d_]+", text)
    return len(words) >= 2 and all(word_re.match(w) for w in words)


# Grey prints verse as short lines and his prose notes as full justified lines (65-80 characters
# in the OCR); the line-length histogram is bimodal with a gap around 55-60.
GREY_VERSE_MAX = 55


def grey_lines(text: str, blank_breaks: bool = False) -> list[str]:
    items: list[str | None] = []
    for line in text.splitlines():
        if not line.strip():
            items.append("")
            continue
        # OCR reads the Māori vocative/particles "O" and "I" as digits when they stand alone
        digits = re.findall(r"\d+", line)
        if digits and all(d in ("0", "1") for d in digits):
            line = re.sub(r"(?<!\S)0(?!\S)", "O", line)
            line = re.sub(r"(?<!\S)1(?!\S)", "I", line)
        verse = len(line.strip()) <= GREY_VERSE_MAX  # longer lines are the prose notes
        items.append(line if verse and _is_polynesian_line(line, _MRI_WORD, keep_apostrophe=False)
                     else None)
    return _runs(items, blank_breaks)


# ------------------------------------------------------------------------------------------
# Hawaiian (Emerson 1909)
# ------------------------------------------------------------------------------------------

def emerson_lines(text: str, blank_breaks: bool = False) -> list[str]:
    items: list[str | None] = []
    for line in _gutenberg_body(text):
        line = re.sub(r"\[Page \d+\]|\[\d+\]|\[[A-Z]\]", " ", line)
        line = re.sub(r"^\s*\d+\s+", " ", line)  # verse numbers
        if not line.strip():
            items.append("")
            continue
        if re.match(r"^\s*_.*_\W*$", line):  # italic titles of the mele
            items.append(None)
            continue
        items.append(line if _is_polynesian_line(line, _HAW_WORD, keep_apostrophe=True) else None)
    return _runs(items, blank_breaks)


# ------------------------------------------------------------------------------------------
# Finnish (Kalevala 1849)
# ------------------------------------------------------------------------------------------

def kalevala_lines(text: str, blank_breaks: bool = False) -> list[str]:
    body = _gutenberg_body(text)
    first = next(i for i, l in enumerate(body) if re.match(r"^\s*Ensimmäinen runo\s*$", l))
    items: list[str | None] = []
    for line in body[first:]:
        if not line.strip():
            items.append("")
        elif re.match(r"^\s*\S+ runo\s*$", line) or re.search(r"\d", line):
            items.append(None)
        else:
            items.append(line)
    return _runs(items, blank_breaks)


# ------------------------------------------------------------------------------------------
# Quechua (Oré database, Rituale 1607)
# ------------------------------------------------------------------------------------------

_CHUNK_LABEL = re.compile(r"^\s*[0-9A-Z]{1,4}Q\d+[a-z]?\s*\.")
_SPANISH_LATIN = {
    # Spanish function words (none is a Quechua word in the Oré spelling)
    "el", "la", "los", "las", "lo", "le", "les", "de", "del", "al", "que", "se", "en", "por",
    "para", "con", "su", "sus", "un", "una", "es", "son", "como", "quando", "cuando", "o", "si",
    "no", "otro", "otros", "este", "esta", "esto", "ha", "han", "diga", "dize", "dizen",
    "hazer", "el", "aqui", "assi", "mas", "muy", "despues", "antes", "tambien", "qual",
    # Latin
    "et", "in", "non", "est", "ad", "cum", "per", "qui", "quae", "quod", "sum", "ego", "te",
    "domine", "deus", "dominus", "nobis", "tibi", "sicut", "ut",
}
_NASAL = {"ã": "an", "ẽ": "en", "ĩ": "in", "õ": "on", "ũ": "un"}


def ore_normalise(word: str) -> str:
    """Colonial (1607) Quechua spelling -> the modern spelling the UDHR text uses, by simple
    rules: ſ ç z -> s, v -> w before a vowel and u elsewhere, hu/gu + vowel -> w, qu + e/i -> k, cc -> q, c + e/i -> s,
    other c -> k (ch kept), j -> y, x -> sh, nasal tilde -> vowel + n."""
    w = word.lower().replace("ſ", "s")
    for k, v in _NASAL.items():
        w = w.replace(k, v)
    w = _strip_marks(w, ("acute", "grave", "circumflex", "diaeresis"))
    w = w.replace("ç", "s").replace("z", "s").replace("j", "y").replace("x", "sh")
    w = re.sub(r"v(?=[aeio])", "w", w).replace("v", "u")  # villa -> willa, vnu -> unu
    w = re.sub(r"(?<!c)[hg]u(?=[aeio])", "w", w)
    w = re.sub(r"qu(?=[ei])", "k", w)
    w = w.replace("ch", "\x01").replace("cc", "q")
    w = re.sub(r"c(?=[ei])", "s", w).replace("c", "k")
    return w.replace("\x01", "ch")


_LANGUAGE_HEADING = re.compile(r"^\W*(?:en la lengua\s+(?:general\s+)?)?quichhua\W*$", re.IGNORECASE)
_LETTER = r"[^\W\d_]"
_INTERRUPTION = re.compile(
    rf"(?<={_LETTER})(?:"
    r"\(\s*\d+\s*\)"  # page marker: quiſpi(249)chiſſunqui
    r"|-(?:\s*\(\s*\d+\s*\)\s*|\s*\n\s*)?"  # hyphen, also at a page or line end
    r"|\?"  # letter the PDF font could not decode: ſ?yacuy
    rf")(?={_LETTER})")
_JOIN = "\x02"  # holds the place of an interruption until the Spanish filter has counted the words


def ore_lines(texts: list[str], blank_breaks: bool = False, fix_cleaning: bool = False) -> list[str]:
    """``texts``: the extracted Quechua texts, one string per Oré text. ``fix_cleaning`` keeps
    words whole that a page marker, a hyphen or an unreadable letter interrupts (the letter is left
    out, not guessed), and drops lines that only name the language."""
    out: list[str] = []
    for text in texts:
        if fix_cleaning:
            text = _INTERRUPTION.sub(_JOIN, text)
        lines = text.splitlines()
        head = next((i for i, l in enumerate(lines) if "(Q)" in l), 0)
        items: list[str | None] = []
        for line in lines[head + 1:]:
            if _CHUNK_LABEL.match(line):
                break  # the second, chunked copy of the same text starts here
            if fix_cleaning and _LANGUAGE_HEADING.match(line):
                items.append(None)
                continue
            line = re.sub(r"\(\s*\d+\s*\)|\?", " ", line)
            line = re.sub(r"^\s*\d+\s+|(?<![\w])[PR]\s*\.", " ", line)  # numbering, P./R. labels
            if not line.strip():
                items.append("")
                continue
            words = re.findall(r"[^\W\d_]+", line.lower().replace("ſ", "s"))
            spanish = sum(w in _SPANISH_LATIN for w in words)
            if re.search(r"\d", line) or (words and spanish >= max(1, 0.2 * len(words))):
                items.append(None)
            else:
                line = line.replace(_JOIN, "")
                items.append(" ".join(ore_normalise(w) for w in re.findall(r"[^\W\d_]+", line)))
        out.extend(_runs(items, blank_breaks))
    return out


# ------------------------------------------------------------------------------------------
# loading
# ------------------------------------------------------------------------------------------

@lru_cache(maxsize=None)
def genre_raw_lines(code: str, blank_breaks: bool = False, fix_cleaning: bool = False) -> tuple[str, ...]:
    if code == "mri_chant":
        lines = grey_lines((GREY / "kongamoteateamen00grey_djvu.txt").read_text(encoding="utf-8"),
                 blank_breaks)
    elif code == "haw_chant":
        lines = emerson_lines((EMERSON / "pg20299.txt").read_text(encoding="utf-8"),
                 blank_breaks)
    elif code == "fin_chant":
        lines = kalevala_lines((KALEVALA / "pg7000.txt").read_text(encoding="utf-8"),
                 blank_breaks)
    elif code == "quz_ritual":
        files = sorted((ORE / "txt").glob("text-*-Quechua_Ore.txt"))
        lines = ore_lines([f.read_text(encoding="utf-8") for f in files], blank_breaks, fix_cleaning)
    else:
        raise KeyError(code)
    return tuple(lines)


def load_genre(code: str, unit: str = "syllable", blank_breaks: bool = False,
               fix_cleaning: bool = False, nucleus: str | None = None) -> Corpus:
    """Load a genre-matched text as lines of words of units ("syllable" or "phoneme").
    ``fix_cleaning`` only affects the Quechua text. ``nucleus`` replaces the language's own way of
    cutting vowels (H5)."""
    g = GENRES[code]
    spec = LANGUAGES[g.base]
    if nucleus is not None:
        spec = replace(spec, nucleus=nucleus)
    # quotation marks enclose dialogue here, not loanwords: drop the marks, keep the words
    raws = (re.sub(r"[\"“”«»„]", " ", raw) for raw in genre_raw_lines(code, blank_breaks, fix_cleaning))
    lines = [w for w in (line_words(raw, spec, unit) for raw in raws) if w]
    return Corpus(name=code, group=spec.group, lines=lines,
                  meta={"language": g.name, "unit": unit, "source": code, "base": g.base,
                        "genre": g.genre})
