"""Recurring glyph sequences, read horizontally and vertically.

Horizontal means reading order: along a line and, by default, on into the next line of the
same side (Rongorongo is written in reverse boustrophedon, so the text runs on across line
breaks). Vertical means the glyph physically above or below, in the next line of the same side.

The transcriptions give no glyph coordinates, so vertical neighbours are an *estimate*: each
glyph is placed at its proportional position along its line, every second line is mirrored
(reverse boustrophedon turns alternate lines upside down, so they run the other way), and
the nearest glyph in the next line is taken. Treat vertical results as approximate.

Everything works on a graph of locations: ``nodes`` maps a location ``(line_id, index)`` to
its glyph (gaps are left out), and ``succ`` maps a location to the next one in the chosen
direction. An n-gram is a chain of n locations; it "recurs" when the same glyph tuple starts
at two or more locations.
"""

from __future__ import annotations

import random
import re
from collections import defaultdict

from .corpus import GAP

Loc = tuple[str, int]
LINE_RE = re.compile(r"^([A-Z])([a-z]?)(\d+)$")


def parse_line_id(line_id: str) -> tuple[str, str, int]:
    """``"Aa1" -> ("A", "a", 1)``."""
    m = LINE_RE.match(line_id)
    if not m:
        raise ValueError(f"cannot parse line id {line_id!r}")
    return m.group(1), m.group(2), int(m.group(3))


def sides(tablets: dict[str, dict[str, list[str]]]) -> dict[str, list[str]]:
    """``{"Aa": ["Aa1", "Aa2", ...]}``: the lines of each side, in reading order."""
    out: dict[str, list[tuple[int, str]]] = defaultdict(list)
    for lines in tablets.values():
        for lid in lines:
            t, s, n = parse_line_id(lid)
            out[t + s].append((n, lid))
    return {side: [lid for _, lid in sorted(v)] for side, v in out.items()}


def nodes_of(tablets: dict[str, dict[str, list[str]]]) -> dict[Loc, str]:
    return {(lid, i): g for lines in tablets.values() for lid, gl in lines.items()
            for i, g in enumerate(gl) if g != GAP}


def horizontal_succ(tablets: dict[str, dict[str, list[str]]],
                    cross_lines: bool = True) -> dict[Loc, Loc]:
    """Next location in reading order. A gap ends the chain; so does the end of a side."""
    flat = {lid: gl for lines in tablets.values() for lid, gl in lines.items()}
    succ: dict[Loc, Loc] = {}
    for side_lines in sides(tablets).values():
        order = [(lid, i) for lid in side_lines for i in range(len(flat[lid]))]
        for a, b in zip(order, order[1:]):
            if not cross_lines and a[0] != b[0]:
                continue
            if flat[a[0]][a[1]] != GAP and flat[b[0]][b[1]] != GAP:
                succ[a] = b
    return succ


def _position(i: int, n: int, mirrored: bool, shift: float = 0.0) -> float:
    x = (i + 0.5) / n
    x = 1.0 - x if mirrored else x
    return (x + shift) % 1.0


def vertical_succ(tablets: dict[str, dict[str, list[str]]],
                  shifts: dict[str, float] | None = None) -> dict[Loc, Loc]:
    """Estimated glyph directly below/above in the next line of the same side.

    ``shifts`` (line id -> fraction of a line) displaces a line's estimated positions; the
    null model uses random shifts to break any real column alignment.
    """
    flat = {lid: gl for lines in tablets.values() for lid, gl in lines.items()}
    shifts = shifts or {}
    succ: dict[Loc, Loc] = {}
    for side_lines in sides(tablets).values():
        for k, (la, lb) in enumerate(zip(side_lines, side_lines[1:])):
            ga, gb = flat[la], flat[lb]
            if not ga or not gb:
                continue
            # line k and line k+1 run in opposite physical directions
            sa, sb = shifts.get(la, 0.0), shifts.get(lb, 0.0)
            for i, g in enumerate(ga):
                if g == GAP:
                    continue
                x = _position(i, len(ga), k % 2 == 1, sa)
                # invert the position formula for line b, which is mirrored relative to a
                xb = (x - sb) % 1.0
                xb = 1.0 - xb if k % 2 == 0 else xb
                j = min(len(gb) - 1, max(0, int(xb * len(gb))))
                if gb[j] != GAP:
                    succ[(la, i)] = (lb, j)
    return succ


def repeated_ngrams(nodes: dict[Loc, str], succ: dict[Loc, Loc], n_min: int = 2,
                    n_max: int | None = None,
                    merge_converging: bool = False) -> dict[int, dict[tuple[str, ...], list[Loc]]]:
    """All glyph n-grams (n >= n_min) that start at two or more locations.

    Returns ``{n: {glyph_tuple: [start locations]}}``, stopping at the first n with no
    repeat. Extension is Apriori-style: an n-gram can only repeat if its first n-1 glyphs do.

    ``merge_converging``: when ``succ`` is not one-to-one (vertical neighbours: two glyphs can
    sit above the same glyph of a shorter line), chains that reach the same location are one
    column, not two places, so only the first is kept.
    """
    out: dict[int, dict[tuple[str, ...], list[Loc]]] = {}
    current: dict[tuple[str, ...], list[tuple[Loc, Loc]]] = defaultdict(list)
    for loc, g in nodes.items():
        current[(g,)].append((loc, loc))
    n = 1
    while True:
        n += 1
        if n_max is not None and n > n_max:
            break
        nxt: dict[tuple[str, ...], list[tuple[Loc, Loc]]] = defaultdict(list)
        for key, chains in current.items():
            if len(chains) < 2:
                continue
            for start, end in chains:
                b = succ.get(end)
                if b is not None and b in nodes:
                    nxt[key + (nodes[b],)].append((start, b))
        if merge_converging:
            for k, v in nxt.items():
                seen: set[Loc] = set()
                nxt[k] = [c for c in v if not (c[1] in seen or seen.add(c[1]))]
        rep = {k: v for k, v in nxt.items() if len(v) >= 2}
        if not rep:
            break
        if n >= n_min:
            out[n] = {k: sorted(s for s, _ in v) for k, v in rep.items()}
        current = rep
    return out


def all_ngrams(nodes: dict[Loc, str], succ: dict[Loc, Loc],
               n: int) -> dict[tuple[str, ...], list[Loc]]:
    """Every n-gram (repeated or not), keyed by glyph tuple."""
    out: dict[tuple[str, ...], list[Loc]] = defaultdict(list)
    for start, g in nodes.items():
        key, cur = [g], start
        for _ in range(n - 1):
            cur = succ.get(cur)
            if cur is None or cur not in nodes:
                break
            key.append(nodes[cur])
        else:
            out[tuple(key)].append(start)
    return out


def maximal(repeats: dict[int, dict[tuple[str, ...], list[Loc]]]) -> set[tuple[str, ...]]:
    """Repeats that are not just part of a longer repeat with the same number of occurrences."""
    keep = {k for d in repeats.values() for k in d}
    for n, d in repeats.items():
        shorter = repeats.get(n - 1, {})
        for k, locs in d.items():
            for part in (k[:-1], k[1:]):
                if part in shorter and len(shorter[part]) == len(locs):
                    keep.discard(part)
    return keep


def shuffle_within_lines(tablets: dict[str, dict[str, list[str]]],
                         rng: random.Random) -> dict[str, dict[str, list[str]]]:
    """Null text: glyphs shuffled inside each line, gaps kept in place."""
    out = {}
    for tab, lines in tablets.items():
        out[tab] = {}
        for lid, gl in lines.items():
            idx = [i for i, g in enumerate(gl) if g != GAP]
            vals = [gl[i] for i in idx]
            rng.shuffle(vals)
            new = list(gl)
            for i, v in zip(idx, vals):
                new[i] = v
            out[tab][lid] = new
    return out


def random_shifts(tablets: dict[str, dict[str, list[str]]], rng: random.Random) -> dict[str, float]:
    return {lid: rng.random() for lines in tablets.values() for lid in lines}


def tablets_of(locs: list[Loc]) -> list[str]:
    return sorted({parse_line_id(lid)[0] for lid, _ in locs})


def scope_of(locs: list[Loc], parallel_groups: list[list[str]]) -> str:
    """same tablet | parallel texts (one known parallel group) | different tablets."""
    tabs = set(tablets_of(locs))
    if len(tabs) == 1:
        return "same tablet"
    if any(tabs <= set(g) for g in parallel_groups):
        return "parallel texts"
    return "different tablets"
