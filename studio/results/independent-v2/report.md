# Independent rerun of Reviewed v2

Claude confirmed the null result only. None of the three units established a language affiliation or reliable mixture.

2026-12-21 · Claude Opus 5.5 Extra · Rongorongo Reviewed v2 independent rerun

[Comparison CSV](comparison.csv) · [Comparison JSON](report.json)

Claude chose the seeds before seeing scores. Neither checkout included the prior profile reports. The first checkout lacked two photo indexes needed at import. Claude restored those files and then repeated the benchmark, tablet run and tests in a clean checkout containing both tracked indexes. Both completed runs used the same seeds. Only one fresh seed set enters the comparison.

Claude reported 16 passed and 3 deselected. Those three cases used the withheld earlier reports.

The reviewer used the same implementation, machine, Python environment and documents. Claude also participated in the earlier editorial review. This checks the stability of the conclusion under resampling. It provides no independent new inscriptions or independent implementation.

The same modern legal translations supply the reference samples. Related varieties, orthographic segmentation and few tablets limit interpretation. Rapa Nui chants differ in genre and are separate from the panel tests. Japanese lacks a word segmentation here and is omitted in the word test only.

The controls are Finnish, Basque, Turkish and Japanese. A control match defeats historical attribution. Random one-to-one glyph relabeling leaves these equality-based features exactly unchanged. The language benchmark also permutes the correct labels. The order null shuffles symbols inside each window.

Each interval for a contrast or gain resamples whole tablets (1,000 draws). Each order test uses 399 shuffles per seed with a two-sided floor of 0.0050. The threshold is 0.05/9. A small p alone does not tell us which panel fits or whether the fit improved. The same tablets were reused, so the runs are not independent samples of inscriptions.

Positive Δ means a smaller distance to Polynesian references. Negative Δ favors South American references. The blend needs positive gain with a lower interval bound above zero and an advantage over shuffled fits across all encodings.

## Syllable proxy

### [Primary · 41, 137, 811](../reviewed-v2-profiles-41-137-811/report.json)

Known-language accuracy 62.2% (95% interval 42.2% to 80.0%) against 6.7% chance. Label permutation p = 0.0002. Inconclusive. The direction changes across transcriptions. Shuffling can bring the leading panel just as close or closer. At least one tablet interval includes zero.

| Encoding | Δ and 95% interval | Shuffled Δ and 95% range | Order p | Control match | Blend gain and 95% interval | Blend p |
|---|---|---|---:|---|---|---:|
| raw | -0.0157 [-0.3865, +0.3152] | -0.2318 [-0.2717, -0.1851] | 0.0050 | None | +0.0998 [-0.1352, +0.1456] | 0.0025 |
| clean | +0.5608 [+0.3436, +0.7450] | +0.3908 [+0.3636, +0.4222] | 0.0050 | None | +0.0000 [+0.0000, +0.0000] | 0.0025 |
| simple | +0.8625 [+0.8322, +0.8957] | +0.7615 [+0.7418, +0.7816] | 0.0050 | None | +0.0000 [+0.0000, +0.0000] | 1.0000 |

### [Second · 97, 389, 1021](../reviewed-v2-profiles-97-389-1021/report.json)

Known-language accuracy 53.3% (95% interval 37.8% to 66.7%) against 6.7% chance. Label permutation p = 0.0002. Inconclusive. Shuffling can bring the leading panel just as close or closer. At least one tablet interval includes zero.

| Encoding | Δ and 95% interval | Shuffled Δ and 95% range | Order p | Control match | Blend gain and 95% interval | Blend p |
|---|---|---|---:|---|---|---:|
| raw | +0.0016 [-0.3695, +0.3259] | -0.2057 [-0.2457, -0.1611] | 0.0050 | None | +0.1005 [-0.1356, +0.1373] | 0.0025 |
| clean | +0.5560 [+0.3600, +0.7243] | +0.4118 [+0.3863, +0.4373] | 0.0050 | None | +0.0000 [+0.0000, +0.0000] | 0.0025 |
| simple | +0.8474 [+0.8180, +0.8760] | +0.7736 [+0.7560, +0.7930] | 0.0050 | None | +0.0000 [+0.0000, +0.0000] | 1.0000 |

### [Claude · 7193, 264071, 880603](../reviewed-v2-profiles-7193-264071-880603/report.json)

Known-language accuracy 64.4% (95% interval 46.7% to 82.2%) against 6.7% chance. Label permutation p = 0.0002. Inconclusive. Shuffling can bring the leading panel just as close or closer. At least one tablet interval includes zero.

| Encoding | Δ and 95% interval | Shuffled Δ and 95% range | Order p | Control match | Blend gain and 95% interval | Blend p |
|---|---|---|---:|---|---|---:|
| raw | +0.0082 [-0.3262, +0.3263] | -0.1892 [-0.2271, -0.1490] | 0.0050 | None | +0.0944 [-0.1243, +0.1322] | 0.0025 |
| clean | +0.5584 [+0.3743, +0.7203] | +0.4372 [+0.4083, +0.4659] | 0.0050 | None | +0.0000 [+0.0000, +0.0000] | 0.0025 |
| simple | +0.8423 [+0.8121, +0.8724] | +0.7928 [+0.7751, +0.8094] | 0.0050 | None | +0.0000 [+0.0000, +0.0000] | 1.0000 |

## Letters

### [Primary · 41, 137, 811](../reviewed-v2-profiles-41-137-811/report.json)

Known-language accuracy 91.1% (95% interval 77.8% to 100.0%) against 6.7% chance. Label permutation p = 0.0002. Inconclusive. The control panel is at least as close as both candidate panels.

| Encoding | Δ and 95% interval | Shuffled Δ and 95% range | Order p | Control match | Blend gain and 95% interval | Blend p |
|---|---|---|---:|---|---|---:|
| raw | -0.6663 [-0.7105, -0.6202] | -0.7025 [-0.7127, -0.6909] | 0.0050 | Panel | +0.0000 [+0.0000, +0.0000] | 1.0000 |
| clean | -0.5257 [-0.6188, -0.4120] | -0.6286 [-0.6452, -0.6112] | 0.0050 | Panel | +0.0000 [+0.0000, +0.0000] | 1.0000 |
| simple | -0.3031 [-0.5084, -0.0853] | -0.4087 [-0.4275, -0.3891] | 0.0050 | Panel | -0.0217 [-0.0639, +0.0211] | 1.0000 |

### [Second · 97, 389, 1021](../reviewed-v2-profiles-97-389-1021/report.json)

Known-language accuracy 93.3% (95% interval 80.0% to 100.0%) against 6.7% chance. Label permutation p = 0.0002. Inconclusive. The control panel is at least as close as both candidate panels.

| Encoding | Δ and 95% interval | Shuffled Δ and 95% range | Order p | Control match | Blend gain and 95% interval | Blend p |
|---|---|---|---:|---|---|---:|
| raw | -0.6688 [-0.7144, -0.6186] | -0.7070 [-0.7180, -0.6949] | 0.0050 | Panel | +0.0000 [+0.0000, +0.0000] | 1.0000 |
| clean | -0.5282 [-0.6315, -0.4281] | -0.6349 [-0.6517, -0.6191] | 0.0050 | Panel | +0.0000 [+0.0000, +0.0000] | 1.0000 |
| simple | -0.3095 [-0.5215, -0.0842] | -0.4178 [-0.4377, -0.3968] | 0.0050 | Panel | -0.0219 [-0.0654, +0.0201] | 1.0000 |

### [Claude · 7193, 264071, 880603](../reviewed-v2-profiles-7193-264071-880603/report.json)

Known-language accuracy 93.3% (95% interval 86.7% to 97.8%) against 6.7% chance. Label permutation p = 0.0002. Inconclusive. A control matches or beats the closest candidate. The control panel is at least as close as both candidate panels.

| Encoding | Δ and 95% interval | Shuffled Δ and 95% range | Order p | Control match | Blend gain and 95% interval | Blend p |
|---|---|---|---:|---|---|---:|
| raw | -0.6519 [-0.6925, -0.6099] | -0.6872 [-0.6967, -0.6758] | 0.0050 | Panel | +0.0000 [+0.0000, +0.0000] | 1.0000 |
| clean | -0.5187 [-0.6102, -0.4176] | -0.6184 [-0.6351, -0.6032] | 0.0050 | Panel | +0.0000 [+0.0000, +0.0000] | 1.0000 |
| simple | -0.3134 [-0.5168, -0.1205] | -0.4098 [-0.4288, -0.3930] | 0.0050 | Panel + Japanese | -0.0230 [-0.0571, +0.0074] | 1.0000 |

## Words

### [Primary · 41, 137, 811](../reviewed-v2-profiles-41-137-811/report.json)

Known-language accuracy 16.7% (95% interval 7.1% to 28.6%) against 7.1% chance. Label permutation p = 0.0430. Inconclusive. Shuffling can bring the leading panel just as close or closer.

| Encoding | Δ and 95% interval | Shuffled Δ and 95% range | Order p | Control match | Blend gain and 95% interval | Blend p |
|---|---|---|---:|---|---|---:|
| raw | +0.3003 [+0.0388, +0.5143] | +0.2207 [+0.1957, +0.2496] | 0.0050 | None | +0.0000 [+0.0000, +0.0000] | 0.0025 |
| clean | +0.5422 [+0.5127, +0.5726] | +0.6226 [+0.6097, +0.6368] | 0.0050 | None | +0.0000 [+0.0000, +0.0000] | 1.0000 |
| simple | +0.6254 [+0.6067, +0.6472] | +0.6751 [+0.6676, +0.6823] | 0.0050 | None | +0.0000 [+0.0000, +0.0000] | 1.0000 |

### [Second · 97, 389, 1021](../reviewed-v2-profiles-97-389-1021/report.json)

Known-language accuracy 21.4% (95% interval 9.5% to 33.3%) against 7.1% chance. Label permutation p = 0.0038. Inconclusive. Shuffling can bring the leading panel just as close or closer. The panel contrast does not consistently clear the order-shuffle test.

| Encoding | Δ and 95% interval | Shuffled Δ and 95% range | Order p | Control match | Blend gain and 95% interval | Blend p |
|---|---|---|---:|---|---|---:|
| raw | +0.2811 [+0.0511, +0.4685] | +0.1973 [+0.1663, +0.2298] | 0.0050 | None | +0.0000 [+0.0000, +0.0000] | 0.0025 |
| clean | +0.5118 [+0.4619, +0.5551] | +0.5379 [+0.5200, +0.5574] | 0.0050 | None | +0.0000 [+0.0000, +0.0000] | 1.0000 |
| simple | +0.6069 [+0.5870, +0.6275] | +0.5919 [+0.5807, +0.6042] | 0.0150 | None | +0.0000 [+0.0000, +0.0000] | 1.0000 |

### [Claude · 7193, 264071, 880603](../reviewed-v2-profiles-7193-264071-880603/report.json)

Known-language accuracy 16.7% (95% interval 9.5% to 23.8%) against 7.1% chance. Label permutation p = 0.0278. Inconclusive. Shuffling can bring the leading panel just as close or closer. The panel contrast does not consistently clear the order-shuffle test.

| Encoding | Δ and 95% interval | Shuffled Δ and 95% range | Order p | Control match | Blend gain and 95% interval | Blend p |
|---|---|---|---:|---|---|---:|
| raw | +0.2432 [+0.0473, +0.4127] | +0.1806 [+0.1464, +0.2134] | 0.0050 | None | -0.0017 [-0.0042, +0.0000] | 0.0400 |
| clean | +0.4436 [+0.4074, +0.4827] | +0.4968 [+0.4785, +0.5187] | 0.0050 | None | +0.0000 [+0.0000, +0.0000] | 1.0000 |
| simple | +0.5383 [+0.5193, +0.5603] | +0.5453 [+0.5314, +0.5587] | 0.2600 | None | +0.0000 [+0.0000, +0.0000] | 1.0000 |

## Reproducibility

Clean checkout `aabbd63e2d48a77e583720c5dde2de331b0c2d4a` on `agent/claude`. The reviewer reported identical SHA-256 values for the two executions with the fresh seeds. The unchanged machine-generated Markdown retains its pre-review heading. This record supersedes that status.

- `report.json` · `916449193ee29974d6e795c133a87aa5ffb891be36996edab9518e9ee5022799`
- `benchmark.json` · `f2cdb1313a15150d333b121cce0eb2ae4d6967a04ccbde3e8afef8810f8f088e`
- `report.md` · `42fafbe8db7c744c221788b602898659755ffcdc420c56b0e16009d09348a96e`

The exact-parallel check found no shared eight-token runs across the retained tablets in any transcription. Variant parallels can survive. The inventory includes all lines, including those screened out of scoring.

The frozen checkout, shared raw files and Python environment stay in the offline studio. The public edition includes the [review record and checksums](../../research/independent-v2.json).
