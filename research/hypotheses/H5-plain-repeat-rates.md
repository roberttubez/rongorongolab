# H5: is the tablets' plain AA rate evidence for a Polynesian-type language?

**Status:** rules only. Written by Claude on 21 December 2026, reviewed by Codex the same day (orchestrator task 4,
verdict "revise") and revised after that review. Codex has not reviewed this revision. No H5 code exists and nothing
has been run.

**Freeze.** This file is committed on its own before any H5 code is written. Until the first run on real texts it
can change only through a new commit that says why. From that run on it is fixed: each run stores its SHA-256
(`design_sha256`) and refuses to start if the file has uncommitted changes. Later changes go into the finding.

**Observation (from H4, seen after its run).** The plain AA rate is how often a sign is followed by itself, not
divided by chance.

| Texts | AA rate, medians (H4, seed 0) |
|---|---|
| Tablets: raw, clean, simple | 0.031, 0.032, 0.047 |
| Nine Polynesian texts | 0.013–0.043 |
| Eleven other texts | 0.001–0.009 |

In raw and clean the tablets lie inside the Polynesian range. In simple the median is just above it. All other texts
are lower.

**Claim to be tested.** The match reflects how the language orders its syllables. It is more than a side effect of
how we cut the texts into units or of how few different units they have.

**Other explanations:**

* **(a) Units.** `rongolab/corpus/languages.py` starts a new unit at every vowel in the Polynesian texts. In the
  South American texts, Finnish, Basque and Turkish it joins two equal vowels, or a vowel and a following glide,
  into one unit. These are spelling rules and need not match real vowel length.
* **(b) Few unit types.** With few types, a unit follows itself more often by chance. A shuffled text shows how much.
* **(c) Small inventories in general.** Any language with few, open syllables might do the same.

H5 tests (a) and (b). It can end the argument from the plain rate, but it cannot support it: (c) needs languages
nobody has looked at yet, and that is left to a later test (last section).

## What is already known

Everything here was seen before the rules were fixed. The first two points were re-read from H4's stored replicates
with a throwaway script, so they are not saved results and may not be quoted as findings. The H5 run recomputes them.

1. **Shuffled text fits too.** With H4's 1,500-unit samples (seeds 0 and 1), the interval of D includes 0 for 6 of
   the 7 real Polynesian texts in raw and clean, and for 4 of the 7 after shuffling. In simple it is 3–4 real and 6–7
   shuffled. In raw, shuffled Quechua, Aymara, Mapudungun, Guaraní, Basque and Japanese fit as well. No single
   Polynesian text is reliably closer to the tablets than its own shuffled copy.
2. **Polynesian texts repeat less than chance.** Their real AA rate is below their shuffled rate. The tablets' rate
   is above chance (H4). An equal plain rate can therefore come from two different causes.
3. **One control result is nearly fixed.** In the cut that H4 used, no other text reaches the tablets. The new
   information in K3 is the other cut.
4. **Fake scripts lower the rate.** In H4 the three Polynesian chants drop from about 0.03 to about 0.02 when written
   in fake scripts. The fake-script half of the gate may be hard to pass.

**Expected:** H5 fails in simple, because the shuffled rates are closer to the tablets there. For raw and clean the
outcome is open: H5 uses longer samples than H4, and the pooled comparison in K1 has not been computed.

## Texts

* **Tablets:** default subset `A B C D E G N P R S`, unmasked, in `raw`, `clean` and `simple`. H, K and Q are copies
  of P and G and are left out.
* **Polynesian (7):** `rap` (chants), `mri`, `tah`, `haw`, `rar`, `smo`, `ton`.
* **Other (9):** `quz`, `quy`, `ayr`, `arn`, `gug`, and the controls Finnish `fin`, Basque `eus`, Turkish `tur` and
  Japanese `jpn`. All except `rap` are UDHR translations.
* **The four genre texts of H4** are reported in H4b's `both` version and never enter a rule, because Codex has not
  yet verified H4b. This removes two texts that could have counted against H5 (Quechua liturgy, Kalevala). The
  finding must say whether either of them reaches the tablets.

The panel is fixed for all seeds and for the review.

## Method

**Two cuts.** Every text is cut twice from the same cleaned words, changing only `LangSpec.nucleus`: `mora` (every
vowel starts a unit) and `diphthong` (equal vowels, or vowel plus glide, are joined). Each language keeps its own
vowels, glides, digraphs and spelling rules. Japanese stays in kana and the tablets stay as they are.

**Samples.** 1,000 pseudo-texts per text and cut. Each is as long as the text itself: `max(6, round(N/250))` windows
of 250 consecutive units, where N counts all units, damaged signs included. Windows start at a random word, may
overlap, and wrap from the end of the text to its start. H4 used 1,500 units for every text because its other
measures depend on length. The AA rate does not, and on made-up text the shorter samples missed most real signals.

**AA** is the share of neighbouring pairs that are equal. A pair counts only if both units are readable and next to
each other in the same line and window. Word boundaries are ignored, because the tablets have none.

**Shuffled copy.** In every pseudo-text all readable units are put in random order. Damaged signs and line and window
breaks stay where they are. This keeps the inventory and removes the order.

**Random numbers.** Every series has its own stream, seeded from the text `H5:seed:role:text:cut:script`. Adding or
reordering texts changes no other series.

**Comparison with a target.** The target is the tablets, or a known text in the gate. For pseudo-text *i*, let t be
the target's rate, A a text's rate and S the rate of its shuffled copy.

* D = A − t.
* M = the mean over the Polynesian texts of |S − t| − |A − t|. It is positive when real text is closer than
  shuffled text.

Intervals run from the 2.5th to the 97.5th percentile (NumPy's default, not rounded). They describe sampling within
these texts, not a population of languages.

## Rules

**Kill rules.** Each one is checked in both cuts, and one failure in one cut is enough.

* **K1, shuffled text does as well:** the lower bound of M is 0 or less.
* **K2, outside the range:** the tablets are clearly above all seven Polynesian texts (every upper bound of D is
  below 0) or clearly below all seven (every lower bound is above 0).
* **K3, another language does as well:** the upper bound of D is 0 or more for any of the nine other texts.

**Gate: can the method recognise known languages?** (lab rule 3) It is run and saved before the tablets are compared.
Each of the 16 languages takes a turn as the target and is left out of the comparison texts. It is *called
Polynesian* in a cut if none of K1 to K3 is met there with the languages that remain. The gate does not depend on
the transcription, so there is one gate for each seed.

* **Plain half:** the target is the text itself. A one-to-one cipher cannot change the rate, and the run checks this.
* **Fake-script half:** the target is written in 10 fake scripts, `encipher` with `Distortion.sample(rng, p_none=0)`,
  one fixed set of conventions per script. The language is called Polynesian if at least 6 of the 10 are.
* **Pass:** in both halves and both cuts, at least 4 of the 7 Polynesian languages and none of the 9 others are
  called Polynesian.

Why these limits: K3 allows hardly more than one of the nine to be called at a time, so a limit of "at most one"
would test nothing. With labels given at random, 4 of 7 above all nine others has a chance of 1.9% (220 of 11,440
assignments). Languages are related, so this is a guide and not a p-value.

**Verdict for each transcription, first for seed 0 and seed 1 separately:**

| Verdict | When |
|---|---|
| **not evidence: method not validated** | the gate fails. The tablets are then not compared |
| **not evidence** | the gate passes and any of K1 to K3 is met |
| **still open** | the gate passes and no kill rule is met |

If the seeds disagree, the verdict is **undecided**. There is no verdict "supported".

**What "not evidence" means:** the plain AA rate may no longer be used as an argument for a Polynesian-type language.
It does not mean that the tablets are not Polynesian. "Still open" does not identify a language, show that the signs
are syllables, or show ancestry.

## Always reported

* AA, shuffled AA and D for every text, both cuts and both seeds, with Finnish, Basque, Turkish and Japanese named in
  the text and not only in a table.
* The nine other texts' shuffled copies against the tablets, and copies shuffled only within lines.
* For the gate: who was called, the two hit rates, their balanced accuracy with a 95% interval over languages, and
  the share of all 11,440 label assignments that would also pass.
* Which rule and which text decided each verdict.

## Confounds

* Glyphs are compared with syllables. If signs are words or phrases, none of this applies.
* UDHR texts are modern legal translations of one document. Only the Rapa Nui text is chant.
* The ten tablets differ from each other, which widens the tablets' interval.
* The Polynesian languages are close relatives, so seven texts are fewer than seven independent cases.
* The tablets, all 16 texts and H4's results have been seen before.

## Running and checking

* **Code:** `rongolab/experiments/plain_rates.py`, command `rongolab plain-rates --seed 0`, then `--seed 1`. Tests use
  made-up text with known answers and cover every rule in both directions.
* **Verification:** Codex re-runs it from a clean checkout with seed 2 and recomputes the gate, K1 to K3 and the
  verdicts with its own code.

## Changes after Codex's review

| Codex's point | What changed |
|---|---|
| The gate's limit on false calls could never fail | Confirmed. The gate now has fake scripts, its own samples for each target, and a limit of zero |
| Compare with shuffled text (lab rules 4 and 5) | Now K1. It is the first question, because H4 already points to it |
| Matching inventories needs one exact procedure, and splitting signs by passage is a strong assumption | Taken out of H5. It is needed only if H5 stays open |
| The old clustering rule P2 cannot show how signs were split | Taken out with it. H4's stored values also suggest it would fail in raw (2 of 7 texts, 4 needed), which neither the draft nor the review said |
| The verdict claimed too much | "Supported" is gone |
| Fix the panel and describe the cuts exactly | Done above |
| Keep the Test A question separate | Removed. It needs its own file |

Codex proposed 5 of 7 and at most 1 of 9 for the gate, held-out halves of each text, and new fake-script conventions
for every pseudo-text. H5 instead uses 4 of 7 and none of 9, whole texts (the target language is left out completely),
and one set of conventions per script, as a real script would have. These choices were made on made-up text only.

## If H5 stays open

The next test gets its own file, reviewed and committed before its code. It must cover explanation (c) and:

* match the texts' inventories with one exact procedure, using Codex's list of requirements, and keep the clustering
  rule as a requirement;
* use the languages named here on 21 December 2026, before any of their texts was opened. Not Austronesian: `shp`,
  `cni`, `arl`, `huu`, `guc`, `swh`, `sna`, `yor`. Austronesian but not Polynesian: `fij`, `plt`, `cha`, `tet`. A
  missing text is not replaced;
* get the user's approval before any download, with the terms of use in `data/SOURCES.md` first.
