# H4b: do H4's decisions survive the registered line boundaries and clean Quechua?

**Written 2026-12-21, before the run.** This file is not edited after the run. Each run stores its SHA-256
(`design_sha256` in `provenance.json`), so anyone can check that the rules below are the ones that were in
place. Results go only into `research/findings/`.

**Why.** Codex's review of H4 ([review](../reviews/2026-12-20-H4-seed2.md)) found two flaws in how the
genre texts were prepared:

1. H4 registered that genre texts are split into lines at blank lines. The code ignored blank lines.
2. Two words or headings in the Quechua liturgy were cleaned wrongly.

The effect of either on H4's decisions was not measured. This re-run measures it.

## What was already known

* All H4 results for seeds 0, 1 and 2, including that the Kalevala's K1 result in `clean` is marginal (upper
  bounds 0.491, 0.491 and 0.471 against the 0.5 cut).
* The raw text layout: blank lines, page markers and headings were counted by script, and parts were read.
* No repetition statistic had been computed on any changed text.

## The two changes

**Blank lines (`blank`).** Every blank line in the source ends a corpus line, in all four genre texts loaded
by `rongolab/corpus/genre.py` (Māori, Hawaiian, Quechua, Kalevala). A dropped line still ends one too. This is
the registered wording taken literally. What it does to each text was counted in advance:

| Text | Lines, original | Lines, blank lines end a line | Median syllables per line |
|---|---|---|---|
| Māori chants | 1,720 | 10,229 | 38 → 9 |
| Hawaiian mele | 192 | 252 | 92 → 66 |
| Quechua liturgy | 70 | 95 | 155 → 136 |
| Kalevala | 50 | 55 | 3,537 → 3,355 |

* In Grey's Māori OCR a blank line follows nearly every verse, so a corpus line becomes about one verse, not a
  stanza.
* The Kalevala edition has almost no blank lines inside a runo, so it barely changes.

The original setting and this one are the two extremes, so any reasonable stanza rule lies between them. The
Rapa Nui chants and the UDHR texts have their own line structure and do not change.

**Quechua cleaning (`cleaning`).** Codex named one example of each slip. Searching all 50 texts showed more of
the same kind, so the rules are general:

* A line that only names the language ("Quichhua", "En la lengua Quichhua") is a heading and is dropped.
* A word interrupted inside by a page marker, a hyphen or an unreadable letter is one word. Examples:
  `quiſpi(249)chiſſunqui`, `chaſquiſcan- (56) mantaca`, `fiesta-kuna`, `ſ?yacuy`. An unreadable letter
  (printed `?` between two letters) is left out, not guessed. Which lines count as Spanish is decided on the
  words as they were split before, so this rule drops no line.

This changes 19 places: one heading goes and 18 passages lose a false word break (9,328 words become 9,304).

Not changed, and still a limit: Spanish loan headings and labels such as *Pregunta* and *Exhortacion*, the
name placeholder *N.*, and prayers that the *Rituale* prints more than once.

## Arms

| Arm | Blank lines end a line | Quechua cleaning fixed |
|---|---|---|
| `original` | no | no |
| `blank` | yes | no |
| `cleaning` | no | yes |
| **`both`** (primary) | yes | yes |

Everything else is H4 unchanged: the same measures, 1,500-token pseudo-texts from 6 windows, 1,000
replicates, tablets, references, transcriptions and decision rules (K1 to K6, S1, G1, rule 4; see
[H4](H4-excess-repetition.md)). The tablets, the Rapa Nui chants and the UDHR texts are identical in every arm.
Leave-one-tablet-out is not repeated, because no decision rule uses it.

**Seeds:** 0, 1 and 2, the seeds of the three existing H4 runs. The `original` arm must reproduce the stored
replicates of those runs exactly. If it does not, the comparison is invalid and nothing is concluded. The
reviewer re-runs with other seeds (rule 2).

## Decision rules (applied separately to raw, clean and simple)

A decision **changes** if it differs between the `both` arm and the `original` arm of the same seed in at least
**2 of 3** seeds. A difference in 1 of 3 seeds is reported as seed-dependent, not as a change. H4 itself showed
such differences between seeds (2 of 78 yes/no results between seeds 0 and 1).

* **B1, kill criterion for the genre verdict.** H4 says the genre explanation is rejected in raw and clean by the
  Quechua liturgy (K1, R_SA upper bound < 0.5). For each of the two transcriptions, that verdict is
  **withdrawn** if the upper bound in the `both` arm is 0.5 or more in at least 2 of 3 seeds. In simple, the
  verdict "not rejected" is withdrawn if the upper bound is below 0.5 in at least 2 of 3 seeds.
* **B2, the same for the Kalevala** (K1, R_C). It is reported next to B1 and does not decide it.
* **B3, all other rules.** Every other yes/no result of H4's rules is listed if it changes. Rule 4, which H4
  reports as an interval, counts as yes if the interval includes 1 (the control does as well).
* **B4, which change did it.** For every changed decision, the `blank` and `cleaning` arms show which of the
  two causes it alone.
* **B5, the shuffle null** (secondary; it backs a descriptive claim in the H4 finding, not a decision rule). The
  claim "after shuffling each line the tablets keep more AA excess than every reference text" **stands** in a
  transcription if the tablets' lower 95% bound of shuffled `rep1_excess` is above every reference text's upper
  bound in at least 2 of 3 seeds. It is reported for `original` and `both`.

**H4 is robust to these two flaws** if B1, B2 and B3 show no change in any transcription. Otherwise the H4
finding must be corrected for each change.

## Predictions

* The Quechua cleaning touches 19 places in about 9,300 words, so `cleaning` alone should change nothing.
* Splitting at blank lines makes the Māori lines much shorter. The shuffle then stays within a verse, so the
  Māori chants' shuffled AA excess should rise. The unshuffled values should move little, because only pairs
  across a boundary are lost.
* B1 should not change: the Quechua texts have few blank lines, and the upper bounds in raw (0.14) and clean
  (0.23) are far from 0.5.
* B2 should not change either, because the Kalevala barely changes. Its clean result sits close to the 0.5 cut, so
  a flip there would most likely be sampling noise. The rule still counts it as a change if it happens in 2 of 3
  seeds.

## Confounds

The same as in H4. One is specific to this run: a verse, a stanza and a tablet line are different units, so
neither line setting makes the genre texts' lines truly comparable to the tablets'. The re-run tests
whether the decisions depend on that choice. It does not remove the mismatch.
