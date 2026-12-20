"""Rongorongo corpus in three transcriptions (see data/SOURCES.md)."""

from __future__ import annotations

import json
import re

from ..paths import RONGOPY
from . import GAP, Corpus

VERSIONS = {
    "raw": "tablets.json",  # Barthel with suffixes and ligature marks
    "clean": "tablets_clean.json",  # suffixes stripped, ligatures split
    "simple": "tablets_simple.json",  # allographs merged (Horley-like)
}

ALL_TABLETS = ["A", "B", "C", "D", "E", "G", "H", "K", "N", "P", "Q", "R", "S"]
# One representative per group of parallel texts: H≈P≈Q -> P, K ⊂ G -> G.
DEFAULT_SUBSET = ["A", "B", "C", "D", "E", "G", "N", "P", "R", "S"]
PARALLEL_GROUPS = [["H", "P", "Q"], ["G", "K"]]


def _norm_raw_token(tok: str) -> str:
    tok = tok.strip().rstrip("*")
    if not tok or "?" in tok:
        return GAP
    # zero-pad every leading number in each ligature component: "380.1" -> "380.001"
    parts = re.split(r"([.:])", tok)
    out = []
    for p in parts:
        m = re.match(r"^(\d+)(.*)$", p)
        out.append(f"{int(m.group(1)):03d}{m.group(2)}" if m else p)
    norm = "".join(out)
    if norm.startswith("000"):
        return GAP
    return norm


def _norm_token(tok: str) -> str:
    tok = tok.strip()
    if not tok or "?" in tok:
        return GAP
    if tok.isdigit():
        tok = f"{int(tok):03d}"
    return GAP if tok == "000" else tok


def load_tablets(version: str = "clean") -> dict[str, dict[str, list[str]]]:
    """Return {tablet: {line_id: [glyph, ...]}} with gaps marked as ``GAP``."""
    if version not in VERSIONS:
        raise ValueError(f"unknown transcription {version!r}; choose from {list(VERSIONS)}")
    data = json.loads((RONGOPY / "ga_lstm" / "tablets" / VERSIONS[version]).read_text())
    norm = _norm_raw_token if version == "raw" else _norm_token
    return {
        tab: {line: [norm(t) for t in seq.split("-")] for line, seq in lines.items()}
        for tab, lines in data.items()
    }


def load_corpus(version: str = "clean", tablets: list[str] | None = None) -> Corpus:
    tablets = tablets or DEFAULT_SUBSET
    data = load_tablets(version)
    lines = []
    line_ids = []
    for tab in tablets:
        for line_id, glyphs in data[tab].items():
            # each glyph is its own "word": the script has no word dividers
            lines.append([(g,) for g in glyphs])
            line_ids.append(line_id)
    return Corpus(
        name=f"rongorongo_{version}",
        group="rongorongo",
        lines=lines,
        meta={"version": version, "tablets": tablets, "line_ids": line_ids},
    )


def check_no_parallel_leak(train: list[str], test: list[str]) -> None:
    """Raise if any group of parallel texts is split across train and test."""
    for group in PARALLEL_GROUPS:
        if set(group) & set(train) and set(group) & set(test):
            raise ValueError(f"parallel texts {group} appear on both sides of the split")
