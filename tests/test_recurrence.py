"""Recurring-sequence search on tiny synthetic tablets with known answers."""

import random

from rongolab.corpus import GAP
from rongolab.sequences import (horizontal_succ, maximal, nodes_of, repeated_ngrams, scope_of,
                                shuffle_within_lines, vertical_succ)

TABLETS = {
    "X": {"Xa1": ["A", "B", "C", "D"], "Xa2": ["Z", "A", "B", "C"]},
    "Y": {"Ya1": ["A", "B", "C", "Q"]},
}


def _rep(tablets, **kw):
    return repeated_ngrams(nodes_of(tablets), horizontal_succ(tablets, **kw))


def test_horizontal_repeats_and_locations():
    rep = _rep(TABLETS)
    assert rep[3][("A", "B", "C")] == [("Xa1", 0), ("Xa2", 1), ("Ya1", 0)]
    assert ("A", "B", "C", "D") not in rep.get(4, {})
    assert max(rep) == 3


def test_reading_runs_across_line_breaks_only_when_asked():
    t = {"X": {"Xa1": ["P", "Q"], "Xa2": ["R", "S"]}, "Y": {"Ya1": ["P", "Q", "R"]}}
    assert ("P", "Q", "R") in _rep(t)[3]
    assert 3 not in _rep(t, cross_lines=False)


def test_gaps_break_sequences():
    t = {"X": {"Xa1": ["A", GAP, "B"]}, "Y": {"Ya1": ["A", "B"]}}
    assert _rep(t) == {}


def test_vertical_neighbours_follow_reverse_boustrophedon():
    t = {"X": {"Xa1": ["a", "b", "c"], "Xa2": ["x", "y", "z"], "Xa3": ["p", "q", "r"]}}
    v = vertical_succ(t)
    # line 2 is upside down, so its first glyph (in reading order) sits at the right end
    assert v[("Xa1", 0)] == ("Xa2", 2)
    assert v[("Xa1", 2)] == ("Xa2", 0)
    # line 3 is upright again: the glyph below line 2's last glyph (left end) is line 3's first
    assert v[("Xa2", 2)] == ("Xa3", 0)
    assert ("Xa3", 0) not in v  # no line below


def test_vertical_repeat_found():
    # columns a/z and a/z recur at two places on two tablets
    t = {"X": {"Xa1": ["a", "b"], "Xa2": ["y", "z"]}, "Y": {"Ya1": ["a", "c"], "Ya2": ["w", "z"]}}
    nodes = nodes_of(t)
    rep = repeated_ngrams(nodes, vertical_succ(t))
    assert rep[2][("a", "z")] == [("Xa1", 0), ("Ya1", 0)]


def test_maximal_drops_parts_with_same_count():
    rep = _rep(TABLETS)
    keep = maximal(rep)
    assert ("A", "B", "C") in keep
    assert ("A", "B") not in keep and ("B", "C") not in keep


def test_shuffle_keeps_line_contents_and_gaps():
    t = {"X": {"Xa1": ["A", GAP, "B", "C", "C"]}}
    s = shuffle_within_lines(t, random.Random(1))["X"]["Xa1"]
    assert s[1] == GAP and sorted(s) == sorted(t["X"]["Xa1"])


def test_scope_labels():
    groups = [["H", "P", "Q"], ["G", "K"]]
    assert scope_of([("Ha1", 0), ("Ha2", 3)], groups) == "same tablet"
    assert scope_of([("Hr1", 0), ("Pr2", 3)], groups) == "parallel texts"
    assert scope_of([("Hr1", 0), ("Ar2", 3)], groups) == "different tablets"


def test_shuffled_text_has_fewer_long_repeats():
    rng = random.Random(0)
    phrase = ["A", "B", "C", "D", "E"]
    lines = {f"Xa{i}": phrase + [rng.choice("FGHIJKLMNO") for _ in range(10)] for i in range(1, 9)}
    t = {"X": lines}
    obs = len(_rep(t).get(5, {}))
    shuf = len(_rep(shuffle_within_lines(t, random.Random(2))).get(5, {}))
    assert obs >= 1 and shuf < obs


def test_converging_vertical_chains_count_once():
    # two identical glyphs above a one-glyph line both point at the same glyph below
    t = {"X": {"Xa1": ["a", "a"], "Xa2": ["z"]}}
    nodes, v = nodes_of(t), vertical_succ(t)
    assert v[("Xa1", 0)] == v[("Xa1", 1)] == ("Xa2", 0)
    assert ("a", "z") in repeated_ngrams(nodes, v)[2]
    assert repeated_ngrams(nodes, v, merge_converging=True) == {}
