# Test B: annealing decipherment against each language

> Validation (`20261220-152801-benchmark`, distorted scripts, chance 0.33 for groups, 0.06 for languages):
> * `gain`: language 0.25, group with own language removed 0.59 [0.38, 0.81]
> * `zgain`: language 0.22, group with own language removed 0.62 [0.44, 0.81]
> * `deficit`: language 0.06, group with own language removed 0.25 [0.06, 0.50]

4 subsamples of 1500 glyphs per transcription; top 60 glyphs mapped; 2 restarts × 30000 steps.
Values are bits per bigram (higher = better fit), mean over subsamples.

## `gain`: real − shuffled: how much glyph *order* the language explains

| Transcription | Polynesian | South American | Control | Best three languages |
|---|---|---|---|---|
| raw | 0.934 | 1.043 | 1.063 | jpn 1.182, gug 1.156, quz 1.123 |
| clean | 0.434 | 0.463 | 0.392 | jpn 0.530, ton 0.507, gug 0.498 |
| simple | 0.343 | 0.371 | 0.323 | ton 0.433, ayr 0.413, eus 0.388 |

## `zgain`: gain z-scored against what that model gives unrelated texts

| Transcription | Polynesian | South American | Control | Best three languages |
|---|---|---|---|---|
| raw | 1.390 | 1.371 | 1.671 | tur 1.905, fin 1.669, jpn 1.669 |
| clean | 0.532 | 0.469 | 0.345 | mri 0.651, tah 0.567, jpn 0.557 |
| simple | 0.377 | 0.333 | 0.218 | ayr 0.489, tah 0.453, smo 0.439 |

## `deficit`: real − genuine text: distance from a real text in that language

| Transcription | Polynesian | South American | Control | Best three languages |
|---|---|---|---|---|
| raw | -5.609 | -4.698 | -2.891 | fin -0.638, tur -0.955, quz -4.255 |
| clean | -3.256 | -2.304 | -0.522 | fin 1.744, tur 1.392, quz -1.893 |
| simple | -1.292 | -0.337 | 1.514 | fin 3.863, tur 3.459, quz 0.029 |

## All languages (`zgain`, mean ± sd over subsamples)

| Language | Group | raw | clean | simple |
|---|---|---|---|---|
| eus | Control | 1.44 ± 0.11 | 0.50 ± 0.06 | 0.42 ± 0.23 |
| fin | Control | 1.67 ± 0.70 | -0.01 ± 0.24 | -0.05 ± 0.18 |
| jpn | Control | 1.67 ± 0.39 | 0.56 ± 0.15 | 0.31 ± 0.10 |
| tur | Control | 1.90 ± 0.39 | 0.34 ± 0.12 | 0.19 ± 0.19 |
| haw | Polynesian | 1.34 ± 0.37 | 0.38 ± 0.17 | 0.22 ± 0.13 |
| mri | Polynesian | 1.50 ± 0.16 | 0.65 ± 0.25 | 0.37 ± 0.18 |
| rap | Polynesian | 1.48 ± 0.52 | 0.49 ± 0.30 | 0.34 ± 0.03 |
| rar | Polynesian | 1.42 ± 0.55 | 0.55 ± 0.07 | 0.43 ± 0.18 |
| smo | Polynesian | 1.11 ± 0.18 | 0.55 ± 0.16 | 0.44 ± 0.02 |
| tah | Polynesian | 1.21 ± 0.56 | 0.57 ± 0.19 | 0.45 ± 0.12 |
| ton | Polynesian | 1.67 ± 0.37 | 0.53 ± 0.20 | 0.40 ± 0.13 |
| arn | South American | 0.95 ± 0.63 | 0.43 ± 0.35 | 0.27 ± 0.09 |
| ayr | South American | 1.57 ± 0.70 | 0.46 ± 0.25 | 0.49 ± 0.17 |
| gug | South American | 1.56 ± 0.35 | 0.49 ± 0.16 | 0.30 ± 0.15 |
| quy | South American | 1.30 ± 0.22 | 0.46 ± 0.06 | 0.29 ± 0.14 |
| quz | South American | 1.47 ± 0.47 | 0.51 ± 0.18 | 0.31 ± 0.09 |
