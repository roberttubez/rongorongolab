# H6: does the earlier null result leave room for South American *influence*, and what do doubled sequences say?

**Status:** rules, written by Claude on 21 December 2026 before the code and before any run. Not reviewed by Codex yet.

**Where this comes from.** The user's hypothesis: Rongorongo writes an island language with Polynesian roots that
also took in words from South American languages, perhaps extinct ones, and the repetitions are the clue. H2 asked a
different question: is the text *as a whole* closer to a South American language? v0.1 gave South American languages
0% of the vote. Nobody has checked what that vote does when only *part* of a text is South American.

## Part A: would Test A notice borrowed words?

**Claim (in favour of the user's hypothesis).** v0.1's 0% does not rule out that a quarter of the words are South
American loans.

**Method.** Known Polynesian texts get a known share *f* of foreign material, are written in random fake scripts
(`encipher` with `Distortion.sample`, as in the benchmark), cut to 1,500 units and judged by Test A.

* **Base:** the 7 Polynesian texts. **Donors:** 5 South American (`quz quy ayr arn gug`) and, as a placebo, 4 controls
  (`fin eus tur jpn`).
* **f** (share of words, or of units for passages): 0, 0.10, 0.25, 0.50, 0.75, and 1 (the pure donor text).
* **Three kinds of mixing:**
  * `loans`: randomly chosen base word types covering a share f of the words are replaced, each always by the same
    donor word. Donor words are drawn by frequency without replacement.
  * `adapted`: the same, but the loan is fitted to open syllables with an echo vowel, as in *kumar* → *kumara*.
  * `passages`: whole lines are replaced by consecutive donor lines until a share f of the units is foreign.
* **Unseen languages.** The base and the donor are removed from the reference texts. The two Quechuas are removed
  together. This stands in for an extinct language we have no text of.
* **Samples:** 20 texts for each base, donor, f and kind; 60 more at f = 0 to set the threshold. Reference cloud and k as
  in Test A (150 samples per language, k = 25). Feature sets: all 15, and without the 4 repetition features.
* **Measure:** the South American share of the vote.

**Reported:**

* **Power:** how often the share is above the 95th percentile of the f = 0 texts (same donor removed). The
  **detection limit** is the smallest f with power of at least 0.8.
* **Placebo:** the same power for control donors. If the difference (South American minus control donors) has an
  interval that includes 0, the vote reacts to foreign material and not to *South American* material.
* **Compatibility:** the fraction of mixed texts whose share is as low as the tablets' median share or lower. An f is
  *ruled out* for a transcription if that is 5% or less.
* 95% intervals from 2,000 resamples of base and donor languages.

**Kill criterion.** With all features, f = 0.25 is ruled out in at least two of three transcriptions for *any* of the
three kinds of mixing. Then v0.1's null does count against loans on that scale.

If the claim survives, that is **not** evidence for South American influence. It only means the earlier test could
not see it.

## Part B: doubled sequences

H4 counted a sign that returns one or two places later. It never counted a whole *sequence* said twice in a row: ABAB
(as in *rongo-rongo*), ABCABC, ABCDABCD. Full reduplication of words produces exactly these.

**Measure.** For p = 1 to 4, the number of places where p signs are followed at once by the same p signs, within an
unbroken stretch of a line. An unbroken chain (ABABAB) counts once. A block that is itself a repetition (AA, ABAB)
does not count for a longer p. Eight features: for each p the rate per 1,000 signs (log 1 + x) and
log2((count + 0.5) / (mean count after shuffling + 0.5)), 20 shuffles inside unbroken stretches.

**Gate (lab rule 3).** Can these 8 features alone name the group of a known language in a fake script, its own language
removed? 40 texts for each of the 16 languages. Passed only if both hold:

1. balanced accuracy over the three groups has a lower limit above 1/3 (2,000 resamples of languages within groups);
2. at least 3 of the 4 genre texts (`mri_chant haw_chant quz_ritual fin_chant`) get their own group as the most
   frequent answer (their own language removed), because the tablets are not a legal text.

The same gate is also run on texts shuffled within lines, as a null.

**Tablets.** The vote is computed for the three transcriptions. If the gate fails, it is shown as *not validated* and
says nothing about language.

**Catalogue.** All doubled sequences with p = 1 to 6 on the ten tablets, by place, against 1,000 shuffles, also with
the Mamari calendar (Ca6–Ca9) masked. This is a description. It needs no gate and carries no language claim.

**Prediction.** If repetition is the key to the language branch, the gate passes. **Kill:** if the gate fails, doubled
sequences cannot be used to choose between Polynesian and South American languages with these texts and this method.

## Confounds

* The South American texts are modern translations of one legal document. None is extinct.
* `rap` is the only chant among the 16. All Polynesian texts are close relatives.
* Fake scripts are syllabic with some word signs. If the tablets write whole words or prompts for memory, neither part
  applies.
* The tablets lie outside every reference cloud (typicality 100). "Ruled out" therefore holds only if the tablets
  behave like the synthetic texts.
* `adapted` does not change consonants. Real loans would, which makes them harder to see.
* The tablets, all texts and the v0.1 votes were known when these rules were written. No doubled sequence was counted.

## Running and checking

`rongolab influence --seed 0`, then `--seed 1`. The run stores this file's SHA-256. The verdicts must agree between
seeds, otherwise the result is undecided. Codex re-runs with seed 2 (lab rule 2).

## Next step, not part of H6

Extinct languages need data we do not have. Named now, before opening any text:

* Mochica (17 texts) and Puquina (36 texts) from the Oré database, the same source and terms as the Quechua texts;
* word lists for Rapa Nui, Mochica, Puquina, Kunza, Chibcha (Muisca), Chipaya and Callawalla from ASJP (CC BY 4.0), to test
  whether *spoken* Rapa Nui shares more words with them than chance and more than other Polynesian languages do.
