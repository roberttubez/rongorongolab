"""Tests for the H4 repetition experiment and the genre-matched corpora, with known answers."""

import math
import random

import numpy as np
import pytest

from rongolab.corpus import GAP, Corpus
from rongolab.corpus.genre import (GENRES, emerson_lines, grey_lines, kalevala_lines, load_genre,
                                   ore_lines, ore_normalise)
from rongolab.corpus.languages import load_language
from rongolab.corpus.rongorongo import load_corpus
from rongolab.experiments.repetition import (CALENDAR, Sampler, decide, interval, mask_lines,
                                             paired, relabel, rep_stats, shuffle_within_lines,
                                             summarise, unit_lines, word_level)
from rongolab.stats import features


def _iid(n, k, rng):
    return [[str(rng.randrange(k)) for _ in range(n)]]


# --- measures -------------------------------------------------------------------------------

def test_rep_stats_match_test_a_features():
    """The experiment must measure exactly what Test A calls rep1/rep2(_excess)."""
    for lines in (load_language("mri").unit_lines()[:40], load_corpus("raw").unit_lines()[:60],
                  _iid(3000, 30, random.Random(0))):
        a, b = rep_stats(lines), features(lines)
        for k in ("rep1", "rep2", "rep1_excess", "rep2_excess"):
            assert a[k] == pytest.approx(b[k], rel=1e-12), k


def test_relabelling_signs_changes_nothing_and_keeps_gaps():
    lines = load_corpus("raw").unit_lines()
    assert any(GAP in l for l in lines)
    ciph = relabel(lines, random.Random(3))
    assert [l.count(GAP) for l in ciph] == [l.count(GAP) for l in lines]
    assert rep_stats(ciph) == pytest.approx(rep_stats(lines), rel=1e-12)


def test_independent_tokens_repeat_at_chance():
    s = rep_stats(_iid(60000, 25, random.Random(1)))
    assert s["rep1_excess"] == pytest.approx(1.0, abs=0.06)
    assert s["rep2_excess"] == pytest.approx(1.0, abs=0.06)


def test_long_run_share_known_answer():
    # runs: aaa (2 identical neighbours, in a long run), cc (1, short run)
    s = rep_stats([["a", "a", "a", "b", "c", "c", "d"]])
    assert s["rep1"] == pytest.approx(3 / 6)
    assert s["long_run_share"] == pytest.approx(2 / 3)
    # gaps break runs
    assert rep_stats([["a", "a", GAP, "a", "a"]])["long_run_share"] == 0
    assert math.isnan(rep_stats([["a", "b", "c"]])["long_run_share"])


def test_within_line_shuffle_keeps_composition_and_gaps_and_kills_order():
    rng = random.Random(2)
    line = [s for i in range(300) for s in (str(i % 30),) * 2]  # every sign written twice
    lines = [line[:300] + [GAP] + line[300:]]
    sh = shuffle_within_lines(lines, rng)
    assert sorted(sh[0]) == sorted(lines[0]) and sh[0].index(GAP) == 300
    real, null = rep_stats(lines), rep_stats(sh)
    assert real["rep1_excess"] > 10
    assert null["rep1_excess"] == pytest.approx(1.0, abs=0.5)


# --- sampling and masking ---------------------------------------------------------------------

def test_sampler_is_length_matched_deterministic_and_keeps_breaks():
    c = Corpus("t", "x", [[("a", "b"), ("c",)], [("d", "e", "f")], [("g",)]])
    s = Sampler(c)
    r1 = s.replicate(12, 3, random.Random(5))
    r2 = s.replicate(12, 3, random.Random(5))
    assert r1 == r2
    assert sum(len(w) for l in r1 for w in l) == 12
    # a window never joins two source lines: "c" is never followed by "d" inside one line
    for _ in range(200):
        for line in unit_lines(s.window(5, random.Random(_))):
            assert ("c", "d") not in list(zip(line, line[1:]))
            assert ("g", "a") not in list(zip(line, line[1:]))  # wrap-around is a break too


def test_calendar_mask_removes_exactly_ca6_to_ca9():
    full = load_corpus("clean")
    masked = mask_lines(full, CALENDAR)
    assert len(full.lines) - len(masked.lines) == 4
    assert not set(CALENDAR) & set(masked.meta["line_ids"])


def test_masking_a_planted_count_passage_restores_the_baseline():
    """Positive control for the notation explanation: plant calendar-like runs, then mask them."""
    base = load_language("haw")
    ids = [f"L{i}" for i in range(len(base.lines))]
    planted = [[("ma",)] * 8 + [("ka",)] * 8] * 12
    c = Corpus("p", "x", base.lines + planted, {"line_ids": ids + [f"P{i}" for i in range(12)]})
    with_runs, clean = rep_stats(c.unit_lines()), rep_stats(base.unit_lines())
    assert with_runs["rep1_excess"] > 1.5 * clean["rep1_excess"]
    assert with_runs["long_run_share"] > clean["long_run_share"]
    masked = rep_stats(mask_lines(c, {f"P{i}" for i in range(12)}).unit_lines())
    assert masked["rep1_excess"] == pytest.approx(clean["rep1_excess"])


def test_word_level_turns_words_into_single_units():
    c = word_level(Corpus("w", "x", [[("ki", "a"), ("ki", "a")]]))
    assert c.unit_lines() == [["ki.a", "ki.a"]]


# --- intervals and decision rules -------------------------------------------------------------

def test_paired_ratio_and_difference():
    a, b = np.full(400, 2.0), np.full(400, 4.0)
    r = paired(a, b, "ratio")
    assert r["median"] == pytest.approx(0.5) and r["p_ge"] == 0
    d = paired(b, a, "diff")
    assert d["lo"] == pytest.approx(2.0) and d["p_ge"] == 1
    assert interval([math.nan, 1.0, 3.0])["n"] == 2


def _fake_raw(tab: float, masked: float, refs: dict[str, float], n: int = 300, seed: int = 0):
    """Replicate series with known centres: the decision rules must come out as designed."""
    from rongolab.experiments.repetition import GENRE_REFS, UDHR_REFS, VERSIONS
    rs = np.random.default_rng(seed)

    def series(m):
        return {k: list(rs.normal(m, 0.02 * m, n)) for k in
                ("rep1_excess", "rep2_excess", "rep1", "rep2", "long_run_share")}

    raw = {}
    for v in VERSIONS:
        for cond, m in (("unmasked", tab), ("calendar_masked", masked), ("no_C", masked)):
            raw[f"tablets/{v}/{cond}"] = {"real": series(m), "shuffled": series(1.0), "distorted": None}
    for c in GENRE_REFS + UDHR_REFS:
        for unit in ("syllable", "word"):
            raw[f"ref/{c}/{unit}"] = {"real": series(refs.get(c, 0.5)), "shuffled": series(1.0),
                                      "distorted": series(0.5) if unit == "syllable" else None}
    # Synthetic K2 pairs use the same index in the two known series.
    for v in VERSIONS:
        raw[f"tablets/{v}/unmasked"].update(
            matched=raw[f"tablets/{v}/calendar_masked"]["real"],
            matched_null=raw[f"tablets/{v}/calendar_masked"]["shuffled"], exposure=[True] * n)
    for r in raw.values():
        r.update(n_tokens_text=1, n_types_text=1, n_lines_text=1, substitution_invariant=True)
    return raw


def test_decision_rules_kill_genre_when_genre_texts_stay_low():
    raw = _fake_raw(tab=6.0, masked=5.5, refs={"quz_ritual": 1.0, "fin_chant": 1.2, "rap": 1.8})
    d = decide(raw, summarise(raw), "clean")
    assert d["K1"]["genre_rejected_by_SA"] and d["K1"]["genre_rejected_by_control"]
    assert not d["S1"]["genre_sufficient"]
    assert d["K3"]["persists_any"]
    assert d["K2"]["rep2_excess"]["exposed_drop"]["lo"] > 0
    assert not d["K2"]["rep2_excess"]["masked_reference_overlap"]


def test_decision_rules_accept_genre_when_a_control_chant_matches():
    raw = _fake_raw(tab=2.0, masked=1.9, refs={"quz_ritual": 2.0, "fin_chant": 2.1, "fin": 0.4})
    d = decide(raw, summarise(raw), "simple")
    assert not d["K1"]["genre_rejected_by_SA"]
    assert d["S1"]["genre_sufficient"]
    assert not d["K3"]["persists_any"]
    assert d["G1"]["delta"]["fin_chant"]["rep2_excess"]["lo"] > 0


# --- genre-matched corpora ------------------------------------------------------------------

def test_colonial_quechua_spelling_is_normalised():
    got = [ore_normalise(w) for w in
           "huarmi quiquin ccapac villac vnu Chriſtop huchaçapa animanmãmi quiſpichihuaicu".split()]
    assert got == ["warmi", "kikin", "qapak", "willak", "unu", "christop", "huchasapa",
                   "animanmanmi", "kispichiwaiku"]


def test_ore_lines_drop_rubrics_and_the_chunked_copy():
    text = ("text 9 Quechua Ore\nTitulo 10 (Q)\n"
            "Eſta platica ſe podra hazer a los Indios del pueblo\n"
            "Yayaicu hanacpachacunapi cac (56) Sutiiqui\n\nmuchaſqa cachun\n"
            "9Q1. Yayaicu hanacpachacunapi cac\n9Q2. Sutiiqui muchaſqa cachun\n")
    assert ore_lines([text]) == ["yayaiku hanakpachakunapi kak sutiiki muchasqa kachun"]


def test_polynesian_line_filters_drop_english_and_keep_chants():
    grey = "PREFACE.\nThe men who accomplished these things\n\nKo  te  rangi  e  tu  nei\n\n0  te  ata  i  nga  pae\nHE TANGI.\nE  tu  ra  e\n"
    assert grey_lines(grey) == ["Ko  te  rangi  e  tu  nei O  te  ata  i  nga  pae", "E  tu  ra  e"]
    body = ("*** START OF X ***\n  E ulu, e ulu, Kini o ke Akua!\n   5   Ulu Kane me Kanaloa!\n"
            "  Grow, grow, ye hosts of the gods!\n  Eia ka wai la\n*** END OF X ***\n")
    assert emerson_lines(body) == ["E ulu, e ulu, Kini o ke Akua! Ulu Kane me Kanaloa!", "Eia ka wai la"]
    kal = ("*** START OF X ***\nIntro 1849\n  Ensimmäinen runo\n\n  Mieleni minun tekevi,\n"
           "  aivoni ajattelevi\n\n  Toinen runo\n  Nousi vanha Väinämöinen\n*** END OF X ***\n")
    assert kalevala_lines(kal) == ["Mieleni minun tekevi, aivoni ajattelevi", "Nousi vanha Väinämöinen"]


def test_genre_corpora_load_and_are_large_enough():
    for code in GENRES:
        c = load_genre(code)
        assert c.n_tokens() > 15000, code
        assert c.group == {"mri_chant": "polynesian", "haw_chant": "polynesian",
                           "quz_ritual": "south_american", "fin_chant": "control"}[code]

@pytest.mark.parametrize("planted", [False, True])
def test_k2_detects_planted_calendar_with_matched_windows(monkeypatch, planted):
    from rongolab.experiments import repetition as rep

    # Each full-length draw contains the same background in both arms.
    # A planted line has many short runs of different signs.
    background = [(str(i % 10),) for i in range(100)]
    passage = [(str(i // 10),) for i in range(100)]
    ids = ["A1", "Ca6" if planted else "A2", "B1"]
    corpus = Corpus("synthetic", "rongorongo", [background, passage, background], {"line_ids": ids})
    monkeypatch.setattr(rep, "job_corpus", lambda *_: corpus)
    job = rep.Job("tablets", "raw", "unmasked", 100, False, 71)
    result = rep.run_job(job, 300, 1)
    raw = _fake_raw(2, 2, {}, n=100)
    raw[job.key] = result
    decision = decide(raw, summarise(raw), "raw")["K2"]
    for k in rep.PRIMARY:
        assert decision[k]["exposed_drop"]["n"] == (100 if planted else 0)
        assert decision[k]["exposed"] == (100 if planted else 0)
        if planted:
            assert decision[k]["drop"]["lo"] > 0
            assert result["matched"][k] == [0] * 100
        else:
            assert result["matched"][k] == result["real"][k]
            assert result["matched_null"][k] == result["shuffled"][k]


@pytest.mark.parametrize("shuffled_effect", [False, True])
def test_sparse_exposure_separates_local_drop_from_shuffle(shuffled_effect):
    raw = _fake_raw(2, 2, {}, n=100)
    draws = raw["tablets/raw/unmasked"]
    draws["exposure"] = [i % 4 == 0 for i in range(100)]
    for k in ("rep1_excess", "rep2_excess"):
        draws["real"][k] = [4 if hit else 2 for hit in draws["exposure"]]
        draws["matched"][k] = [2] * 100
        draws["shuffled"][k] = [3 if hit and shuffled_effect else 1 for hit in draws["exposure"]]
        draws["matched_null"][k] = [1] * 100
    for d in decide(raw, summarise(raw), "raw")["K2"].values():
        assert d["drop"]["median"] == 0
        assert d["exposed"] == d["exposed_net_drop"]["n"] == 25
        assert d["exposed_drop"]["lo"] == 2
        assert d["exposed_net_drop"]["median"] == (0 if shuffled_effect else 2)
        assert "calendar_contributes" not in d


# --- H4b: registered blank-line boundaries and Quechua cleaning ------------------------------

def test_blank_lines_end_a_line_only_when_asked():
    grey = "Ko  te  rangi  e\n\nKo  te  ata  e\nE  tu  ra  e\n"
    assert grey_lines(grey) == ["Ko  te  rangi  e Ko  te  ata  e E  tu  ra  e"]
    assert grey_lines(grey, blank_breaks=True) == ["Ko  te  rangi  e", "Ko  te  ata  e E  tu  ra  e"]
    body = "*** START OF X ***\n  E ulu, e ulu\n\n  Ulu Kane me Kanaloa!\n*** END OF X ***\n"
    assert emerson_lines(body, blank_breaks=True) == ["E ulu, e ulu", "Ulu Kane me Kanaloa!"]
    kal = ("*** START OF X ***\n  Ensimmäinen runo\n\n  Mieleni minun tekevi,\n\n"
           "  aivoni ajattelevi\n*** END OF X ***\n")
    assert kalevala_lines(kal, blank_breaks=True) == ["Mieleni minun tekevi,", "aivoni ajattelevi"]
    ore = "text 9\nTitulo 10 (Q)\nYayaicu cac\n \nmuchaſqa cachun\n"
    assert ore_lines([ore]) == ["yayaiku kak muchasqa kachun"]
    assert ore_lines([ore], blank_breaks=True) == ["yayaiku kak", "muchasqa kachun"]


@pytest.mark.parametrize("raw, fixed", [
    ("quiſpi(249)chiſſunqui cachun", "kispichissunki kachun"),          # page marker inside a word
    ("chaſquiſcan- (56) mantaca cachun", "chaskiskanmantaka kachun"),    # hyphen + page marker
    ("gracia-\n(58) huan tac", "grasiawan tak"),                         # hyphen at a page break
    ("fiesta-kuna cachun", "fiestakuna kachun"),                         # hyphen inside a word
    ("paymi ſ?yacuy cachun", "paymi syakuy kachun"),                     # unreadable letter
    ("mana (134) cachun", "mana kachun"),                                # marker between words stays a break
    ("canqui? Manam", "kanki manam"),                                    # a real question mark too
])
def test_fixed_quechua_cleaning_keeps_interrupted_words_whole(raw, fixed):
    assert ore_lines([f"text 9\nTitulo 10 (Q)\n{raw}\n"], fix_cleaning=True) == [fixed]


@pytest.mark.parametrize("heading", ["Quichhua ", "En la lengua Quichhua", "En la lengua general Quichhua."])
def test_fixed_quechua_cleaning_drops_language_headings(heading):
    text = f"text 9\nTitulo 10 (Q)\n{heading}\nYayaicu cac\n"
    assert ore_lines([text], fix_cleaning=True) == ["yayaiku kak"]


def test_fixed_quechua_cleaning_does_not_change_which_lines_count_as_spanish():
    """Text L3: 3 Spanish words of 16 are kept; joining the Quechua words must not make it 3 of 10."""
    text = ("text L3\nTercero 150 (Q)\ndomingo kuna-pi, fiesta-kuna-pi-pas llamca-q-chu canqii? "
            "(en los llanos del arcobispado)\n")
    assert ore_lines([text]) == [
        "domingo kuna pi fiesta kuna pi pas llamka q chu kanqii en los llanos del arkobispado"]
    assert ore_lines([text], fix_cleaning=True) == [
        "domingo kunapi fiestakunapipas llamkaqchu kanqii en los llanos del arkobispado"]


def test_genre_variants_change_only_what_they_should():
    def words(c):
        return [w for l in c.lines for w in l]

    for code in GENRES:
        old, blank = load_genre(code), load_genre(code, blank_breaks=True)
        assert words(blank) == words(old), code  # the same text, only cut into more lines
        assert len(blank.lines) > len(old.lines), code
        fixed = load_genre(code, fix_cleaning=True)
        assert (fixed.lines == old.lines) == (code != "quz_ritual"), code


# --- H4b: the boundary re-run ------------------------------------------------------------------

def test_job_variant_changes_the_text_but_not_the_random_stream():
    from rongolab.experiments.repetition import Job, job_corpus, run_job
    old = Job("ref", "quz_ritual", "syllable", 3, False, 0)
    new = Job("ref", "quz_ritual", "syllable", 3, False, 0, blank_breaks=True, fix_cleaning=True)
    assert old.key == new.key
    assert len(job_corpus(new).lines) > len(job_corpus(old).lines)
    # texts without a variant give the same replicates in every arm
    a = Job("ref", "mri", "syllable", 3, False, 0)
    b = Job("ref", "mri", "syllable", 3, False, 0, blank_breaks=True, fix_cleaning=True)
    assert run_job(a, 300, 3) == run_job(b, 300, 3)


def test_changed_flags_need_two_of_three_seeds():
    from rongolab.experiments.boundary import changed_flags
    base = [{"raw": {"K1": True, "K4": False, "x": 1.5}}] * 3
    arm = [{"raw": {"K1": False, "K4": True, "x": 9.0}}, {"raw": {"K1": False, "K4": False, "x": 9.0}},
           {"raw": {"K1": True, "K4": False, "x": 9.0}}]
    out = changed_flags(base, arm)
    assert out["changed"] == {"raw/K1": {"from": [True] * 3, "to": [False, False, True]}}
    assert out["seed_dependent"] == {"raw/K4": {"from": [False] * 3, "to": [True, False, False]}}
    assert out["compared"] == 2  # numbers are not yes/no results


def _arm_decisions(hi_sa, hi_c=0.3):
    return {v: {"K1": {"R_SA_rep2": {"median": 0.1, "lo": 0.05, "hi": hi_sa},
                       "R_C_rep2": {"median": 0.1, "lo": 0.05, "hi": hi_c}}}
            for v in ("raw", "clean", "simple")}


def test_b1_withdraws_the_verdict_only_with_two_of_three_seeds():
    from rongolab.experiments.boundary import k1_verdicts
    base = [_arm_decisions(0.2)] * 3
    two = k1_verdicts(base, [_arm_decisions(0.6), _arm_decisions(0.5), _arm_decisions(0.2)], "R_SA_rep2")
    assert two["clean"]["upper_bounds"] == [0.6, 0.5, 0.2]
    assert two["clean"]["original_rejected"] and two["clean"]["withdrawn"]
    one = k1_verdicts(base, [_arm_decisions(0.6), _arm_decisions(0.4), _arm_decisions(0.2)], "R_SA_rep2")
    assert not one["clean"]["withdrawn"]
    # the other direction: "not rejected" is withdrawn when the bound falls below 0.5
    up = k1_verdicts([_arm_decisions(0.6)] * 3, [_arm_decisions(0.3)] * 3, "R_SA_rep2")
    assert not up["simple"]["original_rejected"] and up["simple"]["withdrawn"]


def test_b5_shuffle_claim_compares_bounds():
    from rongolab.experiments.boundary import shuffle_claim
    def summ(tab_lo, ref_hi):
        s = {f"tablets/{v}/unmasked": {"rep1_excess_shuffled": {"median": 9, "lo": tab_lo, "hi": 10}}
             for v in ("raw", "clean", "simple")}
        s["ref/a/syllable"] = {"rep1_excess_shuffled": {"median": 1, "lo": 0.5, "hi": 1.1}}
        s["ref/b/syllable"] = {"rep1_excess_shuffled": {"median": 1, "lo": 0.5, "hi": ref_hi}}
        s["ref/b/word"] = {"rep1_excess_shuffled": {"median": 1, "lo": 0.5, "hi": 99.0}}  # not used
        return s
    out = shuffle_claim([summ(2.0, 1.5), summ(2.0, 1.5), summ(2.0, 2.5)])
    assert out["raw"]["stands"] and out["raw"]["per_seed"] == [True, True, False]
    assert out["raw"]["top_ref"] == ["b", "b", "b"]
    assert not shuffle_claim([summ(2.0, 2.5)] * 3)["raw"]["stands"]


@pytest.mark.parametrize("masked, contributes, explains", [(1.0, True, True), (6.0, False, False)])
def test_h4b_applies_h4s_original_calendar_rule(masked, contributes, explains):
    """`decide` now gives no yes/no answer on the calendar; H4b's frozen design still needs the registered one."""
    from rongolab.experiments.boundary import flags, h4_decisions
    raw = _fake_raw(tab=6.0, masked=masked, refs={"rap": 1.0})
    out = h4_decisions(raw, summarise(raw))
    assert set(out) == {"raw", "clean", "simple"}
    for d in out.values():
        for k in ("rep1_excess", "rep2_excess"):
            assert d["K2"][k]["calendar_contributes"] is contributes
            assert d["K2"][k]["calendar_explains"] is explains
        assert isinstance(d["rule4"]["control_does_as_well"], bool)
    assert len(flags(out)) == 81  # the yes/no results compared in the stored H4b run


def test_replay_check_finds_a_changed_text():
    from rongolab.experiments.boundary import replay_differences
    r = {"real": {"rep1": [1.0, math.nan]}, "shuffled": {"rep1": [2.0]}, "distorted": None}
    same = {"real": {"rep1": [1.0, None]}, "shuffled": {"rep1": [2.0]}, "distorted": None}
    other = {**same, "shuffled": {"rep1": [2.1]}}
    assert replay_differences({"a": r, "b": r}, {"a": same, "b": other}) == ["b"]
    assert replay_differences({"a": r}, {}) == ["a"]


def test_variant_jobs_touch_only_texts_that_differ():
    from rongolab.experiments.boundary import variant_jobs
    from rongolab.experiments.repetition import make_jobs
    jobs = make_jobs(0, 5, 1)
    assert {j.name for j in variant_jobs(jobs, "cleaning")} == {"quz_ritual"}
    assert {j.name for j in variant_jobs(jobs, "both")} == set(GENRES)
    assert len(variant_jobs(jobs, "both")) == 2 * len(GENRES)  # syllable and word level


def test_k5_margin_counts_seeds_and_pools_replicates():
    from rongolab.experiments.boundary import k5_margin
    tab = [{"rep1_excess": [4.0, 5.0], "rep2_excess": [4.0, 5.0]}] * 2
    near = {"rep1_excess": [1.0, 4.5], "rep2_excess": [1.0, 4.5]}  # overlaps the tablets on both
    far = {"rep1_excess": [1.0, 2.0], "rep2_excess": [1.0, 4.5]}  # rep1 stays below
    out = k5_margin(tab, [near, far])
    assert out["per_seed"] == [True, False] and out["share"] == 0.5
    assert out["pooled"]["rep1_excess"]["ref_hi"] == pytest.approx(np.percentile([1, 4.5, 1, 2], 97.5))
    assert out["pooled"]["rep1_excess"]["tablets_lo"] == pytest.approx(np.percentile([4, 5, 4, 5], 2.5))
    assert out["pooled_yes"] == (out["pooled"]["rep1_excess"]["ref_hi"] >= out["pooled"]["rep1_excess"]["tablets_lo"]
                                 and out["pooled"]["rep2_excess"]["ref_hi"] >= out["pooled"]["rep2_excess"]["tablets_lo"])
