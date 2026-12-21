"""H6 on made-up data with known answers."""

import random

import numpy as np

from rongolab.corpus import GAP, Corpus
from rongolab.corpus.languages import load_language
from rongolab.experiments import influence as inf


def count(text: str, p: int) -> int:
    x, seg, _ = inf.stretches([[GAP if c == "?" else c for c in line] for line in text.split("/")])
    return int(inf.doubled(x[None], seg, p).sum())


def test_doubled_sequences():
    assert count("xABABy", 2) == 1 and count("xABABy", 1) == 0
    assert count("ABABAB", 2) == 1  # one chain
    assert count("ABABxCDCD", 2) == 2
    assert count("ABCABC", 3) == 1 and count("ABCABC", 2) == 0
    assert count("AAAA", 1) == 1 and count("AAAA", 2) == 0  # AA is not a new block
    assert count("ABABABAB", 4) == 0 and count("ABCDABCD", 4) == 1
    assert count("AAAAAA", 3) == 0
    assert count("ABACABAC", 4) == 1


def test_doubled_sequences_stop_at_breaks():
    assert count("AB/AB", 2) == 0
    assert count("AB?AB", 2) == 0
    assert count("A/A", 1) == 0
    assert count("ABAB/CDCD", 2) == 2


def test_doubled_matches_a_slow_count():
    rng = np.random.default_rng(1)
    x, seg = rng.integers(0, 3, 400), np.repeat(np.arange(8), 50)
    for p in range(1, 7):
        slow, prev = 0, False
        for i in range(400 - 2 * p + 1):
            b = list(x[i:i + p])
            now = (seg[i] == seg[i + 2 * p - 1] and b == list(x[i + p:i + 2 * p])
                   and not any(p % q == 0 and b == b[:q] * (p // q) for q in range(1, p)))
            slow += now and not prev
            prev = now
        assert inf.doubled(x[None], seg, p).sum() == slow


def test_shuffles_keep_each_stretch():
    x, seg = np.arange(30), np.repeat([1, 2, 5], 10)
    s = inf.shuffles(x, seg, 5, np.random.default_rng(0))
    for row in s:
        for g in (1, 2, 5):
            assert sorted(row[seg == g]) == sorted(x[seg == g])
    assert not (s == x).all()


def test_adapt_makes_open_syllables():
    assert inf.adapt(tuple("kumar"), "aeiou") == ("ku", "ma", "ra")
    assert inf.adapt(tuple("aska"), "aeiou") == ("a", "sa", "ka")
    assert inf.adapt(tuple("tzi"), "aeiou") == ("ti", "zi")
    assert inf.adapt(tuple("wai"), "aeiou") == ("wa", "i")
    assert inf.adapt(("s",), "aeiou") == ()
    for w in (w for l in inf.adapted_corpus("quz").lines for w in l):
        assert all(u[-1] in "aeiou" for u in w)


def test_mixing_reaches_the_asked_share():
    base, donor = load_language("mri"), load_language("quz")
    foreign = {("F",) + w for l in donor.lines for w in l}
    marked = Corpus("d", donor.group, [[("F",) + w for w in l] for l in donor.lines])
    for f in (0.1, 0.25, 0.5, 0.75):
        text, share = inf.mix_loans(base, marked, f, random.Random(0))
        words = [w for l in text.lines for w in l]
        assert abs(sum(w in foreign for w in words) / len(words) - f) < 0.02
        assert abs(share - f) < 0.02
        _, share = inf.mix_passages(base, donor, f, random.Random(0))
        assert f <= share < f + 0.06


def test_loans_are_consistent():
    base = Corpus("b", "polynesian", [[("a",), ("b",), ("a",), ("c",)]] * 10)
    donor = Corpus("d", "south_american", [[("X",), ("Y",), ("Z",)]])
    text, share = inf.mix_loans(base, donor, 0.5, random.Random(3))
    assert share == 0.5
    assert all(l == text.lines[0] for l in text.lines)


def test_quechuas_are_removed_together():
    assert inf.removed("mri", "quy") == {"mri", "quy", "quz"}
    assert inf.removed("mri", "ayr") == {"mri", "ayr"}


def _fake_rows(sa_value: float) -> tuple[list[dict], dict, dict]:
    rows = [{"base": b, "donor": d, "kind": k, "share": f, "real_share": f,
             "all": sa_value if d in inf.SA else 0.0, "no_repetition": 0.0}
            for b in inf.BASES for d in inf.SA + inf.CONTROLS for k in inf.KINDS for f in inf.SHARES
            for _ in range(2)]
    pure = {d: {fs: [[0.0] * 4 for _ in inf.BASES] for fs in inf.FEATURE_SETS} for d in inf.SA + inf.CONTROLS}
    tablets = {v: {fs: {d: [0.0] for d in inf.SA} for fs in inf.FEATURE_SETS} for v in inf.VERSIONS}
    return rows, pure, tablets


def test_claim_is_killed_only_when_loans_are_visible():
    seen = inf.analyse_mixing(*_fake_rows(1.0), n_test=2)
    assert seen["claim_killed"] and seen["all"]["kinds"]["loans"]["detection_limit"] == 0.10
    assert seen["all"]["kinds"]["loans"]["curve"][0]["difference"][0] == 1.0
    unseen = inf.analyse_mixing(*_fake_rows(0.0), n_test=2)
    assert not unseen["claim_killed"] and unseen["all"]["kinds"]["loans"]["detection_limit"] is None


def test_balanced_accuracy_weights_groups_equally():
    acc = {c: 1.0 if s.group == "polynesian" else 0.0 for c, s in inf.LANGUAGES.items()}
    assert abs(inf.balanced_accuracy(acc)[0] - 1 / 3) < 1e-9


def test_catalogue_finds_places():
    job = inf._catalogue_job(dict(seed=0, version="clean", masked=False, n=50))
    lines = dict(zip(inf.load_corpus("clean").meta["line_ids"], inf.load_corpus("clean").unit_lines()))
    for p, r in job["periods"].items():
        assert r["found"] == len(r["items"])
        for it in r["items"]:
            k, line = it["place"] - 1, lines[it["line"]]
            assert line[k:k + p] == line[k + p:k + 2 * p] == it["block"].split("-")


def test_pairs_count_each_pair_once():
    from rongolab.experiments.pairs import pair_stats

    filler = [f"f{i}" for i in range(96)]
    one = [["A", "B", "A", "B"], ["A", "B", "A", "B"], ["B", "A", "B", "A"], filler]
    s = pair_stats(one, np.random.default_rng(0))
    assert abs(s["rate"] - 1000 * 3 / 108) < 1e-9
    assert abs(s["distinct"] - 1000 * 1 / 108) < 1e-9
    none = pair_stats([filler], np.random.default_rng(0))
    assert none["rate"] == 0 and none["excess"] == 0
