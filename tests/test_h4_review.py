"""Boundary and replicate checks for the independent H4 review."""
import random
from collections import Counter
from unittest.mock import Mock

import pytest

from rongolab.corpus import GAP, Corpus
from rongolab.corpus.genre import load_genre, ore_lines
from rongolab.experiments.h4_review import k1
from rongolab.experiments.repetition import (Sampler, rep_stats, shuffle_within_lines,
                                             tablet_corpus, unit_lines)
from rongolab.paths import ORE


def test_k1_pairs_by_index_before_taking_quantiles():
    def series(xs):
        return {"real": {"rep2_excess": xs}}

    pairs = {"tablets/raw/unmasked": series([2, 4, 8]),
             "ref/quz_ritual/syllable": series([1, 4, 2]),
             "ref/fin_chant/syllable": series([1, 2, 4])}
    out = k1(pairs, "raw")
    assert out["quz_ritual"] == pytest.approx([0.2625, 0.5, 0.975])
    assert out["fin_chant"] == [0.5] * 3


@pytest.mark.parametrize("version", ["raw", "clean", "simple"])
def test_exact_mask_and_gap_boundaries(version):
    full = tablet_corpus(version, "unmasked")
    masked = tablet_corpus(version, "calendar_masked")
    ids = full.meta["line_ids"]
    removed = ["Ca6", "Ca7", "Ca8", "Ca9"]
    assert [i for i in ids if i not in masked.meta["line_ids"]] == removed
    assert list(zip(masked.meta["line_ids"], masked.lines, strict=True)) == [
        (i, line) for i, line in zip(ids, full.lines, strict=True) if i not in removed]
    lines = full.unit_lines()
    for old, new in zip(lines, shuffle_within_lines(lines, random.Random(2)), strict=True):
        start = 0
        for i, token in enumerate(old + [GAP]):
            if token == GAP:
                assert Counter(old[start:i]) == Counter(new[start:i])
                if i < len(old):
                    assert new[i] == GAP
                start = i + 1


def test_wrap_and_window_boundaries_never_make_pairs():
    rng = Mock()
    rng.randrange.return_value = 2
    c = Corpus("toy", "toy", [[("a",), ("b",), ("a",)]])
    lines = unit_lines(Sampler(c).replicate(6, 2, rng))
    assert lines == [["a"], ["a", "b"], ["a"], ["a", "b"]]
    assert rep_stats(lines)["rep1"] == rep_stats(lines)["rep2"] == 0
    assert rep_stats([["a", "b", "a"]])["rep2"] == 1
    assert rep_stats([["a", "a", "a"]])["rep2"] == 1


def test_ore_sample_matches_source_and_avoids_second_copy():
    def read(n):
        return (ORE / "txt" / f"text-{n}-Quechua_Ore.txt").read_text()

    seven, eight = read("07"), read("08")
    assert "Quichhua" in seven and "huarmihuan caſaracuyta" in seven
    assert ore_lines([seven])[0].startswith("kichwa kay n karim kay n warmiwan kasarakuyta")
    assert "quiſpi(249)chiſſunqui" in eight and "8Q1." in eight
    lines = ore_lines([eight])
    assert lines == ore_lines([eight.split("8Q1.")[0]])
    assert lines[0].startswith("churi apunchik iesu christo")
    assert "kispi chissunki" in lines[0]
    assert any(line[10:12] == [("kis", "pi"), ("chis", "sun", "ki")]
               for line in load_genre("quz_ritual").lines)


def test_equal_retained_and_lost_excess():
    from rongolab.experiments.h4_review import composition_contrast

    assert composition_contrast(5, 3) == 0
    assert composition_contrast(5, 4) == 2
    assert composition_contrast(5, 2) == -2
