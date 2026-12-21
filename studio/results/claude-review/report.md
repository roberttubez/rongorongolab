# Reviewed studio transcription · v1

> Public text edition. Photographs, interactive viewers and rebuild instructions refer to the offline studio. Source credits and editorial records accompany the reports.

2026-12-21 · Claude Opus 5.5 · Rongorongo visual verification stage one

In a new Claude Desktop session, the reviewer saw four unmarked strips before seeing local codes, CEIPP and Kohaumotu readings, and Barthel and Fischer outlines. The questions named landmarks. Claude reported that general project notes about repetition and calendar masking were loaded automatically. The initial counts were made without the proposed counts. Claude then checked C.csv, E.csv, K.csv and the Mamari tracing. This record paraphrases the three responses.

This is a second AI reading of selected passages. The two sets of outlines share editorial labels. Crops and historical reproductions may share a source. No museum inspection, expert certification or independent statistical replication is claimed.

[Edits](edits.csv) · [Source images and credits](../photo-review/sources.csv)

This is a derived edition of [Rongopy](https://github.com/jgregoriods/rongopy) by Jonas Gregorio de Souza. The original files remain intact. Field numbers in earlier audits refer to the original. The exact edits below use local spelling. Clean separates numeric components and simple follows the source substitutions visible in these same lines.

The London marker `_._._` records one unknown span in the compound text. Its normalized `000` breaks the sequence. Neither spelling specifies a number of signs. This avoids inventing an immediate repeat. The restored third group follows Kohaumotu. Its numeric assignment is less certain than its presence.

## Editorial decisions

### Ca8 · Mamari · Panel C

Three opening crescents followed by a seated figure touching a crescent facing the opposite way. The close contours could be mistaken for a fourth opening crescent.

The photograph and both archival readings support the prefix. Claude checked the drawing and original CSV. Ca7 ends with two separate crescents and no final 390.41. Its ending remains unchanged. Only one photographic view was available.

| Encoding | Original | Reviewed |
|---|---|---|
| raw | `378y-041h` | `40-40-40-390.41-378y-041h` |
| clean | `378-041` | `040-040-040-390-041-378-041` |
| simple | `378-041` | `041-041-041-280-041-378-041` |

[First review and sources](../photo-review/report.md)

### Er4 · Keiti · Panel D

One beaked figure with a cross-shaped extension before the crescent.

Claude found one occurrence between the upright and crescent, in agreement with both editions. High confidence in the count. Whether the cross is separate remains open.

| Encoding | Original | Reviewed |
|---|---|---|
| raw | `520fy.44-520fy.44` | `520fy.44` |
| clean | `520-044-520-044` | `520-044` |
| simple | `200-059-044-200-059-044` | `200-059-044` |

[First review and sources](../photo-review/report.md)

### Er8 · Keiti · Panel A

Claude counted two visible forms between the fork and blade and considered one joined unit possible.

Claude revised the initial count after seeing the labels. Both drawings treat the joined head, curled leg and raised hand as one 206s. There is no second complete head and hand. Moderate to high confidence, dependent on the convention for compounds.

| Encoding | Original | Reviewed |
|---|---|---|
| raw | `206s-206s` | `206s` |
| clean | `206-206` | `206` |
| simple | `200-006-006-200-006-006` | `200-006-006` |

[First review and sources](../photo-review/report.md)

### Kr5 · Small London · Panel B

Three visible curved groups before the raised-arms sign. A worn cluster separates the second and third.

Claude confirmed the omission only with an explicit gap. Kohaumotu supports the third 380.001.003. CEIPP agrees with the shorter original. The top edge is damaged. The intervening cluster and the number of parts in it remain unknown.

| Encoding | Original | Reviewed |
|---|---|---|
| raw | `380.001.003-315` | `380.001.003-_._._-380.001.003-315` |
| clean | `380-001-003-315` | `380-001-003-000-380-001-003-315` |
| simple | `200-001-003-200-010` | `200-001-003-000-200-001-003-200-010` |

[First review and sources](../photo-review/report.md)

## Recount on the complete transcription

Counts include all objects in the three original studio files. A pair consists of successive readable tokens on one line without gaps. A repeat is an equal pair. Units differ between the encodings. These descriptive counts do not estimate linguistic probabilities. The statistical comparison uses a separate held-out subset.

| Encoding | Edition | Readable | Gaps | Pairs | Repeats |
|---|---|---:|---:|---:|---:|
| raw | original | 8096 | 854 | 7558 | 232 |
| raw | reviewed | 8099 | 855 | 7560 | 232 |
| clean | original | 11666 | 334 | 11314 | 375 |
| clean | reviewed | 11671 | 335 | 11318 | 376 |
| simple | original | 14572 | 334 | 14220 | 657 |
| simple | reviewed | 14574 | 335 | 14221 | 658 |

## Files and reproduction

The decision file is [research/claude-review.json](../../research/claude-review.json). It records the verdicts, method and reservations. The inputs in the first step included two Keiti regions of the [Hoare print](https://digitalpasifik.org/items/755121) from Hocken Collections – Uare Taoka o Hākena, University of Otago, P1998-067-002b. All input and output hashes are recorded in [review.json](review.json).

[All lines CSV](transcriptions.csv)

From the studio directory run `../../.venv/bin/python -m rongolab.experiments.edition`. Rebuild both profile runs with the `--reviewed` option. The original estimates and source field coordinates remain available for comparison.
