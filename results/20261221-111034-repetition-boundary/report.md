# H4b: H4 with the registered blank-line boundaries and fixed Quechua cleaning

> Context (rule 3): the repetition features are part of Test A, validated in `20261220-152801-benchmark` (distorted scripts, group identified with own language removed 0.78 [0.61, 0.92], chance 0.33). This experiment measures, it does not classify; its own checks are the synthetic tests in `tests/test_repetition.py` and the substitution-invariance check below.

Seeds 0, 1, 2. Median and 95% interval over 1000 pseudo-texts of 1500 tokens, as in H4. Rules: `research/hypotheses/H4b-boundary-sensitivity.md` (SHA-256 `3a588540acfc4d18…`).

Arms: `original` = the texts H4 used; `blank` = blank lines end a line; `cleaning` = Quechua cleaning fixed; `both` = the primary arm.

**H4 is robust to the two flaws (no decision changes in the `both` arm): no.**

## 1. Does the original arm reproduce the stored H4 runs?

| Seed | Stored run | Texts compared | Different |
|---|---|---|---|
| 0 | 20261220-160630-repetition | 49 | 0 |
| 1 | 20261220-160640-repetition | 49 | 0 |
| 2 | 20261220-163559-repetition | 49 | 0 |

## 2. The genre texts in each arm

| Text | Arm | Lines | Words | Syllables | Median syllables per line |
|---|---|---|---|---|---|
| mri_chant | original | 1,720 | 63,777 | 122,869 | 38 |
| mri_chant | blank | 10,229 | 63,777 | 122,869 | 9 |
| mri_chant | cleaning | 1,720 | 63,777 | 122,869 | 38 |
| mri_chant | both | 10,229 | 63,777 | 122,869 | 9 |
| haw_chant | original | 192 | 12,238 | 22,207 | 92 |
| haw_chant | blank | 252 | 12,238 | 22,207 | 66 |
| haw_chant | cleaning | 192 | 12,238 | 22,207 | 92 |
| haw_chant | both | 252 | 12,238 | 22,207 | 66 |
| quz_ritual | original | 70 | 9,218 | 29,218 | 155 |
| quz_ritual | blank | 95 | 9,218 | 29,218 | 136 |
| quz_ritual | cleaning | 70 | 9,198 | 29,216 | 155 |
| quz_ritual | both | 94 | 9,198 | 29,216 | 137 |
| fin_chant | original | 50 | 68,189 | 189,581 | 3,537 |
| fin_chant | blank | 55 | 68,189 | 189,581 | 3,355 |
| fin_chant | cleaning | 50 | 68,189 | 189,581 | 3,537 |
| fin_chant | both | 55 | 68,189 | 189,581 | 3,355 |

## 3. B1: K1 with the Quechua liturgy

Ratio Quechua liturgy / unmasked tablets, `rep2_excess`. Genre is rejected if the upper bound is below 0.5.

| Transcription | Arm | seed 0 | seed 1 | seed 2 | Verdict withdrawn |
|---|---|---|---|---|---|
| raw | original | 0.076 [0.036–0.144] | 0.075 [0.035–0.144] | 0.076 [0.035–0.146] | – |
| raw | blank | 0.073 [0.035–0.145] | 0.075 [0.035–0.147] | 0.077 [0.037–0.141] | no |
| raw | cleaning | 0.075 [0.038–0.154] | 0.074 [0.035–0.141] | 0.078 [0.035–0.155] | no |
| raw | both | 0.074 [0.037–0.152] | 0.075 [0.035–0.149] | 0.076 [0.037–0.147] | no |
| clean | original | 0.126 [0.064–0.234] | 0.122 [0.060–0.235] | 0.123 [0.059–0.218] | – |
| clean | blank | 0.121 [0.058–0.227] | 0.124 [0.062–0.216] | 0.125 [0.063–0.220] | no |
| clean | cleaning | 0.122 [0.061–0.237] | 0.122 [0.059–0.236] | 0.126 [0.063–0.238] | no |
| clean | both | 0.123 [0.061–0.234] | 0.123 [0.058–0.226] | 0.124 [0.059–0.232] | no |
| simple | original | 0.339 [0.174–0.562] | 0.329 [0.166–0.553] | 0.330 [0.159–0.561] | – |
| simple | blank | 0.328 [0.170–0.572] | 0.329 [0.172–0.570] | 0.334 [0.165–0.577] | no |
| simple | cleaning | 0.335 [0.165–0.579] | 0.328 [0.164–0.594] | 0.339 [0.167–0.615] | no |
| simple | both | 0.335 [0.166–0.594] | 0.331 [0.157–0.562] | 0.337 [0.156–0.559] | no |

## 4. B2: K1 with the Kalevala

Ratio Kalevala / unmasked tablets, `rep2_excess`. Genre is rejected if the upper bound is below 0.5.

| Transcription | Arm | seed 0 | seed 1 | seed 2 | Verdict withdrawn |
|---|---|---|---|---|---|
| raw | original | 0.165 [0.087–0.318] | 0.167 [0.086–0.319] | 0.169 [0.086–0.316] | – |
| raw | blank | 0.166 [0.084–0.304] | 0.164 [0.078–0.309] | 0.167 [0.084–0.309] | no |
| raw | cleaning | 0.165 [0.087–0.318] | 0.167 [0.086–0.319] | 0.169 [0.086–0.316] | no |
| raw | both | 0.166 [0.084–0.304] | 0.164 [0.078–0.309] | 0.167 [0.084–0.309] | no |
| clean | original | 0.274 [0.145–0.491] | 0.269 [0.146–0.491] | 0.269 [0.146–0.471] | – |
| clean | blank | 0.272 [0.147–0.495] | 0.266 [0.139–0.495] | 0.270 [0.142–0.468] | no |
| clean | cleaning | 0.274 [0.145–0.491] | 0.269 [0.146–0.491] | 0.269 [0.146–0.471] | no |
| clean | both | 0.272 [0.147–0.495] | 0.266 [0.139–0.495] | 0.270 [0.142–0.468] | no |
| simple | original | 0.736 [0.399–1.263] | 0.726 [0.417–1.226] | 0.719 [0.411–1.210] | – |
| simple | blank | 0.746 [0.396–1.225] | 0.718 [0.361–1.214] | 0.722 [0.368–1.229] | no |
| simple | cleaning | 0.736 [0.399–1.263] | 0.726 [0.417–1.226] | 0.719 [0.411–1.210] | no |
| simple | both | 0.746 [0.396–1.225] | 0.718 [0.361–1.214] | 0.722 [0.368–1.229] | no |

## 5. B3 and B4: every yes/no result compared with the original arm

**blank**: 81 yes/no results; 2 change in most seeds, 0 in a minority of seeds.

* changed: `raw/K5/rep1_excess/fin_chant`: original no, yes, no → yes, yes, yes
* changed: `raw/K5/compatible_any`: original no, yes, no → yes, yes, yes

**cleaning**: 81 yes/no results; 0 change in most seeds, 0 in a minority of seeds.


**both**: 81 yes/no results; 2 change in most seeds, 0 in a minority of seeds.

* changed: `raw/K5/rep1_excess/fin_chant`: original no, yes, no → yes, yes, yes
* changed: `raw/K5/compatible_any`: original no, yes, no → yes, yes, yes

## 6. B5: AA excess left after shuffling each line

The claim stands if the tablets' lower bound is above every reference text's upper bound in most seeds.

| Transcription | Arm | Tablets, lower bound | Highest reference upper bound | Stands |
|---|---|---|---|---|
| raw | original | 2.85, 2.65, 2.74 | 1.79 (quz_ritual), 1.80 (quz_ritual), 1.82 (fin_chant) | **yes** (yes, yes, yes) |
| raw | both | 2.85, 2.65, 2.74 | 1.77 (quz_ritual), 1.83 (fin_chant), 1.80 (fin_chant) | **yes** (yes, yes, yes) |
| clean | original | 1.59, 1.61, 1.54 | 1.79 (quz_ritual), 1.80 (quz_ritual), 1.82 (fin_chant) | no (no, no, no) |
| clean | both | 1.59, 1.61, 1.54 | 1.77 (quz_ritual), 1.83 (fin_chant), 1.80 (fin_chant) | no (no, no, no) |
| simple | original | 1.11, 1.09, 1.11 | 1.79 (quz_ritual), 1.80 (quz_ritual), 1.82 (fin_chant) | no (no, no, no) |
| simple | both | 1.11, 1.09, 1.11 | 1.77 (quz_ritual), 1.83 (fin_chant), 1.80 (fin_chant) | no (no, no, no) |

## 7. The genre texts' measures by arm (seed 0)

| Text | Arm | rep1_excess | rep2_excess | rep1_excess, lines shuffled | rep2_excess, lines shuffled | adjacency (rep1) | adjacency (rep2) |
|---|---|---|---|---|---|---|---|
| mri_chant | original | 0.65 [0.45–0.91] | 1.32 [0.99–1.76] | 1.08 [0.83–1.36] | 1.07 [0.82–1.38] | 0.60 [0.38–0.90] | 1.23 [0.84–1.80] |
| mri_chant | blank | 0.66 [0.44–0.93] | 1.41 [1.01–1.88] | 1.04 [0.76–1.32] | 1.03 [0.76–1.35] | 0.64 [0.41–0.95] | 1.37 [0.94–1.95] |
| mri_chant | both | 0.66 [0.44–0.93] | 1.41 [1.01–1.88] | 1.04 [0.76–1.32] | 1.03 [0.76–1.35] | 0.64 [0.41–0.95] | 1.37 [0.94–1.95] |
| haw_chant | original | 0.54 [0.34–0.85] | 1.60 [1.25–1.97] | 1.07 [0.86–1.34] | 1.08 [0.87–1.32] | 0.51 [0.31–0.80] | 1.47 [1.10–1.96] |
| haw_chant | blank | 0.55 [0.33–0.84] | 1.60 [1.27–2.00] | 1.09 [0.85–1.31] | 1.08 [0.85–1.32] | 0.51 [0.30–0.80] | 1.49 [1.13–1.96] |
| haw_chant | both | 0.55 [0.33–0.84] | 1.60 [1.27–2.00] | 1.09 [0.85–1.31] | 1.08 [0.85–1.32] | 0.51 [0.30–0.80] | 1.49 [1.13–1.96] |
| quz_ritual | original | 0.32 [0.13–0.67] | 0.70 [0.37–1.10] | 1.22 [0.79–1.79] | 1.23 [0.77–1.78] | 0.26 [0.10–0.62] | 0.56 [0.27–1.07] |
| quz_ritual | blank | 0.32 [0.12–0.68] | 0.69 [0.35–1.08] | 1.24 [0.77–1.82] | 1.25 [0.78–1.79] | 0.26 [0.08–0.59] | 0.56 [0.26–1.00] |
| quz_ritual | cleaning | 0.32 [0.09–0.65] | 0.68 [0.37–1.09] | 1.24 [0.79–1.78] | 1.24 [0.78–1.78] | 0.26 [0.09–0.56] | 0.56 [0.28–1.06] |
| quz_ritual | both | 0.31 [0.09–0.66] | 0.70 [0.37–1.14] | 1.23 [0.79–1.77] | 1.23 [0.79–1.77] | 0.25 [0.07–0.59] | 0.56 [0.27–1.10] |
| fin_chant | original | 0.27 [0.00–0.64] | 1.52 [0.91–2.29] | 1.16 [0.62–1.77] | 1.17 [0.65–1.81] | 0.23 [0.00–0.69] | 1.32 [0.67–2.67] |
| fin_chant | blank | 0.28 [0.06–0.66] | 1.53 [0.90–2.36] | 1.18 [0.63–1.77] | 1.17 [0.63–1.87] | 0.24 [0.04–0.64] | 1.31 [0.68–2.87] |
| fin_chant | both | 0.28 [0.06–0.66] | 1.53 [0.90–2.36] | 1.18 [0.63–1.77] | 1.17 [0.63–1.87] | 0.24 [0.04–0.64] | 1.31 [0.68–2.87] |

Tablets for comparison (the same in every arm; seed 0):

| Transcription | rep1_excess | rep2_excess | rep1_excess, lines shuffled | rep2_excess, lines shuffled |
|---|---|---|---|---|
| raw | 5.16 [2.85–8.24] | 9.21 [5.82–13.41] | 4.53 [2.85–6.55] | 4.47 [2.66–6.43] |
| clean | 1.86 [1.00–3.48] | 5.65 [3.47–7.66] | 2.29 [1.59–3.25] | 2.33 [1.55–3.29] |
| simple | 1.03 [0.68–1.45] | 2.08 [1.55–2.77] | 1.42 [1.11–1.81] | 1.40 [1.09–1.79] |

## 8. H4's decision table in the original and the primary arm (all seeds)

| Rule | Transcription | original | both |
|---|---|---|---|
| K1 Quechua rejects genre | raw | yes, yes, yes | yes, yes, yes |
| K1 Quechua rejects genre | clean | yes, yes, yes | yes, yes, yes |
| K1 Quechua rejects genre | simple | no, no, no | no, no, no |
| K1 Kalevala rejects genre | raw | yes, yes, yes | yes, yes, yes |
| K1 Kalevala rejects genre | clean | yes, yes, yes | yes, yes, yes |
| K1 Kalevala rejects genre | simple | no, no, no | no, no, no |
| S1 genre sufficient | raw | no, no, no | no, no, no |
| S1 genre sufficient | clean | no, no, no | no, no, no |
| S1 genre sufficient | simple | no, no, no | no, no, no |
| G1 genre raises rep1 | raw | no, no, no | no, no, no |
| G1 genre raises rep1 | clean | no, no, no | no, no, no |
| G1 genre raises rep1 | simple | no, no, no | no, no, no |
| G1 genre raises rep2 | raw | no, no, no | no, no, no |
| G1 genre raises rep2 | clean | no, no, no | no, no, no |
| G1 genre raises rep2 | simple | no, no, no | no, no, no |
| K2 calendar contributes (either measure) | raw | no, no, no | no, no, no |
| K2 calendar contributes (either measure) | clean | no, no, no | no, no, no |
| K2 calendar contributes (either measure) | simple | no, no, no | no, no, no |
| K2 masked overlap, rep1 | raw | no, no, no | no, no, no |
| K2 masked overlap, rep1 | clean | yes, yes, yes | yes, yes, yes |
| K2 masked overlap, rep1 | simple | yes, yes, yes | yes, yes, yes |
| K2 masked overlap, rep2 | raw | no, no, no | no, no, no |
| K2 masked overlap, rep2 | clean | no, no, no | no, no, no |
| K2 masked overlap, rep2 | simple | yes, yes, yes | yes, yes, yes |
| K3 above every reference, rep1 | raw | yes, yes, yes | yes, yes, yes |
| K3 above every reference, rep1 | clean | no, no, no | no, no, no |
| K3 above every reference, rep1 | simple | no, no, no | no, no, no |
| K3 above every reference, rep2 | raw | yes, yes, yes | yes, yes, yes |
| K3 above every reference, rep2 | clean | yes, yes, yes | yes, yes, yes |
| K3 above every reference, rep2 | simple | no, no, no | no, no, no |
| K4 long runs | raw | no, no, no | no, no, no |
| K4 long runs | clean | no, no, no | no, no, no |
| K4 long runs | simple | no, no, no | no, no, no |
| K5 word level compatible | raw | no, yes, no | yes, yes, yes |
| K5 word level compatible | clean | yes, yes, yes | yes, yes, yes |
| K5 word level compatible | simple | yes, yes, yes | yes, yes, yes |
| K6 sequential, rep1 | raw | no, no, no | no, no, no |
| K6 sequential, rep1 | clean | no, no, no | no, no, no |
| K6 sequential, rep1 | simple | no, no, no | no, no, no |
| K6 sequential, rep2 | raw | yes, yes, yes | yes, yes, yes |
| K6 sequential, rep2 | clean | yes, yes, yes | yes, yes, yes |
| K6 sequential, rep2 | simple | yes, yes, yes | yes, yes, yes |
| Rule 4 control does as well | raw | yes, yes, yes | yes, yes, yes |
| Rule 4 control does as well | clean | yes, yes, yes | yes, yes, yes |
| Rule 4 control does as well | simple | yes, yes, yes | yes, yes, yes |

Rule 4 (Kalevala / best Polynesian chant, rep2; the same in every transcription):

* original: 0.83 [0.46–1.57] (rap), 0.84 [0.44–1.56] (rap), 0.84 [0.46–1.57] (rap)
* blank: 0.83 [0.44–1.62] (rap), 0.83 [0.42–1.60] (rap), 0.84 [0.43–1.59] (rap)
* cleaning: 0.83 [0.46–1.57] (rap), 0.84 [0.44–1.56] (rap), 0.84 [0.46–1.57] (rap)
* both: 0.83 [0.44–1.62] (rap), 0.83 [0.42–1.60] (rap), 0.84 [0.43–1.59] (rap)

Plain substitution cipher leaves every measure unchanged, for every text and arm: **yes**.
