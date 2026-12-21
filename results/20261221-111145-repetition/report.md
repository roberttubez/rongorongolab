# H4: excess repetition, genre or writing system?

> Context (rule 3): the repetition features are part of Test A, validated in `20261220-152801-benchmark` (distorted scripts, group identified with own language removed 0.78 [0.61, 0.92], chance 0.33). This experiment measures, it does not classify; its own checks are the synthetic tests in `tests/test_repetition.py` and the substitution-invariance check below.

Seed 4. Each value is the median and 95% interval over 1000 pseudo-texts of 1500 tokens (6 random contiguous windows). Tablets: glyph tokens of the default subset (A B C D E G N P R S); languages: syllables. Design and deviations: `research/hypotheses/H4-excess-repetition.md`.

`rep1_excess` / `rep2_excess`: P(sign repeated at distance 1 / 2) over the chance that two random tokens are identical (1 = chance). `long_run_share`: share of identical neighbours inside runs of 3+ signs. `adjacency`: the value over its value after shuffling each line (1 = the order adds nothing).

## 1. The tablets

| Transcription | Condition | rep1_excess | rep2_excess | long_run_share | adjacency (rep1) | adjacency (rep2) |
|---|---|---|---|---|---|---|
| raw | unmasked | 5.05 [2.72–8.21] | 9.15 [5.76–13.65] | 0.17 [0.00–0.41] | 1.12 [0.60–2.08] | 2.05 [1.24–3.71] |
| raw | calendar_masked | 4.85 [2.75–7.37] | 9.00 [5.78–13.67] | 0.14 [0.00–0.34] | 1.08 [0.58–2.00] | 2.05 [1.24–3.58] |
| raw | no_C | 4.83 [2.51–7.49] | 9.51 [5.92–13.91] | 0.11 [0.00–0.32] | 1.07 [0.54–2.20] | 2.19 [1.36–4.18] |
| clean | unmasked | 1.90 [1.00–3.47] | 5.62 [3.96–7.67] | 0.21 [0.00–0.43] | 0.84 [0.41–1.50] | 2.44 [1.56–3.79] |
| clean | calendar_masked | 1.82 [0.96–2.87] | 5.53 [3.72–7.67] | 0.18 [0.00–0.38] | 0.80 [0.39–1.39] | 2.46 [1.59–3.67] |
| clean | no_C | 1.75 [1.00–2.69] | 5.63 [3.56–7.88] | 0.16 [0.00–0.39] | 0.79 [0.41–1.33] | 2.49 [1.56–3.76] |
| simple | unmasked | 1.01 [0.71–1.42] | 2.06 [1.60–2.71] | 0.16 [0.00–0.35] | 0.73 [0.48–1.04] | 1.47 [1.09–2.00] |
| simple | calendar_masked | 1.01 [0.71–1.37] | 2.04 [1.59–2.65] | 0.14 [0.03–0.30] | 0.73 [0.49–1.02] | 1.47 [1.08–2.00] |
| simple | no_C | 0.99 [0.66–1.36] | 2.05 [1.56–2.65] | 0.12 [0.00–0.31] | 0.71 [0.46–1.06] | 1.48 [1.07–2.01] |

Leave one tablet out (median `rep1_excess` / `rep2_excess`):

| Transcription | −A | −B | −C | −D | −E | −G | −N | −P | −R | −S |
|---|---|---|---|---|---|---|---|---|---|---|
| raw | 4.81 / 9.07 | 5.10 / 8.40 | 4.70 / 9.60 | 4.97 / 9.28 | 5.11 / 8.63 | 5.28 / 9.08 | 5.16 / 9.13 | 4.61 / 8.42 | 5.26 / 9.56 | 5.16 / 9.36 |
| clean | 1.88 / 5.63 | 2.11 / 5.65 | 1.73 / 5.56 | 1.92 / 5.69 | 1.90 / 5.54 | 1.92 / 6.01 | 1.86 / 5.63 | 1.79 / 5.74 | 1.85 / 5.70 | 1.96 / 5.69 |
| simple | 1.01 / 2.08 | 1.05 / 2.13 | 0.98 / 2.03 | 1.04 / 2.09 | 1.02 / 2.08 | 1.04 / 2.10 | 1.05 / 2.08 | 1.03 / 2.08 | 0.98 / 2.10 | 1.02 / 2.09 |

## 2. Reference texts (syllables)

| Text | Group | Genre | Syllables | rep1_excess | rep2_excess | long_run_share | adjacency (rep2) |
|---|---|---|---|---|---|---|---|
| rap | Polynesian | chant | 9,237 | 0.80 [0.60–1.11] | 1.83 [1.09–2.57] | 0.08 [0.00–0.20] | 1.50 [0.91–2.27] |
| mri_chant | Polynesian | chant | 122,869 | 0.65 [0.44–0.92] | 1.33 [0.96–1.76] | 0.04 [0.00–0.15] | 1.24 [0.86–1.75] |
| haw_chant | Polynesian | chant | 22,207 | 0.55 [0.34–0.84] | 1.60 [1.24–1.97] | 0.05 [0.00–0.24] | 1.49 [1.10–1.97] |
| quz_ritual | South American | liturgy | 29,218 | 0.31 [0.09–0.66] | 0.70 [0.35–1.13] | 0.00 [0.00–0.33] | 0.57 [0.25–1.12] |
| fin_chant | Control | chant | 189,581 | 0.28 [0.00–0.63] | 1.51 [0.86–2.32] | 0.00 [0.00–0.00] | 1.31 [0.64–2.91] |
| mri | Polynesian | UDHR | 6,476 | 0.70 [0.50–0.91] | 1.18 [0.97–1.41] | 0.00 [0.00–0.00] | 1.12 [0.87–1.49] |
| tah | Polynesian | UDHR | 6,585 | 0.46 [0.33–0.60] | 1.06 [0.81–1.32] | 0.05 [0.00–0.18] | 1.07 [0.78–1.42] |
| haw | Polynesian | UDHR | 4,710 | 0.25 [0.11–0.37] | 1.65 [1.38–1.91] | 0.00 [0.00–0.21] | 1.65 [1.27–2.17] |
| rar | Polynesian | UDHR | 6,677 | 0.35 [0.23–0.47] | 1.34 [1.13–1.60] | 0.05 [0.00–0.15] | 1.37 [1.06–1.76] |
| smo | Polynesian | UDHR | 6,994 | 0.63 [0.48–0.79] | 1.51 [1.26–1.75] | 0.00 [0.00–0.07] | 1.53 [1.21–1.92] |
| ton | Polynesian | UDHR | 6,587 | 0.90 [0.70–1.09] | 1.11 [0.78–1.48] | 0.00 [0.00–0.00] | 1.09 [0.70–1.60] |
| quz | South American | UDHR | 3,098 | 0.45 [0.25–0.67] | 0.53 [0.28–0.80] | 0.00 [0.00–0.00] | 0.47 [0.22–0.85] |
| quy | South American | UDHR | 4,388 | 0.18 [0.04–0.39] | 0.52 [0.21–0.89] | 0.00 [0.00–0.00] | 0.52 [0.21–1.00] |
| ayr | South American | UDHR | 3,235 | 0.32 [0.19–0.45] | 0.82 [0.61–1.03] | 0.00 [0.00–0.00] | 0.82 [0.54–1.27] |
| arn | South American | UDHR | 3,411 | 0.08 [0.00–0.21] | 0.40 [0.21–0.60] | 0.00 [0.00–0.00] | 0.41 [0.20–0.76] |
| gug | South American | UDHR | 3,750 | 0.21 [0.06–0.39] | 1.37 [0.94–1.80] | 0.00 [0.00–0.00] | 1.47 [0.91–2.42] |
| fin | Control | UDHR | 3,994 | 0.21 [0.00–0.46] | 0.47 [0.15–0.85] | 0.00 [0.00–0.00] | 0.44 [0.13–1.00] |
| eus | Control | UDHR | 4,383 | 0.04 [0.00–0.11] | 0.71 [0.50–0.96] | 0.00 [0.00–0.00] | 0.81 [0.48–1.35] |
| tur | Control | UDHR | 3,657 | 0.67 [0.30–1.09] | 0.65 [0.28–1.07] | 0.00 [0.00–0.00] | 0.67 [0.26–1.44] |
| jpn | Control | UDHR | 5,134 | 0.11 [0.04–0.20] | 1.31 [0.87–1.77] | 0.00 [0.00–0.00] | 1.36 [0.87–2.05] |

## 3. Genre effect within a language (genre − UDHR)

| Genre text | UDHR | Δ rep1_excess | Δ rep2_excess |
|---|---|---|---|
| mri_chant | mri | -0.04 [-0.35–0.28] | 0.15 [-0.28–0.62] |
| haw_chant | haw | 0.31 [0.04–0.62] | -0.06 [-0.48–0.39] |
| quz_ritual | quz | -0.14 [-0.45–0.27] | 0.17 [-0.24–0.67] |
| fin_chant | fin | 0.06 [-0.30–0.49] | 1.04 [0.27–1.94] |

## 4. How close do the genre texts come? Ratio R = reference / unmasked tablets

| Text | raw rep1 | raw rep2 | clean rep1 | clean rep2 | simple rep1 | simple rep2 |
|---|---|---|---|---|---|---|
| rap | 0.16 [0.09–0.32] | 0.20 [0.10–0.36] | 0.43 [0.22–0.83] | 0.32 [0.18–0.55] | 0.79 [0.49–1.27] | 0.88 [0.51–1.35] |
| mri_chant | 0.13 [0.07–0.25] | 0.15 [0.09–0.26] | 0.34 [0.17–0.70] | 0.23 [0.15–0.39] | 0.64 [0.38–1.09] | 0.65 [0.43–0.96] |
| haw_chant | 0.11 [0.06–0.25] | 0.17 [0.11–0.29] | 0.28 [0.13–0.64] | 0.28 [0.19–0.44] | 0.54 [0.29–0.93] | 0.77 [0.55–1.09] |
| quz_ritual | 0.06 [0.02–0.16] | 0.08 [0.04–0.15] | 0.16 [0.05–0.42] | 0.12 [0.06–0.23] | 0.31 [0.09–0.70] | 0.34 [0.16–0.59] |
| fin_chant | 0.05 [0.00–0.16] | 0.16 [0.08–0.33] | 0.14 [0.00–0.40] | 0.26 [0.14–0.49] | 0.27 [0.00–0.71] | 0.73 [0.41–1.27] |

(R is computed from independent replicate pairs; 1 = the reference repeats as much as the tablets.)

## 5. Script conventions and the glyph = word reading

Genre texts written in fake scripts drawn from the benchmark's distortion prior (logograms, ligatures, allographs, damage), and the same texts with whole words as units:

| Text | rep1_excess distorted | rep2_excess distorted | rep1_excess words | rep2_excess words |
|---|---|---|---|---|
| rap | 0.85 [0.58–1.30] | 2.00 [1.22–2.97] | 0.71 [0.28–1.24] | 2.15 [1.31–3.29] |
| mri_chant | 0.72 [0.42–1.15] | 1.42 [0.92–2.16] | 0.15 [0.03–0.43] | 1.22 [0.64–2.21] |
| haw_chant | 0.64 [0.34–1.06] | 1.69 [1.23–2.31] | 0.94 [0.49–1.65] | 1.52 [0.99–2.30] |
| quz_ritual | 0.32 [0.07–0.75] | 0.68 [0.26–1.23] | 0.30 [0.00–0.93] | 4.10 [1.91–9.34] |
| fin_chant | 0.27 [0.00–0.70] | 1.48 [0.66–2.42] | 0.81 [0.00–2.73] | 4.36 [1.28–9.05] |

Word level, UDHR texts (median rep1_excess / rep2_excess): mri 0.00/0.80, tah 0.11/0.37, haw 0.07/0.33, rar 0.07/0.39, smo 0.05/0.56, ton 0.03/0.28, quz 0.13/2.64, quy 0.00/0.66, ayr 0.00/0.00, arn 0.00/0.62, gug 0.00/0.07, fin 0.00/0.30, eus 0.21/0.83, tur 0.00/0.00, jpn 0.00/0.41.

## 6. Decision rules and paired K2 sensitivity analysis

K2 drops use the same windows before and after removing Ca6–Ca9 without refilling. Draws missing these lines count as zero change, so the median may be zero even if the passage matters. For draws touching the passage, the net drop subtracts the same draw's within-line shuffled drop. These are descriptive 95% ranges over resampled windows. Repeated draws of one passage cannot establish a calendar effect. Reference overlap uses a separate length-matched sample and cannot establish causation. Blank lines do not split the genre texts as originally proposed. The raw K5 decision varied across the original seeds. Treat both tests as exploratory.

### raw

* **K1** (kill genre): R_SA (Quechua liturgy, rep2) = 0.08 [0.04–0.15]; upper bound < 0.5 → genre rejected: **yes**. Kalevala R_C = 0.16 [0.08–0.33] → rejected: **yes**.
* **S1** (genre sufficient: a non-Polynesian genre text reaches R = 1 on both measures): no.
* **G1** (genre raises repetition in ≥ 3 of 4 languages): rep1 no (1/4), rep2 no (1/4).
* **K2** rep1_excess: paired drop 0.00 [0.00–1.76], shuffled drop 0.00 [-0.02–0.97], draws containing calendar lines 257/1000. Among those draws, drop 1.05 [-0.04–2.02], shuffled drop 0.43 [-0.16–1.39], paired net drop 0.54 [-0.12–1.35] (n=257). Masked overlap with rap (no).
* **K2** rep2_excess: paired drop 0.00 [-0.05–0.64], shuffled drop 0.00 [-0.03–1.06], draws containing calendar lines 257/1000. Among those draws, drop 0.25 [-0.20–0.86], shuffled drop 0.34 [-0.16–1.48], paired net drop -0.09 [-1.02–0.43] (n=257). Masked overlap with rap (no).
* **K3** (atypical after masking, above every reference): rep1 **yes** (masked lower 2.75 vs max reference upper 1.11), rep2 **yes** (masked lower 5.78 vs 2.57).
* **K4** (count/list-like runs): tablets 0.17 [0.00–0.41] vs max reference upper 0.33 → no.
* **K5** (a word-level genre text reaches the tablets on both measures): **yes**.
* **K6** (the excess is sequential, adjacency lower bound > 1): rep1 no, rep2 **yes**.
* **Rule 4**: Kalevala / best Polynesian chant (rap), rep2: 0.83 [0.42–1.69].

### clean

* **K1** (kill genre): R_SA (Quechua liturgy, rep2) = 0.12 [0.06–0.23]; upper bound < 0.5 → genre rejected: **yes**. Kalevala R_C = 0.26 [0.14–0.49] → rejected: **yes**.
* **S1** (genre sufficient: a non-Polynesian genre text reaches R = 1 on both measures): no.
* **G1** (genre raises repetition in ≥ 3 of 4 languages): rep1 no (1/4), rep2 no (1/4).
* **K2** rep1_excess: paired drop 0.00 [0.00–0.84], shuffled drop 0.00 [0.00–0.40], draws containing calendar lines 229/1000. Among those draws, drop 0.53 [0.03–1.11], shuffled drop 0.20 [-0.04–0.55], paired net drop 0.29 [-0.00–0.81] (n=229). Masked overlap with rap (**yes**).
* **K2** rep2_excess: paired drop 0.00 [0.00–0.81], shuffled drop 0.00 [0.00–0.44], draws containing calendar lines 229/1000. Among those draws, drop 0.53 [-0.06–1.03], shuffled drop 0.20 [-0.04–0.57], paired net drop 0.24 [-0.08–0.68] (n=229). Masked overlap with rap (no).
* **K3** (atypical after masking, above every reference): rep1 no (masked lower 0.96 vs max reference upper 1.11), rep2 **yes** (masked lower 3.72 vs 2.57).
* **K4** (count/list-like runs): tablets 0.21 [0.00–0.43] vs max reference upper 0.33 → no.
* **K5** (a word-level genre text reaches the tablets on both measures): **yes**.
* **K6** (the excess is sequential, adjacency lower bound > 1): rep1 no, rep2 **yes**.
* **Rule 4**: Kalevala / best Polynesian chant (rap), rep2: 0.83 [0.42–1.69].

### simple

* **K1** (kill genre): R_SA (Quechua liturgy, rep2) = 0.34 [0.16–0.59]; upper bound < 0.5 → genre rejected: no. Kalevala R_C = 0.73 [0.41–1.27] → rejected: no.
* **S1** (genre sufficient: a non-Polynesian genre text reaches R = 1 on both measures): no.
* **G1** (genre raises repetition in ≥ 3 of 4 languages): rep1 no (1/4), rep2 no (1/4).
* **K2** rep1_excess: paired drop 0.00 [0.00–0.23], shuffled drop 0.00 [0.00–0.23], draws containing calendar lines 201/1000. Among those draws, drop 0.14 [0.01–0.30], shuffled drop 0.13 [-0.03–0.34], paired net drop 0.02 [-0.08–0.12] (n=201). Masked overlap with rap (**yes**).
* **K2** rep2_excess: paired drop 0.00 [0.00–0.38], shuffled drop 0.00 [-0.00–0.22], draws containing calendar lines 201/1000. Among those draws, drop 0.26 [-0.02–0.49], shuffled drop 0.12 [-0.03–0.31], paired net drop 0.12 [-0.03–0.29] (n=201). Masked overlap with rap (**yes**).
* **K3** (atypical after masking, above every reference): rep1 no (masked lower 0.71 vs max reference upper 1.11), rep2 no (masked lower 1.59 vs 2.57).
* **K4** (count/list-like runs): tablets 0.16 [0.00–0.35] vs max reference upper 0.33 → no.
* **K5** (a word-level genre text reaches the tablets on both measures): **yes**.
* **K6** (the excess is sequential, adjacency lower bound > 1): rep1 no, rep2 **yes**.
* **Rule 4**: Kalevala / best Polynesian chant (rap), rep2: 0.83 [0.42–1.69].

## 7. Where the excess comes from (descriptive, not a decision rule)

`rep1_excess` = P(AA) / chance. The table splits it into the plain repeat probability P(AA) and the excess left after shuffling each line, which keeps which signs share a line and destroys their order: a shuffled excess above 1 means lines differ in which signs they use (clustering), not that signs follow themselves.

| Text | P(rep1) | P(rep2) | rep1_excess, lines shuffled | rep2_excess, lines shuffled |
|---|---|---|---|---|
| tablets raw | 0.030 [0.018–0.055] | 0.057 [0.036–0.080] | 4.54 [2.56–6.59] | 4.44 [2.58–6.48] |
| tablets clean | 0.032 [0.019–0.057] | 0.095 [0.069–0.125] | 2.31 [1.58–3.24] | 2.31 [1.59–3.28] |
| tablets simple | 0.046 [0.032–0.064] | 0.093 [0.072–0.120] | 1.40 [1.10–1.79] | 1.39 [1.08–1.81] |
| rap | 0.035 [0.027–0.046] | 0.080 [0.051–0.108] | 1.21 [0.95–1.50] | 1.22 [0.95–1.52] |
| mri_chant | 0.028 [0.019–0.038] | 0.057 [0.042–0.074] | 1.07 [0.82–1.35] | 1.08 [0.81–1.39] |
| haw_chant | 0.030 [0.019–0.045] | 0.087 [0.068–0.109] | 1.07 [0.86–1.32] | 1.07 [0.85–1.31] |
| quz_ritual | 0.005 [0.001–0.009] | 0.011 [0.005–0.018] | 1.21 [0.77–1.77] | 1.22 [0.77–1.76] |
| fin_chant | 0.003 [0.000–0.005] | 0.013 [0.007–0.021] | 1.17 [0.65–1.84] | 1.16 [0.59–1.79] |
| mri | 0.035 [0.025–0.045] | 0.059 [0.048–0.071] | 1.08 [0.85–1.31] | 1.05 [0.83–1.26] |
| tah | 0.027 [0.020–0.035] | 0.064 [0.048–0.079] | 0.99 [0.80–1.17] | 0.99 [0.79–1.18] |
| haw | 0.013 [0.006–0.019] | 0.087 [0.071–0.104] | 0.98 [0.78–1.18] | 1.00 [0.79–1.20] |
| rar | 0.025 [0.017–0.034] | 0.096 [0.078–0.116] | 0.97 [0.79–1.14] | 0.98 [0.81–1.15] |
| smo | 0.043 [0.031–0.054] | 0.102 [0.083–0.120] | 1.00 [0.82–1.17] | 0.99 [0.82–1.18] |
| ton | 0.030 [0.023–0.037] | 0.037 [0.026–0.050] | 1.03 [0.73–1.29] | 1.02 [0.77–1.33] |
| quz | 0.009 [0.005–0.013] | 0.010 [0.006–0.015] | 1.12 [0.75–1.50] | 1.14 [0.75–1.54] |
| quy | 0.003 [0.001–0.008] | 0.010 [0.004–0.018] | 1.02 [0.67–1.40] | 1.01 [0.67–1.46] |
| ayr | 0.007 [0.004–0.010] | 0.018 [0.013–0.023] | 1.00 [0.69–1.37] | 1.00 [0.68–1.39] |
| arn | 0.001 [0.000–0.003] | 0.007 [0.004–0.011] | 0.98 [0.62–1.39] | 0.98 [0.62–1.39] |
| gug | 0.004 [0.001–0.008] | 0.028 [0.019–0.038] | 0.94 [0.62–1.28] | 0.93 [0.58–1.29] |
| fin | 0.002 [0.000–0.005] | 0.004 [0.001–0.008] | 1.06 [0.58–1.69] | 1.07 [0.56–1.72] |
| eus | 0.001 [0.000–0.002] | 0.014 [0.009–0.019] | 0.87 [0.55–1.23] | 0.89 [0.58–1.28] |
| tur | 0.006 [0.003–0.010] | 0.006 [0.003–0.011] | 0.98 [0.53–1.56] | 0.97 [0.49–1.58] |
| jpn | 0.003 [0.001–0.006] | 0.042 [0.028–0.057] | 0.96 [0.70–1.26] | 0.96 [0.70–1.25] |

## 8. Checks

* Plain substitution cipher leaves every measure unchanged, for every text: **yes**.
* Text sizes (tokens excluding gaps / types): raw/unmasked 6,275/2,194, raw/calendar_masked 6,165/2,172, raw/no_C 5,557/2,048, clean/unmasked 8,945/546, clean/calendar_masked 8,795/542, clean/no_C 7,965/526, simple/unmasked 11,153/227, simple/calendar_masked 10,979/223, simple/no_C 9,972/213.
