# H6: the old test cannot see South American influence, and doubled pairs are the best clue so far

**Status:** draft by Claude, not verified by Codex (lab rule 2). Rules:
[H6](../hypotheses/H6-south-american-influence.md), committed (`1f413f2`) before the code and the runs.

**Runs:** `results/20261221-114044-influence` (seed 0), `results/20261221-114105-influence` (seed 1). Post hoc:
`results/20261221-114245-pairs` (seed 0), `results/20261221-114251-pairs` (seed 1).
**Commands:** `rongolab influence --seed 0`, `rongolab influence --pairs --seed 0`.

## Summary

1. **Registered, claim survives in both seeds.** v0.1's "0% South American" does not rule out that a quarter of the words
   are South American loans. This is not evidence *for* such loans.
2. **Test A's South American vote is not specific.** Finnish, Basque, Turkish and Japanese loans raise it as much as
   South American ones, or more. It can neither show nor exclude South American influence.
3. **Registered, gate passed but not usable.** The doubling features named the language group with balanced accuracy
   0.54 [0.46, 0.63] and 0.57 [0.48, 0.66] (chance 0.33). Texts shuffled within lines reached 0.51 and 0.50. The features
   mostly recognise inventory size and not doubling. The tablets' 100% Polynesian vote from them is **not evidence**.
4. **Post hoc, needs a new test.** Doubled pairs (ABAB) are about 5 to 10 times more common on the tablets than in shuffled
   copies, in all three transcriptions. The Polynesian texts show the same. No other text here does, apart from Guaraní,
   where one phrase causes it.

## Part A: would the old test have noticed?

How often a known Polynesian text with a quarter foreign words (f = 0.25) gets a South American share as low as the
tablets' (0 in all three transcriptions, all features). 5% or less would rule f out.

| Kind of mixing | Seed 0 | Seed 1 |
|---|---|---|
| Loans as they are | 0.36 [0.19, 0.55] | 0.39 [0.20, 0.59] |
| Loans fitted to open syllables (*kumar* → *kumara*) | 0.74 [0.56, 0.89] | 0.80 [0.64, 0.94] |
| Whole foreign passages | 0.48 [0.27, 0.69] | 0.46 [0.26, 0.66] |

* With fitted loans nothing is ruled out, not even a text made *only* of South American words: 0.55 [0.23, 0.87] and
  0.59 [0.27, 0.89].
* A pure South American text in its own syllables *is* ruled out (0.00 [0.00, 0.01], seed 0).
* **Placebo.** At f = 0.25 the vote rises above its threshold in 0.64 of texts with South American loans and in 0.77 of
  texts with control loans (difference −0.14 [−0.30, 0.01]; seed 1 −0.14 [−0.31, −0.00]). The threshold is 0, so one
  South American neighbour out of 25 counts as a detection.
* Without the repetition features, half the words (loans or passages) is ruled out in raw and simple but not in clean.

## Part B: doubled sequences (registered)

Per language the gate is good for Polynesian (0.60 to 1.00 right in seed 0) and poor for the rest: Mapudungun goes to the
controls, Japanese and Turkish go to South American. The Kalevala is wrong, the other three genre texts are right.

**Catalogue**, ten tablets, whole text, seed 0 (1,000 shuffles inside unbroken stretches):

| Signs doubled | raw: found / shuffled | clean | simple |
|---|---|---|---|
| 1 (AA) | 168 / 152.0 | 252 / 306.6 | 461 / 612.6 |
| 2 (ABAB) | **32 / 5.6** | **116 / 11.5** | **154 / 32.5** |
| 3 (ABCABC) | 7 / 0.4 | 16 / 1.0 | 52 / 2.8 |
| 4 | 1 / 0.0 | 9 / 0.1 | 18 / 0.2 |

For 2 and 3 signs p = 0.001, the smallest possible value. Single signs are *not* doubled more than chance, and in clean
and simple less. Masking the Mamari calendar changes nothing. ABAB is on all ten tablets (nine in raw). It is not
one formula: 27 different pairs of 32 in raw, 101 of 116 in clean, 105 of 154 in simple.

## Post hoc: the same count in every text

Samples of 1,500 units, median and 95% range, seed 0. Excess is log2(real / shuffled).

| Texts | ABAB per 1,000 | Excess | Excess, each pair counted once |
|---|---|---|---|
| Tablets raw | 4.9 [2.8, 8.9] | 2.1 [1.3, 3.2] | 1.9 [1.3, 3.2] |
| Tablets clean | 12.5 [7.4, 22.0] | 2.9 [2.0, 4.4] | 2.8 [1.9, 4.2] |
| Tablets simple | 14.2 [8.9, 20.5] | 2.1 [1.2, 2.8] | 1.9 [1.0, 2.5] |
| Tablets shuffled | 0.7 to 2.8 | −0.1 to 0.0 | −0.1 to 0.0 |
| 9 Polynesian texts, both cuts (medians) | 4.7 to 24.0 | 1.1 to 3.4 | 0.4 to 3.0 |
| Quechua ×2, Aymara, Mapudungun, Quechua liturgy | 0.0 | −1.2 to −0.4 | −1.2 to −0.4 |
| Finnish, Basque, Turkish, Japanese | 0.0 to 0.7 | −0.6 to 0.7 | −0.6 to 0.7 |
| Kalevala | 0.3 [0.0, 1.6] | 1.2 [−0.8, 3.1] | 1.2 [−0.8, 3.0] |
| **Guaraní** | 6.7 [6.0, 8.7] | 2.9 [2.5, 3.5] | 1.0 [0.3, 1.6] |

* **Guaraní** is a false match. The phrase *Mayma yvypóra* ("every person") is cut into ma-y-ma-y; it occurs 22 times
  and makes up nearly all of the 26 pairs.
* **Polynesian texts have false matches too.** Hawaiian *nā kānaka* ("the people", 39 times) gives na-ka-na-ka. Few
  different syllables make this likely. Counting each pair once lowers it: Tahitian falls to 0.4, below the Kalevala.
* In fake scripts the Polynesian medians stay above 0 (0.8 to 2.9) and all others except Guaraní are at 0 or below.

## What this means

* The pattern "single signs not doubled more than chance, pairs doubled far more" is what a language with doubled
  two-syllable words would give if signs were syllables. Rapa Nui is such a language.
* It fits a Polynesian-type language better than the living South American languages tested here. It is a sound
  pattern and not proof of ancestry: Malay and others also double words, and none of them was tested.
* It says nothing yet about **extinct** South American languages. Mochica and Puquina can be put through exactly this test.

## Confounds

* The comparison of ABAB across texts was chosen after seeing the catalogue. It cannot confirm itself.
* Refrains, lists and ritual formulas also give ABAB. The meaning of the signs is unknown.
* In clean, some ABAB are one *compound* sign written twice in raw. The excess is there in raw too, but smaller.
* South American texts are modern legal translations and one Catholic liturgy. A native chant might double more.
* Whether others have already described these doubled pairs has not been checked.

## Next

1. Codex re-runs with seed 2 and attacks the ABAB result.
2. A registered test on languages not yet opened: Mochica and Puquina (Oré), plus languages that double words but are not
   Polynesian (list in H5, "If H5 stays open"). **Prediction for the South American hypothesis:** Mochica or Puquina
   show an ABAB excess like the tablets'. If neither does, this clue does not point to them.
3. Word lists (ASJP): does *spoken* Rapa Nui share more words with these languages than chance allows?

<!-- author: Claude -->
