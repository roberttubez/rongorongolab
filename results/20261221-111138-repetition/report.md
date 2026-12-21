# H4: excess repetition, genre or writing system?

> Context (rule 3): the repetition features are part of Test A, validated in `20261220-152801-benchmark` (distorted scripts, group identified with own language removed 0.78 [0.61, 0.92], chance 0.33). This experiment measures, it does not classify; its own checks are the synthetic tests in `tests/test_repetition.py` and the substitution-invariance check below.

Seed 3. Each value is the median and 95% interval over 1000 pseudo-texts of 1500 tokens (6 random contiguous windows). Tablets: glyph tokens of the default subset (A B C D E G N P R S); languages: syllables. Design and deviations: `research/hypotheses/H4-excess-repetition.md`.

`rep1_excess` / `rep2_excess`: P(sign repeated at distance 1 / 2) over the chance that two random tokens are identical (1 = chance). `long_run_share`: share of identical neighbours inside runs of 3+ signs. `adjacency`: the value over its value after shuffling each line (1 = the order adds nothing).

## 1. The tablets

| Transcription | Condition | rep1_excess | rep2_excess | long_run_share | adjacency (rep1) | adjacency (rep2) |
|---|---|---|---|---|---|---|
| raw | unmasked | 5.00 [2.66–8.31] | 9.10 [5.75–13.54] | 0.17 [0.00–0.41] | 1.12 [0.59–2.06] | 2.07 [1.28–3.70] |
| raw | calendar_masked | 4.93 [2.88–7.65] | 9.12 [5.66–13.30] | 0.14 [0.00–0.34] | 1.12 [0.60–2.05] | 2.09 [1.26–3.73] |
| raw | no_C | 4.80 [2.60–7.60] | 9.50 [5.83–13.86] | 0.11 [0.00–0.33] | 1.10 [0.53–2.30] | 2.22 [1.40–4.24] |
| clean | unmasked | 1.87 [1.03–3.36] | 5.69 [3.61–7.67] | 0.21 [0.00–0.42] | 0.82 [0.43–1.46] | 2.44 [1.57–3.87] |
| clean | calendar_masked | 1.80 [1.02–2.84] | 5.60 [3.67–7.69] | 0.19 [0.00–0.40] | 0.81 [0.44–1.39] | 2.42 [1.56–3.73] |
| clean | no_C | 1.74 [1.03–2.62] | 5.64 [3.65–7.71] | 0.16 [0.00–0.38] | 0.79 [0.43–1.38] | 2.52 [1.61–4.00] |
| simple | unmasked | 1.03 [0.71–1.50] | 2.09 [1.59–2.75] | 0.16 [0.03–0.36] | 0.73 [0.48–1.05] | 1.48 [1.08–2.00] |
| simple | calendar_masked | 1.00 [0.70–1.37] | 2.05 [1.57–2.65] | 0.15 [0.02–0.30] | 0.72 [0.47–1.04] | 1.48 [1.08–2.02] |
| simple | no_C | 0.99 [0.68–1.37] | 2.05 [1.61–2.69] | 0.13 [0.00–0.29] | 0.71 [0.47–1.01] | 1.49 [1.11–2.04] |

Leave one tablet out (median `rep1_excess` / `rep2_excess`):

| Transcription | −A | −B | −C | −D | −E | −G | −N | −P | −R | −S |
|---|---|---|---|---|---|---|---|---|---|---|
| raw | 4.92 / 8.88 | 5.51 / 8.68 | 4.78 / 9.55 | 4.92 / 9.31 | 5.06 / 8.91 | 5.11 / 9.04 | 5.15 / 8.92 | 4.50 / 8.34 | 4.95 / 9.27 | 5.43 / 9.37 |
| clean | 1.93 / 5.56 | 2.04 / 5.51 | 1.70 / 5.54 | 1.84 / 5.63 | 1.88 / 5.61 | 2.02 / 5.95 | 1.88 / 5.72 | 1.74 / 5.59 | 1.85 / 5.67 | 1.91 / 5.74 |
| simple | 1.01 / 2.07 | 1.05 / 2.09 | 0.99 / 2.06 | 1.05 / 2.07 | 0.99 / 2.00 | 1.06 / 2.07 | 1.05 / 2.07 | 1.06 / 2.18 | 1.01 / 2.09 | 1.03 / 2.05 |

## 2. Reference texts (syllables)

| Text | Group | Genre | Syllables | rep1_excess | rep2_excess | long_run_share | adjacency (rep2) |
|---|---|---|---|---|---|---|---|
| rap | Polynesian | chant | 9,237 | 0.80 [0.60–1.08] | 1.83 [1.12–2.59] | 0.08 [0.00–0.20] | 1.51 [0.89–2.29] |
| mri_chant | Polynesian | chant | 122,869 | 0.65 [0.46–0.91] | 1.33 [0.97–1.77] | 0.00 [0.00–0.14] | 1.24 [0.85–1.74] |
| haw_chant | Polynesian | chant | 22,207 | 0.55 [0.33–0.82] | 1.61 [1.26–1.98] | 0.06 [0.00–0.25] | 1.49 [1.11–1.94] |
| quz_ritual | South American | liturgy | 29,218 | 0.32 [0.10–0.66] | 0.69 [0.36–1.08] | 0.00 [0.00–0.36] | 0.57 [0.26–1.06] |
| fin_chant | Control | chant | 189,581 | 0.25 [0.07–0.61] | 1.52 [0.86–2.39] | 0.00 [0.00–0.00] | 1.31 [0.64–2.67] |
| mri | Polynesian | UDHR | 6,476 | 0.72 [0.50–0.91] | 1.17 [0.96–1.43] | 0.00 [0.00–0.00] | 1.13 [0.86–1.50] |
| tah | Polynesian | UDHR | 6,585 | 0.46 [0.32–0.58] | 1.06 [0.81–1.33] | 0.05 [0.00–0.18] | 1.07 [0.78–1.47] |
| haw | Polynesian | UDHR | 4,710 | 0.24 [0.12–0.37] | 1.66 [1.38–1.92] | 0.00 [0.00–0.20] | 1.67 [1.26–2.20] |
| rar | Polynesian | UDHR | 6,677 | 0.35 [0.24–0.46] | 1.34 [1.13–1.63] | 0.05 [0.00–0.15] | 1.37 [1.08–1.81] |
| smo | Polynesian | UDHR | 6,994 | 0.63 [0.47–0.78] | 1.50 [1.28–1.74] | 0.00 [0.00–0.08] | 1.52 [1.20–1.92] |
| ton | Polynesian | UDHR | 6,587 | 0.89 [0.71–1.10] | 1.11 [0.77–1.48] | 0.00 [0.00–0.00] | 1.07 [0.69–1.64] |
| quz | South American | UDHR | 3,098 | 0.45 [0.24–0.68] | 0.53 [0.27–0.77] | 0.00 [0.00–0.00] | 0.47 [0.23–0.85] |
| quy | South American | UDHR | 4,388 | 0.18 [0.04–0.38] | 0.54 [0.22–0.87] | 0.00 [0.00–0.00] | 0.52 [0.21–1.00] |
| ayr | South American | UDHR | 3,235 | 0.32 [0.19–0.44] | 0.83 [0.63–1.03] | 0.00 [0.00–0.00] | 0.82 [0.54–1.27] |
| arn | South American | UDHR | 3,411 | 0.08 [0.00–0.22] | 0.41 [0.23–0.60] | 0.00 [0.00–0.00] | 0.41 [0.21–0.79] |
| gug | South American | UDHR | 3,750 | 0.21 [0.07–0.37] | 1.36 [0.95–1.86] | 0.00 [0.00–0.00] | 1.48 [0.87–2.52] |
| fin | Control | UDHR | 3,994 | 0.21 [0.00–0.46] | 0.45 [0.14–0.83] | 0.00 [0.00–0.00] | 0.43 [0.12–1.00] |
| eus | Control | UDHR | 4,383 | 0.03 [0.00–0.11] | 0.72 [0.46–0.95] | 0.00 [0.00–0.00] | 0.81 [0.48–1.36] |
| tur | Control | UDHR | 3,657 | 0.70 [0.34–1.10] | 0.65 [0.29–1.09] | 0.00 [0.00–0.00] | 0.67 [0.27–1.60] |
| jpn | Control | UDHR | 5,134 | 0.11 [0.04–0.21] | 1.29 [0.88–1.74] | 0.00 [0.00–0.00] | 1.33 [0.89–2.04] |

## 3. Genre effect within a language (genre − UDHR)

| Genre text | UDHR | Δ rep1_excess | Δ rep2_excess |
|---|---|---|---|
| mri_chant | mri | -0.05 [-0.33–0.27] | 0.16 [-0.31–0.64] |
| haw_chant | haw | 0.31 [0.04–0.61] | -0.05 [-0.47–0.38] |
| quz_ritual | quz | -0.12 [-0.44–0.26] | 0.17 [-0.23–0.65] |
| fin_chant | fin | 0.06 [-0.30–0.46] | 1.05 [0.29–1.98] |

## 4. How close do the genre texts come? Ratio R = reference / unmasked tablets

| Text | raw rep1 | raw rep2 | clean rep1 | clean rep2 | simple rep1 | simple rep2 |
|---|---|---|---|---|---|---|
| rap | 0.16 [0.09–0.32] | 0.20 [0.11–0.36] | 0.43 [0.22–0.85] | 0.32 [0.18–0.57] | 0.79 [0.48–1.26] | 0.87 [0.50–1.34] |
| mri_chant | 0.13 [0.07–0.26] | 0.15 [0.09–0.25] | 0.35 [0.17–0.69] | 0.24 [0.15–0.39] | 0.63 [0.39–1.05] | 0.64 [0.41–0.94] |
| haw_chant | 0.11 [0.05–0.24] | 0.18 [0.11–0.29] | 0.29 [0.14–0.59] | 0.28 [0.19–0.46] | 0.53 [0.29–0.90] | 0.77 [0.54–1.06] |
| quz_ritual | 0.06 [0.02–0.17] | 0.08 [0.04–0.14] | 0.16 [0.05–0.44] | 0.12 [0.06–0.22] | 0.31 [0.10–0.72] | 0.33 [0.17–0.56] |
| fin_chant | 0.05 [0.01–0.14] | 0.17 [0.08–0.32] | 0.13 [0.02–0.42] | 0.27 [0.14–0.50] | 0.24 [0.05–0.66] | 0.72 [0.40–1.21] |

(R is computed from independent replicate pairs; 1 = the reference repeats as much as the tablets.)

## 5. Script conventions and the glyph = word reading

Genre texts written in fake scripts drawn from the benchmark's distortion prior (logograms, ligatures, allographs, damage), and the same texts with whole words as units:

| Text | rep1_excess distorted | rep2_excess distorted | rep1_excess words | rep2_excess words |
|---|---|---|---|---|
| rap | 0.85 [0.55–1.29] | 2.01 [1.16–3.10] | 0.69 [0.28–1.19] | 2.08 [1.24–3.25] |
| mri_chant | 0.72 [0.44–1.11] | 1.44 [0.95–2.18] | 0.16 [0.02–0.42] | 1.20 [0.61–2.16] |
| haw_chant | 0.63 [0.32–1.10] | 1.70 [1.23–2.33] | 0.94 [0.47–1.71] | 1.49 [0.91–2.27] |
| quz_ritual | 0.33 [0.08–0.75] | 0.69 [0.25–1.18] | 0.31 [0.00–0.85] | 4.17 [1.88–9.44] |
| fin_chant | 0.26 [0.00–0.70] | 1.48 [0.68–2.50] | 0.82 [0.00–2.81] | 4.48 [1.46–9.38] |

Word level, UDHR texts (median rep1_excess / rep2_excess): mri 0.00/0.80, tah 0.11/0.37, haw 0.07/0.33, rar 0.07/0.38, smo 0.05/0.55, ton 0.03/0.28, quz 0.13/2.67, quy 0.00/0.66, ayr 0.00/0.00, arn 0.00/0.62, gug 0.00/0.07, fin 0.00/0.31, eus 0.21/0.83, tur 0.00/0.00, jpn 0.00/0.41.

## 6. Decision rules and paired K2 sensitivity analysis

K2 drops use the same windows before and after removing Ca6–Ca9 without refilling. Draws missing these lines count as zero change, so the median may be zero even if the passage matters. For draws touching the passage, the net drop subtracts the same draw's within-line shuffled drop. These are descriptive 95% ranges over resampled windows. Repeated draws of one passage cannot establish a calendar effect. Reference overlap uses a separate length-matched sample and cannot establish causation. Blank lines do not split the genre texts as originally proposed. The raw K5 decision varied across the original seeds. Treat both tests as exploratory.

### raw

* **K1** (kill genre): R_SA (Quechua liturgy, rep2) = 0.08 [0.04–0.14]; upper bound < 0.5 → genre rejected: **yes**. Kalevala R_C = 0.17 [0.08–0.32] → rejected: **yes**.
* **S1** (genre sufficient: a non-Polynesian genre text reaches R = 1 on both measures): no.
* **G1** (genre raises repetition in ≥ 3 of 4 languages): rep1 no (1/4), rep2 no (1/4).
* **K2** rep1_excess: paired drop 0.00 [0.00–1.69], shuffled drop 0.00 [-0.04–1.01], draws containing calendar lines 262/1000. Among those draws, drop 1.12 [-0.05–1.97], shuffled drop 0.45 [-0.16–1.36], paired net drop 0.61 [-0.08–1.31] (n=262). Masked overlap with ton (no).
* **K2** rep2_excess: paired drop 0.00 [-0.04–0.65], shuffled drop 0.00 [-0.06–1.01], draws containing calendar lines 262/1000. Among those draws, drop 0.28 [-0.22–0.82], shuffled drop 0.43 [-0.19–1.37], paired net drop -0.11 [-1.05–0.32] (n=262). Masked overlap with rap (no).
* **K3** (atypical after masking, above every reference): rep1 **yes** (masked lower 2.88 vs max reference upper 1.10), rep2 **yes** (masked lower 5.66 vs 2.59).
* **K4** (count/list-like runs): tablets 0.17 [0.00–0.41] vs max reference upper 0.36 → no.
* **K5** (a word-level genre text reaches the tablets on both measures): **yes**.
* **K6** (the excess is sequential, adjacency lower bound > 1): rep1 no, rep2 **yes**.
* **Rule 4**: Kalevala / best Polynesian chant (rap), rep2: 0.83 [0.45–1.66].

### clean

* **K1** (kill genre): R_SA (Quechua liturgy, rep2) = 0.12 [0.06–0.22]; upper bound < 0.5 → genre rejected: **yes**. Kalevala R_C = 0.27 [0.14–0.50] → rejected: **yes**.
* **S1** (genre sufficient: a non-Polynesian genre text reaches R = 1 on both measures): no.
* **G1** (genre raises repetition in ≥ 3 of 4 languages): rep1 no (1/4), rep2 no (1/4).
* **K2** rep1_excess: paired drop 0.00 [0.00–0.82], shuffled drop 0.00 [0.00–0.42], draws containing calendar lines 238/1000. Among those draws, drop 0.60 [0.01–0.93], shuffled drop 0.20 [-0.03–0.58], paired net drop 0.30 [0.00–0.69] (n=238). Masked overlap with ton (**yes**).
* **K2** rep2_excess: paired drop 0.00 [0.00–0.80], shuffled drop 0.00 [-0.01–0.43], draws containing calendar lines 238/1000. Among those draws, drop 0.53 [-0.04–0.88], shuffled drop 0.19 [-0.06–0.54], paired net drop 0.27 [-0.07–0.66] (n=238). Masked overlap with rap (no).
* **K3** (atypical after masking, above every reference): rep1 no (masked lower 1.02 vs max reference upper 1.10), rep2 **yes** (masked lower 3.67 vs 2.59).
* **K4** (count/list-like runs): tablets 0.21 [0.00–0.42] vs max reference upper 0.36 → no.
* **K5** (a word-level genre text reaches the tablets on both measures): **yes**.
* **K6** (the excess is sequential, adjacency lower bound > 1): rep1 no, rep2 **yes**.
* **Rule 4**: Kalevala / best Polynesian chant (rap), rep2: 0.83 [0.45–1.66].

### simple

* **K1** (kill genre): R_SA (Quechua liturgy, rep2) = 0.33 [0.17–0.56]; upper bound < 0.5 → genre rejected: no. Kalevala R_C = 0.72 [0.40–1.21] → rejected: no.
* **S1** (genre sufficient: a non-Polynesian genre text reaches R = 1 on both measures): no.
* **G1** (genre raises repetition in ≥ 3 of 4 languages): rep1 no (1/4), rep2 no (1/4).
* **K2** rep1_excess: paired drop 0.00 [0.00–0.23], shuffled drop 0.00 [0.00–0.23], draws containing calendar lines 199/1000. Among those draws, drop 0.16 [0.01–0.33], shuffled drop 0.12 [-0.03–0.32], paired net drop 0.02 [-0.08–0.14] (n=199). Masked overlap with ton (**yes**).
* **K2** rep2_excess: paired drop 0.00 [0.00–0.39], shuffled drop 0.00 [-0.00–0.24], draws containing calendar lines 199/1000. Among those draws, drop 0.27 [-0.02–0.54], shuffled drop 0.13 [-0.02–0.32], paired net drop 0.11 [-0.04–0.34] (n=199). Masked overlap with rap (**yes**).
* **K3** (atypical after masking, above every reference): rep1 no (masked lower 0.70 vs max reference upper 1.10), rep2 no (masked lower 1.57 vs 2.59).
* **K4** (count/list-like runs): tablets 0.16 [0.03–0.36] vs max reference upper 0.36 → no.
* **K5** (a word-level genre text reaches the tablets on both measures): **yes**.
* **K6** (the excess is sequential, adjacency lower bound > 1): rep1 no, rep2 **yes**.
* **Rule 4**: Kalevala / best Polynesian chant (rap), rep2: 0.83 [0.45–1.66].

## 7. Where the excess comes from (descriptive, not a decision rule)

`rep1_excess` = P(AA) / chance. The table splits it into the plain repeat probability P(AA) and the excess left after shuffling each line, which keeps which signs share a line and destroys their order: a shuffled excess above 1 means lines differ in which signs they use (clustering), not that signs follow themselves.

| Text | P(rep1) | P(rep2) | rep1_excess, lines shuffled | rep2_excess, lines shuffled |
|---|---|---|---|---|
| tablets raw | 0.030 [0.018–0.055] | 0.057 [0.036–0.081] | 4.52 [2.62–6.68] | 4.46 [2.60–6.37] |
| tablets clean | 0.032 [0.019–0.056] | 0.097 [0.069–0.127] | 2.33 [1.59–3.16] | 2.29 [1.57–3.23] |
| tablets simple | 0.046 [0.032–0.065] | 0.094 [0.073–0.121] | 1.40 [1.08–1.78] | 1.41 [1.10–1.83] |
| rap | 0.036 [0.026–0.046] | 0.081 [0.051–0.108] | 1.21 [0.94–1.51] | 1.21 [0.95–1.53] |
| mri_chant | 0.028 [0.020–0.039] | 0.057 [0.042–0.075] | 1.07 [0.84–1.38] | 1.08 [0.83–1.37] |
| haw_chant | 0.030 [0.019–0.044] | 0.088 [0.068–0.110] | 1.07 [0.85–1.31] | 1.08 [0.86–1.32] |
| quz_ritual | 0.005 [0.001–0.010] | 0.010 [0.005–0.017] | 1.21 [0.74–1.81] | 1.24 [0.79–1.80] |
| fin_chant | 0.002 [0.001–0.005] | 0.013 [0.007–0.022] | 1.15 [0.61–1.79] | 1.17 [0.64–1.76] |
| mri | 0.035 [0.025–0.045] | 0.058 [0.047–0.071] | 1.07 [0.85–1.29] | 1.05 [0.82–1.28] |
| tah | 0.027 [0.019–0.035] | 0.063 [0.048–0.080] | 1.00 [0.80–1.19] | 0.99 [0.79–1.20] |
| haw | 0.013 [0.007–0.019] | 0.088 [0.071–0.106] | 0.99 [0.78–1.20] | 0.99 [0.79–1.21] |
| rar | 0.025 [0.016–0.033] | 0.097 [0.080–0.117] | 0.97 [0.80–1.15] | 0.98 [0.81–1.17] |
| smo | 0.043 [0.032–0.054] | 0.102 [0.085–0.118] | 0.99 [0.80–1.19] | 0.99 [0.82–1.18] |
| ton | 0.030 [0.023–0.037] | 0.037 [0.026–0.050] | 1.03 [0.76–1.30] | 1.03 [0.76–1.33] |
| quz | 0.009 [0.005–0.013] | 0.010 [0.005–0.015] | 1.11 [0.74–1.53] | 1.12 [0.72–1.55] |
| quy | 0.003 [0.001–0.008] | 0.011 [0.004–0.018] | 1.01 [0.67–1.40] | 1.02 [0.65–1.45] |
| ayr | 0.007 [0.004–0.010] | 0.018 [0.013–0.023] | 0.99 [0.69–1.33] | 1.02 [0.67–1.37] |
| arn | 0.001 [0.000–0.004] | 0.007 [0.004–0.011] | 0.99 [0.60–1.38] | 0.98 [0.60–1.41] |
| gug | 0.004 [0.001–0.008] | 0.028 [0.019–0.039] | 0.94 [0.63–1.27] | 0.93 [0.63–1.27] |
| fin | 0.002 [0.000–0.005] | 0.004 [0.001–0.008] | 1.06 [0.53–1.63] | 1.08 [0.58–1.67] |
| eus | 0.001 [0.000–0.002] | 0.014 [0.009–0.019] | 0.88 [0.56–1.23] | 0.88 [0.54–1.27] |
| tur | 0.007 [0.003–0.011] | 0.006 [0.003–0.011] | 0.98 [0.50–1.48] | 0.98 [0.49–1.58] |
| jpn | 0.003 [0.001–0.007] | 0.041 [0.028–0.056] | 0.95 [0.70–1.25] | 0.96 [0.71–1.28] |

## 8. Checks

* Plain substitution cipher leaves every measure unchanged, for every text: **yes**.
* Text sizes (tokens excluding gaps / types): raw/unmasked 6,275/2,194, raw/calendar_masked 6,165/2,172, raw/no_C 5,557/2,048, clean/unmasked 8,945/546, clean/calendar_masked 8,795/542, clean/no_C 7,965/526, simple/unmasked 11,153/227, simple/calendar_masked 10,979/223, simple/no_C 9,972/213.
