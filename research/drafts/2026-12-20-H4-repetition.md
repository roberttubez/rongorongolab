# H4 excess repetition across texts and transcriptions

**Status:** draft, **not yet verified** (rule 2). Written by Claude from the runs below. Codex should
re-run it from a clean checkout with a different seed before anyone relies on it. The original run used an uncommitted working tree.

**Runs:** [`results/20261220-160630-repetition`](../../results/20261220-160630-repetition/report.md)
(seed 0, main) and [`results/20261220-160640-repetition`](../../results/20261220-160640-repetition/report.md)
(seed 1, stability check by the same author, not the independent verification).
**Command:** `bin/rongolab repetition --seed 0` (about 8 s). **Design and kill criteria:**
[`research/hypotheses/H4-excess-repetition.md`](../hypotheses/H4-excess-repetition.md), committed alongside the results. The chronology cannot be independently established.

**Benchmark (rule 3):** the repetition features are part of Test A, validated in
`results/20261220-152801-benchmark`. On distorted fake scripts it identifies the language group with the
text's own language removed 0.78 [0.61, 0.92] of the time (chance 0.33). This experiment measures and does not
classify. Its own checks are 17 synthetic tests with known answers (`tests/test_repetition.py`) and a
substitution-invariance check that passes for every text.

## Question

v0.1 found that the tablets repeat signs (AA = `rep1_excess`, ABAB = `rep2_excess`) far more than chance
and more than any reference text, and that these features carry the Polynesian vote. Does the Mamari
calendar explain this? Does genre (chant, liturgy) explain it? Or the writing system?

## Design in one paragraph

The tablets were measured in the default subset (A B C D E G N P R S), in `raw`, `clean` and `simple`, in three
conditions: unmasked, Mamari Ca6–Ca9 masked, and tablet C removed, plus leave-one-tablet-out. The references
are the 15 UDHR languages and five genre texts: the Rapa Nui chants, Māori chants (Grey 1853), Hawaiian
mele (Emerson 1909), Quechua liturgy (Oré 1607) and the Finnish Kalevala (control). Four languages
therefore have both a genre and a UDHR version. Each text was measured with a moving-block bootstrap:
1,000 pseudo-texts of 1,500 tokens, each built from 6 contiguous windows. Every text also got a
within-line shuffle null, a word-level version and a fake-script (distortion) version. Comparisons use
independent replicate pairs. Sources and cleaning are recorded in `data/SOURCES.md`.

## Results (seed 0; median and 95% interval)

### The tablets, and what masking does

| Transcription | rep1_excess unmasked | rep1_excess Ca6–Ca9 masked | rep2_excess unmasked | rep2_excess Ca6–Ca9 masked |
|---|---|---|---|---|
| raw | 5.16 [2.85–8.24] | 4.87 [2.56–7.52] | 9.21 [5.82–13.41] | 9.19 [5.74–13.45] |
| clean | 1.86 [1.00–3.48] | 1.82 [0.96–2.88] | 5.65 [3.47–7.66] | 5.58 [3.68–7.63] |
| simple | 1.03 [0.68–1.45] | 1.01 [0.71–1.35] | 2.08 [1.55–2.77] | 2.05 [1.57–2.61] |

The most repetitive reference at syllable level is the Rapa Nui chants: `rep1_excess` 0.82 [0.60–1.10]
(Tongan UDHR also reaches 1.10) and `rep2_excess` 1.84 [1.12–2.62]. The calendar comparison is inconclusive.
The drop has an interval that includes 0 in every transcription, for example raw rep2 0.04 [−4.86–5.39].
Leave-one-tablet-out medians stay within raw 4.51–5.39 / 8.63–9.55,
clean 1.71–2.02 / 5.46–5.95 and simple 0.99–1.06 / 2.04–2.12, so no single tablet carries the excess.

### Original decision rules

| Rule | raw | clean | simple |
|---|---|---|---|
| **K1** genre rejected by the Quechua liturgy (R_SA upper bound < 0.5) | **yes**, 0.08 [0.04–0.14] | **yes**, 0.13 [0.06–0.23] | no, 0.34 [0.17–0.56] |
| K1 the same for the Kalevala (R_C) | **yes**, 0.17 [0.09–0.32] | **yes**, 0.27 [0.14–0.49] | no, 0.74 [0.40–1.26] |
| **S1** a non-Polynesian genre text reaches the tablets on both measures | no | no | no |
| **G1** genre raises repetition within ≥ 3 of 4 languages | no (1/4 for rep1 and for rep2) | same | same |
| **K2** drop interval excludes 0 | no | no | no |
| K2 the masked tablets overlap the most repetitive reference ("explains") | no | rep1 yes, rep2 no | yes, yes |
| **K3** the masked tablets are above every reference | rep1 yes, rep2 yes | rep1 no, rep2 **yes** (3.68 vs 2.62) | no, no |
| **K4** long runs (AAA…) like counts or lists | no | no | no |
| **K5** a word-level genre text reaches the tablets | seed-dependent (0 no, 1 yes) | yes | yes |
| **K6** the excess is sequential (adjacency ratio lower bound > 1) | rep1 no, rep2 yes | rep1 no, rep2 yes | rep1 no, rep2 yes |
| **Rule 4** Kalevala / best Polynesian chant (rap), rep2 | 0.83 [0.46–1.57] | same | same |

The unmasked tablets already overlap the chants in some comparisons. Reference overlap
after masking therefore cannot show whether the calendar explains the excess. The original
drop intervals include zero and allow nonzero effects. Those runs used independent samples.
The [paired follow-up](../hypotheses/H4-excess-repetition.md#deviations-and-follow-up)
uses the same windows for both conditions.

Genre effect within each language (genre minus UDHR): the only positive intervals are Hawaiian mele for
rep1 (+0.31 [0.05–0.64]) and the Kalevala for rep2 (+1.06 [0.32–1.96]). Māori chants (rep2 +0.15
[−0.28–0.61]) and the Quechua liturgy (+0.17 [−0.22–0.64]) are no more repetitive than their UDHR texts. Writing
the genre texts in fake scripts barely moves them: the Rapa Nui chants' rep2 goes to 2.00 [1.18–3.02].

### Where the excess comes from (descriptive, added after the rules were evaluated)

This section is **not** a pre-registered test. The run's report (section 7) splits each excess into the plain
repeat probability and the excess that remains after shuffling each line:

| Text | P(AA) | P(ABAB, distance 2) | rep1_excess, lines shuffled | rep2 adjacency ratio |
|---|---|---|---|---|
| tablets raw | 0.031 [0.018–0.056] | 0.057 [0.036–0.082] | 4.53 [2.85–6.55] | 2.06 [1.25–3.72] |
| tablets clean | 0.032 [0.018–0.055] | 0.096 [0.067–0.124] | 2.29 [1.59–3.25] | 2.40 [1.54–3.84] |
| tablets simple | 0.047 [0.032–0.066] | 0.094 [0.071–0.120] | 1.42 [1.11–1.81] | 1.46 [1.09–2.04] |
| Rapa Nui chants | 0.036 [0.027–0.045] | 0.081 [0.053–0.108] | 1.21 [0.95–1.49] | 1.49 [0.93–2.33] |
| Polynesian UDHR (range of medians) | 0.013–0.043 | 0.037–0.103 | 0.98–1.06 | 1.06–1.66 |
| all 20 reference texts (range of medians) | 0.001–0.043 | 0.004–0.103 | 0.87–1.22 | 0.41–1.66 |

1. **The tablets do not repeat signs more often than Polynesian syllable texts do.** Their plain repeat
   probabilities sit inside the Polynesian range in all three transcriptions. The "excess" is large because
   the chance level it is divided by is small, and the chance level falls as the catalogue splits signs
   (227 → 546 → 2,194 types from simple to raw).
2. **Most of the gap is composition, not order.** After a within-line shuffle the tablets keep an excess of 4.5
   (raw) and 2.3 (clean), while every reference text falls to about 1. A line on the tablets therefore draws
   on a narrower set of signs than the corpus as a whole, and this clustering shrinks as signs are merged
   (4.53 → 2.29 → 1.42). That fits prediction (b), the catalogue-splitting part of the notation explanation:
   allographs or tablet-specific forms that Barthel codes separately and that a carver uses consistently
   within one passage. It also fits a large-inventory script whose signs are words, which repeat in bursts
   (K5 is met in clean and simple). This run cannot tell the two apart.
3. **The part that depends on order is ordinary.** AA repeats are no more frequent than line composition
   predicts (K6 rep1 no, adjacency 0.73–1.13). ABAB repeats do depend on order (K6 rep2 yes). But the size of
   that order effect (medians 1.46–2.40) overlaps the Polynesian syllable texts (medians 1.06–1.66; Hawaiian UDHR
   1.66 [1.29–2.17]), and also Guarani (1.47) and Japanese (1.35). So it does not mark a language group.

## Interpretation

* **The calendar (part of b)** remains unresolved. The original test has limited sensitivity.
* **Counts and lists (part of b):** no support. The tablets have no excess of long runs (K4), although the
  intervals are wide.
* **Genre (a):** rejected as the explanation in raw and clean. Both non-Polynesian genre texts fail K1, no genre
  text reaches the tablets (S1), and genre does not generally raise repetition within a language (G1, 1 of 4).
  In simple, K1 does not reject genre, but there is little left to explain: the tablets fall inside the
  reference range (K3 no) and overlap the Rapa Nui chants (R 0.79 [0.48–1.28] for rep1 and 0.87 [0.51–1.40] for rep2). Under
  rule 6 the genre verdict is **transcription-dependent**.
* **Catalogue splitting (part of b):** favoured, but only descriptively (point 2 above). No pre-registered rule
  tested it, so it is a lead, not a result.
* **Reduplication (c):** undecided. The run-length test (K4) cannot separate reduplication from anything else,
  and the ABAB order effect is Polynesian-sized but not specific to Polynesian.
* **For the language question:** the repetition features are not a language signal. The Kalevala matches the
  best Polynesian chant (rule 4: 0.83 [0.46–1.57]), the order effect is shared across groups, and most of the
  excess comes from the transcription's granularity. The Polynesian vote that v0.1 drew from these features
  therefore does not support H1. This is a **null result** for the language question.
* **H4 overall:** "a notation effect, not a language effect" survives, with the notation narrowed to
  catalogue granularity or local clustering as possibilities. Calendar effects remain uncertain. "A genre effect" is rejected in two of
  three transcriptions.

## What this does not show

* It does not show that the tablets are not chants. Genealogies and lists, the genres most often proposed for
  the tablets, have no openly licensed text here. The only Rapa Nui text is small (9,237 syllables).
* It does not show that catalogue splitting causes the excess. That needs a positive control: give a reference
  text locally consistent variants and see whether the same excess appears (follow-up below).
* It does not test Aymara genre texts (none with an open licence was found) or other South American languages.

## Confounds (rule 10)

* **Genre labels are coarse.** The Quechua text is liturgical prose translated from Spanish (1607), not native
  chant. Grey (1853) is OCR. Emerson (1909) uses missionary orthography. Lönnrot regularised the Kalevala.
* **Orthography.** Colonial Quechua was normalised with simple rules before syllabification (`ore_normalise`).
  The Polynesian texts were filtered against English with word-shape rules that may drop or keep some lines
  wrongly.
* **Units.** Glyph tokens are compared with syllables, and at word level with words. The excess measures
  correct for inventory size only under the assumption that signs are used the same way everywhere, and the
  clustering above shows they are not.
* **Line units differ.** The genre loaders ignore blank lines, unlike the proposed segmentation. Some units span whole songs or runos. This matters for the within-line shuffle
  and for repeats at line ends, which are not counted. Damage gaps break the tablets' lines more often than
  anything breaks the references'.
* **Small corpora:** 1,500-token samples, 6,275 to 11,153 tablet tokens. The `long_run_share` intervals are wide.
* **Calendar boundaries** are those named in H4. Removing tablet C covers uncertainty about where it starts and ends.

## Seed stability (same author; not the rule-2 verification)

Seed 1 reproduces every median of the main conditions and reference texts within 0.11 (largest change: raw rep1
5.16 → 5.05). The leave-one-tablet-out medians, from 300 replicates each, are within 0.42 (raw −G rep2
8.87 → 9.29). Seed 1 also reproduces all original decisions except the secondary rule K5 in raw. There, the Kalevala's word-level rep1 interval just reaches the
tablets with seed 1 and just misses with seed 0. K1 by the Kalevala in clean is marginal in both seeds (upper
bound 0.49 against the 0.5 threshold). The raw K5 decision is unstable. These results refer to the historical code at `2443e5b`.

## Reproduce and verify

Use `2443e5b` for the original method. The current runner uses the paired K2 follow-up.

```bash
bin/rongolab verify-data
bin/rongolab repetition --seed 0
.venv/bin/python -m pytest -q tests/test_repetition.py
```

The verifier should use another seed, check the substitution-invariance line and the text sizes in section 8
of the report, and recompute K1 from `replicates.json`.

## Next steps

1. **Verification** by Codex: a clean checkout and another seed (rule 2).
2. **Positive control for catalogue splitting:** split syllables in a Polynesian or control text into variants
   that are chosen consistently within a stanza, then check whether the excess and the within-line clustering
   appear at the tablets' size.
3. **Locate the clustering:** do the lines with the most within-line clustering coincide with the recurring
   sequences in `2026-12-20-recurring-sequences.md`, or with particular tablets or Barthel sign families?
4. **Test A without the chance normalisation:** report the plain repeat probabilities next to the excess features
   so the Polynesian vote is not driven by inventory size.
