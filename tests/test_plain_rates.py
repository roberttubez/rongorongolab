"""Tests for H5 (plain AA rate). Repeat rates are measured on made-up text only: real texts are loaded
to check the two cuts, and nothing is counted in them."""

import hashlib
import json
import shutil
import subprocess
import tracemalloc
from fractions import Fraction
from itertools import combinations
from pathlib import Path

import numpy as np
import pytest

from rongolab import cli
from rongolab.corpus import GAP, Corpus
from rongolab.corpus.genre import load_genre
from rongolab.corpus.languages import LANGUAGES, load_language, syllabify, tokenize
from rongolab.experiments import plain_rates as pr
from rongolab.experiments.repetition import rep_stats


def corpus(lines, name="toy", group="control"):
    """Lines of words; a word is a string of one-letter units, '?' is a damaged sign."""
    return Corpus(name, group, [[tuple(GAP if ch == "?" else ch for ch in w) for w in line] for line in lines])


def made_up(k, avoid, n, seed, group="control"):
    """``n`` units from ``k`` types. ``avoid`` is the chance that an immediate repeat is dropped, so
    0 gives text in random order. Words of 1-3 units, lines of 30 words."""
    r = np.random.default_rng(seed)
    p = 1 / np.arange(2, k + 2)
    draws, keep, out = r.choice(k, 3 * n, p=p / p.sum()), r.random(3 * n), [-1]
    for a, u in zip(draws, keep):
        if len(out) > n:
            break
        if a != out[-1] or u >= avoid:
            out.append(int(a))
    units, words, i = [f"u{a}" for a in out[1:]], [], 0
    while i < len(units):
        size = int(r.integers(1, 4))
        words.append(tuple(units[i:i + size]))
        i += size
    return Corpus("made-up", group, [words[j:j + 30] for j in range(0, len(words), 30)])


# --- samples and the AA rate ----------------------------------------------------------------

def naive_lines(c, start, size):
    """The window written out unit by unit, for comparison with the fast code."""
    flat = [(li, u) for li, line in enumerate(c.lines) for w in line for u in w]
    out, prev = [], None
    for j in range(size):
        i = (start + j) % len(flat)
        if prev is None or flat[i][0] != prev or i == 0:
            out.append([])
        out[-1].append(flat[i][1])
        prev = flat[i][0]
    return out


def test_aa_equals_the_h4_measure_on_the_same_windows():
    c = made_up(12, 0.4, 900, 1)
    c.lines[3][4] = (GAP, "u1", "u1")
    c.lines[7][0] = ("u2", GAP)
    text = pr.flatten(c)
    starts = pr.draw_windows(text, 5, np.random.default_rng(0))
    for row, got in zip(starts, pr.aa_rates(text, starts), strict=True):
        lines = [l for s in row for l in naive_lines(c, int(s), pr.WINDOW)]
        assert got == pytest.approx(rep_stats(lines)["rep1"], rel=1e-12)


def test_a_text_shorter_than_a_window_wraps_round():
    c = corpus([["aab"], ["bb"]])
    starts = np.array([[0, 3]])
    lines = [l for s in starts[0] for l in naive_lines(c, int(s), pr.WINDOW)]
    assert pr.aa_rates(pr.flatten(c), starts)[0] == pytest.approx(rep_stats(lines)["rep1"], rel=1e-12)


def test_a_long_text_needs_little_memory():
    c = Corpus("long", "control", [[(f"u{i % 7}",)] * 40 for i in range(5000)])  # 200,000 units
    text = pr.flatten(c)
    starts = pr.draw_windows(text, 1000, np.random.default_rng(0))
    tracemalloc.start()
    pr.aa_rates(text, starts)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    assert peak < 100e6


@pytest.mark.parametrize("lines, equal, pairs", [
    ([["aab"]], 1, 2),
    ([["a", "a"]], 1, 1),  # a word boundary does not break a pair
    ([["a"], ["a"]], 0, 0),  # a line break does
    ([["a?a", "a"]], 1, 1),  # so does a damaged sign, and two damaged signs are not a repeat
    ([["a??b"]], 0, 0),
])
def test_which_pairs_count(lines, equal, pairs):
    text = pr.flatten(corpus(lines))
    assert (int(text.equal.sum()), int(text.pair.sum())) == (equal, pairs)


def test_a_text_without_a_pair_that_counts_is_an_error():
    for lines in ([[("a",)]] * 40, [[("a",), (GAP,)] * 20], []):  # one sign a line; damage in between; empty
        with pytest.raises(ValueError, match="no pair that counts"):
            pr.measure(corpus(lines), 5, np.random.default_rng(0))


def test_the_wrap_from_end_to_start_is_not_a_pair():
    text = pr.flatten(corpus([["ab", "a"]]))
    assert not text.pair[-1]


def test_sample_is_as_long_as_the_text_with_at_least_six_windows():
    assert [pr.n_windows(n) for n in (300, 1500, 3098, 9237, 11407)] == [6, 6, 12, 37, 46]


def test_windows_start_at_words_only():
    text = pr.flatten(corpus([["abc", "de"], ["fgh"]]))
    starts = pr.draw_windows(text, 200, np.random.default_rng(0))
    assert starts.shape == (200, 6)
    assert set(np.unique(starts)) == {0, 3, 5}


# --- shuffled copies ------------------------------------------------------------------------

def test_shuffled_copy_keeps_units_and_damage_and_loses_the_order():
    c = made_up(6, 0.0, 3000, 2)
    c.lines[0][0] = (GAP, "u0")
    text = pr.flatten(c)
    starts = pr.draw_windows(text, 1, np.random.default_rng(1))[0]
    before = text.ids[pr.window_index(text, starts)]
    after = pr.shuffle_text(before, np.random.default_rng(2))
    assert np.array_equal(before == pr.DAMAGED, after == pr.DAMAGED)
    assert np.array_equal(np.sort(before, axis=None), np.sort(after, axis=None))
    assert not np.array_equal(before, after)


def test_shuffled_rate_is_the_chance_rate_of_the_inventory():
    c = made_up(20, 0.9, 5000, 3)
    m = pr.measure(c, 200, np.random.default_rng(0))
    n = np.unique(pr.flatten(c).ids, return_counts=True)[1]
    chance = (n * (n - 1)).sum() / (n.sum() * (n.sum() - 1))
    assert np.mean(m["shuffled"]) == pytest.approx(chance, rel=0.05)
    assert np.mean(m["aa"]) < 0.3 * chance


def test_shuffle_within_lines_keeps_every_line():
    text = pr.flatten(corpus([["abcabc", "dd"], ["ee?ff", "gg"], ["hij"]]))
    starts = np.zeros(6, dtype=int)
    idx = pr.window_index(text, starts)
    after = pr.shuffle_lines(text.ids[idx], text.line[idx], np.random.default_rng(0))
    for w in range(6):
        for line in range(3):
            here = text.line[idx[w]] == line
            assert np.array_equal(np.sort(text.ids[idx[w]][here]), np.sort(after[w][here]))
    assert np.array_equal(text.ids[idx] == pr.DAMAGED, after == pr.DAMAGED)


def test_text_in_blocks_of_one_sign_shows_the_difference_between_the_two_shuffles():
    c = Corpus("blocks", "control", [[(f"s{i}",)] * 50 for i in range(40)])
    m = pr.measure(c, 20, np.random.default_rng(0), lines_rng=np.random.default_rng(1))
    assert np.all(m["aa"] == 1) and np.all(m["shuffled_lines"] == 1)
    assert np.mean(m["shuffled"]) < 0.1


def test_the_copy_shuffled_within_lines_leaves_the_main_shuffle_alone():
    c = made_up(20, 0.5, 2000, 8)
    alone = pr.measure(c, 10, np.random.default_rng(0))
    both_ = pr.measure(c, 10, np.random.default_rng(0), lines_rng=np.random.default_rng(1))
    assert np.array_equal(alone["shuffled"], both_["shuffled"]) and "shuffled_lines" not in alone


def test_one_to_one_cipher_changes_nothing():
    c = made_up(15, 0.3, 2000, 4)
    assert pr.cipher_changes_nothing(c)


def test_streams_depend_only_on_their_own_name():
    a = pr.stream(0, "text", "mri", "mora").random(4)
    assert np.array_equal(a, pr.stream(0, "text", "mri", "mora").random(4))
    for other in ((1, "text", "mri", "mora"), (0, "target", "mri", "mora"), (0, "text", "haw", "mora"),
                  (0, "text", "mri", "diphthong"), (0, "text", "mri", "mora", 0)):
        assert not np.array_equal(a, pr.stream(*other).random(4))


# --- the two cuts ---------------------------------------------------------------------------

def test_cut_changes_only_the_nucleus():
    assert pr.CUTS == ("mora", "diphthong")
    fin = LANGUAGES["fin"]
    words = {cut: syllabify(tokenize("suurempaan", s := pr.cut_spec(fin, cut)), s) for cut in pr.CUTS}
    assert words == {"mora": ["su", "u", "rem", "pa", "an"], "diphthong": ["suu", "rem", "paan"]}
    changed = pr.cut_spec(fin, "mora")
    assert {f for f in fin.__dataclass_fields__ if getattr(fin, f) != getattr(changed, f)} == {"nucleus"}


@pytest.mark.parametrize("code, cut", [("mri", "mora"), ("quz", "diphthong"), ("tur", "diphthong")])
def test_the_cut_h4_used_gives_the_h4_text(code, cut):
    assert pr.load_cut(code, cut).lines == load_language(code).lines


def test_genre_texts_can_be_cut_the_same_two_ways():
    fixed = {"blank_breaks": True, "fix_cleaning": True}
    h4b = load_genre("quz_ritual", **fixed)
    assert load_genre("quz_ritual", **fixed, nucleus="diphthong").lines == h4b.lines
    mora = load_genre("quz_ritual", **fixed, nucleus="mora")
    letters = lambda c: ["".join(u for w in line for u in w) for line in c.lines]
    assert letters(mora) == letters(h4b) and mora.n_tokens() > h4b.n_tokens()


def test_japanese_is_the_same_in_both_cuts():
    assert pr.load_cut("jpn", "mora").lines == pr.load_cut("jpn", "diphthong").lines


# --- the rules ------------------------------------------------------------------------------

def series(value, shuffled=None, spread=0.001, n=200):
    """Rates spread evenly around a value, so every interval is known."""
    x = np.linspace(-spread, spread, n)
    return {"aa": value + x, "shuffled": (value if shuffled is None else shuffled) + x}


POL = {f"p{i}": series(v, 0.06) for i, v in enumerate((0.02, 0.025, 0.03, 0.03, 0.035, 0.04, 0.045))}
OTH = {f"o{i}": series(v, 0.02) for i, v in enumerate((0.001, 0.002, 0.003, 0.004, 0.005, 0.006, 0.007, 0.008, 0.009))}
TARGET = np.full(200, 0.031)


def met(target=TARGET, pol=POL, oth=OTH):
    j = pr.judge(target, pol, oth)
    return [k for k in ("K1", "K2", "K3") if j[k]["met"]]


def test_no_rule_is_met_when_real_text_is_closer_in_range_and_alone():
    assert met() == []


def test_k1_is_met_when_shuffled_text_is_as_close():
    assert met(pol={k: series(v["aa"].mean()) for k, v in POL.items()}) == ["K1"]
    assert met(pol={k: series(v["aa"].mean(), 0.031) for k, v in POL.items()}) == ["K1"]


def test_k1_compares_the_group_and_not_single_texts():
    pol = {**POL, "p0": series(0.02, 0.031)}  # one text whose shuffled copy is closer
    assert met(pol=pol) == []


def test_k2_is_met_above_and_below_the_range():
    far = {k: series(v["aa"].mean(), 0.5) for k, v in POL.items()}  # keeps K1 out of the way
    above, below = pr.judge(np.full(200, 0.06), far, OTH), pr.judge(np.full(200, 0.012), far, OTH)
    assert (above["K2"], below["K2"]) == ({"met": True, "side": "above"}, {"met": True, "side": "below"})
    assert not above["K3"]["met"] and not below["K3"]["met"]
    # one text that is not clearly on the same side is enough to be in the range
    assert not pr.judge(np.full(200, 0.0455), far, OTH)["K2"]["met"]


def test_k3_is_met_by_one_other_text_and_names_it():
    j = pr.judge(TARGET, POL, {**OTH, "o3": series(0.031)})
    assert j["K3"] == {"met": True, "texts": ["o3"]}
    assert met(oth={**OTH, "o3": series(0.05)}) == ["K3"]  # far above counts too


def test_limits_that_are_exactly_zero():
    flat = lambda v, s: {"aa": np.full(200, v), "shuffled": np.full(200, s)}
    t = np.full(200, 0.5)
    assert pr.judge(t, {"p": flat(0.5, 0.5)}, {"o": flat(0.25, 0.25)})["K1"]["met"]  # M = 0
    j = pr.judge(t, {"p": flat(0.5, 0.75)}, {"o": flat(0.5, 0.5)})
    assert (j["K1"]["met"], j["K2"]["met"], j["K3"]["met"]) == (False, False, True)  # D = 0


TIED = [(449, 250), (435, 250), (250, 435), (250, 449), (250, 427), (50, 50), (427, 250)]  # gains add up to 0


def tied(order, n=200):
    """Codex's example (task 9): real and shuffled rates in thousandths, target 0.050."""
    return {f"p{i}": {"aa": np.full(n, TIED[i][0] / 1000), "shuffled": np.full(n, TIED[i][1] / 1000)} for i in order}


def test_an_exact_tie_does_not_depend_on_the_order_of_the_texts():
    neg = {"o": {"aa": np.full(200, 0.01), "shuffled": np.full(200, 0.01)}}
    for order in ([0, 1, 2, 3, 4, 5, 6], [0, 1, 6, 5, 4, 2, 3]):
        j = pr.judge(np.full(200, 0.05), tied(order), neg)
        assert pr.rules_met(j) == ["K1"] and j["M"]["lo_sign"] == 0


def test_a_tie_counts_the_same_when_labels_are_counted():
    r, target, flat = np.random.default_rng(0), np.full(40, 0.05), lambda a, s: {"aa": np.full(40, a), "shuffled": np.full(40, s)}
    rounded_up = 0
    for _ in range(60):  # three pairs of gains that cancel, and one text at the target
        x = r.integers(51, 999, (3, 2)) / 1000
        rates = [*x, *x[:, ::-1], (0.05, 0.05)]
        lib = {f"p{i}": flat(*rates[i]) for i in r.permutation(7)} | {"o": flat(0.01, 0.01), "x": series(0.05, n=40)}
        codes = list(lib)
        label = np.array([[c.startswith("p") for c in codes]])
        rounded_up += (label @ np.array([pr.gain(s, target) for s in lib.values()]) > 0).any()
        assert not pr._not_killed(lib, codes, codes.index("x"), target, label)[0]
    assert rounded_up  # otherwise this test would not need the exact answer


def test_sign_of_a_limit_is_exact_near_zero():
    third, seventh = 1 / 3, 1 / 7
    aa, t = np.full(40, third + 0), np.full(40, third)
    assert pr.limits(aa - t, lambda i: pr.exact(aa[i]) - pr.exact(t[i]))["lo_sign"] == 0
    # sums that are 0 on paper but not in floating point
    noisy = np.full(40, 0.1 + 0.2 - 0.3)
    assert noisy[0] != 0
    got = pr.limits(noisy, lambda i: pr.exact(0.1) + pr.exact(0.2) - pr.exact(0.3))
    assert (got["lo_sign"], got["hi_sign"]) == (0, 0)
    # the smallest difference two rates can have here is not a tie
    x, y = 1 / 11152, 1 / 11153
    got = pr.limits(np.full(40, x - y), lambda i: pr.exact(x) - pr.exact(y))
    assert (got["lo_sign"], got["hi_sign"]) == (1, 1)
    assert pr.exact(seventh) * 7 == 1


def test_nothing_but_exactly_zero_counts_as_zero():
    for tiny, sign in ((Fraction(1, 10**15), 1), (Fraction(0), 0), (Fraction(-1, 10**15), -1)):
        got = pr.limits(np.zeros(40), lambda i: tiny)
        assert (got["lo_sign"], got["hi_sign"]) == (sign, sign)


def test_exact_sign_comes_from_the_right_draw():
    v = np.array([5.0] * 77 + [-1.0, 0.0, -0.5, 0.7])  # 81 draws: the 2.5% point is the third smallest
    assert pr.limits(v, lambda i: Fraction(1, 10**15) if v[i] == 0 else pr.exact(v[i]))["lo_sign"] == 1


def test_sign_is_exact_when_the_limit_lies_between_two_draws():
    v = np.array([-1.0] * 1 + [39.0] * 40)  # 41 draws: the 2.5% point is draw 1.0 exactly, i.e. the second one
    assert pr.limits(v, lambda i: pr.exact(v[i]))["lo_sign"] == 1
    v = np.array([-0.5, 0.5] + [1.0] * 19)  # 21 draws: halfway between the first two
    assert pr.limits(v, lambda i: pr.exact(v[i]))["lo_sign"] == 0


def test_the_report_shows_a_sign_only_for_a_limit_that_is_not_zero():
    shown = lambda x, sign: pr._f({"median": 0.0, "lo": x, "hi": 0.5, "lo_sign": sign, "hi_sign": 1})
    assert shown(-1e-17, 0) == shown(1e-17, 0) == "0.0000 [0.0000, 0.5000]"
    assert shown(-2e-5, -1) == "0.0000 [−0.0000, 0.5000]" and shown(2e-5, 1) == "0.0000 [+0.0000, 0.5000]"
    assert pr._end(-1e-17) == "0.0000" and pr._end(-0.0123) == "−0.0123"


def test_unequal_numbers_of_draws_are_an_error():
    with pytest.raises(ValueError, match="draws"):
        pr.judge(TARGET, POL, {**OTH, "o1": {"aa": np.full(1, 0.01)}})
    with pytest.raises(ValueError, match="no comparison"):
        pr.judge(TARGET, POL, {})


def test_missing_rates_are_an_error_and_not_a_result():
    with pytest.raises(ValueError, match="o1"):
        pr.judge(TARGET, POL, {**OTH, "o1": {"aa": np.full(200, np.nan)}})


# --- the gate -------------------------------------------------------------------------------

P7, O9 = [f"p{i}" for i in range(7)], [f"o{i}" for i in range(9)]


def calls(n_pol=4, n_other=0):
    one = {**{c: i < n_pol for i, c in enumerate(P7)}, **{c: i < n_other for i, c in enumerate(O9)}}
    return {half: {cut: dict(one) for cut in pr.CUTS} for half in ("plain", "fake")}


def test_gate_needs_four_of_seven_and_no_false_call():
    assert pr.gate_passes(calls(4, 0), P7)
    assert not pr.gate_passes(calls(3, 0), P7)
    assert not pr.gate_passes(calls(7, 1), P7)


@pytest.mark.parametrize("half", ["plain", "fake"])
@pytest.mark.parametrize("cut", pr.CUTS)
def test_gate_needs_both_halves_and_both_cuts(half, cut):
    c = calls()
    c[half][cut] = calls(3, 0)[half][cut]
    assert not pr.gate_passes(c, P7)


def test_a_language_needs_six_of_its_ten_fake_scripts():
    assert pr.called_in_half("fake", [True] * 6 + [False] * 4)
    assert not pr.called_in_half("fake", [True] * 5 + [False] * 5)
    assert pr.called_in_half("plain", [True]) and not pr.called_in_half("plain", [False])


def test_a_missing_script_is_an_error():
    for half, flags in (("fake", [True]), ("fake", [True] * 9), ("plain", [True] * 10), ("plain", [])):
        with pytest.raises(ValueError, match="incomplete"):
            pr.called_in_half(half, flags)


def test_a_gate_without_the_other_languages_is_an_error():
    c = {half: {cut: {p: True for p in P7} for cut in pr.CUTS} for half in ("plain", "fake")}
    with pytest.raises(ValueError, match="incomplete"):
        pr.gate_passes(c, P7)
    with pytest.raises(ValueError, match="incomplete"):
        pr.gate_passes({"plain": calls()["plain"]}, P7)


def test_hit_rates_known_answer():
    h = pr.hit_rates(calls(4, 0)["plain"]["mora"], P7)
    assert h["polynesian"]["value"] == pytest.approx(4 / 7) and h["other"] == {"value": 1, "lo": 1, "hi": 1}
    assert h["balanced"]["value"] == pytest.approx((4 / 7 + 1) / 2)
    for k in ("polynesian", "balanced"):
        assert h[k]["lo"] < h[k]["value"] < h[k]["hi"] <= 1


def world(pol, oth, k_oth=400, n_boot=200):
    """Made-up languages, measured. Returns the library and one plain target for each language."""
    texts = {f"p{i}": made_up(60, a, 6000, 10 + i) for i, a in enumerate(pol)}
    texts |= {f"o{i}": made_up(k_oth, a, 3500, 50 + i) for i, a in enumerate(oth)}
    lib = {c: pr.measure(t, n_boot, pr.stream(0, "text", c, "x")) for c, t in texts.items()}
    aim = {c: [pr.measure(t, n_boot, pr.stream(0, "target", c, "x"), shuffled=False)["aa"]] for c, t in texts.items()}
    return lib, aim


@pytest.fixture(scope="module")
def clear_world():
    return world((0.3, 0.35, 0.4, 0.3, 0.35, 0.4, 0.35), (0.7, 0.8, 0.9) * 3)


def both(x):
    return {cut: x for cut in pr.CUTS}


def test_gate_recognises_a_clear_made_up_group(clear_world):
    lib, aim = clear_world
    got = pr.gate_calls(both(lib), {"plain": both(aim)}, P7)["plain"]["mora"]
    assert sum(got[c] for c in P7) >= 4 and not any(got[c] for c in O9)


def test_gate_fails_when_only_the_inventory_differs():
    lib, aim = world((0,) * 7, (0,) * 9)
    assert not any(pr.gate_calls(both(lib), {"plain": both(aim)}, P7)["plain"]["mora"].values())


def test_gate_fails_when_the_groups_are_alike():
    lib, aim = world((0.5,) * 7, (0.5,) * 9, k_oth=60)
    assert not any(pr.gate_calls(both(lib), {"plain": both(aim)}, P7)["plain"]["mora"].values())


def test_a_target_is_never_compared_with_its_own_language():
    aim = {"p3": [TARGET], "o8": [TARGET]}
    def rules(lib):
        got = pr.gate_rules(both(lib), {"plain": both(aim)}, P7)["plain"]["mora"]
        return {code: [r["met"] for r in records] for code, records in got.items()}
    lib = {**POL, **OTH}
    assert rules(lib) == {"p3": [[]], "o8": [[]]}
    spoiler = {"aa": np.full(200, 0.9), "shuffled": np.full(200, 0.031)}  # trips K1 or K3 where it is used
    assert rules({**lib, "p3": spoiler}) == {"p3": [[]], "o8": [["K1"]]}
    assert rules({**lib, "o8": spoiler}) == {"p3": [["K3"]], "o8": [[]]}


def test_share_of_label_assignments_matches_a_slow_count():
    r = np.random.default_rng(5)
    codes = list("abcdef")
    lib = {c: {"aa": r.normal(m, 0.002, 60), "shuffled": r.normal(0.06, 0.002, 60)}
           for c, m in zip(codes, (0.03, 0.033, 0.036, 0.005, 0.008, 0.011))}
    targets = {"plain": both({c: [r.normal(lib[c]["aa"].mean(), 0.002, 60)] for c in codes}),
               "fake": both({c: [r.normal(lib[c]["aa"].mean(), 0.003, 60) for _ in range(10)] for c in codes})}
    sets = [list(s) for s in combinations(codes, 3)]
    label = np.array([[c in s for c in codes] for s in sets])
    seen = set()
    for i, code in enumerate(codes):  # call by call
        fast = pr._not_killed(lib, codes, i, targets["plain"]["mora"][code][0], label)
        slow = [pr.gate_calls(both(lib), {"plain": both({code: targets["plain"]["mora"][code]})}, s)["plain"]["mora"][code]
                for s in sets]
        assert fast.tolist() == slow
        seen |= set(slow)
    assert seen == {True, False}
    slow = [pr.gate_passes(pr.gate_calls(both(lib), targets, s), s, need=1) for s in sets]
    assert 0 < sum(slow) < len(slow)
    assert pr.count_labellings(both(lib), targets, 3, need=1) == (sum(slow), len(slow))


def test_gate_record_names_the_texts_and_the_side():
    aim = {"p3": [np.full(200, 0.06)], "o8": [TARGET]}
    got = pr.gate_rules(both({**POL, **OTH, "o3": series(0.031)}), {"plain": both(aim)}, P7)["plain"]["mora"]
    assert got["p3"][0]["side"] == "above" and got["o8"][0]["texts"] == ["o3"]
    assert set(got["o8"][0]["D"]) == {*P7, *O9} - {"o8"} and {"lo_sign", "lo", "hi"} <= set(got["o8"][0]["M"])


# --- verdicts -------------------------------------------------------------------------------

def cut_result(*rules):
    return {k: {"met": k in rules} for k in ("K1", "K2", "K3")}


def test_verdict_of_one_seed():
    clean = both(cut_result())
    assert pr.seed_verdict(True, clean) == "still open"
    assert pr.seed_verdict(False, None) == "not evidence: method not validated"
    for rule in ("K1", "K2", "K3"):
        for cut in pr.CUTS:  # one rule in one cut is enough
            assert pr.seed_verdict(True, {**clean, cut: cut_result(rule)}) == "not evidence"


def test_seeds_that_disagree_leave_it_undecided():
    assert pr.final_verdict(["not evidence", "not evidence"]) == "not evidence"
    assert pr.final_verdict(["still open", "not evidence"]) == "undecided"


# --- fake scripts ---------------------------------------------------------------------------

def test_fake_scripts_share_their_conventions_between_the_cuts():
    texts = both(made_up(40, 0.4, 2000, 6))
    s = pr.fake_scripts("mri", texts, seed=0)
    assert [len(s[c]) for c in pr.CUTS] == [10, 10]
    d = {c: [x.distortion for x in s[c]] for c in pr.CUTS}
    assert d["mora"] == d["diphthong"]
    assert len(set(d["mora"])) == 10 and all(x.ligature_rate > 0 for x in d["mora"])
    assert [x.distortion for x in pr.fake_scripts("mri", texts, seed=1)["mora"]] != d["mora"]


# --- a whole run on made-up text ------------------------------------------------------------

CODES = pr.POLYNESIAN + pr.OTHER


def made_up_inputs(pol_avoid, oth_avoid, k_pol=25, k_oth=400, tablets=None):
    langs = {c: both(made_up(k_pol, a, 5000, 10 + i)) for i, (c, a) in enumerate(zip(pr.POLYNESIAN, pol_avoid))}
    langs |= {c: both(made_up(k_oth, a, 3500, 50 + i)) for i, (c, a) in enumerate(zip(pr.OTHER, oth_avoid))}
    genres = {g: both(made_up(k_oth, 0.95, 3000, 90 + i)) for i, g in enumerate(("mri_chant", "haw_chant", "quz_ritual", "fin_chant"))}
    return pr.Inputs(langs, genres, {v: tablets or made_up(k_pol, 0.7, 6000, 99) for v in ("raw", "clean", "simple")})


STRONG = ((0.45, 0.5, 0.6, 0.65, 0.7, 0.8, 0.85), (0.95,) * 9)


def test_the_panel_is_the_registered_one():
    assert pr.POLYNESIAN == ["rap", "mri", "tah", "haw", "rar", "smo", "ton"]
    assert pr.OTHER == ["quz", "quy", "ayr", "arn", "gug", "fin", "eus", "tur", "jpn"]


@pytest.fixture
def results_dir(tmp_path, monkeypatch):
    monkeypatch.setattr("rongolab.results.RESULTS", tmp_path)
    monkeypatch.setattr(pr, "design_sha256", lambda: "made-up")
    return tmp_path


def run(results_dir, inputs, seed=0, **kw):
    path = Path(pr.run_plain_rates(seed=seed, n_boot=120, inputs=inputs, **kw))
    return path, json.loads((path / "plain_rates.json").read_text())


@pytest.fixture(scope="module")
def open_run(tmp_path_factory):
    """One finished run in which every verdict is "still open". Tests may read it, not change it."""
    folder = tmp_path_factory.mktemp("results")
    with pytest.MonkeyPatch.context() as m:
        m.setattr("rongolab.results.RESULTS", folder)
        m.setattr(pr, "design_sha256", lambda: "made-up")
        path, out = run(folder, made_up_inputs(*STRONG))
    return folder, path, out


def gate_of(folder, out):
    return json.loads((folder / out["benchmark"] / "gate.json").read_text())


def test_tablets_like_the_made_up_group_stay_open(open_run):
    folder, path, out = open_run
    assert gate_of(folder, out)["passed"]
    assert out["verdicts"] == {v: "still open" for v in ("raw", "clean", "simple")}
    for v, cuts in out["tablets"].items():
        for j in cuts.values():  # both kinds of shuffled copy are compared with the tablets
            assert set(pr.OTHER) <= set(j["D_shuffled"]) and set(pr.OTHER) <= set(j["D_shuffled_lines"])
    text = (path / "report.md").read_text()
    assert text.count("shuffled within lines, D") == 3  # one for each transcription
    assert "supported" not in text.lower()
    # these tablets avoid repeats, so their shuffled copy repeats more and gets another result
    assert all(pr.rules_met(j) for cuts in out["shuffled_tablets"].values() for j in cuts.values())
    assert "They get another result: raw, clean, simple." in text
    for name in ("Finnish", "Basque", "Turkish", "Japanese"):
        assert name in text.split("|", 1)[0]  # named in the text before the first table


def test_tablets_with_shuffled_order_are_not_evidence(results_dir):
    out = run(results_dir, made_up_inputs(*STRONG, tablets=made_up(25, 0.0, 6000, 99)))[1]
    assert gate_of(results_dir, out)["passed"]
    assert set(out["verdicts"].values()) == {"not evidence"}
    assert out["tablets"]["raw"]["mora"]["K1"]["met"]


def test_a_failed_gate_stops_the_run_before_the_tablets(results_dir):
    path, out = run(results_dir, made_up_inputs((0,) * 7, (0,) * 9))
    assert not gate_of(results_dir, out)["passed"]
    assert set(out["verdicts"].values()) == {"not evidence: method not validated"}
    assert out["tablets"] is None and not (path / "series.npz").exists()
    text = (path / "report.md").read_text()
    assert "Skipped because the gate failed" in text and "genre" in text.split("Skipped because the gate failed")[1]


def test_stored_series_must_be_complete_rates():
    good = {"a/x": np.full(5, 0.1), "a/y": np.array([0, 0.5, 1, 0, 0.0])}
    pr.check_series(good, ["a/x", "a/y"], 5)
    for bad in ({"a/x": good["a/x"]}, {**good, "a/z": good["a/x"]}, {**good, "a/y": np.full(4, 0.1)},
                {**good, "a/y": np.array([0, 0, 0, 0, np.nan])}, {**good, "a/y": np.full(5, 1.5)},
                {**good, "a/y": np.full(5, -0.1)}, {**good, "a/y": np.full((5, 1), 0.1)}):
        with pytest.raises(ValueError, match="a/[yz]"):
            pr.check_series(bad, ["a/x", "a/y"], 5)
    assert len(pr.known_names()) == 2 * 16 * (3 + 1 + 1 + 10) and len(pr.tablet_names()) == 3 * 3 + 2 * 4 * 2


@pytest.mark.parametrize("step, name", [("measure_known", "null/mora/fin"), ("measure_tablets", "genre/mora/fin_chant/shuffled")])
def test_a_missing_or_broken_series_stops_the_run(results_dir, monkeypatch, step, name):
    measured = getattr(pr, step)
    for damage in (lambda x: x[:-1], lambda x: np.full_like(x, np.nan)):
        monkeypatch.setattr(pr, step, lambda *a: {k: damage(x) if k == name else x for k, x in measured(*a).items()})
        with pytest.raises(ValueError, match=name):
            pr.run_plain_rates(seed=0, n_boot=120, inputs=made_up_inputs(*STRONG))
    assert not list(results_dir.glob("*/plain_rates.json"))
    assert bool(list(results_dir.glob("*/gate.json"))) == (step == "measure_tablets")


def test_a_missing_language_stops_the_run(results_dir):
    inputs = made_up_inputs(*STRONG)
    del inputs.languages["tur"]
    with pytest.raises(ValueError, match="incomplete.*tur"):
        pr.run_plain_rates(seed=0, n_boot=120, inputs=inputs)
    assert not list(results_dir.glob("*/plain_rates.json"))


def test_a_rate_that_a_cipher_can_change_is_an_error_and_not_a_failed_gate(results_dir, monkeypatch):
    monkeypatch.setattr(pr, "cipher_changes_nothing", lambda _: False)
    with pytest.raises(RuntimeError, match="cipher"):
        pr.run_plain_rates(seed=0, n_boot=120, inputs=made_up_inputs(*STRONG))


def test_shuffled_tablets_are_judged_and_change_no_verdict(results_dir):
    # 82 signs in random order repeat about as often as the made-up group: the real verdict stays open,
    # and the report must say that the shuffled tablets get the same one
    path, out = run(results_dir, made_up_inputs(*STRONG, tablets=made_up(150, 0.0, 6000, 7)))
    assert out["verdicts"]["raw"] == "still open"
    assert all(not pr.rules_met(j) for j in out["shuffled_tablets"]["raw"].values())
    assert "Shuffled tablets get the same result as the real ones: raw, clean, simple." in (path / "report.md").read_text()


def test_report_shows_influence_controls_and_gate(open_run):
    folder, path, out = open_run
    for j in out["influence"]["raw"].values():
        assert set(j["gains"]) == set(j["M_without"]) == set(pr.POLYNESIAN)
        assert set(j["control_minus_M"]) == {"fin", "eus", "tur", "jpn"}
        assert min(x["median"] for x in j["M_without"].values()) < max(x["median"] for x in j["M_without"].values())
    gate = gate_of(folder, out)
    assert gate["labellings"]["total"] == 11440 and gate["labellings"]["passed"] >= 1
    assert len(gate["records"]["fake"]["mora"]["rap"]) == 10
    assert len(gate["scripts"]["rap"]) == 10 and "ligature_rate" in gate["scripts"]["rap"][0]
    assert set(gate["shuffled_targets"]["mora"]) == set(CODES)
    text = (path / "report.md").read_text()
    assert out["benchmark"] in text and "of 11,440" in text
    assert "no advantage" not in text and "gain advantage" in text
    assert "Agreement does not establish order independence" in text and "transcription-dependent" not in text


def test_one_seed_says_when_its_transcriptions_differ(open_run):
    folder, path, out = open_run
    differ = {**out, "verdicts": {**out["verdicts"], "simple": "not evidence"}}
    assert "transcription-dependent" in pr.report(differ, gate_of(folder, out))


def test_stored_series_give_the_same_verdict_again(open_run):
    folder, path, out = open_run
    lib = np.load(folder / out["benchmark"] / "series.npz")
    tab = np.load(path / "series.npz")
    get = lambda c: {k: lib[f"text/mora/{c}/{k}"] for k in ("aa", "shuffled")}
    j = pr.judge(tab["tablets/raw/aa"], {c: get(c) for c in pr.POLYNESIAN}, {c: get(c) for c in pr.OTHER})
    assert j["M"] == out["tablets"]["raw"]["mora"]["M"]
    assert lib["fake/mora/rap/9"].shape == (120,)


def test_a_genre_text_is_reported_but_cannot_decide(results_dir):
    inputs = made_up_inputs(*STRONG)
    inputs.genres["fin_chant"] = both(made_up(25, 0.0, 5000, 91))  # reaches the tablets
    path, out = run(results_dir, inputs)
    assert out["genre_texts_reaching_tablets"]["raw"] == both(["fin_chant"])
    assert out["verdicts"]["raw"] == "still open"
    rows = [l for l in (path / "report.md").read_text().splitlines() if "fin_chant" in l and l.startswith("|")]
    assert len(rows) == 2 + 3  # its rates in two cuts, and D for each transcription
    verdict = next(l for l in (path / "report.md").read_text().splitlines() if l.startswith("| raw | **"))
    assert "Kalevala" in verdict and "liturgy" not in verdict  # the flag stands beside the verdict


def test_gate_is_saved_before_the_tablets_are_measured(results_dir, monkeypatch):
    def stop(*_):
        raise RuntimeError("tablets")
    monkeypatch.setattr(pr, "measure_tablets", stop)
    with pytest.raises(RuntimeError, match="tablets"):
        pr.run_plain_rates(seed=0, n_boot=120, inputs=made_up_inputs(*STRONG))
    [saved] = results_dir.glob("*/gate.json")
    assert json.loads(saved.read_text())["passed"]


@pytest.fixture
def first_seed(open_run, results_dir):
    """A complete run of seed 0 (gate and tablets) that a test may damage."""
    shutil.copytree(open_run[0], results_dir, dirs_exist_ok=True)
    return results_dir / open_run[1].name, results_dir / open_run[2]["benchmark"]


def test_second_seed_names_the_first_and_gives_the_final_verdict(first_seed, results_dir):
    first, benchmark = first_seed
    assert "Final verdict" not in (first / "report.md").read_text()
    second, out = run(results_dir, made_up_inputs(*STRONG), seed=1, partner=first.name)
    assert out["final"]["verdicts"] == {v: "still open" for v in ("raw", "clean", "simple")}
    one, two = out["final"]["seeds"]["0"], out["final"]["seeds"]["1"]
    assert (one["run"], one["benchmark"]) == (first.name, benchmark.name)
    assert (two["run"], two["benchmark"], two["verdicts"]) == (second.name, out["benchmark"], out["verdicts"])
    text = (second / "report.md").read_text()
    assert "Final verdict" in text and f"../{first.name}/report.md" in text and benchmark.name in text
    with pytest.raises(RuntimeError, match="already has a final verdict"):  # only the first run of a pair can be named
        pr.load_partner(second.name, pr.identity(120, made_up_inputs(*STRONG), True), seed=0)


def test_the_first_seed_is_never_picked_automatically(first_seed, results_dir):
    assert run(results_dir, made_up_inputs(*STRONG), seed=1)[1]["final"] is None


def test_seeds_are_not_combined_if_anything_else_differs(first_seed):
    first = first_seed[0].name
    ok = pr.identity(120, made_up_inputs(*STRONG), True)
    assert pr.load_partner(first, ok, seed=1)["run"] == first
    with pytest.raises(RuntimeError, match="n_boot"):
        pr.load_partner(first, {**ok, "n_boot": 100}, seed=1)
    with pytest.raises(RuntimeError, match="inputs_sha256"):
        pr.load_partner(first, pr.identity(120, made_up_inputs(*STRONG, k_pol=26), True), seed=1)
    for key in ("code_sha256", "design_sha256", "numpy", "python", "pykakasi", "uncommitted_code"):
        with pytest.raises(RuntimeError, match=key):
            pr.load_partner(first, {**ok, key: "other"}, seed=1)
    with pytest.raises(RuntimeError, match="window"):  # something only the first run recorded
        pr.load_partner(first, {k: v for k, v in ok.items() if k != "window"}, seed=1)
    for seed in (0, 2):  # the same seed twice, or a check seed
        with pytest.raises(RuntimeError, match="seed"):
            pr.load_partner(first, ok, seed=seed)


def test_a_first_seed_with_a_missing_file_is_refused(first_seed):
    ok = pr.identity(120, made_up_inputs(*STRONG), True)
    for folder in first_seed:
        for path in sorted(folder.iterdir()):
            kept = path.read_bytes()
            path.unlink()
            with pytest.raises(RuntimeError, match=f"{path.name} is missing"):
                pr.load_partner(first_seed[0].name, ok, seed=1)
            path.write_bytes(kept)
    assert pr.load_partner(first_seed[0].name, ok, seed=1)["verdicts"]["raw"] == "still open"


def test_a_first_seed_that_does_not_follow_from_its_samples_is_refused(first_seed):
    (first, benchmark), ok = first_seed, pr.identity(120, made_up_inputs(*STRONG), True)

    def refused(path, change, match):
        kept = path.read_bytes()
        data = json.loads(kept)
        change(data)
        path.write_text(json.dumps(data))
        with pytest.raises(RuntimeError, match=match):
            pr.load_partner(first.name, ok, seed=1)
        path.write_bytes(kept)
    result, gate = first / "plain_rates.json", benchmark / "gate.json"
    refused(result, lambda d: d["verdicts"].update(raw="not evidence"), "verdicts")
    refused(result, lambda d: d["reasons"].update(raw="gate failed"), "reasons")
    refused(result, lambda d: d.update(tablets=None), "tablets")
    refused(gate, lambda d: d["calls"]["fake"]["mora"].update(fin=True), "calls")
    refused(gate, lambda d: d.update(passed=False), "passed")
    refused(gate, lambda d: d["scripts"]["rap"].pop(), "scripts")
    refused(benchmark / "provenance.json", lambda d: d["config"].update(seed=5), "another run")
    with np.load(benchmark / "series.npz") as f:
        flat = {k: f[k] for k in f.files}
    np.savez_compressed(benchmark / "series.npz", **{**flat, "null/mora/fin": flat["null/mora/fin"][:-1]})
    with pytest.raises(ValueError, match="null/mora/fin"):
        pr.load_partner(first.name, ok, seed=1)


def test_a_first_seed_with_another_report_is_refused(first_seed):
    ok = pr.identity(120, made_up_inputs(*STRONG), True)
    tablets, gate = (folder / "report.md" for folder in first_seed)
    for path, change in ((tablets, lambda t: t.replace("still open", "not evidence")), (tablets, lambda t: ""),
                         (tablets, lambda t: t + "\n**Final verdict**\n"), (gate, lambda t: t.replace("passed", "failed")),
                         (gate, lambda t: "")):
        kept = path.read_text()
        assert change(kept) != kept
        path.write_text(change(kept))
        with pytest.raises(RuntimeError, match=f"{path.parent.name}: its report.md"):
            pr.load_partner(first_seed[0].name, ok, seed=1)
        path.write_text(kept)
    assert pr.load_partner(first_seed[0].name, ok, seed=1)["verdicts"]["raw"] == "still open"


def test_a_first_seed_with_an_invented_final_verdict_is_refused(first_seed):
    path, ok = first_seed[0] / "plain_rates.json", pr.identity(120, made_up_inputs(*STRONG), True)
    done = json.loads(path.read_text())
    for final in ({"seeds": {}, "verdicts": {"raw": "not evidence"}}, {}):
        path.write_text(json.dumps({**done, "final": final}))
        with pytest.raises(RuntimeError, match="already has a final verdict"):
            pr.load_partner(first_seed[0].name, ok, seed=1)


def test_the_paired_report_shows_what_each_seed_found(open_run):
    folder, path, out = open_run
    gate = gate_of(folder, out)
    warned = {**out, "genre_texts_reaching_tablets": {v: {"mora": [], "diphthong": ["fin_chant"]} for v in out["verdicts"]}}
    failed = {**out, "tablets": None, "benchmark": "other-gate", "reasons": dict.fromkeys(out["verdicts"], "gate failed"),
              "verdicts": dict.fromkeys(out["verdicts"], pr.NOT_VALIDATED)}
    final = pr.pair({"0": pr.summary("first", warned, gate), "1": pr.summary("second", failed, gate)})
    text = "\n".join(pr.paired_report(final))
    assert set(final["verdicts"].values()) == {"undecided"}
    row = next(l for l in text.splitlines() if l.startswith("| raw |"))
    zero, one = row.split("|")[3:5]
    assert "Kalevala (diphthong)" in zero and "skipped" in one and "Kalevala" not in one
    assert out["benchmark"] in text and "other-gate" in text and "../first/report.md" in text
    assert text.count("fake scripts, diphthong") == 2  # the accuracy of both gates


@pytest.fixture
def as_if_real(results_dir, monkeypatch):
    """The path of a real run, with made-up text in place of the real files."""
    monkeypatch.setattr(pr, "load_inputs", lambda: made_up_inputs(*STRONG))
    monkeypatch.setattr(pr, "uncommitted_code", lambda: [])
    monkeypatch.setattr(pr, "N_BOOT", 120)
    return results_dir


def test_a_real_run_needs_committed_code(as_if_real, monkeypatch):
    for state in (["rongolab/cli.py"], None):
        monkeypatch.setattr(pr, "uncommitted_code", lambda: state)
        for start in (pr.run_plain_rates, pr.benchmark_engine):
            with pytest.raises(RuntimeError, match="code is not committed"):
                start(seed=0)
    assert not list(as_if_real.iterdir())


def test_a_real_run_has_the_registered_number_of_draws(as_if_real, monkeypatch):
    monkeypatch.setattr(pr, "load_inputs", lambda: pytest.fail("the texts were opened"))
    with pytest.raises(ValueError, match="1,?20 pseudo-texts"):
        pr.benchmark_engine(seed=0, quick=True)
    with pytest.raises(ValueError, match="1,?20 pseudo-texts"):
        pr.run_plain_rates(seed=0, n_boot=100)


def test_a_real_run_fixes_the_rules_before_it_measures_anything(as_if_real, monkeypatch):
    def stop(*_):
        raise KeyboardInterrupt
    monkeypatch.setattr(pr, "measure_known", stop)
    with pytest.raises(KeyboardInterrupt):
        pr.benchmark_engine(seed=0)
    pr.check_rules_unchanged("made-up")
    with pytest.raises(RuntimeError, match="fixed"):
        pr.check_rules_unchanged("other rules")


def test_nothing_unchecked_is_saved_as_a_real_benchmark(as_if_real, monkeypatch):
    """The function that saves the gate checks for itself, whoever calls it."""
    inputs, config = pr.prepare(0, 120, None)
    monkeypatch.setattr(pr, "measure_known", lambda *_: pytest.fail("a rate was measured"))

    def refused(error, match, inputs=inputs, **changed):
        with pytest.raises(error, match=match):
            pr.run_benchmark(inputs, {**config, **changed})
    refused(ValueError, "120 pseudo-texts", n_boot=19)
    refused(RuntimeError, "do not belong", inputs_sha256="other")
    refused(RuntimeError, "do not belong", code_sha256="other")
    refused(RuntimeError, "do not belong", note="a setting nobody registered")
    refused(RuntimeError, "do not belong", inputs=made_up_inputs(*STRONG, k_pol=26))
    refused(ValueError, "incomplete input", inputs=pr.Inputs(inputs.languages, {}, inputs.tablets))
    for state in (["rongolab/cli.py"], None):
        monkeypatch.setattr(pr, "uncommitted_code", lambda: state)
        refused(RuntimeError, "code is not committed", uncommitted_code=state)
        refused(RuntimeError, "code is not committed")  # settings from before the change
    monkeypatch.setattr(pr, "uncommitted_code", lambda: [])
    assert not list(as_if_real.iterdir())
    earlier_run(as_if_real)
    refused(RuntimeError, "rules were fixed")
    assert len(list(as_if_real.iterdir())) == 1


def test_the_gate_is_a_benchmark_engine(as_if_real, capsys):
    results_dir = as_if_real
    cli.main(["benchmark", "--engines", "plain-rates", "--seed", "3"])
    [saved] = results_dir.glob("*-benchmark-plain-rates-seed3/gate.json")
    assert json.loads(saved.read_text())["passed"] and not list(results_dir.glob("*/plain_rates.json"))
    assert "at least 4" in capsys.readouterr().out


# --- the freeze -----------------------------------------------------------------------------

def test_a_run_needs_the_committed_rules(tmp_path):
    git = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.org", *a],
                                    cwd=tmp_path, check=True, capture_output=True)
    git("init", "-q")
    rules = tmp_path / "rules.md"
    rules.write_text("rules\n")
    with pytest.raises(RuntimeError, match="not committed"):
        pr.design_sha256(rules)
    git("add", "rules.md")
    git("commit", "-qm", "rules")
    assert pr.design_sha256(rules) == hashlib.sha256(b"rules\n").hexdigest()
    rules.write_text("other rules\n")
    with pytest.raises(RuntimeError, match="not committed"):
        pr.design_sha256(rules)


def test_a_run_records_uncommitted_code_and_not_its_own_results(tmp_path):
    git = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.org", *a],
                                    cwd=tmp_path, check=True, capture_output=True)
    code, res = tmp_path / "rongolab", tmp_path / "results"
    assert pr.uncommitted_code(tmp_path) is None  # no repository: nobody can tell
    (code / "corpus").mkdir(parents=True), res.mkdir()
    (code / "a.py").write_text("a = 1\n")
    git("init", "-q"), git("add", "."), git("commit", "-qm", "code")
    (res / "report.md").write_text("a result")
    assert pr.uncommitted_code(code) == []
    (code / "a.py").write_text("a = 2\n"), (code / "corpus" / "b.py").write_text("")
    assert pr.uncommitted_code(code) == ["rongolab/a.py", "rongolab/corpus/b.py"]


def test_the_code_hash_covers_every_python_file(tmp_path):
    (tmp_path / "corpus").mkdir()
    for name in ("cli.py", "results.py", "corpus/__init__.py"):
        (tmp_path / name).write_text(name)
    before = pr.code_sha256(tmp_path)
    (tmp_path / "notes.txt").write_text("not code")
    assert pr.code_sha256(tmp_path) == before
    for name in ("cli.py", "results.py", "corpus/__init__.py"):
        (tmp_path / name).write_text("changed")
        assert pr.code_sha256(tmp_path) != before
        (tmp_path / name).write_text(name)
    (tmp_path / "results.py").rename(tmp_path / "runs.py")  # the same bytes, in the same order, under another name
    assert pr.code_sha256(tmp_path) != before


def test_the_report_names_uncommitted_code():
    cfg = {"seed": 0, "n_boot": 1000, "design_sha256": "x" * 64, "code_sha256": "y" * 64, "made_up_inputs": False}
    assert "y" * 16 in pr._setting({**cfg, "uncommitted_code": []})
    assert "all committed" in pr._setting({**cfg, "uncommitted_code": []})
    assert "`rongolab/a.py`" in pr._setting({**cfg, "uncommitted_code": ["rongolab/a.py"]})
    assert "unknown" in pr._setting({**cfg, "uncommitted_code": None})


def earlier_run(folder, **config):
    d = folder / "20261221-000000-benchmark-plain-rates-seed0"
    d.mkdir()
    (d / "provenance.json").write_text(json.dumps({"config": {"design_sha256": "a", "made_up_inputs": False, **config}}))


def test_the_first_real_run_fixes_the_rules(results_dir):
    pr.check_rules_unchanged("b")  # nothing has been run
    earlier_run(results_dir)
    pr.check_rules_unchanged("a")
    with pytest.raises(RuntimeError, match="fixed"):
        pr.check_rules_unchanged("b")


def test_runs_on_made_up_text_do_not_fix_the_rules(results_dir):
    earlier_run(results_dir, made_up_inputs=True)
    pr.check_rules_unchanged("b")


def test_the_command_exists(monkeypatch, capsys, tmp_path):
    (tmp_path / "report.md").write_text("the report")
    monkeypatch.setattr(pr, "run_plain_rates",
                        lambda seed, partner: str(tmp_path) if (seed, partner) == (1, "first") else None)
    cli.main(["plain-rates", "--seed", "1", "--with", "first"])
    assert "the report" in capsys.readouterr().out
