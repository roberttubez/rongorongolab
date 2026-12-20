# H4: excess repetition, genre or writing system?

> Context (rule 3): the repetition features are part of Test A, validated in `20261220-152801-benchmark` (distorted scripts, group identified with own language removed 0.78 [0.61, 0.92], chance 0.33). This experiment measures, it does not classify; its own checks are the synthetic tests in `tests/test_repetition.py` and the substitution-invariance check below.

Seed 2. Each value is the median and 95% interval over 1000 pseudo-texts of 1500 tokens (6 random contiguous windows). Tablets: glyph tokens of the default subset (A B C D E G N P R S); languages: syllables. Pre-registered design and rules: `research/hypotheses/H4-excess-repetition.md`.

`rep1_excess` / `rep2_excess`: P(sign repeated at distance 1 / 2) over the chance that two random tokens are identical (1 = chance). `long_run_share`: share of identical neighbours inside runs of 3+ signs. `adjacency`: the value over its value after shuffling each line (1 = the order adds nothing).

## 1. The tablets

| Transcription | Condition | rep1_excess | rep2_excess | long_run_share | adjacency (rep1) | adjacency (rep2) |
|---|---|---|---|---|---|---|
| raw | unmasked | 5.04 [2.83–8.52] | 9.03 [5.68–13.38] | 0.17 [0.00–0.40] | 1.11 [0.58–2.07] | 2.02 [1.24–3.88] |
| raw | calendar_masked | 4.86 [2.68–7.53] | 9.15 [5.67–13.55] | 0.14 [0.00–0.33] | 1.09 [0.57–2.06] | 2.08 [1.25–3.89] |
| raw | no_C | 4.78 [2.37–7.51] | 9.40 [5.91–14.19] | 0.10 [0.00–0.33] | 1.07 [0.51–2.22] | 2.22 [1.39–4.00] |
| clean | unmasked | 1.90 [1.06–3.42] | 5.67 [3.74–7.64] | 0.21 [0.00–0.43] | 0.82 [0.44–1.52] | 2.40 [1.54–3.67] |
| clean | calendar_masked | 1.82 [0.95–2.81] | 5.58 [3.79–7.75] | 0.19 [0.00–0.40] | 0.80 [0.41–1.30] | 2.50 [1.61–3.94] |
| clean | no_C | 1.78 [1.05–2.69] | 5.71 [3.72–7.68] | 0.16 [0.00–0.39] | 0.80 [0.42–1.40] | 2.55 [1.61–3.80] |
| simple | unmasked | 1.02 [0.69–1.44] | 2.09 [1.57–2.72] | 0.15 [0.00–0.34] | 0.73 [0.47–1.04] | 1.48 [1.14–1.98] |
| simple | calendar_masked | 1.00 [0.70–1.37] | 2.04 [1.60–2.62] | 0.15 [0.03–0.30] | 0.72 [0.48–1.01] | 1.45 [1.09–2.00] |
| simple | no_C | 0.99 [0.70–1.39] | 2.07 [1.57–2.72] | 0.13 [0.00–0.30] | 0.72 [0.48–1.04] | 1.49 [1.10–2.04] |

Leave one tablet out (median `rep1_excess` / `rep2_excess`):

| Transcription | −A | −B | −C | −D | −E | −G | −N | −P | −R | −S |
|---|---|---|---|---|---|---|---|---|---|---|
| raw | 4.78 / 9.14 | 5.44 / 8.86 | 4.71 / 9.64 | 4.79 / 9.28 | 4.96 / 8.69 | 5.16 / 9.09 | 5.18 / 8.67 | 4.65 / 8.60 | 4.99 / 9.43 | 5.39 / 9.65 |
| clean | 1.98 / 5.77 | 2.08 / 5.58 | 1.72 / 5.61 | 1.87 / 5.61 | 1.95 / 5.56 | 1.95 / 5.87 | 1.91 / 5.62 | 1.80 / 5.52 | 1.87 / 5.64 | 1.96 / 5.65 |
| simple | 1.01 / 2.04 | 1.05 / 2.11 | 0.98 / 2.03 | 1.03 / 2.08 | 0.98 / 2.05 | 1.05 / 2.11 | 1.04 / 2.07 | 1.03 / 2.13 | 0.99 / 2.08 | 1.04 / 2.10 |

## 2. Reference texts (syllables)

| Text | Group | Genre | Syllables | rep1_excess | rep2_excess | long_run_share | adjacency (rep2) |
|---|---|---|---|---|---|---|---|
| rap | Polynesian | chant | 9,237 | 0.81 [0.59–1.05] | 1.82 [1.11–2.54] | 0.08 [0.00–0.19] | 1.48 [0.89–2.32] |
| mri_chant | Polynesian | chant | 122,869 | 0.65 [0.45–0.92] | 1.34 [0.98–1.75] | 0.00 [0.00–0.14] | 1.23 [0.87–1.82] |
| haw_chant | Polynesian | chant | 22,207 | 0.55 [0.33–0.82] | 1.59 [1.27–1.98] | 0.06 [0.00–0.24] | 1.49 [1.09–2.02] |
| quz_ritual | South American | liturgy | 29,218 | 0.31 [0.10–0.66] | 0.69 [0.35–1.07] | 0.00 [0.00–0.34] | 0.57 [0.26–1.06] |
| fin_chant | Control | chant | 189,581 | 0.25 [0.00–0.59] | 1.52 [0.89–2.32] | 0.00 [0.00–0.00] | 1.32 [0.70–2.67] |
| mri | Polynesian | UDHR | 6,476 | 0.70 [0.48–0.90] | 1.18 [0.94–1.42] | 0.00 [0.00–0.00] | 1.14 [0.85–1.52] |
| tah | Polynesian | UDHR | 6,585 | 0.46 [0.33–0.59] | 1.06 [0.80–1.31] | 0.05 [0.00–0.18] | 1.06 [0.77–1.44] |
| haw | Polynesian | UDHR | 4,710 | 0.24 [0.12–0.37] | 1.65 [1.38–1.94] | 0.00 [0.00–0.20] | 1.67 [1.27–2.19] |
| rar | Polynesian | UDHR | 6,677 | 0.35 [0.24–0.48] | 1.34 [1.11–1.61] | 0.05 [0.00–0.15] | 1.38 [1.07–1.79] |
| smo | Polynesian | UDHR | 6,994 | 0.64 [0.47–0.78] | 1.51 [1.27–1.74] | 0.00 [0.00–0.07] | 1.52 [1.20–1.95] |
| ton | Polynesian | UDHR | 6,587 | 0.90 [0.70–1.09] | 1.11 [0.77–1.48] | 0.00 [0.00–0.00] | 1.09 [0.69–1.63] |
| quz | South American | UDHR | 3,098 | 0.45 [0.24–0.70] | 0.53 [0.28–0.77] | 0.00 [0.00–0.00] | 0.46 [0.22–0.81] |
| quy | South American | UDHR | 4,388 | 0.18 [0.04–0.40] | 0.53 [0.22–0.87] | 0.00 [0.00–0.00] | 0.51 [0.20–1.05] |
| ayr | South American | UDHR | 3,235 | 0.32 [0.19–0.45] | 0.83 [0.62–1.03] | 0.00 [0.00–0.00] | 0.81 [0.54–1.27] |
| arn | South American | UDHR | 3,411 | 0.08 [0.00–0.20] | 0.41 [0.22–0.59] | 0.00 [0.00–0.00] | 0.41 [0.21–0.76] |
| gug | South American | UDHR | 3,750 | 0.21 [0.07–0.38] | 1.37 [0.97–1.84] | 0.00 [0.00–0.00] | 1.48 [0.89–2.48] |
| fin | Control | UDHR | 3,994 | 0.22 [0.00–0.46] | 0.46 [0.15–0.81] | 0.00 [0.00–0.00] | 0.43 [0.12–1.00] |
| eus | Control | UDHR | 4,383 | 0.04 [0.00–0.11] | 0.71 [0.49–0.95] | 0.00 [0.00–0.00] | 0.80 [0.48–1.40] |
| tur | Control | UDHR | 3,657 | 0.68 [0.30–1.07] | 0.65 [0.28–1.11] | 0.00 [0.00–0.00] | 0.67 [0.27–1.60] |
| jpn | Control | UDHR | 5,134 | 0.11 [0.04–0.20] | 1.31 [0.85–1.79] | 0.00 [0.00–0.00] | 1.33 [0.85–2.03] |

## 3. Genre effect within a language (genre − UDHR)

| Genre text | UDHR | Δ rep1_excess | Δ rep2_excess |
|---|---|---|---|
| mri_chant | mri | -0.04 [-0.36–0.28] | 0.16 [-0.26–0.65] |
| haw_chant | haw | 0.32 [0.04–0.60] | -0.06 [-0.48–0.42] |
| quz_ritual | quz | -0.14 [-0.46–0.28] | 0.17 [-0.26–0.61] |
| fin_chant | fin | 0.05 [-0.31–0.43] | 1.06 [0.34–1.94] |

## 4. How close do the genre texts come? Ratio R = reference / unmasked tablets

| Text | raw rep1 | raw rep2 | clean rep1 | clean rep2 | simple rep1 | simple rep2 |
|---|---|---|---|---|---|---|
| rap | 0.16 [0.09–0.31] | 0.20 [0.10–0.36] | 0.43 [0.23–0.82] | 0.32 [0.17–0.55] | 0.78 [0.51–1.29] | 0.87 [0.50–1.35] |
| mri_chant | 0.13 [0.07–0.25] | 0.15 [0.09–0.25] | 0.35 [0.17–0.68] | 0.24 [0.15–0.39] | 0.64 [0.38–1.02] | 0.64 [0.42–0.95] |
| haw_chant | 0.11 [0.05–0.23] | 0.18 [0.11–0.29] | 0.29 [0.14–0.59] | 0.28 [0.20–0.45] | 0.54 [0.30–0.98] | 0.76 [0.54–1.07] |
| quz_ritual | 0.06 [0.02–0.15] | 0.08 [0.03–0.15] | 0.16 [0.05–0.42] | 0.12 [0.06–0.22] | 0.30 [0.10–0.72] | 0.33 [0.16–0.56] |
| fin_chant | 0.05 [0.00–0.15] | 0.17 [0.09–0.32] | 0.13 [0.00–0.40] | 0.27 [0.15–0.47] | 0.25 [0.00–0.63] | 0.72 [0.41–1.21] |

(R is computed from independent replicate pairs; 1 = the reference repeats as much as the tablets.)

## 5. Script conventions and the glyph = word reading

Genre texts written in fake scripts drawn from the benchmark's distortion prior (logograms, ligatures, allographs, damage), and the same texts with whole words as units:

| Text | rep1_excess distorted | rep2_excess distorted | rep1_excess words | rep2_excess words |
|---|---|---|---|---|
| rap | 0.86 [0.55–1.32] | 2.00 [1.19–2.92] | 0.70 [0.29–1.19] | 2.13 [1.31–3.33] |
| mri_chant | 0.71 [0.42–1.14] | 1.44 [0.95–2.16] | 0.16 [0.03–0.45] | 1.24 [0.66–2.42] |
| haw_chant | 0.63 [0.34–1.12] | 1.70 [1.25–2.32] | 0.96 [0.51–1.72] | 1.53 [0.90–2.21] |
| quz_ritual | 0.32 [0.06–0.71] | 0.68 [0.27–1.17] | 0.28 [0.00–0.88] | 4.19 [1.91–9.63] |
| fin_chant | 0.24 [0.00–0.72] | 1.52 [0.69–2.47] | 0.82 [0.00–2.67] | 4.39 [1.57–8.96] |

Word level, UDHR texts (median rep1_excess / rep2_excess): mri 0.00/0.79, tah 0.11/0.37, haw 0.07/0.33, rar 0.08/0.39, smo 0.05/0.56, ton 0.03/0.28, quz 0.13/2.64, quy 0.00/0.65, ayr 0.00/0.00, arn 0.00/0.62, gug 0.00/0.07, fin 0.00/0.31, eus 0.21/0.84, tur 0.00/0.00, jpn 0.00/0.42.

## 6. Pre-registered decision rules

### raw

* **K1** (kill genre): R_SA (Quechua liturgy, rep2) = 0.08 [0.03–0.15]; upper bound < 0.5 → genre rejected: **yes**. Kalevala R_C = 0.17 [0.09–0.32] → rejected: **yes**.
* **S1** (genre sufficient: a non-Polynesian genre text reaches R = 1 on both measures): no.
* **G1** (genre raises repetition in ≥ 3 of 4 languages): rep1 no (1/4), rep2 no (1/4).
* **K2** rep1_excess: drop when Ca6–Ca9 are masked 0.24 [-3.43–4.22]; contributes: no; explains (masked overlaps the most repetitive reference, ton): no.
* **K2** rep2_excess: drop when Ca6–Ca9 are masked -0.09 [-5.27–5.39]; contributes: no; explains (masked overlaps the most repetitive reference, rap): no.
* **K3** (atypical after masking, above every reference): rep1 **yes** (masked lower 2.68 vs max reference upper 1.09), rep2 **yes** (masked lower 5.67 vs 2.54).
* **K4** (count/list-like runs): tablets 0.17 [0.00–0.40] vs max reference upper 0.34 → no.
* **K5** (a word-level genre text reaches the tablets on both measures): no.
* **K6** (the excess is sequential, adjacency lower bound > 1): rep1 no, rep2 **yes**.
* **Rule 4**: Kalevala / best Polynesian chant (rap), rep2: 0.84 [0.46–1.57].

### clean

* **K1** (kill genre): R_SA (Quechua liturgy, rep2) = 0.12 [0.06–0.22]; upper bound < 0.5 → genre rejected: **yes**. Kalevala R_C = 0.27 [0.15–0.47] → rejected: **yes**.
* **S1** (genre sufficient: a non-Polynesian genre text reaches R = 1 on both measures): no.
* **G1** (genre raises repetition in ≥ 3 of 4 languages): rep1 no (1/4), rep2 no (1/4).
* **K2** rep1_excess: drop when Ca6–Ca9 are masked 0.08 [-1.25–1.85]; contributes: no; explains (masked overlaps the most repetitive reference, ton): **yes**.
* **K2** rep2_excess: drop when Ca6–Ca9 are masked 0.10 [-2.86–2.90]; contributes: no; explains (masked overlaps the most repetitive reference, rap): no.
* **K3** (atypical after masking, above every reference): rep1 no (masked lower 0.95 vs max reference upper 1.09), rep2 **yes** (masked lower 3.79 vs 2.54).
* **K4** (count/list-like runs): tablets 0.21 [0.00–0.43] vs max reference upper 0.34 → no.
* **K5** (a word-level genre text reaches the tablets on both measures): **yes**.
* **K6** (the excess is sequential, adjacency lower bound > 1): rep1 no, rep2 **yes**.
* **Rule 4**: Kalevala / best Polynesian chant (rap), rep2: 0.84 [0.46–1.57].

### simple

* **K1** (kill genre): R_SA (Quechua liturgy, rep2) = 0.33 [0.16–0.56]; upper bound < 0.5 → genre rejected: no. Kalevala R_C = 0.72 [0.41–1.21] → rejected: no.
* **S1** (genre sufficient: a non-Polynesian genre text reaches R = 1 on both measures): no.
* **G1** (genre raises repetition in ≥ 3 of 4 languages): rep1 no (1/4), rep2 no (1/4).
* **K2** rep1_excess: drop when Ca6–Ca9 are masked 0.02 [-0.49–0.50]; contributes: no; explains (masked overlaps the most repetitive reference, ton): **yes**.
* **K2** rep2_excess: drop when Ca6–Ca9 are masked 0.04 [-0.71–0.84]; contributes: no; explains (masked overlaps the most repetitive reference, rap): **yes**.
* **K3** (atypical after masking, above every reference): rep1 no (masked lower 0.70 vs max reference upper 1.09), rep2 no (masked lower 1.60 vs 2.54).
* **K4** (count/list-like runs): tablets 0.15 [0.00–0.34] vs max reference upper 0.34 → no.
* **K5** (a word-level genre text reaches the tablets on both measures): **yes**.
* **K6** (the excess is sequential, adjacency lower bound > 1): rep1 no, rep2 **yes**.
* **Rule 4**: Kalevala / best Polynesian chant (rap), rep2: 0.84 [0.46–1.57].

## 7. Where the excess comes from (descriptive, not a decision rule)

`rep1_excess` = P(AA) / chance. The table splits it into the plain repeat probability P(AA) and the excess left after shuffling each line, which keeps which signs share a line and destroys their order: a shuffled excess above 1 means lines differ in which signs they use (clustering), not that signs follow themselves.

| Text | P(rep1) | P(rep2) | rep1_excess, lines shuffled | rep2_excess, lines shuffled |
|---|---|---|---|---|
| tablets raw | 0.031 [0.018–0.059] | 0.058 [0.036–0.081] | 4.64 [2.74–6.65] | 4.45 [2.56–6.47] |
| tablets clean | 0.032 [0.018–0.058] | 0.096 [0.068–0.125] | 2.33 [1.54–3.20] | 2.33 [1.57–3.26] |
| tablets simple | 0.046 [0.032–0.065] | 0.095 [0.073–0.121] | 1.40 [1.11–1.79] | 1.40 [1.08–1.77] |
| rap | 0.036 [0.026–0.045] | 0.080 [0.051–0.106] | 1.22 [0.92–1.51] | 1.21 [0.94–1.53] |
| mri_chant | 0.028 [0.020–0.039] | 0.057 [0.042–0.074] | 1.09 [0.83–1.37] | 1.08 [0.82–1.36] |
| haw_chant | 0.030 [0.019–0.045] | 0.088 [0.069–0.110] | 1.08 [0.86–1.33] | 1.07 [0.84–1.32] |
| quz_ritual | 0.005 [0.001–0.009] | 0.010 [0.005–0.016] | 1.22 [0.74–1.81] | 1.24 [0.76–1.80] |
| fin_chant | 0.002 [0.000–0.005] | 0.013 [0.008–0.021] | 1.15 [0.64–1.82] | 1.16 [0.63–1.78] |
| mri | 0.035 [0.024–0.045] | 0.059 [0.046–0.071] | 1.07 [0.84–1.30] | 1.03 [0.81–1.30] |
| tah | 0.027 [0.020–0.035] | 0.063 [0.048–0.078] | 0.99 [0.79–1.18] | 1.00 [0.80–1.18] |
| haw | 0.013 [0.007–0.019] | 0.088 [0.070–0.108] | 0.98 [0.77–1.20] | 0.99 [0.79–1.22] |
| rar | 0.025 [0.018–0.033] | 0.097 [0.078–0.117] | 0.97 [0.80–1.16] | 0.98 [0.80–1.16] |
| smo | 0.043 [0.031–0.055] | 0.103 [0.084–0.118] | 0.99 [0.81–1.18] | 0.99 [0.82–1.18] |
| ton | 0.030 [0.023–0.037] | 0.037 [0.026–0.050] | 1.02 [0.76–1.30] | 1.02 [0.75–1.32] |
| quz | 0.009 [0.005–0.013] | 0.010 [0.005–0.015] | 1.12 [0.76–1.54] | 1.13 [0.72–1.53] |
| quy | 0.003 [0.001–0.008] | 0.010 [0.004–0.018] | 1.01 [0.66–1.42] | 1.01 [0.68–1.43] |
| ayr | 0.007 [0.004–0.010] | 0.018 [0.013–0.023] | 1.01 [0.68–1.36] | 1.02 [0.70–1.38] |
| arn | 0.001 [0.000–0.003] | 0.007 [0.004–0.011] | 0.98 [0.63–1.37] | 0.99 [0.62–1.42] |
| gug | 0.004 [0.001–0.008] | 0.028 [0.019–0.039] | 0.93 [0.62–1.32] | 0.93 [0.61–1.29] |
| fin | 0.002 [0.000–0.005] | 0.004 [0.001–0.008] | 1.06 [0.56–1.68] | 1.08 [0.56–1.68] |
| eus | 0.001 [0.000–0.002] | 0.014 [0.009–0.018] | 0.88 [0.53–1.23] | 0.88 [0.55–1.25] |
| tur | 0.007 [0.003–0.010] | 0.006 [0.003–0.011] | 0.96 [0.49–1.48] | 0.97 [0.51–1.55] |
| jpn | 0.003 [0.001–0.006] | 0.042 [0.027–0.058] | 0.96 [0.71–1.23] | 0.97 [0.71–1.27] |

## 8. Checks

* Plain substitution cipher leaves every measure unchanged, for every text: **yes**.
* Text sizes (tokens excluding gaps / types): raw/unmasked 6,275/2,194, raw/calendar_masked 6,165/2,172, raw/no_C 5,557/2,048, clean/unmasked 8,945/546, clean/calendar_masked 8,795/542, clean/no_C 7,965/526, simple/unmasked 11,153/227, simple/calendar_masked 10,979/223, simple/no_C 9,972/213.
