# Recurring glyph sequences: horizontal yes, vertical no

**Status:** draft, not yet verified by Codex (rule 2). **Runs:**
[`results/20261220-155233-recurrence`](../../results/20261220-155233-recurrence/report.md) (seed 0) and
[`results/20261220-155304-recurrence`](../../results/20261220-155304-recurrence/report.md) (seed 1), 200 null
texts per comparison. **Command:** `bin/rongolab recurrence --seed 0`.

## Question

Which runs of 2, 3, 4, 5 or more neighbouring glyphs, read horizontally (reading order) or
vertically (the glyph above or below), also occur somewhere else? And are there more such
repeats than chance gives?

## Method

* **Horizontal** follows the reading order along a line and on into the next line of the same
  side (reverse boustrophedon). Gaps (`?`, damage) end a run.
* **Vertical** uses estimated neighbours. The transcriptions have no glyph coordinates, so
  each glyph sits at its proportional position along the line, every second line is mirrored,
  and the nearest glyph in the next line counts as the one below. Chains that run into the same
  glyph are counted once.
* **Vertical-found-horizontally** asks whether a vertical run also occurs as a horizontal run
  *somewhere else*. The pair at each line turn is both vertical and horizontal by construction,
  so self-matches are excluded.
* **Nulls:** horizontal uses glyphs shuffled within each line (gaps fixed). Vertical uses
  randomised line alignment (each line displaced by a random fraction, text intact).
* **Corpora:** all 13 tablets, and one tablet per group of parallel texts (H/P/Q → P, G/K → G).
  Every recurring sequence is labelled as occurring on the *same tablet*, in *parallel texts*,
  or on *different tablets*.

## Results (both seeds agree)

| | raw | clean | simple |
|---|---|---|---|
| Horizontal, distinct recurring 4-glyph runs, all tablets (observed / null mean) | 126 / 1.4 | 826 / 17.9 | 1,809 / 326.3 |
| Same, one tablet per parallel group | 63 / 1.4 | 262 / 10.6 | 857 / 195.9 |
| Horizontal, longest recurring run, all tablets / one per group | 14 / 9 | 31 / 13 | 36 / 17 |
| Horizontal, lengths above chance (p ≤ 0.01), all tablets | every length 2–14 | every length 2–31 | every length 3–36 |
| Vertical, lengths above chance | none | none | none |
| Vertical-found-horizontally, lengths above chance | none | none | none |

Seed 0 figures. Exact counts and null intervals for every length are in each run's `report.md`.

* **Horizontal order is far from random.** At 4 glyphs and longer, recurring runs are dozens to
  hundreds of times more common than in shuffled text, in every transcription and with parallel
  texts removed. Bigrams of the simple transcription are the one exception (only 228 sign types,
  so most bigrams recur by chance anyway).
* **Vertical neighbours carry no structure** beyond what line content gives. Of 57 vertical
  comparisons per seed (each length, kind, corpus and transcription), 1 (seed 0) and 2 (seed 1)
  fall below p = 0.05, where about 3 are expected by chance. None reaches p ≤ 0.01.
* **Longest runs shared by unrelated tablets:** 9 glyphs on B, G and K (clean:
  `009-260-001-004-711-260-001-004-711`), 11 on B and H (simple), and 8 on H and R (clean,
  extending to E). It has not been checked whether these are already known. Horley's
  parallels list (`data/raw/rongopy/horley_parallels.csv`, 146 entries) uses other line labels
  (`Ar1` for `Aa1`) and raw Barthel codes, so a comparison needs a label mapping first.

## Interpretation

The horizontal result is what any text with formulaic phrases, lists or repeated names would
show. It confirms that reading order carries the structure, and that the vertical layout does
not (no hidden grid or acrostic signal at this resolution). It does not distinguish language
families and says nothing about meaning.

## Caveats and confounds

* Parallel texts (H/P/Q, G/K) and the Mamari calendar (C) repeat by design. Hence the
  separate corpus and the scope labels.
* Vertical neighbours are estimates. Glyph widths vary and line ends do not line up exactly,
  so a real column alignment could be missed. Coordinates from tablet images would settle it.
* Transcriptions differ in how they split ligatures and merge allographs. The simple one
  merges most, so it finds the longest runs.
* p = 0.005 is the smallest value 200 null texts can give.

## Review needed

Codex should re-run with a third seed, check the vertical-neighbour estimate against tablet
images, and try to break the claim that vertical structure is absent.
