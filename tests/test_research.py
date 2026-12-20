"""Tests for the research engines, on data where the right answer is known."""

import random
from collections import Counter

import numpy as np
import pytest

from rongolab.anneal import _State, decipher_gain, glyph_text, mapping_accuracy, score
from rongolab.cipher import Distortion, encipher
from rongolab.corpus import GAP, Corpus
from rongolab.corpus.languages import LANGUAGES, load_language, syllabify, tokenize
from rongolab.corpus.rongorongo import (_norm_raw_token, check_no_parallel_leak, load_corpus)
from rongolab.lm import BigramLM
from rongolab.stats import FEATURES, feature_vector, features


# --- corpora -------------------------------------------------------------------------------

def test_polynesian_morae():
    spec = LANGUAGES["mri"]
    assert syllabify(tokenize("whakaaro", spec), spec) == ["wha", "ka", "a", "ro"]
    assert syllabify(tokenize("tangata", spec), spec) == ["ta", "nga", "ta"]


def test_quechua_closed_syllables_and_ejectives():
    spec = LANGUAGES["quz"]
    assert tokenize("ch'aska", spec) == ["ch'", "a", "s", "k", "a"]
    assert syllabify(tokenize("ch'aska", spec), spec) == ["ch'as", "ka"]
    assert syllabify(tokenize("runakuna", spec), spec) == ["ru", "na", "ku", "na"]


def test_raw_token_normalisation():
    assert _norm_raw_token("380.1") == "380.001"
    assert _norm_raw_token("69*") == "069"
    assert _norm_raw_token("?") == GAP
    assert _norm_raw_token("000!") == GAP


def test_all_corpora_load():
    for v in ("raw", "clean", "simple"):
        assert load_corpus(v).n_tokens() > 5000
    for code in LANGUAGES:
        assert load_language(code).n_tokens() > 2500, code


def test_parallel_texts_cannot_straddle_a_split():
    check_no_parallel_leak(["A", "B", "P"], ["C", "D"])
    with pytest.raises(ValueError):
        check_no_parallel_leak(["A", "H"], ["Q"])


# --- structural statistics -----------------------------------------------------------------

def test_features_are_invariant_to_plain_substitution():
    """The whole point of Test A: relabelling the signs changes nothing."""
    corpus = load_language("mri")
    ciph = encipher(corpus, random.Random(0))
    a = feature_vector(corpus.unit_lines())
    b = feature_vector(ciph.corpus.unit_lines())
    assert np.allclose(a, b)


def test_reduplication_feature():
    # 20 signs, each written twice in a row: half of all adjacent pairs are doubles
    lines = [[str(i % 20) for i in range(400) for _ in range(2)]]
    f = features(lines)
    assert f["rep1"] == pytest.approx(400 / 799)
    assert f["rep1_excess"] > 5  # chance of a double is 1/20
    # four signs in strict rotation: no doubling at all
    assert features([["a", "b", "c", "d"] * 50])["rep1"] == 0


def test_gaps_break_ngrams():
    f1 = features([["a", "b"] * 60])
    f2 = features([["a", GAP, "b", GAP] * 60])
    assert f1["h_cond"] < 0.1 and f2["h_cond"] == pytest.approx(f2["h1"], rel=0.05)


# --- cipher ----------------------------------------------------------------------------------

def test_cipher_key_decodes_back_to_the_original():
    corpus = load_language("haw")
    d = Distortion(allograph_rate=0.3, ligature_rate=0.3, logogram_rate=0.5)
    ciph = encipher(corpus, random.Random(3), d)
    decoded = [s for l in ciph.corpus.unit_lines() for g in l for s in ciph.key[g]]
    assert decoded == [u for l in corpus.unit_lines() for u in l]


def test_distortions_add_signs():
    corpus = load_language("haw")
    plain = encipher(corpus, random.Random(1))
    messy = encipher(corpus, random.Random(1), Distortion(0.4, 3, 0.4, 30, 0.5, 40, 0.0))
    assert len(messy.key) > 2 * len(plain.key)


# --- annealing ------------------------------------------------------------------------------

def test_incremental_delta_is_exact():
    corpus = load_language("rar")
    lm = BigramLM(corpus.unit_lines())
    gt = glyph_text(encipher(corpus, random.Random(0)).corpus.unit_lines(), top_k=30)
    rs = np.random.default_rng(0)
    m = rs.integers(0, len(lm), size=len(gt.glyphs))
    st = _State(gt, lm, m)
    for _ in range(50):
        g, s = int(rs.integers(len(gt.glyphs))), int(rs.integers(len(lm)))
        before = score(gt, lm, st.m)
        d = st.delta(g, s)
        st.apply(g, s)
        assert score(gt, lm, st.m) - before == pytest.approx(d, abs=1e-6)


def test_annealing_recovers_a_plain_polynesian_cipher():
    ref, test = load_language("mri").split_halves()
    rng = random.Random(1)
    ciph = encipher(test.subsample(1500, rng), rng)
    lines = ciph.corpus.unit_lines()
    g = decipher_gain(lines, BigramLM(ref.unit_lines()), seed=0, n_iter=20000)
    acc = mapping_accuracy(g.mapping, ciph.key, Counter(t for l in lines for t in l))
    assert acc > 0.8
    assert g.gain > 0.5  # real order is explained far better than shuffled order


def test_shuffled_text_has_no_gain():
    ref, test = load_language("mri").split_halves()
    rng = random.Random(2)
    lines = [list(l) for l in test.subsample(1500, rng).unit_lines()]
    for l in lines:
        rng.shuffle(l)
    g = decipher_gain(lines, BigramLM(ref.unit_lines()), seed=0, n_iter=10000)
    assert abs(g.gain) < 0.15
