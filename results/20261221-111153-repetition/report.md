# H4: excess repetition, genre or writing system?

> Context (rule 3): the repetition features are part of Test A, validated in `20261220-152801-benchmark` (distorted scripts, group identified with own language removed 0.78 [0.61, 0.92], chance 0.33). This experiment measures, it does not classify; its own checks are the synthetic tests in `tests/test_repetition.py` and the substitution-invariance check below.

Seed 5. Each value is the median and 95% interval over 1000 pseudo-texts of 1500 tokens (6 random contiguous windows). Tablets: glyph tokens of the default subset (A B C D E G N P R S); languages: syllables. Design and deviations: `research/hypotheses/H4-excess-repetition.md`.

`rep1_excess` / `rep2_excess`: P(sign repeated at distance 1 / 2) over the chance that two random tokens are identical (1 = chance). `long_run_share`: share of identical neighbours inside runs of 3+ signs. `adjacency`: the value over its value after shuffling each line (1 = the order adds nothing).

## 1. The tablets

| Transcription | Condition | rep1_excess | rep2_excess | long_run_share | adjacency (rep1) | adjacency (rep2) |
|---|---|---|---|---|---|---|
| raw | unmasked | 5.13 [2.86–8.35] | 9.09 [5.61–13.32] | 0.17 [0.00–0.41] | 1.13 [0.61–2.12] | 2.03 [1.26–3.52] |
| raw | calendar_masked | 4.89 [2.65–7.54] | 9.19 [5.67–13.53] | 0.14 [0.00–0.35] | 1.09 [0.58–1.95] | 2.08 [1.27–3.68] |
| raw | no_C | 4.80 [2.58–7.37] | 9.44 [5.65–13.92] | 0.11 [0.00–0.36] | 1.08 [0.57–2.17] | 2.20 [1.31–4.17] |
| clean | unmasked | 1.94 [1.04–3.35] | 5.69 [3.84–7.68] | 0.22 [0.00–0.41] | 0.84 [0.44–1.53] | 2.44 [1.57–3.74] |
| clean | calendar_masked | 1.83 [1.03–2.83] | 5.54 [3.79–7.61] | 0.20 [0.00–0.38] | 0.81 [0.41–1.40] | 2.42 [1.59–3.67] |
| clean | no_C | 1.72 [0.99–2.77] | 5.58 [3.52–7.76] | 0.17 [0.00–0.40] | 0.78 [0.44–1.39] | 2.50 [1.54–3.90] |
| simple | unmasked | 1.03 [0.71–1.48] | 2.08 [1.58–2.82] | 0.16 [0.03–0.36] | 0.74 [0.50–1.04] | 1.47 [1.09–1.99] |
| simple | calendar_masked | 1.01 [0.70–1.35] | 2.04 [1.57–2.66] | 0.15 [0.03–0.31] | 0.72 [0.47–1.06] | 1.48 [1.10–2.01] |
| simple | no_C | 0.98 [0.69–1.34] | 2.05 [1.60–2.66] | 0.13 [0.00–0.29] | 0.72 [0.47–1.01] | 1.50 [1.10–2.00] |

Leave one tablet out (median `rep1_excess` / `rep2_excess`):

| Transcription | −A | −B | −C | −D | −E | −G | −N | −P | −R | −S |
|---|---|---|---|---|---|---|---|---|---|---|
| raw | 4.74 / 8.85 | 5.50 / 8.89 | 4.75 / 9.54 | 4.84 / 9.03 | 4.94 / 8.75 | 5.28 / 8.98 | 5.06 / 9.06 | 4.69 / 8.47 | 5.22 / 9.40 | 5.46 / 9.30 |
| clean | 1.88 / 5.51 | 2.04 / 5.55 | 1.78 / 5.55 | 1.86 / 5.59 | 1.91 / 5.42 | 1.95 / 6.00 | 1.95 / 5.74 | 1.77 / 5.64 | 1.86 / 5.69 | 1.92 / 5.65 |
| simple | 1.03 / 2.08 | 1.06 / 2.10 | 0.99 / 2.04 | 1.01 / 2.06 | 1.01 / 2.09 | 1.03 / 2.11 | 1.04 / 2.12 | 1.05 / 2.10 | 0.97 / 2.08 | 1.02 / 2.05 |

## 2. Reference texts (syllables)

| Text | Group | Genre | Syllables | rep1_excess | rep2_excess | long_run_share | adjacency (rep2) |
|---|---|---|---|---|---|---|---|
| rap | Polynesian | chant | 9,237 | 0.80 [0.58–1.08] | 1.79 [1.10–2.56] | 0.08 [0.00–0.19] | 1.47 [0.91–2.29] |
| mri_chant | Polynesian | chant | 122,869 | 0.65 [0.44–0.92] | 1.33 [0.99–1.78] | 0.00 [0.00–0.14] | 1.23 [0.83–1.76] |
| haw_chant | Polynesian | chant | 22,207 | 0.55 [0.33–0.85] | 1.59 [1.26–1.97] | 0.06 [0.00–0.24] | 1.48 [1.11–1.97] |
| quz_ritual | South American | liturgy | 29,218 | 0.31 [0.09–0.67] | 0.70 [0.37–1.08] | 0.00 [0.00–0.33] | 0.57 [0.28–1.07] |
| fin_chant | Control | chant | 189,581 | 0.26 [0.00–0.66] | 1.50 [0.88–2.26] | 0.00 [0.00–0.00] | 1.31 [0.65–2.73] |
| mri | Polynesian | UDHR | 6,476 | 0.71 [0.50–0.91] | 1.19 [0.96–1.42] | 0.00 [0.00–0.00] | 1.12 [0.87–1.49] |
| tah | Polynesian | UDHR | 6,585 | 0.45 [0.32–0.59] | 1.07 [0.83–1.31] | 0.05 [0.00–0.17] | 1.07 [0.76–1.47] |
| haw | Polynesian | UDHR | 4,710 | 0.24 [0.12–0.37] | 1.66 [1.40–1.92] | 0.00 [0.00–0.22] | 1.66 [1.30–2.20] |
| rar | Polynesian | UDHR | 6,677 | 0.35 [0.24–0.47] | 1.34 [1.12–1.60] | 0.05 [0.00–0.16] | 1.37 [1.08–1.79] |
| smo | Polynesian | UDHR | 6,994 | 0.63 [0.47–0.78] | 1.51 [1.29–1.77] | 0.03 [0.00–0.07] | 1.53 [1.21–1.96] |
| ton | Polynesian | UDHR | 6,587 | 0.89 [0.69–1.10] | 1.13 [0.79–1.52] | 0.00 [0.00–0.00] | 1.09 [0.72–1.69] |
| quz | South American | UDHR | 3,098 | 0.45 [0.26–0.67] | 0.53 [0.26–0.79] | 0.00 [0.00–0.00] | 0.47 [0.22–0.85] |
| quy | South American | UDHR | 4,388 | 0.18 [0.06–0.41] | 0.53 [0.22–0.87] | 0.00 [0.00–0.00] | 0.52 [0.21–0.96] |
| ayr | South American | UDHR | 3,235 | 0.33 [0.18–0.45] | 0.83 [0.61–1.04] | 0.00 [0.00–0.00] | 0.82 [0.53–1.26] |
| arn | South American | UDHR | 3,411 | 0.08 [0.00–0.23] | 0.41 [0.24–0.60] | 0.00 [0.00–0.00] | 0.41 [0.22–0.74] |
| gug | South American | UDHR | 3,750 | 0.21 [0.06–0.37] | 1.38 [0.94–1.78] | 0.00 [0.00–0.00] | 1.50 [0.91–2.50] |
| fin | Control | UDHR | 3,994 | 0.22 [0.00–0.44] | 0.46 [0.15–0.82] | 0.00 [0.00–0.00] | 0.43 [0.12–1.00] |
| eus | Control | UDHR | 4,383 | 0.03 [0.00–0.11] | 0.72 [0.47–0.96] | 0.00 [0.00–0.00] | 0.81 [0.48–1.33] |
| tur | Control | UDHR | 3,657 | 0.69 [0.30–1.09] | 0.66 [0.29–1.08] | 0.00 [0.00–0.00] | 0.67 [0.28–1.67] |
| jpn | Control | UDHR | 5,134 | 0.11 [0.04–0.20] | 1.31 [0.87–1.76] | 0.00 [0.00–0.00] | 1.34 [0.83–2.08] |

## 3. Genre effect within a language (genre − UDHR)

| Genre text | UDHR | Δ rep1_excess | Δ rep2_excess |
|---|---|---|---|
| mri_chant | mri | -0.06 [-0.35–0.27] | 0.14 [-0.28–0.64] |
| haw_chant | haw | 0.31 [0.05–0.62] | -0.07 [-0.47–0.38] |
| quz_ritual | quz | -0.14 [-0.46–0.25] | 0.17 [-0.25–0.66] |
| fin_chant | fin | 0.06 [-0.30–0.50] | 1.04 [0.30–1.85] |

## 4. How close do the genre texts come? Ratio R = reference / unmasked tablets

| Text | raw rep1 | raw rep2 | clean rep1 | clean rep2 | simple rep1 | simple rep2 |
|---|---|---|---|---|---|---|
| rap | 0.16 [0.09–0.30] | 0.19 [0.11–0.35] | 0.41 [0.21–0.83] | 0.31 [0.18–0.55] | 0.77 [0.47–1.23] | 0.85 [0.49–1.36] |
| mri_chant | 0.13 [0.07–0.25] | 0.15 [0.09–0.24] | 0.34 [0.17–0.68] | 0.24 [0.15–0.38] | 0.63 [0.37–1.02] | 0.64 [0.42–0.98] |
| haw_chant | 0.11 [0.05–0.23] | 0.18 [0.11–0.29] | 0.28 [0.14–0.61] | 0.28 [0.19–0.44] | 0.54 [0.29–0.96] | 0.76 [0.53–1.09] |
| quz_ritual | 0.06 [0.02–0.16] | 0.08 [0.04–0.15] | 0.16 [0.04–0.43] | 0.12 [0.06–0.22] | 0.30 [0.09–0.70] | 0.33 [0.17–0.59] |
| fin_chant | 0.05 [0.00–0.15] | 0.16 [0.09–0.31] | 0.13 [0.00–0.42] | 0.26 [0.15–0.45] | 0.25 [0.00–0.66] | 0.71 [0.39–1.20] |

(R is computed from independent replicate pairs; 1 = the reference repeats as much as the tablets.)

## 5. Script conventions and the glyph = word reading

Genre texts written in fake scripts drawn from the benchmark's distortion prior (logograms, ligatures, allographs, damage), and the same texts with whole words as units:

| Text | rep1_excess distorted | rep2_excess distorted | rep1_excess words | rep2_excess words |
|---|---|---|---|---|
| rap | 0.85 [0.56–1.29] | 1.98 [1.20–2.89] | 0.70 [0.29–1.23] | 2.14 [1.26–3.20] |
| mri_chant | 0.71 [0.43–1.14] | 1.44 [0.96–2.11] | 0.15 [0.03–0.44] | 1.22 [0.64–2.23] |
| haw_chant | 0.63 [0.34–1.07] | 1.69 [1.26–2.34] | 0.92 [0.47–1.65] | 1.49 [0.92–2.26] |
| quz_ritual | 0.33 [0.00–0.73] | 0.67 [0.25–1.21] | 0.31 [0.00–0.93] | 4.18 [1.87–9.70] |
| fin_chant | 0.25 [0.00–0.70] | 1.48 [0.71–2.44] | 0.84 [0.00–2.80] | 4.43 [1.57–8.98] |

Word level, UDHR texts (median rep1_excess / rep2_excess): mri 0.00/0.79, tah 0.11/0.37, haw 0.07/0.32, rar 0.07/0.39, smo 0.05/0.56, ton 0.03/0.28, quz 0.13/2.64, quy 0.00/0.64, ayr 0.00/0.00, arn 0.00/0.63, gug 0.00/0.07, fin 0.00/0.31, eus 0.21/0.83, tur 0.00/0.00, jpn 0.00/0.41.

## 6. Decision rules and paired K2 sensitivity analysis

K2 drops use the same windows before and after removing Ca6–Ca9 without refilling. Draws missing these lines count as zero change, so the median may be zero even if the passage matters. For draws touching the passage, the net drop subtracts the same draw's within-line shuffled drop. These are descriptive 95% ranges over resampled windows. Repeated draws of one passage cannot establish a calendar effect. Reference overlap uses a separate length-matched sample and cannot establish causation. Blank lines do not split the genre texts as originally proposed. The raw K5 decision varied across the original seeds. Treat both tests as exploratory.

### raw

* **K1** (kill genre): R_SA (Quechua liturgy, rep2) = 0.08 [0.04–0.15]; upper bound < 0.5 → genre rejected: **yes**. Kalevala R_C = 0.16 [0.09–0.31] → rejected: **yes**.
* **S1** (genre sufficient: a non-Polynesian genre text reaches R = 1 on both measures): no.
* **G1** (genre raises repetition in ≥ 3 of 4 languages): rep1 no (1/4), rep2 no (1/4).
* **K2** rep1_excess: paired drop 0.00 [0.00–1.83], shuffled drop 0.00 [-0.05–1.04], draws containing calendar lines 289/1000. Among those draws, drop 1.17 [-0.04–2.01], shuffled drop 0.48 [-0.17–1.38], paired net drop 0.55 [-0.10–1.38] (n=289). Masked overlap with ton (no).
* **K2** rep2_excess: paired drop 0.00 [-0.07–0.73], shuffled drop 0.00 [-0.08–0.98], draws containing calendar lines 289/1000. Among those draws, drop 0.31 [-0.28–0.82], shuffled drop 0.45 [-0.19–1.25], paired net drop -0.09 [-0.89–0.35] (n=289). Masked overlap with rap (no).
* **K3** (atypical after masking, above every reference): rep1 **yes** (masked lower 2.65 vs max reference upper 1.10), rep2 **yes** (masked lower 5.67 vs 2.56).
* **K4** (count/list-like runs): tablets 0.17 [0.00–0.41] vs max reference upper 0.33 → no.
* **K5** (a word-level genre text reaches the tablets on both measures): no.
* **K6** (the excess is sequential, adjacency lower bound > 1): rep1 no, rep2 **yes**.
* **Rule 4**: Kalevala / best Polynesian chant (rap), rep2: 0.81 [0.45–1.56].

### clean

* **K1** (kill genre): R_SA (Quechua liturgy, rep2) = 0.12 [0.06–0.22]; upper bound < 0.5 → genre rejected: **yes**. Kalevala R_C = 0.26 [0.15–0.45] → rejected: **yes**.
* **S1** (genre sufficient: a non-Polynesian genre text reaches R = 1 on both measures): no.
* **G1** (genre raises repetition in ≥ 3 of 4 languages): rep1 no (1/4), rep2 no (1/4).
* **K2** rep1_excess: paired drop 0.00 [0.00–0.81], shuffled drop 0.00 [0.00–0.38], draws containing calendar lines 230/1000. Among those draws, drop 0.62 [0.03–0.96], shuffled drop 0.20 [-0.03–0.48], paired net drop 0.31 [-0.01–0.74] (n=230). Masked overlap with ton (**yes**).
* **K2** rep2_excess: paired drop 0.00 [0.00–0.79], shuffled drop 0.00 [-0.00–0.40], draws containing calendar lines 230/1000. Among those draws, drop 0.53 [-0.05–0.86], shuffled drop 0.21 [-0.04–0.55], paired net drop 0.27 [-0.04–0.57] (n=230). Masked overlap with rap (no).
* **K3** (atypical after masking, above every reference): rep1 no (masked lower 1.03 vs max reference upper 1.10), rep2 **yes** (masked lower 3.79 vs 2.56).
* **K4** (count/list-like runs): tablets 0.22 [0.00–0.41] vs max reference upper 0.33 → no.
* **K5** (a word-level genre text reaches the tablets on both measures): **yes**.
* **K6** (the excess is sequential, adjacency lower bound > 1): rep1 no, rep2 **yes**.
* **Rule 4**: Kalevala / best Polynesian chant (rap), rep2: 0.81 [0.45–1.56].

### simple

* **K1** (kill genre): R_SA (Quechua liturgy, rep2) = 0.33 [0.17–0.59]; upper bound < 0.5 → genre rejected: no. Kalevala R_C = 0.71 [0.39–1.20] → rejected: no.
* **S1** (genre sufficient: a non-Polynesian genre text reaches R = 1 on both measures): no.
* **G1** (genre raises repetition in ≥ 3 of 4 languages): rep1 no (1/4), rep2 no (1/4).
* **K2** rep1_excess: paired drop 0.00 [0.00–0.24], shuffled drop 0.00 [0.00–0.23], draws containing calendar lines 206/1000. Among those draws, drop 0.16 [0.02–0.35], shuffled drop 0.13 [-0.02–0.31], paired net drop 0.02 [-0.08–0.13] (n=206). Masked overlap with ton (**yes**).
* **K2** rep2_excess: paired drop 0.00 [0.00–0.39], shuffled drop 0.00 [0.00–0.25], draws containing calendar lines 206/1000. Among those draws, drop 0.27 [-0.02–0.59], shuffled drop 0.14 [-0.02–0.33], paired net drop 0.12 [-0.02–0.32] (n=206). Masked overlap with rap (**yes**).
* **K3** (atypical after masking, above every reference): rep1 no (masked lower 0.70 vs max reference upper 1.10), rep2 no (masked lower 1.57 vs 2.56).
* **K4** (count/list-like runs): tablets 0.16 [0.03–0.36] vs max reference upper 0.33 → no.
* **K5** (a word-level genre text reaches the tablets on both measures): **yes**.
* **K6** (the excess is sequential, adjacency lower bound > 1): rep1 no, rep2 **yes**.
* **Rule 4**: Kalevala / best Polynesian chant (rap), rep2: 0.81 [0.45–1.56].

## 7. Where the excess comes from (descriptive, not a decision rule)

`rep1_excess` = P(AA) / chance. The table splits it into the plain repeat probability P(AA) and the excess left after shuffling each line, which keeps which signs share a line and destroys their order: a shuffled excess above 1 means lines differ in which signs they use (clustering), not that signs follow themselves.

| Text | P(rep1) | P(rep2) | rep1_excess, lines shuffled | rep2_excess, lines shuffled |
|---|---|---|---|---|
| tablets raw | 0.031 [0.019–0.055] | 0.057 [0.036–0.080] | 4.59 [2.57–6.62] | 4.47 [2.63–6.45] |
| tablets clean | 0.032 [0.019–0.056] | 0.095 [0.071–0.125] | 2.30 [1.57–3.22] | 2.29 [1.55–3.16] |
| tablets simple | 0.047 [0.033–0.065] | 0.095 [0.073–0.123] | 1.41 [1.09–1.78] | 1.41 [1.10–1.82] |
| rap | 0.036 [0.026–0.045] | 0.079 [0.052–0.106] | 1.21 [0.95–1.53] | 1.21 [0.93–1.55] |
| mri_chant | 0.028 [0.019–0.039] | 0.057 [0.042–0.074] | 1.08 [0.84–1.37] | 1.08 [0.82–1.38] |
| haw_chant | 0.030 [0.019–0.046] | 0.087 [0.068–0.111] | 1.08 [0.86–1.32] | 1.08 [0.85–1.33] |
| quz_ritual | 0.005 [0.001–0.010] | 0.010 [0.005–0.016] | 1.21 [0.77–1.80] | 1.21 [0.77–1.81] |
| fin_chant | 0.003 [0.000–0.006] | 0.013 [0.008–0.021] | 1.15 [0.64–1.82] | 1.13 [0.63–1.77] |
| mri | 0.035 [0.026–0.044] | 0.059 [0.047–0.071] | 1.07 [0.84–1.30] | 1.05 [0.84–1.26] |
| tah | 0.027 [0.020–0.035] | 0.064 [0.049–0.080] | 0.99 [0.80–1.19] | 0.99 [0.80–1.21] |
| haw | 0.013 [0.007–0.019] | 0.088 [0.071–0.107] | 0.98 [0.78–1.21] | 1.00 [0.79–1.20] |
| rar | 0.025 [0.017–0.034] | 0.096 [0.078–0.116] | 0.97 [0.80–1.14] | 0.98 [0.80–1.15] |
| smo | 0.043 [0.031–0.054] | 0.103 [0.086–0.120] | 0.99 [0.81–1.18] | 0.99 [0.80–1.19] |
| ton | 0.030 [0.022–0.037] | 0.037 [0.026–0.052] | 1.02 [0.76–1.30] | 1.03 [0.78–1.31] |
| quz | 0.009 [0.005–0.013] | 0.010 [0.005–0.015] | 1.10 [0.78–1.52] | 1.13 [0.76–1.56] |
| quy | 0.003 [0.001–0.008] | 0.010 [0.004–0.018] | 1.01 [0.66–1.39] | 1.02 [0.69–1.41] |
| ayr | 0.007 [0.004–0.010] | 0.018 [0.013–0.023] | 1.00 [0.68–1.37] | 1.01 [0.68–1.39] |
| arn | 0.001 [0.000–0.004] | 0.007 [0.004–0.011] | 0.96 [0.64–1.38] | 0.98 [0.64–1.38] |
| gug | 0.004 [0.001–0.008] | 0.028 [0.018–0.038] | 0.95 [0.61–1.31] | 0.92 [0.61–1.26] |
| fin | 0.002 [0.000–0.004] | 0.004 [0.001–0.008] | 1.04 [0.57–1.65] | 1.07 [0.54–1.70] |
| eus | 0.001 [0.000–0.002] | 0.014 [0.009–0.019] | 0.87 [0.55–1.21] | 0.88 [0.59–1.25] |
| tur | 0.007 [0.003–0.011] | 0.006 [0.003–0.011] | 0.95 [0.49–1.50] | 0.96 [0.44–1.53] |
| jpn | 0.003 [0.001–0.007] | 0.042 [0.028–0.057] | 0.96 [0.69–1.27] | 0.97 [0.70–1.27] |

## 8. Checks

* Plain substitution cipher leaves every measure unchanged, for every text: **yes**.
* Text sizes (tokens excluding gaps / types): raw/unmasked 6,275/2,194, raw/calendar_masked 6,165/2,172, raw/no_C 5,557/2,048, clean/unmasked 8,945/546, clean/calendar_masked 8,795/542, clean/no_C 7,965/526, simple/unmasked 11,153/227, simple/calendar_masked 10,979/223, simple/no_C 9,972/213.
