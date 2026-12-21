# H4b, post hoc: K5 in raw with more seeds

> Context (rule 3): the repetition features are part of Test A, validated in `20261220-152801-benchmark` (distorted scripts, group identified with own language removed 0.78 [0.61, 0.92], chance 0.33). This experiment measures, it does not classify; its own checks are the synthetic tests in `tests/test_repetition.py` and the substitution-invariance check below.

**Not pre-registered.** Added after K5 in raw changed in `repetition-boundary`. Question: do the blank lines cause that change, or does K5 sit so close to its line that the seed decides?

40 new seeds (100–139), 1000 pseudo-texts each. K5 in raw: does the Kalevala, with whole words as units, reach the tablets on both measures?

| Kalevala lines | Seeds with yes | Pooled rep1: Kalevala upper / tablets lower | Pooled rep2: Kalevala upper / tablets lower | Pooled answer |
|---|---|---|---|---|
| original | 34 of 40 | 2.900 / 2.710 | 9.069 / 5.676 | **yes** |
| blank | 33 of 40 | 2.880 / 2.710 | 9.011 / 5.676 | **yes** |
