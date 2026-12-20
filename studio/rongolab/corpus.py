"""Independent, read-only loaders. No imports from the sibling implementation."""
import csv
import hashlib
import json
import re
import unicodedata
from collections import defaultdict
from functools import lru_cache
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = next((p / "data/raw" for p in ROOT.parents if (p / "data/raw/rongopy").is_dir()),
            ROOT / "data/raw")
N = 24
VERSIONS = {"raw": "", "clean": "_clean", "simple": "_simple"}
PANELS = {
    "Polynesian": dict(mri="Māori", tah="Tahitian", rar="Rarotongan",
                       ton="Tongan", smo="Samoan", haw="Hawaiian"),
    "South American": dict(quz="Cusco Quechua", quy="Ayacucho Quechua",
                           ayr="Aymara", arn="Mapudungun", gug="Paraguayan Guaraní"),
    "Control": dict(fin="Finnish", eus="Basque", tur="Turkish", jpn="Japanese"),
}
RONGO = DATA / "rongopy/ga_lstm"
CHANT = RONGO / "language/corpus.txt"
PARALLEL = DATA / "rongopy/horley_parallels.csv"
TABLETS = {v: RONGO / f"tablets/tablets{s}.json" for v, s in VERSIONS.items()}
UDHR = {k: DATA / f"udhr/{k}.txt" for panel in PANELS.values() for k in panel}
HEADER = re.compile(r"(?:Rarangi|Paukū|Atikara|Mataupu|Kupu|Madde|Art\.) \d+|"
                    r"\d+\. (?:T'aqa|artikla\.?|atala)|[第弟]\d+条|"
                    r".* (?:ÑIQEN|KAQ|Xoy) \(\d+\)|'IRAVA .*", re.I)


def hashes():
    return {str(p.relative_to(DATA)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [*UDHR.values(), CHANT, PARALLEL, *TABLETS.values()]}


def articles(code):
    out = []
    for line in UDHR[code].read_text(encoding="utf8").splitlines():
        line = unicodedata.normalize("NFKC", line).strip()
        if HEADER.fullmatch(line) or (code == "quy" and re.fullmatch(r".* \(\d+\)", line)):
            out.append([])
        elif line.startswith("ÑAUPAQ NISQA"):
            break
        elif out and line and not line.startswith("["):
            out[-1].append(line)
    if len(out) != 30 or not all(out):
        raise ValueError(f"Check {code} article boundaries: {len(out)}")
    return [" ".join(lines) for lines in out]


@lru_cache(None)
def romanized(text):
    from pykakasi import kakasi
    return " ".join(token["hepburn"] for token in kakasi().convert(text))


def units(text, code, unit):
    if code == "jpn":
        if unit == "word":
            raise ValueError("Japanese requires a word segmenter")
        text = romanized(text)
    if code == "tur":
        text = text.replace("İ", "i").replace("I", "ı")
    text = unicodedata.normalize("NFC", text.lower())
    text = re.sub("[’‘ʻʼ`]", "'", text)
    words = re.findall(r"[^\W\d_]+(?:'[^\W\d_]+)*", text)
    if unit == "word":
        return words
    if unit == "letter":
        return list("".join(words))
    # Orthographic proxy only. Split after each written vowel, retaining final codas.
    vowels = "aeiouāēīōūáéíóúäöüıãẽĩõũỹâêîôû"
    vowels += {"gug": "y", "fin": "y", "arn": "v"}.get(code, "")
    out = []
    for word in words:
        ends = [i + 1 for i, ch in enumerate(word) if ch in vowels]
        start = 0
        for end in ends[:-1] + [len(word)]:
            out.append(word[start:end])
            start = end
    return out


def runs(seq):
    for ok, part in groupby(seq, key=lambda x: x is not None):
        if ok:
            yield list(part)


def blocks(lines):
    return [tuple(r[i:i + N]) for line in lines for r in runs(line)
            for i in range(0, len(r) - N + 1, N)]


def languages(unit):
    refs, held = {}, {}
    for k in UDHR:
        if k == "jpn" and unit == "word":
            continue
        docs = [units(s, k, unit) for s in articles(k)]
        refs[k] = blocks(docs[:18])
        held[k] = docs[18:]
    chants = blocks(units(s, "rap", unit) for s in CHANT.read_text().splitlines())
    return refs, held, chants


def glyph(token, version):
    if version != "raw":
        return token.zfill(3) if int(token) else None
    # Keep compound codes, standardize padding, break at uncertain readings.
    token = re.sub(r"(?<!\d)\d+", lambda m: m[0].zfill(3), token.strip().rstrip("*"))
    if not re.search(r"\d", token) or "000" in token or "?" in token or "(" in token or ")" in token:
        return None
    return token


def load_tablets():
    return {v: {k: {line: [glyph(x, v) for x in text.split("-")]
                    for line, text in rows.items()} for k, rows in sorted(json.loads(p.read_text()).items())}
            for v, p in TABLETS.items()}


def grams(row, n):
    for run in runs(row):
        for i in range(len(run) - n + 1):
            yield tuple(run[i:i+n])


def screen(tablets):
    # Drop whole lines in every edition when any edition has an exact cross-object match.
    keep = sorted(set(tablets["clean"]) - set("HQK"))
    removed = defaultdict(set)
    for edition in tablets.values():
        index = defaultdict(set)
        for k in keep:
            for line, row in edition[k].items():
                for key in grams(row, 8):
                    index[key].add((k, line))
        for seen in index.values():
            if len({k for k, _ in seen}) > 1:
                for k, line in seen:
                    removed[k].add(line)
    motifs = set()
    with PARALLEL.open() as source:
        for record in csv.DictReader(source):
            codes = [glyph(x, "clean") for x in re.findall(r"\d{3}", record["Sequence"].split("#")[0])]
            motifs.update(grams(codes, 6))
    for k in keep:
        for line, row in tablets["clean"][k].items():
            if any(g in motifs for g in grams(row, 6)):
                removed[k].add(line)
    return keep, {k: sorted(removed[k]) for k in keep}
