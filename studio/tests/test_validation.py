import json
from collections import Counter
from math import log2

import numpy as np
import pytest

from rongostudio.__main__ import classify, inventory, make_folds
from rongostudio.corpus import (N, ROOT, UDHR, articles, blocks, glyph, grams,
                             load_tablets, screen, units)
from rongostudio.experiments.validation import (SEEDS, compare, conditions, distance,
                                              encode, evaluate, features, interval,
                                              projection, upper)


def test_known_patterns():
    a = list(range(N))
    x = encode([a, ['x'] * N, ['a', 'b'] * (N // 2)])
    np.testing.assert_allclose(features(x), [
        [log2(N), 1/N, 0, 0, 0, 0, 0, 0],
        [0, 1, 1, 1, 1, 22/23, 21/22, 0],
        [1, .5, 0, 1, 1/3, 21/23, 20/22, 1]
    ])


def test_independent_scalar_reference():
    rows = np.random.default_rng(8).integers(0, 7, size=(35, N))
    def scalar(row):
        freq = [n/N for n in Counter(row).values()]
        def lag(k):
            return sum(a == b for a, b in zip(row, row[k:])) / (N-k)
        def reuse(k):
            seen = {tuple(row[i:i+k]) for i in range(N-k+1)}
            return 1 - len(seen)/(N-k+1)
        abab = sum(a == c and b == d and a != b for a,b,c,d in
                   zip(row,row[1:],row[2:],row[3:])) / (N-3)
        return [-sum(p*log2(p) for p in freq), max(freq), lag(1), lag(2),
                (lag(3)+lag(4)+lag(5))/3, reuse(2), reuse(3), abab]
    np.testing.assert_allclose(features(encode(rows)), [scalar(r) for r in rows])
    np.testing.assert_array_equal(features(encode(rows)), features(encode(80 - rows)))


def test_breaks_and_tokenization():
    assert blocks([['a']*23 + [None] + ['b']*23, ['c']*23]) == []
    assert blocks([range(48)]) == [tuple(range(24)), tuple(range(24,48))]
    for token in ('?', '000!', '004.000!', '20?', '(10', '20)!'):
        assert glyph(token, 'raw') is None
    assert glyph('6', 'simple') == '006'
    assert glyph('1.22a*', 'raw') == '001.022a'
    assert units('kiakia ka', 'rap', 'syllable') == ['ki','a','ki','a','ka']
    assert units('İŞ I', 'tur', 'letter') == ['i','ş','ı']
    assert units("MĀORI 95 ta’ata", 'tah','word') == ['māori',"ta'ata"]
    assert inventory({'x':['a','b',None]}) == dict(lines=1, tokens=2, gaps=1, types=2, entropy=1)


def test_articles():
    assert len(UDHR) == 15
    for k in UDHR:
        parts = articles(k)
        assert len(parts) == 30 and all(parts)
        assert not set(parts[:18]).intersection(parts[18:])
    assert '弟23条' not in ''.join(articles('jpn'))


def test_parallel_line_filter_all_transcriptions():
    fake = {v: {k:{k+'1':[k]*N} for k in 'ABGHPQK'} for v in ('raw','clean','simple')}
    fake['simple']['A']['A1'][:8] = ['B']*8
    keep, omitted = screen(fake)
    assert keep == list("ABGP")
    assert omitted == {'A':['A1'],'B':['B1'],'G':[],'P':[]}


def test_no_cross_object_eight_grams():
    data = load_tablets()
    folds, removed = make_folds(data)
    for v, tabs in data.items():
        seen = set()
        assert set(folds[v]) == set('ABCEGPRS')
        for k in folds[v]:
            local = {g for line, row in tabs[k].items() if line not in removed[k] for g in grams(row, 8)}
            assert local.isdisjoint(seen)
            seen.update(local)


def test_weight_clamping_and_leave_one_out():
    centers = np.array([[0.], [1.], [3.]])
    x = np.array([[[0.], [0.5], [1.]]])
    scores, w = conditions(x, centers, centers)
    np.testing.assert_allclose(w, [[.75, .5, .25]])
    np.testing.assert_allclose(scores[0,:,3], [.75, 0, .75])
    x[0,0,0] = 10
    assert conditions(x, centers, centers)[1][0,0] == .75
    np.testing.assert_allclose(projection(np.array([[-2.], [5.]]), centers), [0, 1])
    assert distance(np.array([0., 0.]), np.array([3., 4.])) == pytest.approx(5/np.sqrt(2))


def test_gate_and_uncertainty():
    with pytest.raises(ValueError, match='gate'):
        compare({}, {'passed':False}, None, SEEDS)
    assert interval(np.arange(101)) == [2.5,97.5]
    assert upper(np.array([1,2,3]),2) == .75
    assert upper(np.array([1,2,3]),4) == .25
    r = dict(delta=1, deltaCI=[.2,1.2], controlWins=False, panelControlWins=True,
             closerThanShuffle=True, p=.005, blendCI=[0,0])
    assert classify(dict(raw=r, clean=r, simple=r))['status'] == 'Inconclusive'


def test_repeatable_benchmark():
    first, _ = evaluate('word', SEEDS)
    second, _ = evaluate('word', SEEDS)
    assert first == second
    assert first['chance'] == 1/14
    assert 'jpn' not in first['codes']


def test_output_consistency():
    report=json.loads((ROOT/'results/profiles-41-137-811/report.json').read_text())
    for u, versions in report['results'].items():
        assert report['benchmark'][u]['passed']
        assert set(versions) == {'raw','clean','simple'}
        for r in versions.values():
            assert len(r['nullDelta']) == report['draws']
            np.testing.assert_allclose(np.mean(r['byTablet'],axis=0),r['scores'])
            assert r['delta'] == pytest.approx(r['scores'][1]-r['scores'][0])
            assert r['blendGain'] == pytest.approx(min(r['scores'][:2])-r['scores'][3])


def test_independent_audit_reference():
    from rongostudio.metric_audit import reference
    ab = reference([list("ab" * 50)])
    assert ab["h_cond"] == 0
    assert ab["log_types"] == pytest.approx(np.log(2))
    assert ab["rep1"] == 0 and ab["rep2"] == 1
    assert ab["rep3gram"] == ab["rep5gram"] == 1
    assert ab["zipf_slope"] == pytest.approx(0, abs=1e-12)
    assert ab["h1"] == pytest.approx(1+1/(200*np.log(2)))


def test_unseen_panel_excludes_both_quechua_varieties():
    from rongostudio.experiments.validation import unseen_panel
    bank = np.array([[[0]], [[1]], [[0]], [[20]], [[21]]], dtype=float)
    labels = np.array([0, 1, 1, 1, 2])
    codes = ['mri','quz','quy','arn','eus']
    assert unseen_panel(np.array([2.]), 1, bank, labels, codes) == 0
    bank[1:3] = 100.0
    assert unseen_panel(np.array([2.]), 1, bank, labels, codes) == 0
