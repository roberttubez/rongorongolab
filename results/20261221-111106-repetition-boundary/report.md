# H4b: H4 with the registered blank-line boundaries and fixed Quechua cleaning

> Context (rule 3): the repetition features are part of Test A, validated in `20261220-152801-benchmark` (distorted scripts, group identified with own language removed 0.78 [0.61, 0.92], chance 0.33). This experiment measures, it does not classify; its own checks are the synthetic tests in `tests/test_repetition.py` and the substitution-invariance check below.

Seeds 3, 4, 5. Median and 95% interval over 1000 pseudo-texts of 1500 tokens, as in H4. Rules: `research/hypotheses/H4b-boundary-sensitivity.md` (SHA-256 `3a588540acfc4d18…`).

Arms: `original` = the texts H4 used; `blank` = blank lines end a line; `cleaning` = Quechua cleaning fixed; `both` = the primary arm.

**H4 is robust to the two flaws (no decision changes in the `both` arm): yes.**

## 1. Does the original arm reproduce the stored H4 runs?

| Seed | Stored run | Texts compared | Different |
|---|---|---|---|
| 3 | none with this seed and size | 49 | – |
| 4 | none with this seed and size | 49 | – |
| 5 | none with this seed and size | 49 | – |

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

| Transcription | Arm | seed 3 | seed 4 | seed 5 | Verdict withdrawn |
|---|---|---|---|---|---|
| raw | original | 0.076 [0.038–0.141] | 0.077 [0.037–0.152] | 0.077 [0.035–0.150] | – |
| raw | blank | 0.077 [0.035–0.148] | 0.076 [0.034–0.153] | 0.077 [0.035–0.144] | no |
| raw | cleaning | 0.075 [0.036–0.149] | 0.076 [0.035–0.149] | 0.074 [0.036–0.148] | no |
| raw | both | 0.077 [0.035–0.143] | 0.076 [0.035–0.148] | 0.077 [0.037–0.151] | no |
| clean | original | 0.123 [0.060–0.224] | 0.124 [0.056–0.228] | 0.124 [0.062–0.221] | – |
| clean | blank | 0.122 [0.061–0.237] | 0.125 [0.058–0.217] | 0.122 [0.062–0.228] | no |
| clean | cleaning | 0.123 [0.059–0.236] | 0.125 [0.055–0.227] | 0.120 [0.060–0.223] | no |
| clean | both | 0.124 [0.061–0.221] | 0.122 [0.058–0.231] | 0.124 [0.065–0.224] | no |
| simple | original | 0.330 [0.168–0.558] | 0.339 [0.165–0.592] | 0.331 [0.172–0.592] | – |
| simple | blank | 0.335 [0.160–0.598] | 0.342 [0.166–0.585] | 0.332 [0.168–0.560] | no |
| simple | cleaning | 0.331 [0.170–0.587] | 0.338 [0.161–0.578] | 0.326 [0.159–0.596] | no |
| simple | both | 0.335 [0.164–0.573] | 0.338 [0.163–0.584] | 0.336 [0.178–0.570] | no |

## 4. B2: K1 with the Kalevala

Ratio Kalevala / unmasked tablets, `rep2_excess`. Genre is rejected if the upper bound is below 0.5.

| Transcription | Arm | seed 3 | seed 4 | seed 5 | Verdict withdrawn |
|---|---|---|---|---|---|
| raw | original | 0.166 [0.083–0.323] | 0.165 [0.084–0.330] | 0.165 [0.086–0.312] | – |
| raw | blank | 0.167 [0.088–0.335] | 0.164 [0.082–0.313] | 0.168 [0.081–0.317] | no |
| raw | cleaning | 0.166 [0.083–0.323] | 0.165 [0.084–0.330] | 0.165 [0.086–0.312] | no |
| raw | both | 0.167 [0.088–0.335] | 0.164 [0.082–0.313] | 0.168 [0.081–0.317] | no |
| clean | original | 0.266 [0.140–0.498] | 0.264 [0.140–0.489] | 0.265 [0.147–0.448] | – |
| clean | blank | 0.274 [0.146–0.505] | 0.267 [0.138–0.487] | 0.271 [0.142–0.491] | no |
| clean | cleaning | 0.266 [0.140–0.498] | 0.264 [0.140–0.489] | 0.265 [0.147–0.448] | no |
| clean | both | 0.274 [0.146–0.505] | 0.267 [0.138–0.487] | 0.271 [0.142–0.491] | no |
| simple | original | 0.725 [0.399–1.208] | 0.732 [0.405–1.275] | 0.713 [0.391–1.198] | – |
| simple | blank | 0.732 [0.399–1.259] | 0.745 [0.393–1.222] | 0.722 [0.383–1.254] | no |
| simple | cleaning | 0.725 [0.399–1.208] | 0.732 [0.405–1.275] | 0.713 [0.391–1.198] | no |
| simple | both | 0.732 [0.399–1.259] | 0.745 [0.393–1.222] | 0.722 [0.383–1.254] | no |

## 5. B3 and B4: every yes/no result compared with the original arm

**blank**: 81 yes/no results; 0 change in most seeds, 3 in a minority of seeds.

* seed-dependent: `raw/K5/rep1_excess/fin_chant`: original yes, yes, no → yes, yes, yes
* seed-dependent: `raw/K5/compatible_any`: original yes, yes, no → yes, yes, yes
* seed-dependent: `clean/K1/genre_rejected_by_control`: original yes, yes, yes → no, yes, yes

**cleaning**: 81 yes/no results; 0 change in most seeds, 0 in a minority of seeds.


**both**: 81 yes/no results; 0 change in most seeds, 3 in a minority of seeds.

* seed-dependent: `raw/K5/rep1_excess/fin_chant`: original yes, yes, no → yes, yes, yes
* seed-dependent: `raw/K5/compatible_any`: original yes, yes, no → yes, yes, yes
* seed-dependent: `clean/K1/genre_rejected_by_control`: original yes, yes, yes → no, yes, yes

## 6. B5: AA excess left after shuffling each line

The claim stands if the tablets' lower bound is above every reference text's upper bound in most seeds.

| Transcription | Arm | Tablets, lower bound | Highest reference upper bound | Stands |
|---|---|---|---|---|
| raw | original | 2.62, 2.56, 2.57 | 1.81 (quz_ritual), 1.84 (fin_chant), 1.82 (fin_chant) | **yes** (yes, yes, yes) |
| raw | both | 2.62, 2.56, 2.57 | 1.80 (fin_chant), 1.82 (quz_ritual), 1.78 (fin_chant) | **yes** (yes, yes, yes) |
| clean | original | 1.59, 1.58, 1.57 | 1.81 (quz_ritual), 1.84 (fin_chant), 1.82 (fin_chant) | no (no, no, no) |
| clean | both | 1.59, 1.58, 1.57 | 1.80 (fin_chant), 1.82 (quz_ritual), 1.78 (fin_chant) | no (no, no, no) |
| simple | original | 1.08, 1.10, 1.09 | 1.81 (quz_ritual), 1.84 (fin_chant), 1.82 (fin_chant) | no (no, no, no) |
| simple | both | 1.08, 1.10, 1.09 | 1.80 (fin_chant), 1.82 (quz_ritual), 1.78 (fin_chant) | no (no, no, no) |

## 7. The genre texts' measures by arm (seed 3)

| Text | Arm | rep1_excess | rep2_excess | rep1_excess, lines shuffled | rep2_excess, lines shuffled | adjacency (rep1) | adjacency (rep2) |
|---|---|---|---|---|---|---|---|
| mri_chant | original | 0.65 [0.46–0.91] | 1.33 [0.97–1.77] | 1.07 [0.84–1.38] | 1.08 [0.83–1.37] | 0.61 [0.40–0.89] | 1.24 [0.85–1.74] |
| mri_chant | blank | 0.64 [0.43–0.94] | 1.39 [0.98–1.91] | 1.02 [0.77–1.36] | 1.03 [0.75–1.35] | 0.63 [0.40–0.98] | 1.36 [0.93–1.95] |
| mri_chant | both | 0.64 [0.43–0.94] | 1.39 [0.98–1.91] | 1.02 [0.77–1.36] | 1.03 [0.75–1.35] | 0.63 [0.40–0.98] | 1.36 [0.93–1.95] |
| haw_chant | original | 0.55 [0.33–0.82] | 1.61 [1.26–1.98] | 1.07 [0.85–1.31] | 1.08 [0.86–1.32] | 0.51 [0.30–0.78] | 1.49 [1.11–1.94] |
| haw_chant | blank | 0.54 [0.34–0.83] | 1.60 [1.25–1.98] | 1.08 [0.86–1.30] | 1.07 [0.85–1.29] | 0.51 [0.31–0.81] | 1.51 [1.13–1.99] |
| haw_chant | both | 0.54 [0.34–0.83] | 1.60 [1.25–1.98] | 1.08 [0.86–1.30] | 1.07 [0.85–1.29] | 0.51 [0.31–0.81] | 1.51 [1.13–1.99] |
| quz_ritual | original | 0.32 [0.10–0.66] | 0.69 [0.36–1.08] | 1.21 [0.74–1.81] | 1.24 [0.79–1.80] | 0.26 [0.08–0.59] | 0.57 [0.26–1.06] |
| quz_ritual | blank | 0.30 [0.12–0.63] | 0.70 [0.36–1.11] | 1.22 [0.78–1.81] | 1.25 [0.80–1.81] | 0.25 [0.09–0.57] | 0.57 [0.26–1.05] |
| quz_ritual | cleaning | 0.31 [0.09–0.67] | 0.69 [0.36–1.10] | 1.22 [0.78–1.78] | 1.20 [0.77–1.74] | 0.25 [0.08–0.62] | 0.58 [0.26–1.07] |
| quz_ritual | both | 0.31 [0.09–0.68] | 0.70 [0.39–1.12] | 1.23 [0.79–1.75] | 1.23 [0.78–1.82] | 0.25 [0.07–0.56] | 0.56 [0.26–1.08] |
| fin_chant | original | 0.25 [0.07–0.61] | 1.52 [0.86–2.39] | 1.15 [0.61–1.79] | 1.17 [0.64–1.76] | 0.22 [0.05–0.67] | 1.31 [0.64–2.67] |
| fin_chant | blank | 0.26 [0.06–0.61] | 1.53 [0.90–2.40] | 1.16 [0.62–1.80] | 1.17 [0.64–1.76] | 0.23 [0.04–0.71] | 1.33 [0.69–2.69] |
| fin_chant | both | 0.26 [0.06–0.61] | 1.53 [0.90–2.40] | 1.16 [0.62–1.80] | 1.17 [0.64–1.76] | 0.23 [0.04–0.71] | 1.33 [0.69–2.69] |

Tablets for comparison (the same in every arm; seed 3):

| Transcription | rep1_excess | rep2_excess | rep1_excess, lines shuffled | rep2_excess, lines shuffled |
|---|---|---|---|---|
| raw | 5.00 [2.66–8.31] | 9.10 [5.75–13.54] | 4.52 [2.62–6.68] | 4.46 [2.60–6.37] |
| clean | 1.87 [1.03–3.36] | 5.69 [3.61–7.67] | 2.33 [1.59–3.16] | 2.29 [1.57–3.23] |
| simple | 1.03 [0.71–1.50] | 2.09 [1.59–2.75] | 1.40 [1.08–1.78] | 1.41 [1.10–1.83] |

## 8. H4's decision table in the original and the primary arm (all seeds)

| Rule | Transcription | original | both |
|---|---|---|---|
| K1 Quechua rejects genre | raw | yes, yes, yes | yes, yes, yes |
| K1 Quechua rejects genre | clean | yes, yes, yes | yes, yes, yes |
| K1 Quechua rejects genre | simple | no, no, no | no, no, no |
| K1 Kalevala rejects genre | raw | yes, yes, yes | yes, yes, yes |
| K1 Kalevala rejects genre | clean | yes, yes, yes | no, yes, yes |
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
| K5 word level compatible | raw | yes, yes, no | yes, yes, yes |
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

* original: 0.83 [0.45–1.66] (rap), 0.83 [0.42–1.69] (rap), 0.81 [0.45–1.56] (rap)
* blank: 0.83 [0.44–1.66] (rap), 0.85 [0.43–1.58] (rap), 0.86 [0.43–1.63] (rap)
* cleaning: 0.83 [0.45–1.66] (rap), 0.83 [0.42–1.69] (rap), 0.81 [0.45–1.56] (rap)
* both: 0.83 [0.44–1.66] (rap), 0.85 [0.43–1.58] (rap), 0.86 [0.43–1.63] (rap)

Plain substitution cipher leaves every measure unchanged, for every text and arm: **yes**.
