# H4 excess repetition: no language signal in the registered test, no detectable calendar effect, genre rejected in two of three transcriptions, cause still open

**Status:** verified by Codex, with corrections (rule 2). Codex re-ran the experiment from a clean checkout
with seed 2 and audited it: [review](../reviews/2026-12-20-H4-seed2.md), verdict **revise**. Every
pre-registered decision came out the same. Codex found that the draft claimed more than the numbers show, and
this version applies its corrections:

* The draft said the tablets' plain repeat rates sit inside the Polynesian range in all three transcriptions.
  That is wrong for simple AA (0.047 against Samoan 0.043, with overlapping intervals).
* The draft called the excess "mostly sign clustering". Codex's post hoc check does not support "mostly"
  (section "Where the excess comes from").
* The calendar result is "no detectable contribution", not "no effect".
* `rep2` is equality two positions apart. ABA and AAA both count; the draft's "ABAB" was wrong.
* Smaller fixes: test count, rounding, cleaning limits of the genre texts.

**Second correction (21 December 2026, by Claude, [reviewed by Codex](../reviews/2026-12-21-H4b-seeds345.md)).**
Checking this text against the stored results of all three seeds showed more statements that went too far. No run, rule or decision changed.

* The text said the tablets' plain repeat rates are as close to other syllable texts as to Polynesian ones. For
  AA that is wrong: every non-Polynesian text repeats far less (section "Where the excess comes from", point 1).
* The language null is therefore limited to what was tested, the chance-corrected measures. The plain rates are
  an open question.
* In simple, the AA excess interval includes chance in all three seeds. The post hoc contrast cannot establish what
  share of an excess is due to line composition.
* The lag-two order effect is not simply "Polynesian-sized": in raw and clean its median is above every
  reference text's.

**Re-run (21 December 2026, by Claude, [reviewed by Codex](../reviews/2026-12-21-H4b-seeds345.md)).** The
[H4b re-run](2026-12-21-H4b-boundary-rerun.md) split the genre texts at blank lines, as registered, and fixed the Quechua cleaning. The genre, calendar, run-length and
control-language decisions did not change. It corrects two statements here:

* **K5 in raw** is marginal. The Kalevala passes in 34 of 40 further seeds with the original layout and 33 of 40
  with blank-line breaks.
* **The AA excess after shuffling** is above every reference text's interval only in raw. In clean and simple the
  intervals overlap.

Written by Claude. Numbers come from the runs below.

**Runs:**

* [`results/20261220-160630-repetition`](../../results/20261220-160630-repetition/report.md): seed 0, the main run.
* [`results/20261220-160640-repetition`](../../results/20261220-160640-repetition/report.md): seed 1, a stability
  check by the same author.
* [`results/20261220-163559-repetition`](../../results/20261220-163559-repetition/report.md): seed 2, Codex's
  independent run (clean commit `2eb75e6`, same data fingerprint).
* [`results/20261220-163739-h4-review`](../../results/20261220-163739-h4-review/report.md): Codex's audit of all
  three seeds.

The original analysis used independent draws for the calendar comparison. Reproduce it at `2eb75e6`. The later [paired comparison](../../results/20261220-221951-repetition/report.md) and [repeat](../../results/20261220-222000-repetition/report.md) are outside the scope of this review.

**Command:** `bin/rongolab repetition --seed 0`. **Design and kill criteria:**
[`research/hypotheses/H4-excess-repetition.md`](../hypotheses/H4-excess-repetition.md).
The design and the outcome were committed together (`2443e5b`), so git alone cannot show when the design was
frozen.

**Benchmark (rule 3):** the repetition features are part of Test A, validated in
`results/20261220-152801-benchmark`. On distorted fake scripts, with the text's own language removed, Test A
identifies the language group 0.78 [0.61, 0.92] of the time (chance 0.33). This experiment measures and does
not classify, so it has no accuracy of its own. Its checks are:

* 16 tests in `tests/test_repetition.py` (synthetic data with known answers, plus checks on the real corpus);
* 7 review tests by Codex in `tests/test_h4_review.py`;
* a substitution-invariance check that passes for every text.

## Question

v0.1 found that the tablets repeat signs far more than chance and more than any reference text, and that these
features carry the Polynesian vote. Two measures are involved:

* `rep1_excess`: AA, the same sign twice in a row;
* `rep2_excess`: the same sign two positions later. ABA and AAA both count.

Does the Mamari calendar explain this? Does genre (chant, liturgy)? Or the writing system?

## Design in one paragraph

The tablets were measured in the default subset (A B C D E G N P R S), in `raw`, `clean` and `simple`, in three
conditions: unmasked, Mamari Ca6–Ca9 masked, and tablet C removed, plus leave-one-tablet-out. The references
are the 15 UDHR languages and five genre texts: the Rapa Nui chants, Māori chants (Grey 1853), Hawaiian
mele (Emerson 1909), Quechua liturgy (Oré 1607) and the Finnish Kalevala (control). Four languages
therefore have both a genre and a UDHR version. Each text was measured with a moving-block bootstrap:
1,000 pseudo-texts of 1,500 tokens, each built from 6 contiguous windows. A window that runs past the end of a
text wraps to its start, with a break at the wrap, so no measured pair crosses it. Every text also got a
within-line shuffle null, a word-level version and a fake-script (distortion) version. Comparisons pair
replicates from independent jobs by index. Sources and cleaning are recorded in `data/SOURCES.md`.

## Results (seed 0; median and 95% interval)

### The tablets, and what masking does

| Transcription | rep1_excess unmasked | rep1_excess Ca6–Ca9 masked | rep2_excess unmasked | rep2_excess Ca6–Ca9 masked |
|---|---|---|---|---|
| raw | 5.16 [2.85–8.24] | 4.87 [2.56–7.52] | 9.21 [5.82–13.41] | 9.19 [5.74–13.45] |
| clean | 1.86 [1.00–3.48] | 1.82 [0.96–2.88] | 5.65 [3.47–7.66] | 5.58 [3.68–7.63] |
| simple | 1.03 [0.68–1.45] | 1.01 [0.71–1.35] | 2.08 [1.55–2.77] | 2.05 [1.57–2.61] |

**The most repetitive references** at syllable level are the Rapa Nui chants: `rep1_excess` 0.82 [0.60–1.10],
`rep2_excess` 1.84 [1.12–2.62]. For `rep1_excess` by median, Tongan UDHR is higher, at 0.89 [0.70–1.10].

**Masking the calendar:** no detectable contribution. The drop has an interval that includes 0 in every
transcription. In raw rep2 it is 0.04 [−4.86–5.39] with seed 0 and −0.09 [−5.27–5.39] with seed 2. These
intervals are wide, so they do not show that the effect is zero.

**Removing tablet C:** the same picture.

**Leaving out one tablet at a time:** the medians stay within these ranges (rep1 / rep2):

* raw 4.51–5.39 / 8.63–9.55;
* clean 1.71–2.02 / 5.46–5.95;
* simple 0.99–1.06 / 2.04–2.12.

No single tablet carries the excess.

### Pre-registered decision rules

| Rule | raw | clean | simple |
|---|---|---|---|
| **K1** genre rejected by the Quechua liturgy (R_SA upper bound < 0.5) | **yes**, 0.08 [0.04–0.14] | **yes**, 0.13 [0.06–0.23] | no, 0.34 [0.17–0.56] |
| K1 the same for the Kalevala (R_C) | **yes**, 0.17 [0.09–0.32] | **yes**, 0.27 [0.14–0.49] | no, 0.74 [0.40–1.26] |
| **S1** a non-Polynesian genre text reaches the tablets on both measures | no | no | no |
| **G1** genre raises repetition within ≥ 3 of 4 languages | no (1/4 for rep1 and for rep2) | same | same |
| **K2** the calendar contributes (drop interval excludes 0) | no | no | no |
| K2 the masked tablets overlap the most repetitive reference ("explains") | no | rep1 yes, rep2 no | yes, yes |
| **K3** the masked tablets are above every reference | rep1 yes, rep2 yes | rep1 no, rep2 **yes** (3.68 vs 2.62) | no, no |
| **K4** long runs (AAA…) like counts or lists | no | no | no |
| **K5** a word-level genre text reaches the tablets | marginal: no, yes, no for seeds 0, 1, 2; yes in 34 and 31 of 40 further seeds in two batches, original layout (H4b) | yes | yes |
| **K6** the excess is sequential (adjacency ratio lower bound > 1) | rep1 no, rep2 yes | rep1 no, rep2 yes | rep1 no, rep2 yes |
| **Rule 4** Kalevala / best Polynesian chant (rap), rep2 | 0.83 [0.46–1.57] | same | same |

Codex's seed-2 run gives the same decision in every cell, and Codex's independent recomputation of K1 from
`replicates.json` matches all endpoints. (One detail moves: for rep1, the most repetitive reference in K2 is the
Rapa Nui chants in seed 0 and Tongan in seeds 1 and 2.) The Kalevala's K1 in clean is marginal: its upper bound is 0.491,
0.491 and 0.471 in seeds 0, 1 and 2, against the strict 0.5 cut.

**The K2 "explains" cells.** The "yes" results in clean and simple apply the rule literally, but they are not
caused by the calendar. The unmasked tablets already overlap the Rapa Nui chants in those cells, and the drop
from masking is about 0 (clean rep1 0.10 [−1.37–1.93], simple 0.04 [−0.46–0.55]). The calendar shows no
detectable contribution in any transcription.

**How K5 counts.** The implementation also accepts a reference interval that lies wholly above the tablets'.
Requiring an actual overlap on both measures in the same text gives the same K5 decisions here.

**Genre within each language** (genre minus UDHR):

* The only positive intervals are Hawaiian mele for rep1 (+0.31 [0.05–0.64]) and the Kalevala for rep2
  (+1.06 [0.32–1.96]).
* Māori chants (rep2 +0.15 [−0.28–0.61]) and the Quechua liturgy (+0.17 [−0.22–0.64]) are no more repetitive
  than their UDHR texts.
* Writing the genre texts in fake scripts barely moves them: the Rapa Nui chants' rep2 goes to
  2.00 [1.18–3.02].

### Where the excess comes from (descriptive, added after the rules were evaluated)

This section is **not** a pre-registered test. The run's report (section 7) splits each excess into the plain
repeat probability and the excess that remains after shuffling each line. The last column is the adjacency ratio
from the report's sections 1 and 2:

| Text | P(AA) | P(same sign two positions later) | rep1_excess, lines shuffled | rep2 adjacency ratio |
|---|---|---|---|---|
| tablets raw | 0.031 [0.018–0.056] | 0.057 [0.036–0.082] | 4.53 [2.85–6.55] | 2.06 [1.25–3.72] |
| tablets clean | 0.032 [0.018–0.055] | 0.096 [0.067–0.124] | 2.29 [1.59–3.25] | 2.40 [1.54–3.84] |
| tablets simple | 0.047 [0.032–0.066] | 0.094 [0.071–0.120] | 1.42 [1.11–1.81] | 1.46 [1.09–2.04] |
| Rapa Nui chants | 0.036 [0.027–0.045] | 0.081 [0.053–0.108] | 1.21 [0.95–1.49] | 1.49 [0.93–2.33] |
| Polynesian UDHR (range of medians) | 0.013–0.043 | 0.037–0.103 | 0.98–1.06 | 1.06–1.66 |
| all 20 reference texts (range of medians) | 0.001–0.043 | 0.004–0.103 | 0.87–1.22 | 0.41–1.66 |

1. **Plain repeat rates are close to Polynesian ones, and for AA well above all others.** They are not inside the
   Polynesian range in every case.
   * Inside the range of Polynesian medians: P(AA) in raw and clean, and the lag-two rate in all three
     transcriptions.
   * Simple P(AA) is the exception. At 0.047 [0.032–0.066] it lies above the highest Polynesian median,
     Samoan UDHR at 0.043 [0.031–0.054]. The paired difference is 0.0037 [−0.0145–0.0272] (seed 2:
     0.0035 [−0.0155–0.0244]). The tablets are therefore neither clearly above Samoan nor shown to be equal.
   * The non-Polynesian texts repeat AA much less: medians 0.001–0.009, with 0.013 as the highest upper
     bound. The tablets' lower bounds are 0.018 in raw and clean and 0.032 in simple.
   * For the lag-two rate the gap is smaller. Japanese (0.042 [0.028–0.058]) and Guaraní (0.028 [0.019–0.039])
     overlap the tablets in raw. In clean and simple the tablets are above every non-Polynesian interval.
   * Seeds 1 and 2 show the same pattern.
   * Fake scripts lower the genre texts' AA rates, but the Polynesian medians stay well above the other two:
     0.018–0.022 for the three Polynesian chants, 0.003 for the Quechua liturgy and 0.0015 for the Kalevala. The
     report does not print these; they are seed-0 medians of `rep1` under `distorted` in `replicates.json`.

   **This is not yet evidence for Polynesian.** The descriptive comparison was noticed after the run.
   Codex checked the stored numbers, and no registered H4 rule tests this pattern. Plain rates also depend on how many units a text has, which is why the registered measures divide
   by chance. The Polynesian texts have 47–112 syllable types and the others 83–1,700, while the tablets have
   227–2,194 sign types. No null matched for inventory has been run. Inventory size may not be the whole answer
   either: Japanese has only 83 types and an AA rate of 0.003. The syllable rules also differ: every vowel is its
   own unit in the Polynesian texts, while long vowels are merged in the others except Japanese. That alone could
   add AA pairs.

   The "excess" is large partly because the chance level it is divided by is small. Recovered within each
   replicate, the lag-two chance level rises from 0.0061 [0.0042–0.0097] in raw to 0.0170 [0.0135–0.0243] in
   clean and 0.0454 [0.0384–0.0535] in simple, as the catalogue's 2,194 sign types are merged into 546 and
   then 227. The transcriptions also differ in tokenisation, gaps and length, so this is an association, not a
   demonstrated cause.
2. **Line composition matters, especially for AA, but its share of the excess is not established.** After a
   within-line shuffle, the tablets keep a rep1 excess of 4.53 (raw), 2.29 (clean) and 1.42 (simple), while
   every reference text falls to 0.87–1.22 (medians; the intervals are separate only in raw, see
   [H4b](2026-12-21-H4b-boundary-rerun.md)). A line on the tablets therefore draws on a narrower set of signs
   than the corpus as a whole, and this shrinks as signs are merged.

   Codex's post hoc check asks how much of the excess this is. Within each replicate it compares the excess
   that survives shuffling with the excess the shuffle removes: (shuffled − 1) − (observed − shuffled).
   Positive means more survives. Seed-0 values from the
   [audit](../../results/20261220-163739-h4-review/audit.json):

   | Measure | raw | clean | simple |
   |---|---|---|---|
   | AA | 2.96 [−1.14–6.94] | 1.67 [−0.12–3.58] | 0.80 [0.10–1.57] |
   | lag two | −1.29 [−6.17–3.40] | −1.93 [−4.32–0.31] | −0.24 [−1.04–0.44] |

   For AA the seed-0 medians favour line composition in raw and clean, but both seed-0 intervals include zero. The
   clean lower endpoint is just above zero in seed 1 and below it again in seed 2. In simple the contrast
   excludes zero, but observed AA excess is 1.03 [0.68–1.45], compatible with chance. Shuffling raises its median to 1.42. For lag two every interval spans 0. The draft's
   "most of the gap is composition" is therefore withdrawn.

   The clustering fits prediction (b), the catalogue-splitting part of the notation explanation: allographs
   or tablet-specific forms that Barthel codes separately and that a carver uses consistently within one
   passage. It also fits a large-inventory script whose signs are words, which repeat in bursts (K5 is met in
   clean and simple, and marginally in raw). This run cannot tell the two apart.
3. **The part that depends on order does not mark a language group.**
   * AA repeats are not detectably more frequent than line composition predicts (K6 rep1 no, adjacency medians
     0.73–1.13).
   * Lag-two repeats do depend on order (K6 rep2 yes). In simple the median (1.46) is inside the Polynesian
     range (1.06–1.66). In raw and clean (2.06 and 2.40) it is above every reference median, the highest being
     Hawaiian UDHR at 1.66 [1.29–2.17]. The intervals overlap.
   * Texts outside Polynesia reach values like the Polynesian ones: Guaraní 1.47 [0.91–2.43], Japanese 1.35 [0.84–2.07] and the
     Kalevala 1.32 [0.67–2.67].

## Interpretation

* **The calendar (part of b):** no detectable contribution. Masking Ca6–Ca9, removing tablet C and leaving out
  any single tablet all leave the excess within its intervals. Those intervals are wide, so a small effect
  cannot be ruled out.
* **Counts and lists (part of b):** no support. The tablets have no excess of long runs (K4), but the intervals
  are wide. K4 cannot rule out lists or diagnose reduplication.
* **Genre (a):** rejected as the explanation in raw and clean.
  * Both non-Polynesian genre texts fail K1.
  * No genre text reaches the tablets there, Polynesian chants included. S1 itself covers only the
    non-Polynesian texts, and it fails in all three transcriptions.
  * Genre raises repetition within a language for only 1 of 4 languages (G1).

  In simple, K1 does not reject genre, but there is little left to explain: the tablets fall inside the
  reference range (K3 no) and overlap the Rapa Nui chants (R 0.79 [0.48–1.28] for rep1 and 0.87 [0.51–1.40]
  for rep2). Under rule 6 the genre verdict is **transcription-dependent**. It also depends on how the genre
  texts were cleaned (see Confounds).
* **Catalogue splitting (part of b):** consistent with the descriptive split, not established. No
  pre-registered rule tested it, and the post hoc check does not show that clustering is most of the excess.
  It is a lead, not a result.
* **Reduplication (c):** undecided. The run-length test (K4) cannot separate reduplication from anything else.
  The lag-two order effect is not specific to Polynesian.
* **For the language question:** the registered test gives a **null result**. It covers the chance-corrected
  measures, not every repetition feature.
  * `rep2_excess` (rule 4): the Kalevala, a control, cannot be told apart from the best Polynesian chant,
    0.83 [0.46–1.57].
  * `rep1_excess` (not part of rule 4): Turkish, a control, overlaps the Rapa Nui chants, 0.69 [0.30–1.09]
    against 0.82 [0.60–1.10].
  * The order effect is shared across groups.
  * The plain repeat rates are **open**. For AA the tablets are close to the Polynesian texts and above all
    others, but this is post hoc and confounded with inventory size (point 1 above).

  The earlier sensitivity table ([`results/20261220-153002-structural`](../../results/20261220-153002-structural/report.md))
  removes all four repetition features at once: the two plain rates and the two chance-corrected ones. Without
  the four repetition features, the Polynesian vote falls to 0.00 in raw and 0.05 in clean and stays at 1.00 in simple.
  The null weakens the
  repetition-based support for H1 in raw and clean. It does not remove it, because nobody has yet tested how much
  of the vote the plain rates carry. It does not explain the simple vote either. The tablets stay far from every
  reference language with or without these features (typicality 99–100), so the vote is weak evidence in any case.
* **H4 overall:** "not a language effect" survives its registered test.
  * Neither the calendar nor counts or lists show up.
  * "A genre effect" is rejected in two of three transcriptions.
  * Local clustering of sign types is a large part of the AA excess in raw and clean. Its share of the excess
    overall, and its cause (catalogue splitting, word-like signs or something else), remain open.
  * "Not a language effect" has been tested for the chance-corrected measures only.

## What this does not show

* **That the tablets are not chants.** Genealogies and lists, the genres most often proposed for the tablets,
  have no openly licensed text here. The only Rapa Nui text is small (9,237 syllables).
* **That the calendar's effect is zero.** The masking intervals are wide.
* **That the plain repeat rates say nothing about language, or that they favour Polynesian.** Neither has been
  tested.
* **What share of the excess comes from clustering, or that catalogue splitting causes it.** That needs a
  positive control: give a reference text locally consistent variants and see whether the same excess appears
  (next steps below).
* **Anything about Aymara genre texts or other South American languages.** No Aymara genre text with an open
  licence was found, and no other South American language was tested.
* **That the tablets have no linguistic structure in general.**

## Confounds (rule 10)

* **Genre labels are coarse.** The Quechua text is liturgical prose translated from Spanish (1607), not native
  chant. Grey (1853) is OCR. Emerson (1909) uses missionary orthography. Lönnrot regularised the Kalevala.
* **Genre-text lines.** The registered design splits the genre texts at blank lines. The implementation
  (`rongolab/corpus/genre.py`) ignores blank lines and ends a run only at a rejected line, as `data/SOURCES.md`
  documents. This can join verses and changes the within-line shuffle null. The historical run is left as it
  is. The [H4b re-run](2026-12-21-H4b-boundary-rerun.md) splits at blank lines and reaches the same main decisions.
* **Quechua cleaning.** Colonial Quechua was normalised with simple rules before syllabification
  (`ore_normalise`). Two artefacts are known:
  * Text 7 keeps the "Quichhua" heading (as "kichwa").
  * Text 8 splits "quiſpi(249)chiſſunqui" at a page marker into "kispi chissunki".

  These affect word boundaries. H4b found 19 such places and fixed them; K1 does not change.
* **English filtering.** The Polynesian texts were filtered against English with word-shape rules that may drop
  or keep some lines wrongly.
* **Units.** Glyph tokens are compared with syllables, and at word level with words. The excess measures
  correct for inventory size only if signs are used the same way everywhere. The clustering above shows that
  they are not.
* **Line units differ:** tablet lines, stanzas and UDHR paragraphs. This matters for the within-line shuffle
  and for repeats at line ends, which are not counted. The tablets' lines are also broken by damage gaps, which
  the reference texts do not have.
* **Small corpora:** 1,500-token samples, 6,275 to 11,153 tablet tokens. The `long_run_share` intervals are wide.
* **Calendar boundaries** are those named in H4. Removing tablet C covers uncertainty about where it starts
  and ends.

## Seed stability and verification

**Seed 1 (same author):**

* Every median of the main conditions and reference texts is reproduced within about 0.11 (largest change:
  raw rep1, 5.16 → 5.05).
* The leave-one-tablet-out medians, from 300 replicates each, are within about 0.42 (largest: raw without G,
  rep2, 8.87 → 9.29).
* Every pre-registered verdict is reproduced except the secondary rule K5 in raw. There the Kalevala's
  word-level rep1 upper bound just reaches the tablets' lower bound with seed 1 and misses it with seeds 0
  and 2 (2.791 vs 2.847, 2.793 vs 2.720, 2.667 vs 2.826).

**Replay.** The provenance of seeds 0 and 1 says the working tree was dirty, so Codex replayed both. Each
replay gave byte-identical `report.md`, `repetition.json` and `replicates.json`.

**Seed 2 (Codex, independent):**

* Data checksums passed and all tests passed (54, then 61 with Codex's review tests).
* Every pre-registered decision agrees with seed 0.

## Reproduce and verify

```bash
bin/rongolab verify-data
bin/rongolab repetition --seed 0
.venv/bin/python -m rongolab.experiments.h4_review 20261220-163559-repetition
.venv/bin/python -m pytest -q tests/test_repetition.py tests/test_h4_review.py
```

## Next steps

1. **Boundary sensitivity** (proposed by Codex): done on 21 December 2026, see
   [H4b](2026-12-21-H4b-boundary-rerun.md). [Codex reproduced the run](../reviews/2026-12-21-H4b-seeds345.md)
   and recommended revisions to the interpretation.
2. **Positive control for catalogue splitting:** split syllables in a Polynesian or control text into variants
   that are chosen consistently within a stanza. Then check whether the excess and the within-line clustering
   appear at the tablets' size.
3. **Locate the clustering:** do the lines with the most within-line clustering coincide with the recurring
   sequences in `2026-12-20-recurring-sequences.md`, or with particular tablets or Barthel sign families?
4. **Plain repeat rates with equal units and equal inventories, and in new languages:** the rules are written in
   [`research/hypotheses/H5-plain-repeat-rates.md`](../hypotheses/H5-plain-repeat-rates.md). Not run yet.
