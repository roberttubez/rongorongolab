"""H4: is the tablets' excess immediate repetition a genre effect or a writing-system effect?

The measures are the repetition features of Test A (``rep1_excess``, ``rep2_excess``: how often a
sign is followed by itself at distance 1 or 2, relative to the chance that two random tokens are
identical), plus ``long_run_share`` (share of identical neighbours that sit in runs of 3+).
The original design and decision rules are in research/hypotheses/H4-excess-repetition.md.

Every text is measured on length-matched 1,500-token pseudo-texts, each made of six contiguous
windows taken at random positions (moving-block bootstrap; local structure is kept inside a
window, n-grams never cross a window or line boundary). Each replicate is also measured after
shuffling its tokens within lines (sequence null) and, for genre texts, after writing it in a
fake script drawn from the benchmark's distortion prior (script-convention null).
"""

from __future__ import annotations

import json
import math
import random
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache, partial

import numpy as np

from ..cipher import Distortion, encipher
from ..corpus import GAP, Corpus
from ..corpus.genre import GENRES, PAIRS, load_genre
from ..corpus.languages import LANGUAGES, load_language
from ..corpus.rongorongo import DEFAULT_SUBSET, VERSIONS, load_corpus
from ..results import latest, mark_latest, new_run, save
from ..stats import segments
from .common import GROUP_LABEL, pmap

CALENDAR = ("Ca6", "Ca7", "Ca8", "Ca9")  # Mamari lunar calendar, as named in H4
KEYS = ("rep1_excess", "rep2_excess", "rep1", "rep2", "long_run_share")
PRIMARY = ("rep1_excess", "rep2_excess")
CONDITIONS = ("unmasked", "calendar_masked", "no_C")
GENRE_REFS = ("rap",) + tuple(GENRES)  # genre-matched texts (rap: Rapa Nui chants)
UDHR_REFS = tuple(c for c in LANGUAGES if c != "rap")
NON_POLYNESIAN_GENRE = ("quz_ritual", "fin_chant")


# ------------------------------------------------------------------------------------------
# measures
# ------------------------------------------------------------------------------------------

def rep_stats(lines: list[list[str]]) -> dict[str, float]:
    """Repetition measures of a token stream (same definitions as ``stats.features``)."""
    segs = segments(lines)
    toks = [t for s in segs for t in s]
    n = len(toks)
    if n == 0:
        return {k: math.nan for k in KEYS}
    chance = sum((c / n) ** 2 for c in Counter(toks).values())
    p1 = e1 = p2 = e2 = long = 0
    for s in segs:
        p1 += max(len(s) - 1, 0)
        p2 += max(len(s) - 2, 0)
        e2 += sum(s[i] == s[i + 2] for i in range(len(s) - 2))
        run = 1
        for i in range(1, len(s) + 1):
            if i < len(s) and s[i] == s[i - 1]:
                run += 1
                continue
            if run >= 2:
                e1 += run - 1
                if run >= 3:
                    long += run - 1
            run = 1
    rep1, rep2 = e1 / max(p1, 1), e2 / max(p2, 1)
    return {
        "rep1_excess": rep1 / chance,
        "rep2_excess": rep2 / chance,
        "rep1": rep1,
        "rep2": rep2,
        "long_run_share": long / e1 if e1 else math.nan,
    }


def shuffle_within_lines(lines: list[list[str]], rng: random.Random) -> list[list[str]]:
    """Shuffle tokens inside each gap-free stretch of each line (keeps line composition and gaps)."""
    out = []
    for line in lines:
        new, cur = [], []
        for t in line + [GAP]:
            if t == GAP:
                rng.shuffle(cur)
                new.extend(cur)
                new.append(GAP)
                cur = []
            else:
                cur.append(t)
        out.append(new[:-1])
    return out


def relabel(lines: list[list[str]], rng: random.Random) -> list[list[str]]:
    """Plain substitution cipher on a token stream: every sign gets a random new name, illegible
    signs stay illegible (``cipher.encipher`` would turn ``GAP`` into an ordinary glyph)."""
    types = sorted({t for l in lines for t in l if t != GAP})
    names = [f"S{i:05d}" for i in range(len(types))]
    rng.shuffle(names)
    key = dict(zip(types, names), **{GAP: GAP})
    return [[key[t] for t in l] for l in lines]


def unit_lines(lines: list[list[tuple[str, ...]]]) -> list[list[str]]:
    return [[u for w in line for u in w] for line in lines]


# ------------------------------------------------------------------------------------------
# corpora and sampling
# ------------------------------------------------------------------------------------------

def mask_lines(corpus: Corpus, drop: tuple[str, ...] | set[str]) -> Corpus:
    """Remove the lines whose Barthel line id is in ``drop``."""
    ids = corpus.meta["line_ids"]
    keep = [i for i, lid in enumerate(ids) if lid not in set(drop)]
    return Corpus(corpus.name, corpus.group, [corpus.lines[i] for i in keep],
                  {**corpus.meta, "line_ids": [ids[i] for i in keep], "masked": sorted(drop)})


def word_level(corpus: Corpus) -> Corpus:
    """Each whole word becomes one unit (the 'one sign = one word' reading of a script)."""
    lines = [[(".".join(w),) for w in line] for line in corpus.lines]
    return Corpus(corpus.name, corpus.group, lines, {**corpus.meta, "unit": "word"})


class Sampler:
    """Draws length-matched pseudo-texts made of contiguous windows of a corpus."""

    def __init__(self, corpus: Corpus):
        self.words = [(li, w) for li, line in enumerate(corpus.lines) for w in line]
        if not self.words:
            raise ValueError(f"empty corpus {corpus.name}")

    def window(self, n_units: int, rng: random.Random, *, indices: list[int] | None = None) -> list[list[tuple[str, ...]]]:
        """``n_units`` consecutive units from a random word on; line breaks (and the wrap from the
        end of the text to its start) are kept as breaks."""
        words, n = self.words, len(self.words)
        i = rng.randrange(n)
        out: list[list[tuple[str, ...]]] = [[]]
        if n_units <= 0:
            return []
        if indices is not None:
            indices.append(words[i][0])
        prev, got, first = words[i][0], 0, True
        while got < n_units:
            li, w = words[i]
            if not first and (li != prev or i == 0):
                out.append([])
                if indices is not None:
                    indices.append(li)
            prev, first = li, False
            take = w[: n_units - got]
            out[-1].append(take)
            got += len(take)
            i = (i + 1) % n
        return [l for l in out if l]

    def replicate(self, n_tokens: int, n_chunks: int, rng: random.Random, *, indices: list[int] | None = None) -> list[list[tuple[str, ...]]]:
        sizes = [n_tokens // n_chunks + (k < n_tokens % n_chunks) for k in range(n_chunks)]
        lines: list[list[tuple[str, ...]]] = []
        for s in sizes:
            lines.extend(self.window(s, rng, indices=indices))
        return lines


# ------------------------------------------------------------------------------------------
# jobs (one text x condition each; run in parallel)
# ------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Job:
    kind: str  # "tablets" | "ref"
    name: str  # transcription, or language / genre code
    condition: str  # tablets: unmasked | calendar_masked | no_C | loo_<T>; refs: syllable | word
    n_boot: int
    distort: bool
    seed: int
    # H4b variants of the genre texts (corpus/genre.py). Not part of the key: every variant uses the
    # same random stream, so texts without a variant give identical replicates.
    blank_breaks: bool = False
    fix_cleaning: bool = False

    @property
    def key(self) -> str:
        return f"{self.kind}/{self.name}/{self.condition}"


def tablet_corpus(version: str, condition: str) -> Corpus:
    if condition == "unmasked":
        return load_corpus(version)
    if condition == "calendar_masked":
        return mask_lines(load_corpus(version), CALENDAR)
    if condition == "no_C":
        return load_corpus(version, [t for t in DEFAULT_SUBSET if t != "C"])
    if condition.startswith("loo_"):
        out = condition[4:]
        return load_corpus(version, [t for t in DEFAULT_SUBSET if t != out])
    raise ValueError(condition)


@lru_cache(maxsize=None)
def job_corpus(job: Job) -> Corpus:
    if job.kind == "tablets":
        return tablet_corpus(job.name, job.condition)
    if job.name in GENRES:
        c = load_genre(job.name, blank_breaks=job.blank_breaks, fix_cleaning=job.fix_cleaning)
    else:
        c = load_language(job.name)
    return word_level(c) if job.condition == "word" else c


def run_job(job: Job, n_tokens: int, n_chunks: int) -> dict:
    corpus = job_corpus(job)
    sampler = Sampler(corpus)
    rng = random.Random(f"repetition:{job.seed}:{job.key}")
    real = {k: [] for k in KEYS}
    shuf = {k: [] for k in KEYS}
    dist = {k: [] for k in KEYS} if job.distort else None
    # K2 changes only the selected lines within each draw. Never refill a removed
    # line from a different part of the corpus. Preserve zero-exposure pairs.
    match = job.kind == "tablets" and job.condition == "unmasked"
    if match:
        removed = {i for i, lid in enumerate(corpus.meta["line_ids"]) if lid in CALENDAR}
        matched = {k: [] for k in PRIMARY}
        matched_null = {k: [] for k in PRIMARY}
        exposure = []
    for _ in range(job.n_boot):
        indices = [] if match else None
        lines = sampler.replicate(n_tokens, n_chunks, rng, indices=indices)
        units = unit_lines(lines)
        shuffled = shuffle_within_lines(units, rng)
        if match:
            keep = [i for i, li in enumerate(indices) if li not in removed]
            exposure.append(len(keep) != len(indices))
            for target, source in ((matched, units), (matched_null, shuffled)):
                stats = rep_stats([source[i] for i in keep])
                for k in PRIMARY:
                    target[k].append(stats[k])
        for store, stats in ((real, rep_stats(units)), (shuf, rep_stats(shuffled))):
            for k in KEYS:
                store[k].append(stats[k])
        if dist is not None:
            ciph = encipher(Corpus("r", corpus.group, lines), rng, Distortion.sample(rng))
            stats = rep_stats(ciph.corpus.unit_lines())
            for k in KEYS:
                dist[k].append(stats[k])
    # validation: a plain substitution cipher must leave every measure unchanged
    units = unit_lines(sampler.replicate(n_tokens, n_chunks, rng))
    plain, ciph = rep_stats(units), rep_stats(relabel(units, rng))
    invariant = all((math.isnan(plain[k]) and math.isnan(ciph[k])) or
                    math.isclose(plain[k], ciph[k], rel_tol=1e-9) for k in KEYS)
    units_all = [u for l in corpus.unit_lines() for u in l if u != GAP]
    paired_data = {"matched": matched, "matched_null": matched_null, "exposure": exposure} if match else {}
    return {**paired_data, "key": job.key, "real": real, "shuffled": shuf, "distorted": dist,
            "n_tokens_text": len(units_all), "n_types_text": len(set(units_all)),
            "n_lines_text": len(corpus.lines), "substitution_invariant": invariant}


# ------------------------------------------------------------------------------------------
# summaries and decision rules
# ------------------------------------------------------------------------------------------

def _clean(a) -> np.ndarray:
    a = np.asarray(a, dtype=float)
    return a[np.isfinite(a)]


def interval(a) -> dict:
    a = _clean(a)
    if a.size == 0:
        return {"median": None, "lo": None, "hi": None, "n": 0}
    return {"median": float(np.median(a)), "lo": float(np.percentile(a, 2.5)),
            "hi": float(np.percentile(a, 97.5)), "n": int(a.size)}


def paired(a, b, op: str) -> dict:
    """Ratio or difference of two aligned replicate series, pairwise, with 95% interval and
    P(a >= b)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = min(a.size, b.size)
    a, b = a[:m], b[:m]
    ok = np.isfinite(a) & np.isfinite(b) & ((b != 0) if op == "ratio" else True)
    v = a[ok] / b[ok] if op == "ratio" else a[ok] - b[ok]
    out = interval(v)
    out["p_ge"] = float(np.mean(a[ok] >= b[ok])) if ok.any() else None
    return out


def summarise(raw: dict[str, dict]) -> dict[str, dict]:
    out = {}
    for key, r in raw.items():
        s = {"n_tokens_text": r["n_tokens_text"], "n_types_text": r["n_types_text"],
             "n_lines_text": r["n_lines_text"], "substitution_invariant": r["substitution_invariant"]}
        for k in KEYS:
            s[k] = interval(r["real"][k])
            s[f"{k}_shuffled"] = interval(r["shuffled"][k])
        for k in PRIMARY:
            s[f"{k}_adjacency_ratio"] = paired(r["real"][k], r["shuffled"][k], "ratio")
            if r["distorted"] is not None:
                s[f"{k}_distorted"] = interval(r["distorted"][k])
        out[key] = s
    return out


def _overlaps(a: dict, b: dict) -> bool:
    return a["lo"] <= b["hi"] and b["lo"] <= a["hi"]


def decide(raw: dict[str, dict], summ: dict[str, dict], version: str) -> dict:
    """Apply the documented decision rules (H4 file) to one transcription."""
    t_key = f"tablets/{version}/unmasked"
    m_key = f"tablets/{version}/calendar_masked"
    tab = raw[t_key]["real"]
    syl_refs = [f"ref/{c}/syllable" for c in GENRE_REFS + UDHR_REFS]
    d: dict = {}

    # K1: kill (a) if the upper bound of R_SA (and, reported alongside, R_C) is below 0.5
    r_sa = paired(raw["ref/quz_ritual/syllable"]["real"]["rep2_excess"], tab["rep2_excess"], "ratio")
    r_c = paired(raw["ref/fin_chant/syllable"]["real"]["rep2_excess"], tab["rep2_excess"], "ratio")
    d["K1"] = {"R_SA_rep2": r_sa, "R_C_rep2": r_c,
               "genre_rejected_by_SA": r_sa["hi"] < 0.5,
               "genre_rejected_by_control": r_c["hi"] < 0.5}

    # S1: (a) sufficient if a non-Polynesian genre text's R interval reaches 1 for both measures
    s1 = {}
    for g in NON_POLYNESIAN_GENRE:
        s1[g] = {k: paired(raw[f"ref/{g}/syllable"]["real"][k], tab[k], "ratio") for k in PRIMARY}
    d["S1"] = {"ratios": s1, "genre_sufficient": any(
        all(s1[g][k]["hi"] >= 1 for k in PRIMARY) for g in NON_POLYNESIAN_GENRE)}

    # G1: within-language genre effect
    g1 = {}
    for genre, udhr in PAIRS.items():
        g1[genre] = {k: paired(raw[f"ref/{genre}/syllable"]["real"][k],
                               raw[f"ref/{udhr}/syllable"]["real"][k], "diff") for k in PRIMARY}
    d["G1"] = {"delta": g1, "n_positive": {k: sum(g1[g][k]["lo"] > 0 for g in g1) for k in PRIMARY}}
    d["G1"]["genre_raises_repetition"] = {k: d["G1"]["n_positive"][k] >= 3 for k in PRIMARY}

    # K2: calendar
    k2 = {}
    for k in PRIMARY:
        top = max(syl_refs, key=lambda r: summ[r][k]["hi"])
        draws = raw[t_key]
        exposed = np.asarray(draws["exposure"], dtype=bool)
        delta = np.subtract(tab[k], draws["matched"][k])
        null = np.subtract(draws["shuffled"][k], draws["matched_null"][k])
        # Unexposed draws are structural zeros. Keep them in the population
        # summary, never as evidence against a change in the passage itself.
        k2[k] = {
            "drop": interval(delta), "shuffled_drop": interval(null),
            "exposed": int(exposed.sum()),
            "exposed_drop": interval(delta[exposed]),
            "exposed_shuffled_drop": interval(null[exposed]),
            "exposed_net_drop": interval((delta - null)[exposed]),
            "most_repetitive_ref": top.split("/")[1],
            "masked_reference_overlap": _overlaps(summ[m_key][k], summ[top][k]),
        }
    d["K2"] = k2

    # K3: atypicality persists after masking
    k3 = {}
    for k in PRIMARY:
        ref_max = max(summ[r][k]["hi"] for r in syl_refs)
        k3[k] = {"masked_lo": summ[m_key][k]["lo"], "max_ref_hi": ref_max,
                 "persists": summ[m_key][k]["lo"] > ref_max}
    d["K3"] = {**k3, "persists_any": any(k3[k]["persists"] for k in PRIMARY)}

    # K4: run-length signature
    lr = summ[t_key]["long_run_share"]
    lr_refs = [summ[r]["long_run_share"]["hi"] for r in syl_refs if summ[r]["long_run_share"]["n"]]
    d["K4"] = {"tablets": lr, "max_ref_hi": max(lr_refs),
               "count_like": lr["lo"] is not None and lr["lo"] > max(lr_refs)}

    # K5: word-level genre texts vs the tablets' glyph-level values
    k5 = {}
    for k in PRIMARY:
        k5[k] = {g: _overlaps(summ[f"ref/{g}/word"][k], summ[t_key][k]) or
                 summ[f"ref/{g}/word"][k]["lo"] > summ[t_key][k]["hi"] for g in GENRE_REFS}
    d["K5"] = {**k5, "compatible_any": any(all(k5[k][g] for k in PRIMARY) for g in GENRE_REFS)}

    # K6: sequence vs composition
    d["K6"] = {k: {"adjacency_ratio": summ[t_key][f"{k}_adjacency_ratio"],
                   "sequential": summ[t_key][f"{k}_adjacency_ratio"]["lo"] > 1} for k in PRIMARY}

    # rule 4: does the negative-control chant do as well as the Polynesian chants?
    best_pol = max(("rap", "mri_chant", "haw_chant"), key=lambda g: summ[f"ref/{g}/syllable"]["rep2_excess"]["median"])
    d["rule4"] = {"best_polynesian_genre": best_pol,
                  "kalevala_vs_best_polynesian_rep2": paired(
                      raw["ref/fin_chant/syllable"]["real"]["rep2_excess"],
                      raw[f"ref/{best_pol}/syllable"]["real"]["rep2_excess"], "ratio")}
    return d


# ------------------------------------------------------------------------------------------
# experiment
# ------------------------------------------------------------------------------------------

def make_jobs(seed: int, n_boot: int, n_boot_loo: int) -> list[Job]:
    jobs = [Job("tablets", v, c, n_boot, False, seed) for v in VERSIONS for c in CONDITIONS]
    jobs += [Job("tablets", v, f"loo_{t}", n_boot_loo, False, seed) for v in VERSIONS for t in DEFAULT_SUBSET]
    jobs += [Job("ref", c, "syllable", n_boot, c in GENRE_REFS, seed) for c in GENRE_REFS + UDHR_REFS]
    jobs += [Job("ref", c, "word", n_boot, False, seed) for c in GENRE_REFS + UDHR_REFS]
    return jobs


def run_repetition(seed: int = 0, n_tokens: int = 1500, n_chunks: int = 6, n_boot: int = 1000,
                   n_boot_loo: int = 300, quick: bool = False) -> str:
    if quick:
        n_boot, n_boot_loo = 60, 30
    cfg = dict(seed=seed, n_tokens=n_tokens, n_chunks=n_chunks, n_boot=n_boot,
               n_boot_loo=n_boot_loo, quick=quick, calendar=list(CALENDAR),
               k2_sampling="same_windows_exposure_v2",
               tablets=DEFAULT_SUBSET, genre_refs=list(GENRE_REFS), udhr_refs=list(UDHR_REFS))
    run = new_run("repetition", cfg)
    jobs = make_jobs(seed, n_boot, n_boot_loo)
    results = pmap(partial(run_job, n_tokens=n_tokens, n_chunks=n_chunks), jobs)
    raw = {r["key"]: r for r in results}
    summ = summarise(raw)
    decisions = {v: decide(raw, summ, v) for v in VERSIONS}
    out = {"config": cfg, "keys": list(KEYS), "summary": summ, "decisions": decisions,
           "ratios": ratio_table(raw), "texts": _text_info()}
    save(run, "repetition.json", _jsonable(out))
    fields = ("real", "shuffled", "distorted", "matched", "matched_null", "exposure")
    save(run, "replicates.json", _jsonable({
        k: {f: r[f] for f in fields if f in r} for k, r in raw.items()
    }))
    save(run, "report.md", report(out))
    mark_latest(run, "repetition")
    return str(run)


def ratio_table(raw: dict[str, dict]) -> dict[str, dict]:
    """R = reference / tablets for every syllable-level reference, transcription, tablet
    condition and primary measure. Keys: ``"<ref>|<version>|<condition>|<measure>"``."""
    out = {}
    for c in GENRE_REFS + UDHR_REFS:
        for v in VERSIONS:
            for cond in CONDITIONS:
                for k in PRIMARY:
                    out[f"{c}|{v}|{cond}|{k}"] = paired(raw[f"ref/{c}/syllable"]["real"][k],
                                                        raw[f"tablets/{v}/{cond}"]["real"][k], "ratio")
    return out


def _text_info() -> dict:
    info = {c: {"group": LANGUAGES[c].group, "name": LANGUAGES[c].name,
                "genre": "chant" if c == "rap" else "UDHR"} for c in LANGUAGES}
    for c, g in GENRES.items():
        info[c] = {"group": LANGUAGES[g.base].group, "name": g.name, "genre": g.genre}
    return info


def _jsonable(o):
    if isinstance(o, float):
        return o if math.isfinite(o) else None
    if isinstance(o, dict):
        return {k: _jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_jsonable(v) for v in o]
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, (np.floating, np.integer)):
        return _jsonable(o.item())
    return o


# ------------------------------------------------------------------------------------------
# report
# ------------------------------------------------------------------------------------------

def _f(iv: dict, digits: int = 2) -> str:
    if not iv or iv.get("median") is None:
        return "–"
    return f"{iv['median']:.{digits}f} [{iv['lo']:.{digits}f}–{iv['hi']:.{digits}f}]"


def _yn(b: bool) -> str:
    return "**yes**" if b else "no"


def _benchmark_line() -> str:
    b = latest("benchmark")
    if not b or not (b / "structural.json").exists():
        return "> No validated Test A benchmark found (`rongolab benchmark`)."
    s = json.loads((b / "structural.json").read_text())["summary"]["distorted"]
    lolo = s["group_ok_lolo"]
    return (f"> Context (rule 3): the repetition features are part of Test A, validated in "
            f"`{b.name}` (distorted scripts, group identified with own language removed "
            f"{lolo['mean']:.2f} [{lolo['ci95'][0]:.2f}, {lolo['ci95'][1]:.2f}], chance 0.33). "
            "This experiment measures, it does not classify; its own checks are the synthetic "
            "tests in `tests/test_repetition.py` and the substitution-invariance check below.")


def report(out: dict) -> str:
    cfg, summ, dec, info = out["config"], out["summary"], out["decisions"], out["texts"]
    md = ["# H4: excess repetition, genre or writing system?", "", _benchmark_line(), "",
          f"Seed {cfg['seed']}. Each value is the median and 95% interval over {cfg['n_boot']} "
          f"pseudo-texts of {cfg['n_tokens']} tokens ({cfg['n_chunks']} random contiguous windows). "
          "Tablets: glyph tokens of the default subset (A B C D E G N P R S); languages: syllables. "
          "Design and deviations: `research/hypotheses/H4-excess-repetition.md`.", "",
          "`rep1_excess` / `rep2_excess`: P(sign repeated at distance 1 / 2) over the chance that "
          "two random tokens are identical (1 = chance). `long_run_share`: share of identical "
          "neighbours inside runs of 3+ signs. `adjacency`: the value over its value after "
          "shuffling each line (1 = the order adds nothing).", ""]

    md += ["## 1. The tablets", "",
           "| Transcription | Condition | rep1_excess | rep2_excess | long_run_share | adjacency (rep1) | adjacency (rep2) |",
           "|---|---|---|---|---|---|---|"]
    for v in VERSIONS:
        for c in CONDITIONS:
            s = summ[f"tablets/{v}/{c}"]
            md.append(f"| {v} | {c} | {_f(s['rep1_excess'])} | {_f(s['rep2_excess'])} | "
                      f"{_f(s['long_run_share'])} | {_f(s['rep1_excess_adjacency_ratio'])} | "
                      f"{_f(s['rep2_excess_adjacency_ratio'])} |")
    md += ["", "Leave one tablet out (median `rep1_excess` / `rep2_excess`):", "",
           "| Transcription | " + " | ".join(f"−{t}" for t in DEFAULT_SUBSET) + " |",
           "|---" * (len(DEFAULT_SUBSET) + 1) + "|"]
    for v in VERSIONS:
        cells = [f"{summ[f'tablets/{v}/loo_{t}']['rep1_excess']['median']:.2f} / "
                 f"{summ[f'tablets/{v}/loo_{t}']['rep2_excess']['median']:.2f}" for t in DEFAULT_SUBSET]
        md.append(f"| {v} | " + " | ".join(cells) + " |")

    md += ["", "## 2. Reference texts (syllables)", "",
           "| Text | Group | Genre | Syllables | rep1_excess | rep2_excess | long_run_share | adjacency (rep2) |",
           "|---|---|---|---|---|---|---|---|"]
    for c in GENRE_REFS + UDHR_REFS:
        s = summ[f"ref/{c}/syllable"]
        md.append(f"| {c} | {GROUP_LABEL[info[c]['group']]} | {info[c]['genre']} | {s['n_tokens_text']:,} | "
                  f"{_f(s['rep1_excess'])} | {_f(s['rep2_excess'])} | {_f(s['long_run_share'])} | "
                  f"{_f(s['rep2_excess_adjacency_ratio'])} |")

    md += ["", "## 3. Genre effect within a language (genre − UDHR)", "",
           "| Genre text | UDHR | Δ rep1_excess | Δ rep2_excess |", "|---|---|---|---|"]
    g1 = dec[next(iter(VERSIONS))]["G1"]  # G1 does not involve the tablets
    for g, u in PAIRS.items():
        md.append(f"| {g} | {u} | {_f(g1['delta'][g]['rep1_excess'])} | {_f(g1['delta'][g]['rep2_excess'])} |")

    md += ["", "## 4. How close do the genre texts come? Ratio R = reference / unmasked tablets", "",
           "| Text | " + " | ".join(f"{v} rep1 | {v} rep2" for v in VERSIONS) + " |",
           "|---" * (2 * len(VERSIONS) + 1) + "|"]
    for c in GENRE_REFS:
        cells = []
        for v in VERSIONS:
            for k in PRIMARY:
                cells.append(_f(out["ratios"][f"{c}|{v}|unmasked|{k}"]))
        md.append(f"| {c} | " + " | ".join(cells) + " |")
    md += ["", "(R is computed from independent replicate pairs; 1 = the reference repeats as much "
           "as the tablets.)"]

    md += ["", "## 5. Script conventions and the glyph = word reading", "",
           "Genre texts written in fake scripts drawn from the benchmark's distortion prior "
           "(logograms, ligatures, allographs, damage), and the same texts with whole words as "
           "units:", "",
           "| Text | rep1_excess distorted | rep2_excess distorted | rep1_excess words | rep2_excess words |",
           "|---|---|---|---|---|"]
    for c in GENRE_REFS:
        s, w = summ[f"ref/{c}/syllable"], summ[f"ref/{c}/word"]
        md.append(f"| {c} | {_f(s['rep1_excess_distorted'])} | {_f(s['rep2_excess_distorted'])} | "
                  f"{_f(w['rep1_excess'])} | {_f(w['rep2_excess'])} |")
    md += ["", "Word level, UDHR texts (median rep1_excess / rep2_excess): " + ", ".join(
        f"{c} {summ[f'ref/{c}/word']['rep1_excess']['median']:.2f}/"
        f"{summ[f'ref/{c}/word']['rep2_excess']['median']:.2f}" for c in UDHR_REFS) + "."]

    md += ["", "## 6. Decision rules and paired K2 sensitivity analysis", "",
           "K2 drops use the same windows before and after removing Ca6–Ca9 without refilling. "
           "Draws missing these lines count as zero change, so the median may be zero even if the "
           "passage matters. For draws touching the passage, the net drop subtracts the same "
           "draw's within-line shuffled drop. These are descriptive 95% ranges over resampled "
           "windows. Repeated draws of one passage cannot establish a calendar effect. "
           "Reference overlap uses a separate length-matched sample and cannot establish causation. "
           "Blank lines do not split the genre texts as originally proposed. The raw K5 decision "
           "varied across the original seeds. Treat both tests as exploratory.", ""]
    for v in VERSIONS:
        d = dec[v]
        md += [f"### {v}", "",
               f"* **K1** (kill genre): R_SA (Quechua liturgy, rep2) = {_f(d['K1']['R_SA_rep2'])}; "
               f"upper bound < 0.5 → genre rejected: {_yn(d['K1']['genre_rejected_by_SA'])}. "
               f"Kalevala R_C = {_f(d['K1']['R_C_rep2'])} → rejected: {_yn(d['K1']['genre_rejected_by_control'])}.",
               f"* **S1** (genre sufficient: a non-Polynesian genre text reaches R = 1 on both measures): "
               f"{_yn(d['S1']['genre_sufficient'])}.",
               f"* **G1** (genre raises repetition in ≥ 3 of 4 languages): rep1 "
               f"{_yn(d['G1']['genre_raises_repetition']['rep1_excess'])} "
               f"({d['G1']['n_positive']['rep1_excess']}/4), rep2 "
               f"{_yn(d['G1']['genre_raises_repetition']['rep2_excess'])} ({d['G1']['n_positive']['rep2_excess']}/4).",
               ]
        for k in PRIMARY:
            k2 = d["K2"][k]
            md.append(f"* **K2** {k}: paired drop {_f(k2['drop'])}, shuffled drop "
                      f"{_f(k2['shuffled_drop'])}, draws containing calendar lines "
                      f"{k2['exposed']}/{cfg['n_boot']}. Among those draws, drop "
                      f"{_f(k2['exposed_drop'])}, shuffled drop {_f(k2['exposed_shuffled_drop'])}, "
                      f"paired net drop {_f(k2['exposed_net_drop'])} "
                      f"(n={k2['exposed_net_drop']['n']}). Masked overlap with "
                      f"{k2['most_repetitive_ref']} ({_yn(k2['masked_reference_overlap'])}).")
        md.append(f"* **K3** (atypical after masking, above every reference): rep1 "
                  f"{_yn(d['K3']['rep1_excess']['persists'])} (masked lower {d['K3']['rep1_excess']['masked_lo']:.2f} vs "
                  f"max reference upper {d['K3']['rep1_excess']['max_ref_hi']:.2f}), rep2 "
                  f"{_yn(d['K3']['rep2_excess']['persists'])} (masked lower {d['K3']['rep2_excess']['masked_lo']:.2f} vs "
                  f"{d['K3']['rep2_excess']['max_ref_hi']:.2f}).")
        md.append(f"* **K4** (count/list-like runs): tablets {_f(d['K4']['tablets'])} vs max reference "
                  f"upper {d['K4']['max_ref_hi']:.2f} → {_yn(d['K4']['count_like'])}.")
        md.append(f"* **K5** (a word-level genre text reaches the tablets on both measures): "
                  f"{_yn(d['K5']['compatible_any'])}.")
        md.append(f"* **K6** (the excess is sequential, adjacency lower bound > 1): rep1 "
                  f"{_yn(d['K6']['rep1_excess']['sequential'])}, rep2 {_yn(d['K6']['rep2_excess']['sequential'])}.")
        r4 = d["rule4"]
        md.append(f"* **Rule 4**: Kalevala / best Polynesian chant ({r4['best_polynesian_genre']}), rep2: "
                  f"{_f(r4['kalevala_vs_best_polynesian_rep2'])}.")
        md.append("")

    md += ["## 7. Where the excess comes from (descriptive, not a decision rule)", "",
           "`rep1_excess` = P(AA) / chance. The table splits it into the plain repeat probability "
           "P(AA) and the excess left after shuffling each line, which keeps which signs share a "
           "line and destroys their order: a shuffled excess above 1 means lines differ in which "
           "signs they use (clustering), not that signs follow themselves.", "",
           "| Text | P(rep1) | P(rep2) | rep1_excess, lines shuffled | rep2_excess, lines shuffled |",
           "|---|---|---|---|---|"]
    rows = [(f"tablets {v}", f"tablets/{v}/unmasked") for v in VERSIONS]
    rows += [(c, f"ref/{c}/syllable") for c in GENRE_REFS + UDHR_REFS]
    for label, key in rows:
        s = summ[key]
        md.append(f"| {label} | {_f(s['rep1'], 3)} | {_f(s['rep2'], 3)} | "
                  f"{_f(s['rep1_excess_shuffled'])} | {_f(s['rep2_excess_shuffled'])} |")
    md.append("")

    ok = all(s["substitution_invariant"] for s in summ.values())
    md += ["## 8. Checks", "",
           f"* Plain substitution cipher leaves every measure unchanged, for every text: {_yn(ok)}.",
           "* Text sizes (tokens excluding gaps / types): " + ", ".join(
               f"{k.split('/', 1)[1]} {s['n_tokens_text']:,}/{s['n_types_text']:,}"
               for k, s in summ.items() if k.startswith("tablets/") and "loo_" not in k) + ".", ""]
    return "\n".join(md)
