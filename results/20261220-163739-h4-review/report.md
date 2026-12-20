# H4 independent replicate audit

> Context (rule 3): the repetition features are part of Test A, validated in `20261220-152801-benchmark` (distorted scripts, group identified with own language removed 0.78 [0.61, 0.92], chance 0.33). This experiment measures, it does not classify; its own checks are the synthetic tests in `tests/test_repetition.py` and the substitution-invariance check below.

Intervals are 95% bootstrap percentiles. K1 uses independent jobs paired by index.
See the input reports for shuffles, random substitutions and control languages.
Genre, modern translations, differing line units and small samples limit interpretation.

| Seed | Version | Quechua / tablets | Kalevala / tablets | K5 | Kalevala / Rapa Nui |
|---|---|---|---|---|---|
| 0 | raw | 0.07559 [0.03642–0.14411] | 0.16507 [0.08658–0.31803] | none | 0.82638 [0.45798–1.56928] |
| 0 | clean | 0.12581 [0.06372–0.23367] | 0.27354 [0.14486–0.49107] | fin_chant | 0.82638 [0.45798–1.56928] |
| 0 | simple | 0.33930 [0.17418–0.56227] | 0.73614 [0.39855–1.26323] | rap, haw_chant, quz_ritual, fin_chant | 0.82638 [0.45798–1.56928] |
| 1 | raw | 0.07511 [0.03484–0.14414] | 0.16689 [0.08619–0.31894] | fin_chant | 0.84278 [0.44112–1.56222] |
| 1 | clean | 0.12153 [0.05994–0.23492] | 0.26925 [0.14594–0.49141] | fin_chant | 0.84278 [0.44112–1.56222] |
| 1 | simple | 0.32927 [0.16634–0.55257] | 0.72582 [0.41690–1.22649] | rap, haw_chant, quz_ritual, fin_chant | 0.84278 [0.44112–1.56222] |
| 2 | raw | 0.07601 [0.03493–0.14593] | 0.16901 [0.08629–0.31555] | none | 0.83902 [0.45766–1.57260] |
| 2 | clean | 0.12260 [0.05946–0.21792] | 0.26917 [0.14636–0.47144] | fin_chant | 0.83902 [0.45766–1.57260] |
| 2 | simple | 0.33016 [0.15874–0.56127] | 0.71912 [0.41082–1.20966] | rap, haw_chant, quz_ritual, fin_chant | 0.83902 [0.45766–1.57260] |
