# Test A: structural similarity

> Validation (`20261220-152801-benchmark`, distorted scripts): group identified with own language removed 0.78 [0.61, 0.92] (chance 0.33); language identified 0.66 (chance 0.06).

Samples of 1500 tokens. Rongorongo is compared with reference clouds in which each language is written in many random fake scripts (with logograms, ligatures, allographs), so script conventions are not mistaken for language.

## Group vote for Rongorongo

| Transcription | Polynesian | South American | Control | Typicality |
|---|---|---|---|---|
| raw | 0.90 [0.60–1.00] | 0.00 [0.00–0.00] | 0.10 [0.00–0.40] | 100 |
| clean | 1.00 [1.00–1.00] | 0.00 [0.00–0.00] | 0.00 [0.00–0.00] | 100 |
| simple | 1.00 [1.00–1.00] | 0.00 [0.00–0.00] | 0.00 [0.00–0.00] | 100 |

Shares are prior-balanced k-NN votes (each group has equal prior mass), mean and 95% range over subsamples. **Typicality** is the percentile of Rongorongo's distance to its nearest neighbours among the reference samples' own distances: around 50 is typical; above 95 means no reference language resembles the tablets well, and the group vote should not be trusted.

Nearest languages:

* **raw**: rap 0.92, tur 0.07, ton 0.01
* **clean**: rap 1.00
* **simple**: smo 0.56, rap 0.33, mri 0.10, rar 0.01

Sensitivity: the same vote with the four repetition features removed:

| Transcription | Polynesian | South American | Control | Typicality |
|---|---|---|---|---|
| raw | 0.00 | 0.02 | 0.98 | 99 |
| clean | 0.05 | 0.40 | 0.55 | 99 |
| simple | 1.00 | 0.00 | 0.00 | 99 |

What makes the tablets atypical: features furthest from the nearest language's cloud (z-scores; positive = Rongorongo higher):

* **raw** vs rap: rep1_excess +23.3, rep2_excess +12.7, h_cond -12.4, hapax_frac +6.0
* **clean** vs rap: rep2_excess +6.1, rep1_excess +5.9, h_cond -3.4, hapax_frac +2.5
* **simple** vs smo: rep1_excess +3.0, rep2_excess +2.8, rep1 +1.8, h_cond +1.7

## Descriptive features (no fake-script distortion)

| Text | h1 | h_cond | log_types | top50_cov | zipf_slope | rep1_excess | rep2_excess | rep3gram | rep5gram |
|---|---|---|---|---|---|---|---|---|---|
| rongorongo_raw (Rongorongo) | 8.86 | 1.62 | 6.47 | 0.40 | -0.68 | 5.49 | 9.28 | 0.05 | 0.01 |
| rongorongo_clean (Rongorongo) | 6.80 | 3.02 | 5.49 | 0.71 | -0.87 | 1.91 | 5.41 | 0.15 | 0.04 |
| rongorongo_simple (Rongorongo) | 5.19 | 3.51 | 4.52 | 0.96 | -1.51 | 1.04 | 2.10 | 0.30 | 0.07 |
| fin (Control) | 7.74 | 2.10 | 5.92 | 0.56 | -0.72 | 0.23 | 0.43 | 0.21 | 0.07 |
| eus (Control) | 6.63 | 2.46 | 5.36 | 0.75 | -0.91 | 0.04 | 0.69 | 0.36 | 0.14 |
| tur (Control) | 7.64 | 2.13 | 5.82 | 0.56 | -0.67 | 0.64 | 0.65 | 0.24 | 0.06 |
| jpn (Control) | 5.46 | 3.01 | 4.32 | 0.96 | -1.25 | 0.11 | 1.33 | 0.50 | 0.21 |
| rap (Polynesian) | 4.93 | 3.67 | 3.84 | 1.00 | -1.13 | 0.80 | 1.76 | 0.41 | 0.16 |
| mri (Polynesian) | 4.83 | 3.25 | 3.84 | 1.00 | -1.23 | 0.73 | 1.18 | 0.55 | 0.20 |
| tah (Polynesian) | 4.61 | 2.97 | 3.82 | 1.00 | -1.45 | 0.45 | 1.05 | 0.67 | 0.33 |
| haw (Polynesian) | 4.69 | 3.11 | 3.76 | 1.00 | -1.35 | 0.26 | 1.66 | 0.61 | 0.27 |
| rar (Polynesian) | 4.39 | 2.97 | 3.76 | 1.00 | -1.56 | 0.36 | 1.34 | 0.72 | 0.38 |
| smo (Polynesian) | 4.43 | 3.15 | 3.77 | 1.00 | -1.53 | 0.63 | 1.51 | 0.65 | 0.32 |
| ton (Polynesian) | 5.25 | 3.04 | 4.06 | 0.99 | -1.19 | 0.88 | 1.10 | 0.57 | 0.30 |
| quz (South American) | 6.46 | 2.69 | 5.21 | 0.79 | -0.97 | 0.45 | 0.53 | 0.30 | 0.06 |
| quy (South American) | 6.53 | 2.35 | 5.30 | 0.77 | -0.97 | 0.19 | 0.56 | 0.42 | 0.17 |
| ayr (South American) | 6.48 | 2.63 | 5.38 | 0.78 | -1.04 | 0.33 | 0.81 | 0.33 | 0.07 |
| arn (South American) | 6.42 | 2.38 | 5.08 | 0.80 | -0.95 | 0.07 | 0.44 | 0.46 | 0.15 |
| gug (South American) | 6.30 | 2.66 | 5.10 | 0.82 | -1.02 | 0.20 | 1.44 | 0.38 | 0.17 |
