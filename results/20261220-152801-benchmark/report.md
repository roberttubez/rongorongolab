# Synthetic-cipher benchmark

Known languages, held-out halves, written in fake scripts. Accuracy is the mean over languages with a 95% bootstrap interval over languages. `plain` = one sign per syllable; `distorted` = random logograms, ligatures, allographs and damage.

## Test A: structural nearest-neighbour classifier

| Measure | Chance | plain | distorted |
|---|---|---|---|
| Language identified | 0.06 | 0.89 [0.78, 0.98] | 0.66 [0.57, 0.74] |
| Group identified (in-set) | 0.33 | 0.95 [0.86, 1.00] | 0.93 [0.86, 0.98] |
| Group identified, own language removed (LOLO) | 0.33 | 0.78 [0.59, 0.94] | 0.78 [0.61, 0.92] |

LOLO group accuracy by true group (distorted):

* Polynesian: 0.98
* South American: 0.81
* Control: 0.39

Where each language goes when it is removed from the references (distorted):

| Language | Polynesian | South American | Control |
|---|---|---|---|
| rap | 1.00 | 0.00 | 0.00 |
| mri | 1.00 | 0.00 | 0.00 |
| tah | 1.00 | 0.00 | 0.00 |
| haw | 0.88 | 0.00 | 0.12 |
| rar | 1.00 | 0.00 | 0.00 |
| smo | 1.00 | 0.00 | 0.00 |
| ton | 1.00 | 0.00 | 0.00 |
| quz | 0.00 | 0.85 | 0.15 |
| quy | 0.00 | 0.57 | 0.42 |
| ayr | 0.00 | 1.00 | 0.00 |
| arn | 0.00 | 0.78 | 0.23 |
| gug | 0.00 | 0.85 | 0.15 |
| fin | 0.00 | 0.12 | 0.88 |
| eus | 0.00 | 1.00 | 0.00 |
| tur | 0.00 | 0.30 | 0.70 |
| jpn | 0.75 | 0.25 | 0.00 |

**Read this before interpreting Test A on Rongorongo.** The features see sound *pattern*, not ancestry: an unrelated language with open CV syllables and a small inventory (Japanese) is put with the Polynesian group, and Basque with the South American group. A Polynesian vote therefore means "structured like a CV-syllabary of a Polynesian-type language", not "genealogically Polynesian".

## Test B: annealing decipherment

`gain` = fit of the real text minus fit of the same text shuffled. `zgain` = gain z-scored against the same model's gains on other languages' texts (removes models that fit anything well). `deficit` = fit of the deciphered text minus fit of genuine text in that language.

| Statistic | Measure | Chance | plain | distorted |
|---|---|---|---|---|
| gain | Language identified | 0.06 | 0.62 [0.41, 0.84] | 0.25 [0.09, 0.44] |
| gain | Group (in-set) | 0.33 | 0.72 [0.50, 0.88] | 0.72 [0.53, 0.88] |
| gain | Group, LOLO, best language | 0.33 | 0.31 [0.16, 0.47] | 0.56 [0.38, 0.75] |
| gain | Group, LOLO, group mean | 0.33 | 0.53 [0.31, 0.75] | 0.59 [0.38, 0.81] |
| zgain | Language identified | 0.06 | 0.62 [0.44, 0.81] | 0.22 [0.06, 0.41] |
| zgain | Group (in-set) | 0.33 | 0.75 [0.59, 0.88] | 0.50 [0.28, 0.72] |
| zgain | Group, LOLO, best language | 0.33 | 0.41 [0.22, 0.59] | 0.41 [0.22, 0.59] |
| zgain | Group, LOLO, group mean | 0.33 | 0.31 [0.19, 0.44] | 0.62 [0.44, 0.81] |
| deficit | Language identified | 0.06 | 0.06 [0.00, 0.19] | 0.06 [0.00, 0.19] |
| deficit | Group (in-set) | 0.33 | 0.25 [0.06, 0.50] | 0.25 [0.06, 0.50] |
| deficit | Group, LOLO, best language | 0.33 | 0.25 [0.06, 0.50] | 0.25 [0.06, 0.50] |
| deficit | Group, LOLO, group mean | 0.33 | 0.25 [0.06, 0.50] | 0.25 [0.06, 0.50] |

| Sign values recovered (true language model) | plain | distorted |
|---|---|---|
| Annealing | 0.46 [0.30, 0.63] | 0.26 [0.15, 0.38] |
| Frequency-rank baseline | 0.27 [0.19, 0.35] | 0.14 [0.11, 0.18] |
