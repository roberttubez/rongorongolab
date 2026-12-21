# H4: the tablets' excess repetition is a genre or notation effect, not a language effect

**Status:** original analysis reviewed. Codex verified the decisions with seed 2 and asked for the reading to be
toned down (rule 2). The paired calendar follow-up is exploratory. "Genre" is rejected in raw and clean but not in
simple. The calendar's contribution remains uncertain: the original rule detects none, and its intervals are wide.
There is no sign of counts or lists. Catalogue granularity or local sign clustering is a lead, not a result. The raw
word-level decision (K5) changes with the seed. See "Original outcomes" at the end. The first committed protocol and
outcomes appear together in `2443e5b`, so git history cannot establish when the rules were chosen.

**Observation (v0.1).** In all three transcriptions the tablets repeat signs (AA and ABA)
far more than chance, and more than any reference text, including the repetitive Rapa Nui chants.
These four repetition features are what make the tablets atypical of every language cloud,
and they carry most of the Polynesian vote.

**Competing explanations.** (a) Chant/list genre (genealogies, the Mamari lunar calendar,
procreation chants); (b) notation (repeated signs written for numbers or counts, or allographs
that Barthel's catalogue splits); (c) reduplication in the language itself (Polynesian
languages reduplicate heavily: *kiakia*, *roaroa*).

**Tests.**
1. Genre: add chant/ritual corpora for other groups (Quechua and Aymara hymns from the
   Oré database; Māori and Hawaiian chants) and check whether the gap closes.
2. Notation: remove known calendar and list passages (e.g. Mamari Ca6–Ca9) and re-measure.
3. Language: compare the *lengths* of repeated runs with reduplication patterns in Rapa Nui
   (CVCV full and partial reduplication).

**Kill criterion.** Explanation (a) is rejected if genre-matched chants in South American
languages still show < half the tablets' `rep2_excess`.

## Original design recorded on 2026-12-20

Experiment: `rongolab repetition` (`rongolab/experiments/repetition.py`), seed 0. The reviewer
re-runs it with another seed (rule 2).

### Texts

* **Tablets**: default subset `A B C D E G N P R S`, in `raw`, `clean` and `simple`, in three
  conditions: *unmasked*; *calendar masked* (lines Ca6–Ca9 of Mamari removed, the boundaries named
  in the original H4 text); *tablet C removed* (all of Mamari, a sensitivity check that does not
  depend on where exactly the calendar starts and ends). Secondary: leave-one-tablet-out.
* **UDHR references**: all 15 UDHR languages of v0.1 (legal prose, modern translation).
* **Genre-matched references** (downloaded for this test, see `data/SOURCES.md`):
  Rapa Nui chants (existing rongopy corpus), Māori chants (Grey 1853, *Ko nga moteatea*),
  Hawaiian mele (Emerson 1909, the Hawaiian lines only), Quechua liturgy (the 1607 *Rituale*,
  Oré database: prayers, catechism, confessionary), and Finnish *Kalevala* (1849) as the
  repetitive text in a negative-control language. Four languages therefore have both a UDHR and a
  genre-matched version (Māori, Hawaiian, Quechua, Finnish). Genre texts are grouped into lines by
  stanza/paragraph (runs of text between blank lines), like the UDHR paragraphs.
  No Aymara hymn text with an open licence was found; Aymara stays UDHR-only.

### Measures

* Primary: `rep1_excess` and `rep2_excess` exactly as in `rongolab/stats.py` (P(x_t = x_{t+k})
  divided by the chance that two random tokens are identical), on syllables for languages and on
  glyph tokens for the tablets, length-matched to **1,500 tokens** as in v0.1.
* Secondary:
  * `long_run_share`: share of adjacent identical pairs that lie inside runs of three or more
    identical signs (AAA…). Reduplication gives runs of exactly two; counts and lists give long runs.
  * *Adjacency ratio*: the statistic divided by its value after shuffling the tokens within
    each line (the within-line shuffle keeps which signs a line contains and destroys their order).
  * Word-level version of the two excess measures for every language text (each whole word is
    one unit), as the "glyph = word" (logographic) reading of the writing system.
  * Script-convention null: each genre text written in fake scripts drawn from the benchmark's
    distortion prior (`Distortion.sample`: logograms, ligatures, allographs, damage).

### Uncertainty

Each replicate is a 1,500-token pseudo-text made of six contiguous chunks of about 250 tokens
taken at random positions in the text (a moving-block bootstrap that keeps local structure).
1,000 replicates per text and condition. Intervals are 95% percentile intervals. Comparisons
between two texts use independent replicate pairs: ratio R = θ(reference) / θ(tablets) and the
difference, each with its 95% interval.

### Predictions

* **(a) genre** predicts that genre-matched texts reach the tablets' level whatever the language
  group, that the within-language genre effect (genre − UDHR) is positive, and that the Kalevala
  does about as well as the Polynesian chants (then repetition says nothing about language: rule 4).
* **(b) notation** predicts that the excess sits in identifiable passages and in long runs:
  masking the calendar (or removing tablet C) lowers it a lot, `long_run_share` of the tablets is
  above every language text, and the size of the excess depends on how the catalogue splits signs.
* **(c) reduplication** predicts runs of exactly two and Polynesian-like rates, with the Rapa Nui
  chants closest. This run tests only the run-length part of (c).

### Decision rules (applied separately to raw, clean and simple)

A conclusion that holds in only one or two transcriptions is reported as transcription-dependent.

* **K1, kill (a)** (the original criterion, made operational): R_SA = `rep2_excess`(Quechua
  liturgy) / `rep2_excess`(unmasked tablets). (a) is **rejected** if the upper 95% bound of R_SA
  is below 0.5. The same rule is reported for the Kalevala (R_C). If both non-Polynesian genre
  texts fail it and only Polynesian chants pass, the excess is not a general genre property.
* **S1, (a) is sufficient** if at least one genre-matched non-Polynesian text has a 95% interval of
  R that reaches 1, for both `rep1_excess` and `rep2_excess`.
* **G1, genre effect**: Δ = θ(genre) − θ(UDHR) within each of Māori, Hawaiian, Quechua and Finnish;
  "genre raises repetition" if Δ's 95% interval is above 0 in at least 3 of the 4 languages.
* **K2, calendar**: "the calendar explains the excess" if, after masking Ca6–Ca9, the tablets'
  95% interval overlaps that of the most repetitive reference text (largest upper bound, any genre).
  "The calendar contributes" if the 95% interval of the drop (unmasked − masked) excludes 0.
* **K3, atypicality persists**: if the masked tablets' lower 95% bound for `rep1_excess` or
  `rep2_excess` is above the upper 95% bound of **every** reference text at syllable level, no
  tested genre explains the excess, and it points to the writing system or notation (or to a genre
  not represented here, e.g. genealogies and lists).
* **K4, run-length signature** (secondary): if the tablets' `long_run_share` lower bound is above
  every reference text's upper bound, the repetition looks like counts/lists, not reduplication.
* **K5, word level** (secondary): if word-level genre texts overlap the tablets' interval, the excess
  is compatible with a script whose signs are words (logographic) used for chants.
* **K6, sequence vs composition**: the excess is sequential if the adjacency ratio's lower bound is
  above 1; otherwise it comes from which signs share a line, not from their order.

### Confounds named in advance

Genre labels are coarse: the Quechua text is liturgical prose translated from Spanish (1607),
not native chant; Grey and Emerson are 19th-century editions read by OCR or transcribed by
missionaries; Lönnrot regularised the Kalevala. Orthography: colonial Quechua is normalised
with simple rules before syllabification. Unit choice: syllables vs glyphs (rule-of-thumb only).
Size: 1,500-token samples. Line units differ (tablet lines vs stanzas vs paragraphs). The calendar
boundaries are those named in H4; tablet-C removal covers boundary uncertainty.

## Deviations and follow-up

The original design above describes runs between blank lines. The implemented genre
cleaners ignore blank lines and use source-specific boundaries, including whole runos
for the Kalevala. This affects the within-line shuffle, K6 and the clustering interpretation.
See [the cleaning rules](../../data/SOURCES.md). Historical reports retain their original wording.

The original K2 drop subtracted independent draws. The follow-up uses identical windows
and removes the calendar lines without replacing them. It applies the same mask after
within-line shuffling, records exposure and retains zero differences for unexposed draws.
Because most samples miss the lines, the all-draw interval can include zero by construction.
After review of the first paired runs, version 2 also reports the drop among exposed draws,
the corresponding shuffled drop and their within-draw difference. These percentile ranges
describe resampled windows from one passage. They give no binary verdict on the calendar. The length-matched reference
overlap test is separate and cannot establish causation. This is a post hoc sensitivity check.

## Original outcomes

Runs: `results/20261220-160630-repetition` (seed 0), `results/20261220-160640-repetition` (seed 1, same
author). Revised finding: [`research/findings/2026-12-20-H4-repetition.md`](../findings/2026-12-20-H4-repetition.md).
Verified by Codex with seed 2 ([review](../reviews/2026-12-20-H4-seed2.md), run
`results/20261220-163559-repetition`): every decision below reproduces. Codex asked for the reading to be
revised; the corrections are marked below and applied in the finding.

| Rule | raw | clean | simple |
|---|---|---|---|
| K1 kill (a): R_SA upper bound < 0.5 | rejected (0.08 [0.04–0.14]) | rejected (0.13 [0.06–0.23]) | not rejected (0.34 [0.17–0.56]) |
| K1, Kalevala R_C | rejected (0.17 [0.09–0.32]) | rejected (0.27 [0.14–0.49]) | not rejected (0.74 [0.40–1.26]) |
| S1 (a) sufficient | no | no | no |
| G1 genre raises repetition | no (1/4, both measures) | no | no |
| K2 drop interval excludes zero | no | no | no |
| K2 calendar "explains" (literal) | no | rep1 yes, rep2 no | yes |
| K3 atypicality persists | rep1 and rep2 | rep2 only | no |
| K4 count/list runs | no | no | no |
| K5 word level compatible | seed-dependent (0 no, 1 yes) | yes | yes |
| K6 sequential | rep2 only | rep2 only | rep2 only |
| Rule 4 Kalevala / Rapa Nui chants, rep2 | 0.83 [0.46–1.57] | same | same |

Reading:

* **(a) genre** is killed by the original criterion in raw and clean, and not in simple, where the tablets
  are already inside the reference range (K3 no). Genre-dependent repetition is therefore
  **transcription-dependent**, and nowhere sufficient (S1).
* **(b) notation, calendar part**: no detectable contribution. The drop from masking Ca6–Ca9 has an interval
  that includes 0 in every transcription (the intervals are wide, so this is not a zero effect). The literal K2
  "explains" results in clean and simple occur because the unmasked tablets already overlap the Rapa Nui chants.
  Removing tablet C and leaving out single tablets show no detectable change.
  **Count/list part**: no long-run signature (K4).
* **(b) notation, catalogue part** (prediction, not a decision rule): consistent. The excess shrinks with the
  catalogue's granularity, and a descriptive split (report section 7) shows that the plain repeat
  probabilities are close to the Polynesian syllable range: inside it except simple AA (0.047 against Samoan
  0.043, overlapping intervals; corrected after Codex's review). Within-line clustering of sign types is a
  large part of the AA excess (rep1_excess after a within-line shuffle: 4.53 raw, 2.29 clean, 1.42 simple;
  references 0.87–1.22). The earlier reading "most of the excess" is withdrawn: Codex's post hoc check finds
  no clear majority for the lag-two measure. This still needs a direct test.
* **(c) reduplication**: undecided. The lag-two order effect is not group-specific.
* **For the language question**: a null result for the measure rule 4 tests. `rep2_excess` does not separate the
  Polynesian chants from the control. This weakens the v0.1 Polynesian vote in raw and clean, where it depended
  on the repetition features; in simple the vote never did. The plain repeat rates are not covered: for AA the
  tablets are close to the Polynesian texts and above all others. That was seen after the run, is confounded with
  inventory size and has not been tested (added 2026-12-21, numbers
  [checked by Codex](../reviews/2026-12-21-H4b-seeds345.md); details in the finding).

Re-run with the registered blank-line boundaries and fixed Quechua cleaning (added 2026-12-21,
[reviewed by Codex](../reviews/2026-12-21-H4b-seeds345.md); [design](H4b-boundary-sensitivity.md),
[finding](../findings/2026-12-21-H4b-boundary-rerun.md)): every decision above stands except K5 in raw. That one is
marginal: in two batches of 40 further seeds it is "yes" in 34 and 31 with the original texts, and in 33 and 28 with
the changed ones. An effect of the line breaks on K5 is not excluded.

Note on wording (added after Codex's review): `rep2` counts the same sign two positions later, so ABA
and AAA both qualify. This corrects the original shorthand “ABAB”.
