# H4: excess repetition, genre or writing system?

> Context (rule 3): the repetition features are part of Test A, validated in `20261220-152801-benchmark` (distorted scripts, group identified with own language removed 0.78 [0.61, 0.92], chance 0.33). This experiment measures, it does not classify; its own checks are the synthetic tests in `tests/test_repetition.py` and the substitution-invariance check below.

Seed 1. Each value is the median and 95% interval over 1000 pseudo-texts of 1500 tokens (6 random contiguous windows). Tablets: glyph tokens of the default subset (A B C D E G N P R S); languages: syllables. Design and deviations: `research/hypotheses/H4-excess-repetition.md`.

`rep1_excess` / `rep2_excess`: P(sign repeated at distance 1 / 2) over the chance that two random tokens are identical (1 = chance). `long_run_share`: share of identical neighbours inside runs of 3+ signs. `adjacency`: the value over its value after shuffling each line (1 = the order adds nothing).

## 1. The tablets

| Transcription | Condition | rep1_excess | rep2_excess | long_run_share | adjacency (rep1) | adjacency (rep2) |
|---|---|---|---|---|---|---|
| raw | unmasked | 5.05 [2.72–8.19] | 9.22 [5.76–13.66] | 0.17 [0.00–0.40] | 1.13 [0.58–2.10] | 2.07 [1.26–3.63] |
| raw | calendar_masked | 4.85 [2.71–7.66] | 9.16 [5.56–13.22] | 0.15 [0.00–0.38] | 1.10 [0.58–2.00] | 2.06 [1.31–3.75] |
| raw | no_C | 4.82 [2.55–7.58] | 9.44 [5.89–14.25] | 0.12 [0.00–0.32] | 1.10 [0.55–2.19] | 2.21 [1.37–4.12] |
| clean | unmasked | 1.91 [1.06–3.49] | 5.64 [3.71–7.74] | 0.21 [0.00–0.43] | 0.83 [0.44–1.46] | 2.41 [1.59–3.97] |
| clean | calendar_masked | 1.84 [1.00–2.76] | 5.58 [3.71–7.78] | 0.19 [0.00–0.40] | 0.80 [0.40–1.32] | 2.42 [1.55–3.64] |
| clean | no_C | 1.74 [0.98–2.65] | 5.56 [3.55–7.71] | 0.17 [0.00–0.39] | 0.77 [0.41–1.35] | 2.44 [1.56–3.87] |
| simple | unmasked | 1.03 [0.70–1.48] | 2.07 [1.60–2.73] | 0.16 [0.03–0.35] | 0.73 [0.49–1.08] | 1.48 [1.10–1.99] |
| simple | calendar_masked | 1.00 [0.68–1.38] | 2.03 [1.58–2.63] | 0.15 [0.03–0.31] | 0.71 [0.48–1.05] | 1.48 [1.08–2.00] |
| simple | no_C | 0.98 [0.68–1.37] | 2.05 [1.59–2.62] | 0.13 [0.00–0.31] | 0.72 [0.47–1.02] | 1.50 [1.09–2.04] |

Leave one tablet out (median `rep1_excess` / `rep2_excess`):

| Transcription | −A | −B | −C | −D | −E | −G | −N | −P | −R | −S |
|---|---|---|---|---|---|---|---|---|---|---|
| raw | 4.82 / 9.09 | 5.38 / 8.49 | 4.96 / 9.34 | 5.03 / 9.24 | 5.04 / 8.80 | 5.41 / 9.29 | 5.20 / 8.80 | 4.63 / 8.41 | 5.05 / 9.45 | 5.51 / 9.67 |
| clean | 1.91 / 5.66 | 2.02 / 5.48 | 1.72 / 5.60 | 2.02 / 5.72 | 1.90 / 5.53 | 1.96 / 5.96 | 1.91 / 5.74 | 1.86 / 5.66 | 1.93 / 5.62 | 1.98 / 5.65 |
| simple | 1.00 / 2.05 | 1.05 / 2.11 | 0.99 / 2.08 | 1.03 / 2.08 | 1.00 / 2.07 | 1.03 / 2.06 | 1.04 / 2.09 | 1.04 / 2.12 | 1.00 / 2.10 | 1.01 / 2.07 |

## 2. Reference texts (syllables)

| Text | Group | Genre | Syllables | rep1_excess | rep2_excess | long_run_share | adjacency (rep2) |
|---|---|---|---|---|---|---|---|
| rap | Polynesian | chant | 9,237 | 0.80 [0.60–1.08] | 1.82 [1.06–2.58] | 0.09 [0.00–0.20] | 1.50 [0.90–2.30] |
| mri_chant | Polynesian | chant | 122,869 | 0.65 [0.45–0.91] | 1.32 [0.95–1.76] | 0.00 [0.00–0.15] | 1.24 [0.85–1.77] |
| haw_chant | Polynesian | chant | 22,207 | 0.54 [0.33–0.87] | 1.60 [1.27–1.96] | 0.06 [0.00–0.26] | 1.47 [1.12–1.97] |
| quz_ritual | South American | liturgy | 29,218 | 0.31 [0.12–0.66] | 0.69 [0.37–1.12] | 0.00 [0.00–0.38] | 0.57 [0.27–1.10] |
| fin_chant | Control | chant | 189,581 | 0.28 [0.06–0.64] | 1.53 [0.91–2.32] | 0.00 [0.00–0.00] | 1.33 [0.65–2.78] |
| mri | Polynesian | UDHR | 6,476 | 0.70 [0.48–0.90] | 1.18 [0.96–1.41] | 0.00 [0.00–0.00] | 1.13 [0.85–1.50] |
| tah | Polynesian | UDHR | 6,585 | 0.46 [0.33–0.58] | 1.06 [0.81–1.31] | 0.05 [0.00–0.17] | 1.07 [0.78–1.45] |
| haw | Polynesian | UDHR | 4,710 | 0.24 [0.12–0.37] | 1.66 [1.39–1.94] | 0.00 [0.00–0.24] | 1.69 [1.29–2.18] |
| rar | Polynesian | UDHR | 6,677 | 0.35 [0.24–0.48] | 1.34 [1.13–1.61] | 0.05 [0.00–0.15] | 1.38 [1.06–1.81] |
| smo | Polynesian | UDHR | 6,994 | 0.63 [0.49–0.78] | 1.52 [1.29–1.75] | 0.00 [0.00–0.08] | 1.52 [1.20–1.92] |
| ton | Polynesian | UDHR | 6,587 | 0.90 [0.70–1.10] | 1.11 [0.77–1.48] | 0.00 [0.00–0.00] | 1.08 [0.70–1.65] |
| quz | South American | UDHR | 3,098 | 0.45 [0.24–0.69] | 0.53 [0.28–0.79] | 0.00 [0.00–0.00] | 0.47 [0.22–0.84] |
| quy | South American | UDHR | 4,388 | 0.18 [0.03–0.40] | 0.52 [0.23–0.88] | 0.00 [0.00–0.00] | 0.50 [0.22–1.00] |
| ayr | South American | UDHR | 3,235 | 0.33 [0.19–0.46] | 0.83 [0.60–1.02] | 0.00 [0.00–0.00] | 0.81 [0.53–1.27] |
| arn | South American | UDHR | 3,411 | 0.08 [0.00–0.21] | 0.40 [0.22–0.59] | 0.00 [0.00–0.00] | 0.40 [0.21–0.72] |
| gug | South American | UDHR | 3,750 | 0.20 [0.06–0.38] | 1.36 [0.96–1.82] | 0.00 [0.00–0.00] | 1.47 [0.91–2.50] |
| fin | Control | UDHR | 3,994 | 0.22 [0.00–0.46] | 0.46 [0.15–0.82] | 0.00 [0.00–0.00] | 0.43 [0.14–1.00] |
| eus | Control | UDHR | 4,383 | 0.03 [0.00–0.11] | 0.71 [0.48–0.95] | 0.00 [0.00–0.00] | 0.80 [0.50–1.38] |
| tur | Control | UDHR | 3,657 | 0.68 [0.31–1.08] | 0.65 [0.29–1.05] | 0.00 [0.00–0.00] | 0.67 [0.26–1.56] |
| jpn | Control | UDHR | 5,134 | 0.11 [0.04–0.20] | 1.32 [0.85–1.77] | 0.00 [0.00–0.00] | 1.36 [0.85–2.06] |

## 3. Genre effect within a language (genre − UDHR)

| Genre text | UDHR | Δ rep1_excess | Δ rep2_excess |
|---|---|---|---|
| mri_chant | mri | -0.05 [-0.35–0.32] | 0.14 [-0.28–0.63] |
| haw_chant | haw | 0.30 [0.08–0.67] | -0.06 [-0.49–0.39] |
| quz_ritual | quz | -0.14 [-0.43–0.26] | 0.15 [-0.25–0.68] |
| fin_chant | fin | 0.07 [-0.29–0.46] | 1.07 [0.31–1.94] |

## 4. How close do the genre texts come? Ratio R = reference / unmasked tablets

| Text | raw rep1 | raw rep2 | clean rep1 | clean rep2 | simple rep1 | simple rep2 |
|---|---|---|---|---|---|---|
| rap | 0.16 [0.09–0.31] | 0.20 [0.10–0.35] | 0.43 [0.21–0.83] | 0.32 [0.18–0.54] | 0.78 [0.48–1.31] | 0.87 [0.48–1.37] |
| mri_chant | 0.13 [0.07–0.25] | 0.15 [0.09–0.24] | 0.34 [0.18–0.68] | 0.24 [0.15–0.39] | 0.64 [0.38–1.07] | 0.64 [0.42–0.92] |
| haw_chant | 0.11 [0.05–0.24] | 0.17 [0.11–0.30] | 0.29 [0.13–0.61] | 0.28 [0.19–0.45] | 0.52 [0.30–1.00] | 0.77 [0.54–1.10] |
| quz_ritual | 0.06 [0.02–0.16] | 0.08 [0.03–0.14] | 0.16 [0.05–0.43] | 0.12 [0.06–0.23] | 0.30 [0.11–0.68] | 0.33 [0.17–0.55] |
| fin_chant | 0.05 [0.01–0.16] | 0.17 [0.09–0.32] | 0.14 [0.02–0.42] | 0.27 [0.15–0.49] | 0.26 [0.05–0.68] | 0.73 [0.42–1.23] |

(R is computed from independent replicate pairs; 1 = the reference repeats as much as the tablets.)

## 5. Script conventions and the glyph = word reading

Genre texts written in fake scripts drawn from the benchmark's distortion prior (logograms, ligatures, allographs, damage), and the same texts with whole words as units:

| Text | rep1_excess distorted | rep2_excess distorted | rep1_excess words | rep2_excess words |
|---|---|---|---|---|
| rap | 0.86 [0.53–1.27] | 2.00 [1.19–2.97] | 0.70 [0.25–1.21] | 2.13 [1.27–3.29] |
| mri_chant | 0.71 [0.44–1.12] | 1.42 [0.97–2.10] | 0.15 [0.03–0.42] | 1.19 [0.61–2.22] |
| haw_chant | 0.64 [0.35–1.09] | 1.70 [1.25–2.36] | 0.95 [0.49–1.77] | 1.49 [0.94–2.30] |
| quz_ritual | 0.32 [0.07–0.70] | 0.68 [0.25–1.22] | 0.34 [0.00–0.93] | 4.09 [1.94–9.42] |
| fin_chant | 0.27 [0.00–0.75] | 1.51 [0.69–2.48] | 0.81 [0.00–2.79] | 4.38 [1.52–8.92] |

Word level, UDHR texts (median rep1_excess / rep2_excess): mri 0.00/0.80, tah 0.11/0.37, haw 0.07/0.33, rar 0.07/0.39, smo 0.05/0.56, ton 0.03/0.29, quz 0.13/2.64, quy 0.00/0.65, ayr 0.00/0.00, arn 0.00/0.62, gug 0.00/0.07, fin 0.00/0.31, eus 0.21/0.82, tur 0.00/0.00, jpn 0.00/0.40.

## 6. Decision rules and paired K2 sensitivity analysis

K2 drops use the same windows before and after removing Ca6–Ca9 without refilling. Draws missing these lines count as zero change, so the median may be zero even if the passage matters. For draws touching the passage, the net drop subtracts the same draw's within-line shuffled drop. These are descriptive 95% ranges over resampled windows. Repeated draws of one passage cannot establish a calendar effect. Reference overlap uses a separate length-matched sample and cannot establish causation. Blank lines do not split the genre texts as originally proposed. The raw K5 decision varied across the original seeds. Treat both tests as exploratory.

### raw

* **K1** (kill genre): R_SA (Quechua liturgy, rep2) = 0.08 [0.03–0.14]; upper bound < 0.5 → genre rejected: **yes**. Kalevala R_C = 0.17 [0.09–0.32] → rejected: **yes**.
* **S1** (genre sufficient: a non-Polynesian genre text reaches R = 1 on both measures): no.
* **G1** (genre raises repetition in ≥ 3 of 4 languages): rep1 no (1/4), rep2 no (1/4).
* **K2** rep1_excess: paired drop 0.00 [0.00–1.78], shuffled drop 0.00 [-0.07–0.99], draws containing calendar lines 273/1000. Among those draws, drop 1.05 [-0.05–2.06], shuffled drop 0.43 [-0.16–1.34], paired net drop 0.57 [-0.09–1.39] (n=273). Masked overlap with ton (no).
* **K2** rep2_excess: paired drop 0.00 [-0.10–0.66], shuffled drop 0.00 [-0.05–0.87], draws containing calendar lines 273/1000. Among those draws, drop 0.26 [-0.35–0.87], shuffled drop 0.37 [-0.17–1.07], paired net drop -0.07 [-0.86–0.45] (n=273). Masked overlap with rap (no).
* **K3** (atypical after masking, above every reference): rep1 **yes** (masked lower 2.71 vs max reference upper 1.10), rep2 **yes** (masked lower 5.56 vs 2.58).
* **K4** (count/list-like runs): tablets 0.17 [0.00–0.40] vs max reference upper 0.38 → no.
* **K5** (a word-level genre text reaches the tablets on both measures): **yes**.
* **K6** (the excess is sequential, adjacency lower bound > 1): rep1 no, rep2 **yes**.
* **Rule 4**: Kalevala / best Polynesian chant (rap), rep2: 0.84 [0.44–1.56].

### clean

* **K1** (kill genre): R_SA (Quechua liturgy, rep2) = 0.12 [0.06–0.23]; upper bound < 0.5 → genre rejected: **yes**. Kalevala R_C = 0.27 [0.15–0.49] → rejected: **yes**.
* **S1** (genre sufficient: a non-Polynesian genre text reaches R = 1 on both measures): no.
* **G1** (genre raises repetition in ≥ 3 of 4 languages): rep1 no (1/4), rep2 no (1/4).
* **K2** rep1_excess: paired drop 0.00 [0.00–0.82], shuffled drop 0.00 [-0.01–0.43], draws containing calendar lines 230/1000. Among those draws, drop 0.52 [0.02–1.08], shuffled drop 0.21 [-0.05–0.54], paired net drop 0.27 [-0.01–0.76] (n=230). Masked overlap with ton (**yes**).
* **K2** rep2_excess: paired drop 0.00 [-0.00–0.82], shuffled drop 0.00 [-0.01–0.43], draws containing calendar lines 230/1000. Among those draws, drop 0.50 [-0.05–1.12], shuffled drop 0.17 [-0.05–0.54], paired net drop 0.26 [-0.06–0.72] (n=230). Masked overlap with rap (no).
* **K3** (atypical after masking, above every reference): rep1 no (masked lower 1.00 vs max reference upper 1.10), rep2 **yes** (masked lower 3.71 vs 2.58).
* **K4** (count/list-like runs): tablets 0.21 [0.00–0.43] vs max reference upper 0.38 → no.
* **K5** (a word-level genre text reaches the tablets on both measures): **yes**.
* **K6** (the excess is sequential, adjacency lower bound > 1): rep1 no, rep2 **yes**.
* **Rule 4**: Kalevala / best Polynesian chant (rap), rep2: 0.84 [0.44–1.56].

### simple

* **K1** (kill genre): R_SA (Quechua liturgy, rep2) = 0.33 [0.17–0.55]; upper bound < 0.5 → genre rejected: no. Kalevala R_C = 0.73 [0.42–1.23] → rejected: no.
* **S1** (genre sufficient: a non-Polynesian genre text reaches R = 1 on both measures): no.
* **G1** (genre raises repetition in ≥ 3 of 4 languages): rep1 no (1/4), rep2 no (1/4).
* **K2** rep1_excess: paired drop 0.00 [0.00–0.24], shuffled drop 0.00 [-0.01–0.23], draws containing calendar lines 220/1000. Among those draws, drop 0.13 [0.01–0.30], shuffled drop 0.10 [-0.03–0.31], paired net drop 0.02 [-0.07–0.14] (n=220). Masked overlap with ton (**yes**).
* **K2** rep2_excess: paired drop 0.00 [-0.00–0.38], shuffled drop 0.00 [-0.01–0.25], draws containing calendar lines 220/1000. Among those draws, drop 0.21 [-0.02–0.52], shuffled drop 0.11 [-0.03–0.32], paired net drop 0.10 [-0.03–0.28] (n=220). Masked overlap with rap (**yes**).
* **K3** (atypical after masking, above every reference): rep1 no (masked lower 0.68 vs max reference upper 1.10), rep2 no (masked lower 1.58 vs 2.58).
* **K4** (count/list-like runs): tablets 0.16 [0.03–0.35] vs max reference upper 0.38 → no.
* **K5** (a word-level genre text reaches the tablets on both measures): **yes**.
* **K6** (the excess is sequential, adjacency lower bound > 1): rep1 no, rep2 **yes**.
* **Rule 4**: Kalevala / best Polynesian chant (rap), rep2: 0.84 [0.44–1.56].

## 7. Where the excess comes from (descriptive, not a decision rule)

`rep1_excess` = P(AA) / chance. The table splits it into the plain repeat probability P(AA) and the excess left after shuffling each line, which keeps which signs share a line and destroys their order: a shuffled excess above 1 means lines differ in which signs they use (clustering), not that signs follow themselves.

| Text | P(rep1) | P(rep2) | rep1_excess, lines shuffled | rep2_excess, lines shuffled |
|---|---|---|---|---|
| tablets raw | 0.030 [0.017–0.055] | 0.058 [0.037–0.082] | 4.58 [2.65–6.58] | 4.43 [2.69–6.59] |
| tablets clean | 0.032 [0.019–0.057] | 0.096 [0.068–0.127] | 2.31 [1.61–3.16] | 2.32 [1.58–3.20] |
| tablets simple | 0.046 [0.031–0.066] | 0.094 [0.072–0.121] | 1.41 [1.09–1.77] | 1.41 [1.09–1.76] |
| rap | 0.036 [0.026–0.045] | 0.080 [0.052–0.108] | 1.21 [0.94–1.51] | 1.20 [0.94–1.52] |
| mri_chant | 0.028 [0.019–0.039] | 0.056 [0.041–0.075] | 1.07 [0.81–1.37] | 1.08 [0.82–1.36] |
| haw_chant | 0.030 [0.019–0.047] | 0.088 [0.068–0.109] | 1.08 [0.86–1.30] | 1.08 [0.86–1.33] |
| quz_ritual | 0.005 [0.002–0.010] | 0.010 [0.005–0.017] | 1.23 [0.80–1.80] | 1.22 [0.79–1.86] |
| fin_chant | 0.003 [0.001–0.006] | 0.014 [0.008–0.022] | 1.17 [0.63–1.80] | 1.17 [0.65–1.80] |
| mri | 0.035 [0.024–0.044] | 0.059 [0.047–0.070] | 1.07 [0.86–1.30] | 1.04 [0.84–1.29] |
| tah | 0.027 [0.020–0.035] | 0.064 [0.047–0.079] | 0.99 [0.81–1.18] | 0.99 [0.81–1.20] |
| haw | 0.013 [0.007–0.019] | 0.088 [0.072–0.107] | 0.99 [0.80–1.21] | 0.99 [0.79–1.21] |
| rar | 0.025 [0.017–0.034] | 0.097 [0.079–0.118] | 0.97 [0.81–1.15] | 0.98 [0.80–1.15] |
| smo | 0.043 [0.032–0.054] | 0.102 [0.085–0.119] | 0.99 [0.81–1.18] | 0.99 [0.82–1.19] |
| ton | 0.030 [0.023–0.037] | 0.037 [0.026–0.050] | 1.02 [0.75–1.31] | 1.02 [0.75–1.32] |
| quz | 0.009 [0.005–0.013] | 0.010 [0.006–0.015] | 1.13 [0.73–1.54] | 1.12 [0.78–1.56] |
| quy | 0.003 [0.001–0.008] | 0.010 [0.004–0.018] | 1.02 [0.69–1.39] | 1.04 [0.67–1.41] |
| ayr | 0.007 [0.004–0.010] | 0.018 [0.012–0.023] | 1.00 [0.67–1.35] | 1.01 [0.66–1.38] |
| arn | 0.001 [0.000–0.003] | 0.007 [0.004–0.011] | 0.98 [0.63–1.39] | 0.99 [0.63–1.38] |
| gug | 0.004 [0.001–0.008] | 0.028 [0.019–0.039] | 0.92 [0.61–1.30] | 0.92 [0.61–1.31] |
| fin | 0.002 [0.000–0.005] | 0.004 [0.001–0.008] | 1.07 [0.54–1.66] | 1.09 [0.56–1.66] |
| eus | 0.001 [0.000–0.002] | 0.014 [0.009–0.019] | 0.87 [0.55–1.25] | 0.88 [0.58–1.21] |
| tur | 0.007 [0.003–0.011] | 0.006 [0.003–0.010] | 0.96 [0.49–1.54] | 0.97 [0.48–1.53] |
| jpn | 0.003 [0.001–0.006] | 0.042 [0.027–0.057] | 0.96 [0.71–1.26] | 0.96 [0.71–1.26] |

## 8. Checks

* Plain substitution cipher leaves every measure unchanged, for every text: **yes**.
* Text sizes (tokens excluding gaps / types): raw/unmasked 6,275/2,194, raw/calendar_masked 6,165/2,172, raw/no_C 5,557/2,048, clean/unmasked 8,945/546, clean/calendar_masked 8,795/542, clean/no_C 7,965/526, simple/unmasked 11,153/227, simple/calendar_masked 10,979/223, simple/no_C 9,972/213.
