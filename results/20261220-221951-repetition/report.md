# H4: excess repetition, genre or writing system?

> Context (rule 3): the repetition features are part of Test A, validated in `20261220-152801-benchmark` (distorted scripts, group identified with own language removed 0.78 [0.61, 0.92], chance 0.33). This experiment measures, it does not classify; its own checks are the synthetic tests in `tests/test_repetition.py` and the substitution-invariance check below.

Seed 0. Each value is the median and 95% interval over 1000 pseudo-texts of 1500 tokens (6 random contiguous windows). Tablets: glyph tokens of the default subset (A B C D E G N P R S); languages: syllables. Design and deviations: `research/hypotheses/H4-excess-repetition.md`.

`rep1_excess` / `rep2_excess`: P(sign repeated at distance 1 / 2) over the chance that two random tokens are identical (1 = chance). `long_run_share`: share of identical neighbours inside runs of 3+ signs. `adjacency`: the value over its value after shuffling each line (1 = the order adds nothing).

## 1. The tablets

| Transcription | Condition | rep1_excess | rep2_excess | long_run_share | adjacency (rep1) | adjacency (rep2) |
|---|---|---|---|---|---|---|
| raw | unmasked | 5.16 [2.85–8.24] | 9.21 [5.82–13.41] | 0.16 [0.00–0.40] | 1.13 [0.59–2.04] | 2.06 [1.25–3.72] |
| raw | calendar_masked | 4.87 [2.56–7.52] | 9.19 [5.74–13.45] | 0.14 [0.00–0.33] | 1.08 [0.57–2.10] | 2.10 [1.31–3.72] |
| raw | no_C | 4.73 [2.59–7.45] | 9.51 [5.70–14.08] | 0.11 [0.00–0.35] | 1.08 [0.56–2.18] | 2.21 [1.35–4.00] |
| clean | unmasked | 1.86 [1.00–3.48] | 5.65 [3.47–7.66] | 0.21 [0.00–0.42] | 0.82 [0.43–1.53] | 2.40 [1.54–3.84] |
| clean | calendar_masked | 1.82 [0.96–2.88] | 5.58 [3.68–7.63] | 0.19 [0.00–0.40] | 0.81 [0.40–1.41] | 2.47 [1.55–3.86] |
| clean | no_C | 1.73 [0.96–2.70] | 5.63 [3.59–7.87] | 0.17 [0.00–0.40] | 0.76 [0.39–1.39] | 2.53 [1.60–3.92] |
| simple | unmasked | 1.03 [0.68–1.45] | 2.08 [1.55–2.77] | 0.15 [0.00–0.35] | 0.73 [0.47–1.07] | 1.46 [1.09–2.04] |
| simple | calendar_masked | 1.01 [0.71–1.35] | 2.05 [1.57–2.61] | 0.15 [0.00–0.32] | 0.72 [0.48–1.03] | 1.48 [1.09–1.97] |
| simple | no_C | 0.97 [0.70–1.37] | 2.04 [1.60–2.67] | 0.12 [0.00–0.30] | 0.71 [0.47–1.02] | 1.48 [1.10–2.03] |

Leave one tablet out (median `rep1_excess` / `rep2_excess`):

| Transcription | −A | −B | −C | −D | −E | −G | −N | −P | −R | −S |
|---|---|---|---|---|---|---|---|---|---|---|
| raw | 4.69 / 8.84 | 5.21 / 8.63 | 4.59 / 9.06 | 4.83 / 9.18 | 5.09 / 8.83 | 5.13 / 8.87 | 5.09 / 8.73 | 4.51 / 8.63 | 4.97 / 9.50 | 5.39 / 9.55 |
| clean | 1.89 / 5.68 | 2.02 / 5.51 | 1.71 / 5.48 | 1.88 / 5.62 | 1.92 / 5.46 | 1.92 / 5.95 | 1.97 / 5.76 | 1.73 / 5.73 | 1.88 / 5.73 | 1.93 / 5.65 |
| simple | 1.01 / 2.04 | 1.05 / 2.10 | 0.99 / 2.04 | 1.02 / 2.08 | 1.00 / 2.06 | 1.03 / 2.09 | 1.04 / 2.10 | 1.06 / 2.12 | 1.00 / 2.09 | 1.01 / 2.07 |

## 2. Reference texts (syllables)

| Text | Group | Genre | Syllables | rep1_excess | rep2_excess | long_run_share | adjacency (rep2) |
|---|---|---|---|---|---|---|---|
| rap | Polynesian | chant | 9,237 | 0.82 [0.60–1.10] | 1.84 [1.12–2.62] | 0.09 [0.00–0.19] | 1.49 [0.93–2.33] |
| mri_chant | Polynesian | chant | 122,869 | 0.65 [0.45–0.91] | 1.32 [0.99–1.76] | 0.03 [0.00–0.15] | 1.23 [0.84–1.80] |
| haw_chant | Polynesian | chant | 22,207 | 0.54 [0.34–0.85] | 1.60 [1.25–1.97] | 0.06 [0.00–0.24] | 1.47 [1.10–1.96] |
| quz_ritual | South American | liturgy | 29,218 | 0.32 [0.13–0.67] | 0.70 [0.37–1.10] | 0.00 [0.00–0.33] | 0.56 [0.27–1.07] |
| fin_chant | Control | chant | 189,581 | 0.27 [0.00–0.64] | 1.52 [0.91–2.29] | 0.00 [0.00–0.00] | 1.32 [0.67–2.67] |
| mri | Polynesian | UDHR | 6,476 | 0.71 [0.49–0.90] | 1.18 [0.97–1.41] | 0.00 [0.00–0.00] | 1.12 [0.85–1.48] |
| tah | Polynesian | UDHR | 6,585 | 0.45 [0.31–0.59] | 1.06 [0.81–1.32] | 0.05 [0.00–0.19] | 1.06 [0.75–1.45] |
| haw | Polynesian | UDHR | 4,710 | 0.24 [0.12–0.36] | 1.65 [1.39–1.92] | 0.00 [0.00–0.20] | 1.66 [1.29–2.17] |
| rar | Polynesian | UDHR | 6,677 | 0.35 [0.24–0.48] | 1.34 [1.11–1.58] | 0.05 [0.00–0.15] | 1.36 [1.06–1.77] |
| smo | Polynesian | UDHR | 6,994 | 0.63 [0.47–0.78] | 1.51 [1.27–1.75] | 0.00 [0.00–0.07] | 1.50 [1.17–1.93] |
| ton | Polynesian | UDHR | 6,587 | 0.89 [0.70–1.10] | 1.11 [0.79–1.51] | 0.00 [0.00–0.00] | 1.08 [0.71–1.68] |
| quz | South American | UDHR | 3,098 | 0.44 [0.25–0.68] | 0.52 [0.27–0.77] | 0.00 [0.00–0.00] | 0.46 [0.23–0.82] |
| quy | South American | UDHR | 4,388 | 0.18 [0.05–0.38] | 0.52 [0.19–0.88] | 0.00 [0.00–0.00] | 0.50 [0.19–1.00] |
| ayr | South American | UDHR | 3,235 | 0.33 [0.19–0.45] | 0.82 [0.61–1.03] | 0.00 [0.00–0.00] | 0.83 [0.54–1.30] |
| arn | South American | UDHR | 3,411 | 0.08 [0.00–0.21] | 0.41 [0.21–0.59] | 0.00 [0.00–0.00] | 0.41 [0.20–0.75] |
| gug | South American | UDHR | 3,750 | 0.21 [0.07–0.37] | 1.35 [0.96–1.85] | 0.00 [0.00–0.00] | 1.47 [0.91–2.43] |
| fin | Control | UDHR | 3,994 | 0.22 [0.00–0.44] | 0.46 [0.15–0.83] | 0.00 [0.00–0.00] | 0.41 [0.12–1.00] |
| eus | Control | UDHR | 4,383 | 0.03 [0.00–0.11] | 0.72 [0.49–0.96] | 0.00 [0.00–0.00] | 0.81 [0.50–1.37] |
| tur | Control | UDHR | 3,657 | 0.69 [0.30–1.09] | 0.65 [0.28–1.12] | 0.00 [0.00–0.00] | 0.67 [0.25–1.44] |
| jpn | Control | UDHR | 5,134 | 0.11 [0.04–0.21] | 1.32 [0.86–1.79] | 0.00 [0.00–0.00] | 1.35 [0.84–2.07] |

## 3. Genre effect within a language (genre − UDHR)

| Genre text | UDHR | Δ rep1_excess | Δ rep2_excess |
|---|---|---|---|
| mri_chant | mri | -0.06 [-0.36–0.28] | 0.15 [-0.28–0.61] |
| haw_chant | haw | 0.31 [0.05–0.64] | -0.06 [-0.48–0.43] |
| quz_ritual | quz | -0.13 [-0.43–0.24] | 0.17 [-0.22–0.64] |
| fin_chant | fin | 0.06 [-0.28–0.50] | 1.06 [0.32–1.96] |

## 4. How close do the genre texts come? Ratio R = reference / unmasked tablets

| Text | raw rep1 | raw rep2 | clean rep1 | clean rep2 | simple rep1 | simple rep2 |
|---|---|---|---|---|---|---|
| rap | 0.16 [0.09–0.31] | 0.20 [0.11–0.37] | 0.44 [0.22–0.89] | 0.33 [0.18–0.57] | 0.79 [0.48–1.28] | 0.87 [0.51–1.40] |
| mri_chant | 0.13 [0.07–0.25] | 0.14 [0.09–0.25] | 0.35 [0.18–0.67] | 0.24 [0.15–0.41] | 0.63 [0.38–1.07] | 0.65 [0.41–0.98] |
| haw_chant | 0.11 [0.05–0.23] | 0.17 [0.11–0.29] | 0.29 [0.14–0.61] | 0.29 [0.19–0.47] | 0.52 [0.30–0.97] | 0.77 [0.54–1.13] |
| quz_ritual | 0.06 [0.02–0.17] | 0.08 [0.04–0.14] | 0.17 [0.05–0.44] | 0.13 [0.06–0.23] | 0.31 [0.12–0.70] | 0.34 [0.17–0.56] |
| fin_chant | 0.05 [0.00–0.15] | 0.17 [0.09–0.32] | 0.14 [0.00–0.42] | 0.27 [0.14–0.49] | 0.26 [0.00–0.70] | 0.74 [0.40–1.26] |

(R is computed from independent replicate pairs; 1 = the reference repeats as much as the tablets.)

## 5. Script conventions and the glyph = word reading

Genre texts written in fake scripts drawn from the benchmark's distortion prior (logograms, ligatures, allographs, damage), and the same texts with whole words as units:

| Text | rep1_excess distorted | rep2_excess distorted | rep1_excess words | rep2_excess words |
|---|---|---|---|---|
| rap | 0.86 [0.55–1.29] | 2.00 [1.18–3.02] | 0.69 [0.29–1.25] | 2.11 [1.27–3.28] |
| mri_chant | 0.72 [0.45–1.11] | 1.43 [0.95–2.13] | 0.15 [0.03–0.39] | 1.20 [0.61–2.25] |
| haw_chant | 0.65 [0.35–1.04] | 1.69 [1.23–2.32] | 0.97 [0.46–1.64] | 1.53 [0.93–2.24] |
| quz_ritual | 0.33 [0.08–0.74] | 0.69 [0.24–1.22] | 0.30 [0.00–0.89] | 4.14 [1.95–9.34] |
| fin_chant | 0.26 [0.00–0.76] | 1.50 [0.70–2.45] | 0.85 [0.00–2.79] | 4.37 [1.41–9.06] |

Word level, UDHR texts (median rep1_excess / rep2_excess): mri 0.00/0.79, tah 0.11/0.37, haw 0.07/0.34, rar 0.07/0.39, smo 0.05/0.55, ton 0.03/0.28, quz 0.13/2.65, quy 0.00/0.65, ayr 0.00/0.00, arn 0.00/0.62, gug 0.00/0.07, fin 0.00/0.30, eus 0.21/0.83, tur 0.00/0.00, jpn 0.00/0.41.

## 6. Decision rules and paired K2 sensitivity analysis

K2 drops use the same windows before and after removing Ca6–Ca9 without refilling. Draws missing these lines count as zero change, so the median may be zero even if the passage matters. For draws touching the passage, the net drop subtracts the same draw's within-line shuffled drop. These are descriptive 95% ranges over resampled windows. Repeated draws of one passage cannot establish a calendar effect. Reference overlap uses a separate length-matched sample and cannot establish causation. Blank lines do not split the genre texts as originally proposed. The raw K5 decision varied across the original seeds. Treat both tests as exploratory.

### raw

* **K1** (kill genre): R_SA (Quechua liturgy, rep2) = 0.08 [0.04–0.14]; upper bound < 0.5 → genre rejected: **yes**. Kalevala R_C = 0.17 [0.09–0.32] → rejected: **yes**.
* **S1** (genre sufficient: a non-Polynesian genre text reaches R = 1 on both measures): no.
* **G1** (genre raises repetition in ≥ 3 of 4 languages): rep1 no (1/4), rep2 no (1/4).
* **K2** rep1_excess: paired drop 0.00 [0.00–1.72], shuffled drop 0.00 [-0.06–1.04], draws containing calendar lines 275/1000. Among those draws, drop 1.11 [-0.02–2.05], shuffled drop 0.42 [-0.16–1.33], paired net drop 0.58 [-0.01–1.28] (n=275). Masked overlap with rap (no).
* **K2** rep2_excess: paired drop 0.00 [-0.03–0.64], shuffled drop 0.00 [-0.05–0.98], draws containing calendar lines 275/1000. Among those draws, drop 0.30 [-0.17–0.82], shuffled drop 0.40 [-0.17–1.32], paired net drop -0.07 [-0.99–0.39] (n=275). Masked overlap with rap (no).
* **K3** (atypical after masking, above every reference): rep1 **yes** (masked lower 2.56 vs max reference upper 1.10), rep2 **yes** (masked lower 5.74 vs 2.62).
* **K4** (count/list-like runs): tablets 0.16 [0.00–0.40] vs max reference upper 0.33 → no.
* **K5** (a word-level genre text reaches the tablets on both measures): no.
* **K6** (the excess is sequential, adjacency lower bound > 1): rep1 no, rep2 **yes**.
* **Rule 4**: Kalevala / best Polynesian chant (rap), rep2: 0.83 [0.46–1.57].

### clean

* **K1** (kill genre): R_SA (Quechua liturgy, rep2) = 0.13 [0.06–0.23]; upper bound < 0.5 → genre rejected: **yes**. Kalevala R_C = 0.27 [0.14–0.49] → rejected: **yes**.
* **S1** (genre sufficient: a non-Polynesian genre text reaches R = 1 on both measures): no.
* **G1** (genre raises repetition in ≥ 3 of 4 languages): rep1 no (1/4), rep2 no (1/4).
* **K2** rep1_excess: paired drop 0.00 [0.00–0.85], shuffled drop 0.00 [-0.00–0.41], draws containing calendar lines 236/1000. Among those draws, drop 0.49 [0.03–1.03], shuffled drop 0.20 [-0.05–0.55], paired net drop 0.28 [0.00–0.75] (n=236). Masked overlap with rap (**yes**).
* **K2** rep2_excess: paired drop 0.00 [0.00–0.80], shuffled drop 0.00 [-0.00–0.46], draws containing calendar lines 236/1000. Among those draws, drop 0.52 [-0.04–1.00], shuffled drop 0.19 [-0.02–0.59], paired net drop 0.24 [-0.09–0.67] (n=236). Masked overlap with rap (no).
* **K3** (atypical after masking, above every reference): rep1 no (masked lower 0.96 vs max reference upper 1.10), rep2 **yes** (masked lower 3.68 vs 2.62).
* **K4** (count/list-like runs): tablets 0.21 [0.00–0.42] vs max reference upper 0.33 → no.
* **K5** (a word-level genre text reaches the tablets on both measures): **yes**.
* **K6** (the excess is sequential, adjacency lower bound > 1): rep1 no, rep2 **yes**.
* **Rule 4**: Kalevala / best Polynesian chant (rap), rep2: 0.83 [0.46–1.57].

### simple

* **K1** (kill genre): R_SA (Quechua liturgy, rep2) = 0.34 [0.17–0.56]; upper bound < 0.5 → genre rejected: no. Kalevala R_C = 0.74 [0.40–1.26] → rejected: no.
* **S1** (genre sufficient: a non-Polynesian genre text reaches R = 1 on both measures): no.
* **G1** (genre raises repetition in ≥ 3 of 4 languages): rep1 no (1/4), rep2 no (1/4).
* **K2** rep1_excess: paired drop 0.00 [0.00–0.23], shuffled drop 0.00 [0.00–0.22], draws containing calendar lines 195/1000. Among those draws, drop 0.17 [0.02–0.32], shuffled drop 0.13 [-0.02–0.35], paired net drop 0.02 [-0.09–0.13] (n=195). Masked overlap with rap (**yes**).
* **K2** rep2_excess: paired drop 0.00 [0.00–0.39], shuffled drop 0.00 [0.00–0.24], draws containing calendar lines 195/1000. Among those draws, drop 0.28 [-0.02–0.55], shuffled drop 0.12 [-0.03–0.32], paired net drop 0.12 [-0.02–0.30] (n=195). Masked overlap with rap (**yes**).
* **K3** (atypical after masking, above every reference): rep1 no (masked lower 0.71 vs max reference upper 1.10), rep2 no (masked lower 1.57 vs 2.62).
* **K4** (count/list-like runs): tablets 0.15 [0.00–0.35] vs max reference upper 0.33 → no.
* **K5** (a word-level genre text reaches the tablets on both measures): **yes**.
* **K6** (the excess is sequential, adjacency lower bound > 1): rep1 no, rep2 **yes**.
* **Rule 4**: Kalevala / best Polynesian chant (rap), rep2: 0.83 [0.46–1.57].

## 7. Where the excess comes from (descriptive, not a decision rule)

`rep1_excess` = P(AA) / chance. The table splits it into the plain repeat probability P(AA) and the excess left after shuffling each line, which keeps which signs share a line and destroys their order: a shuffled excess above 1 means lines differ in which signs they use (clustering), not that signs follow themselves.

| Text | P(rep1) | P(rep2) | rep1_excess, lines shuffled | rep2_excess, lines shuffled |
|---|---|---|---|---|
| tablets raw | 0.031 [0.018–0.056] | 0.057 [0.036–0.082] | 4.53 [2.85–6.55] | 4.47 [2.66–6.43] |
| tablets clean | 0.032 [0.018–0.055] | 0.096 [0.067–0.124] | 2.29 [1.59–3.25] | 2.33 [1.55–3.29] |
| tablets simple | 0.047 [0.032–0.066] | 0.094 [0.071–0.120] | 1.42 [1.11–1.81] | 1.40 [1.09–1.79] |
| rap | 0.036 [0.027–0.045] | 0.081 [0.053–0.108] | 1.21 [0.95–1.49] | 1.22 [0.92–1.52] |
| mri_chant | 0.028 [0.020–0.039] | 0.057 [0.043–0.074] | 1.08 [0.83–1.36] | 1.07 [0.82–1.38] |
| haw_chant | 0.030 [0.019–0.046] | 0.088 [0.069–0.111] | 1.07 [0.86–1.34] | 1.08 [0.87–1.32] |
| quz_ritual | 0.005 [0.002–0.010] | 0.011 [0.005–0.017] | 1.22 [0.79–1.79] | 1.23 [0.77–1.78] |
| fin_chant | 0.003 [0.000–0.006] | 0.014 [0.008–0.021] | 1.16 [0.62–1.77] | 1.17 [0.65–1.81] |
| mri | 0.035 [0.025–0.044] | 0.059 [0.047–0.071] | 1.06 [0.86–1.30] | 1.05 [0.83–1.27] |
| tah | 0.027 [0.019–0.034] | 0.063 [0.047–0.080] | 0.99 [0.79–1.20] | 1.00 [0.80–1.20] |
| haw | 0.013 [0.006–0.019] | 0.088 [0.071–0.105] | 0.98 [0.77–1.19] | 0.99 [0.79–1.20] |
| rar | 0.025 [0.018–0.034] | 0.096 [0.077–0.114] | 0.98 [0.80–1.15] | 0.98 [0.80–1.16] |
| smo | 0.043 [0.031–0.054] | 0.103 [0.083–0.118] | 0.99 [0.82–1.17] | 1.00 [0.83–1.19] |
| ton | 0.030 [0.023–0.037] | 0.037 [0.026–0.051] | 1.03 [0.77–1.33] | 1.03 [0.76–1.31] |
| quz | 0.009 [0.005–0.013] | 0.010 [0.005–0.015] | 1.12 [0.78–1.52] | 1.13 [0.75–1.55] |
| quy | 0.003 [0.001–0.008] | 0.010 [0.004–0.018] | 1.01 [0.65–1.39] | 1.02 [0.66–1.43] |
| ayr | 0.007 [0.004–0.010] | 0.018 [0.013–0.023] | 1.00 [0.65–1.35] | 0.99 [0.65–1.38] |
| arn | 0.001 [0.000–0.003] | 0.007 [0.004–0.011] | 0.97 [0.64–1.39] | 0.98 [0.62–1.39] |
| gug | 0.004 [0.001–0.008] | 0.028 [0.019–0.039] | 0.92 [0.63–1.28] | 0.94 [0.60–1.30] |
| fin | 0.002 [0.000–0.004] | 0.004 [0.001–0.008] | 1.06 [0.53–1.64] | 1.06 [0.56–1.66] |
| eus | 0.001 [0.000–0.002] | 0.014 [0.009–0.019] | 0.87 [0.55–1.25] | 0.88 [0.58–1.27] |
| tur | 0.007 [0.003–0.011] | 0.006 [0.003–0.011] | 0.95 [0.49–1.51] | 0.97 [0.54–1.53] |
| jpn | 0.003 [0.001–0.007] | 0.042 [0.028–0.058] | 0.95 [0.71–1.27] | 0.97 [0.70–1.26] |

## 8. Checks

* Plain substitution cipher leaves every measure unchanged, for every text: **yes**.
* Text sizes (tokens excluding gaps / types): raw/unmasked 6,275/2,194, raw/calendar_masked 6,165/2,172, raw/no_C 5,557/2,048, clean/unmasked 8,945/546, clean/calendar_masked 8,795/542, clean/no_C 7,965/526, simple/unmasked 11,153/227, simple/calendar_masked 10,979/223, simple/no_C 9,972/213.
