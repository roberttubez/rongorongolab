"""H4b: re-run H4 with the registered blank-line boundaries and with the Quechua cleaning fixed.

Codex's review of H4 found that the genre texts were not split at blank lines, as registered, and
that the Quechua liturgy had cleaning slips. This experiment repeats H4 in four arms (``ARMS``) with
the same seeds, and applies the rules fixed in research/hypotheses/H4b-boundary-sensitivity.md.
Only the genre texts differ between arms. The original arm must reproduce the stored H4 replicates
exactly, otherwise no verdict is given.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import replace
from functools import partial

from ..corpus.genre import GENRES, load_genre
from ..corpus.rongorongo import VERSIONS
from ..paths import RESULTS, ROOT
from ..results import mark_latest, new_run, save
from .common import pmap
from .repetition import (GENRE_REFS, PRIMARY, UDHR_REFS, Job, _benchmark_line, _f, _jsonable, _overlaps,
                         _yn, decide, interval, make_jobs, paired, run_job, summarise)

DESIGN = ROOT / "research" / "hypotheses" / "H4b-boundary-sensitivity.md"
ARMS = {  # arm -> variant of the genre texts
    "original": {"blank_breaks": False, "fix_cleaning": False},
    "blank": {"blank_breaks": True, "fix_cleaning": False},
    "cleaning": {"blank_breaks": False, "fix_cleaning": True},
    "both": {"blank_breaks": True, "fix_cleaning": True},
}
PRIMARY_ARM = "both"
CUT = 0.5  # K1
REFS = GENRE_REFS + UDHR_REFS
SERIES = ("real", "shuffled", "distorted")


# ------------------------------------------------------------------------------------------
# rules (H4b)
# ------------------------------------------------------------------------------------------

def _majority(flags: list[bool]) -> bool:
    """At least 2 of 3 seeds (more than half in general)."""
    return 2 * sum(flags) > len(flags)


def flags(x, path: str = "") -> dict[str, bool]:
    """Every yes/no result in a nested decision dict, by path."""
    if isinstance(x, bool):
        return {path: x}
    out: dict[str, bool] = {}
    if isinstance(x, dict):
        for k, v in x.items():
            out.update(flags(v, f"{path}/{k}" if path else k))
    return out


def changed_flags(base: list[dict], arm: list[dict]) -> dict:
    """B3: compare the yes/no results of an arm with the original arm, seed by seed."""
    a, b = [flags(d) for d in base], [flags(d) for d in arm]
    out: dict = {"compared": len(a[0]), "changed": {}, "seed_dependent": {}}
    for k in a[0]:
        old, new = [f[k] for f in a], [f[k] for f in b]
        diff = [x != y for x, y in zip(old, new, strict=True)]
        if any(diff):
            out["changed" if _majority(diff) else "seed_dependent"][k] = {"from": old, "to": new}
    return out


def k1_verdicts(base: list[dict], arm: list[dict], field: str) -> dict:
    """B1 (field R_SA_rep2) and B2 (R_C_rep2): is H4's K1 verdict withdrawn in this arm?"""
    out = {}
    for v in VERSIONS:
        old = _majority([d[v]["K1"][field]["hi"] < CUT for d in base])
        bounds = [d[v]["K1"][field]["hi"] for d in arm]
        out[v] = {"original_rejected": old, "upper_bounds": bounds,
                  "withdrawn": _majority([(hi < CUT) != old for hi in bounds])}
    return out


def shuffle_claim(summs: list[dict]) -> dict:
    """B5: do the tablets keep more AA excess after a line shuffle than every reference text?"""
    k = "rep1_excess_shuffled"
    out = {}
    for v in VERSIONS:
        per_seed, tops, his, los = [], [], [], []
        for s in summs:
            refs = {key.split("/")[1]: r[k]["hi"] for key, r in s.items()
                    if key.startswith("ref/") and key.endswith("/syllable")}
            top = max(refs, key=refs.get)
            lo = s[f"tablets/{v}/unmasked"][k]["lo"]
            per_seed.append(lo > refs[top])
            tops.append(top)
            his.append(refs[top])
            los.append(lo)
        out[v] = {"stands": _majority(per_seed), "per_seed": per_seed, "tablets_lo": los,
                  "top_ref": tops, "top_ref_hi": his}
    return out


def original_k2(raw: dict[str, dict], summ: dict[str, dict], version: str) -> dict:
    """H4's calendar rule (K2) as registered, on independent draws with and without the calendar.
    ``decide`` has since replaced it with a paired comparison that gives no yes/no answer. The H4b
    design applies H4's rules unchanged, so the original is kept here."""
    tab, masked = (f"tablets/{version}/{c}" for c in ("unmasked", "calendar_masked"))
    out = {}
    for k in PRIMARY:
        top = max((f"ref/{c}/syllable" for c in REFS), key=lambda r: summ[r][k]["hi"])
        drop = paired(raw[tab]["real"][k], raw[masked]["real"][k], "diff")
        out[k] = {"drop": drop, "most_repetitive_ref": top.split("/")[1],
                  "calendar_contributes": drop["lo"] > 0 or drop["hi"] < 0,
                  "calendar_explains": _overlaps(summ[masked][k], summ[top][k])}
    return out


def h4_decisions(raw: dict[str, dict], summ: dict[str, dict]) -> dict:
    """H4's registered decisions for every transcription."""
    return with_rule4_flag({v: {**decide(raw, summ, v), "K2": original_k2(raw, summ, v)}
                            for v in VERSIONS})


def with_rule4_flag(d: dict) -> dict:
    """H4 reports rule 4 as an interval; its yes/no form is whether the interval includes 1."""
    for v in d.values():
        r = v["rule4"]["kalevala_vs_best_polynesian_rep2"]
        v["rule4"]["control_does_as_well"] = r["lo"] <= 1 <= r["hi"]
    return d


# ------------------------------------------------------------------------------------------
# replay of the stored H4 runs
# ------------------------------------------------------------------------------------------

def stored_run(cfg: dict):
    """The stored H4 run with this seed and the same settings, if there is one."""
    for run in sorted(RESULTS.glob("*-repetition")):
        c = json.loads((run / "provenance.json").read_text())["config"]
        if all(c.get(k) == cfg[k] for k in ("seed", "n_tokens", "n_chunks", "n_boot")):
            return run
    return None


def replay_differences(raw: dict[str, dict], stored: dict[str, dict]) -> list[str]:
    """Texts whose replicates are not exactly the stored ones."""
    return [key for key, r in raw.items()
            if key not in stored or any(_jsonable(r[s]) != stored[key][s] for s in SERIES)]


# ------------------------------------------------------------------------------------------
# experiment
# ------------------------------------------------------------------------------------------

def variant_jobs(jobs: list[Job], arm: str) -> list[Job]:
    """The jobs whose text really differs from the original in this arm."""
    v = ARMS[arm]
    return [replace(j, **v) for j in jobs if j.kind == "ref" and j.name in GENRES
            and (v["blank_breaks"] or j.name == "quz_ritual")]


def text_table() -> dict:
    out = {}
    for code in GENRES:
        for arm, v in ARMS.items():
            c = load_genre(code, **v)
            sizes = sorted(sum(len(w) for w in l) for l in c.lines)
            out[f"{code}|{arm}"] = {"lines": len(sizes), "syllables": sum(sizes),
                                    "words": sum(len(l) for l in c.lines),
                                    "median_line": sizes[len(sizes) // 2]}
    return out


def run_boundary(seeds: tuple[int, ...] = (0, 1, 2), n_tokens: int = 1500, n_chunks: int = 6,
                 n_boot: int = 1000, quick: bool = False) -> str:
    if quick:
        n_boot = 60
    cfg = dict(seeds=list(seeds), n_tokens=n_tokens, n_chunks=n_chunks, n_boot=n_boot, quick=quick,
               arms=ARMS, primary_arm=PRIMARY_ARM,
               design=str(DESIGN.relative_to(ROOT)),
               design_sha256=hashlib.sha256(DESIGN.read_bytes()).hexdigest())
    run = new_run("repetition-boundary", cfg)
    job = partial(run_job, n_tokens=n_tokens, n_chunks=n_chunks)
    summ: dict[str, list] = {a: [] for a in ARMS}
    dec: dict[str, list] = {a: [] for a in ARMS}
    replay, changed = [], {}
    for seed in seeds:
        jobs = [j for j in make_jobs(seed, n_boot, 1) if not j.condition.startswith("loo_")]
        todo = [("original", j) for j in jobs]
        todo += [(a, j) for a in ARMS if a != "original" for j in variant_jobs(jobs, a)]
        results = pmap(job, [j for _, j in todo])
        raws: dict[str, dict] = {a: {} for a in ARMS}
        for (arm, _), r in zip(todo, results, strict=True):
            raws[arm][r["key"]] = r
        base = raws["original"]
        src = stored_run({"seed": seed, "n_tokens": n_tokens, "n_chunks": n_chunks, "n_boot": n_boot})
        diffs = None if src is None else replay_differences(
            base, json.loads((src / "replicates.json").read_text()))
        replay.append({"seed": seed, "stored_run": src.name if src else None,
                       "texts": len(base), "different": diffs})
        for arm in ARMS:
            raw = {**base, **raws[arm]}
            s = summarise(raw)
            summ[arm].append(s)
            dec[arm].append(h4_decisions(raw, s))
            if arm != "original":
                changed[f"{seed}|{arm}"] = {k: {x: r[x] for x in SERIES} for k, r in raws[arm].items()}

    valid = not any(r["different"] for r in replay)
    out = {"config": cfg, "replay": replay, "valid": valid, "texts": text_table(),
           "verdicts": {arm: {"B1": k1_verdicts(dec["original"], dec[arm], "R_SA_rep2"),
                              "B2": k1_verdicts(dec["original"], dec[arm], "R_C_rep2"),
                              "B3": changed_flags(dec["original"], dec[arm])}
                        for arm in ARMS if arm != "original"},
           "B5": {arm: shuffle_claim(summ[arm]) for arm in ("original", PRIMARY_ARM)},
           "decisions": dec,
           "summary": {arm: [{k: s[k] for k in s if arm == "original" or k.split("/")[1] in GENRES}
                             for s in summ[arm]] for arm in ARMS}}
    out["robust"] = is_robust(out["verdicts"][PRIMARY_ARM]) if valid else None
    save(run, "boundary.json", _jsonable(out))
    # compact: only the replicates that differ from the H4 runs
    (run / "replicates-changed.json").write_text(json.dumps(_jsonable(changed), separators=(",", ":")))
    save(run, "report.md", report(out))
    mark_latest(run, "repetition-boundary")
    return str(run)


def is_robust(verdict: dict) -> bool:
    return not (any(x["withdrawn"] for b in ("B1", "B2") for x in verdict[b].values())
                or verdict["B3"]["changed"])


# ------------------------------------------------------------------------------------------
# post hoc: is the K5 change in raw caused by the blank lines or by sampling noise?
# ------------------------------------------------------------------------------------------

def k5_margin(tablets: list[dict], refs: list[dict]) -> dict:
    """Does a word-level text reach the tablets on both measures (K5), seed by seed and with all
    replicates pooled? Arguments: one dict of replicate series per seed."""
    def compare(tab: dict, ref: dict) -> dict:
        return {k: {"ref_hi": interval(ref[k])["hi"], "tablets_lo": interval(tab[k])["lo"]} for k in PRIMARY}

    def reaches(c: dict) -> bool:
        return all(x["ref_hi"] >= x["tablets_lo"] for x in c.values())

    def pool(rows: list[dict]) -> dict:
        return {k: [x for r in rows for x in r[k]] for k in PRIMARY}

    per_seed = [reaches(compare(t, r)) for t, r in zip(tablets, refs, strict=True)]
    pooled = compare(pool(tablets), pool(refs))
    return {"per_seed": per_seed, "share": sum(per_seed) / len(per_seed), "pooled": pooled,
            "pooled_yes": reaches(pooled)}


def run_k5_margin(seeds: tuple[int, ...], n_tokens: int = 1500, n_chunks: int = 6, n_boot: int = 1000) -> str:
    cfg = dict(seeds=list(seeds), n_tokens=n_tokens, n_chunks=n_chunks, n_boot=n_boot,
               post_hoc=True, transcription="raw", text="fin_chant", unit="word")
    run = new_run("k5-margin", cfg)
    kinds = {"tablets": lambda s: Job("tablets", "raw", "unmasked", n_boot, False, s),
             "original": lambda s: Job("ref", "fin_chant", "word", n_boot, False, s),
             "blank": lambda s: Job("ref", "fin_chant", "word", n_boot, False, s, blank_breaks=True)}
    todo = [(name, make(s)) for name, make in kinds.items() for s in seeds]
    series: dict[str, list] = {name: [] for name in kinds}
    for (name, _), r in zip(todo, pmap(partial(run_job, n_tokens=n_tokens, n_chunks=n_chunks),
                                       [j for _, j in todo]), strict=True):
        series[name].append(r["real"])
    out = {arm: k5_margin(series["tablets"], series[arm]) for arm in ("original", "blank")}
    save(run, "k5_margin.json", _jsonable({"config": cfg, **out}))
    md = ["# H4b, post hoc: K5 in raw with more seeds", "", _benchmark_line(), "",
          "**Not pre-registered.** Added after K5 in raw changed in `repetition-boundary`. Question: do the blank "
          "lines cause that change, or does K5 sit so close to its line that the seed decides?", "",
          f"{len(seeds)} new seeds ({min(seeds)}–{max(seeds)}), {n_boot} pseudo-texts each. K5 in raw: does the "
          "Kalevala, with whole words as units, reach the tablets on both measures?", "",
          "| Kalevala lines | Seeds with yes | Pooled rep1: Kalevala upper / tablets lower | "
          "Pooled rep2: Kalevala upper / tablets lower | Pooled answer |", "|---|---|---|---|---|"]
    for arm, x in out.items():
        cells = [f"{x['pooled'][k]['ref_hi']:.3f} / {x['pooled'][k]['tablets_lo']:.3f}" for k in PRIMARY]
        md.append(f"| {arm} | {sum(x['per_seed'])} of {len(seeds)} | " + " | ".join(cells) + f" | {_yn(x['pooled_yes'])} |")
    save(run, "report.md", "\n".join(md) + "\n")
    return str(run)


# ------------------------------------------------------------------------------------------
# report
# ------------------------------------------------------------------------------------------

def _seq(x: list[bool]) -> str:
    return ", ".join("yes" if b else "no" for b in x)


def report(out: dict) -> str:
    cfg, seeds = out["config"], out["config"]["seeds"]
    md = ["# H4b: H4 with the registered blank-line boundaries and fixed Quechua cleaning", "",
          _benchmark_line(), "",
          f"Seeds {', '.join(map(str, seeds))}. Median and 95% interval over {cfg['n_boot']} pseudo-texts of "
          f"{cfg['n_tokens']} tokens, as in H4. Rules: `{cfg['design']}` "
          f"(SHA-256 `{cfg['design_sha256'][:16]}…`).", "",
          "Arms: `original` = the texts H4 used; `blank` = blank lines end a line; `cleaning` = Quechua "
          "cleaning fixed; `both` = the primary arm.", ""]
    if out["valid"]:
        md += ["**H4 is robust to the two flaws (no decision changes in the `both` arm): "
               f"{'yes' if out['robust'] else 'no'}.**", ""]
    else:
        md += ["**INVALID: the original arm does not reproduce the stored H4 replicates. No verdict.**", ""]

    md += ["## 1. Does the original arm reproduce the stored H4 runs?", "",
           "| Seed | Stored run | Texts compared | Different |", "|---|---|---|---|"]
    for r in out["replay"]:
        md.append(f"| {r['seed']} | {r['stored_run'] or 'none with this seed and size'} | {r['texts']} | "
                  f"{'–' if r['different'] is None else len(r['different'])} |")

    md += ["", "## 2. The genre texts in each arm", "",
           "| Text | Arm | Lines | Words | Syllables | Median syllables per line |", "|---|---|---|---|---|---|"]
    for key, t in out["texts"].items():
        code, arm = key.split("|")
        md.append(f"| {code} | {arm} | {t['lines']:,} | {t['words']:,} | {t['syllables']:,} | {t['median_line']:,} |")

    for b, field, name in (("B1", "R_SA_rep2", "Quechua liturgy"), ("B2", "R_C_rep2", "Kalevala")):
        md += ["", f"## {'3' if b == 'B1' else '4'}. {b}: K1 with the {name}", "",
               f"Ratio {name} / unmasked tablets, `rep2_excess`. Genre is rejected if the upper bound is below 0.5.", "",
               "| Transcription | Arm | " + " | ".join(f"seed {s}" for s in seeds) + " | Verdict withdrawn |",
               "|---" * (len(seeds) + 3) + "|"]
        for v in VERSIONS:
            for arm in ARMS:
                cells = [_f(d[v]["K1"][field], 3) for d in out["decisions"][arm]]
                w = "–" if arm == "original" else _yn(out["verdicts"][arm][b][v]["withdrawn"])
                md.append(f"| {v} | {arm} | " + " | ".join(cells) + f" | {w} |")

    md += ["", "## 5. B3 and B4: every yes/no result compared with the original arm", ""]
    for arm, vd in out["verdicts"].items():
        b3 = vd["B3"]
        md += [f"**{arm}**: {b3['compared']} yes/no results; {len(b3['changed'])} change in most seeds, "
               f"{len(b3['seed_dependent'])} in a minority of seeds.", ""]
        for label, group in (("changed", b3["changed"]), ("seed-dependent", b3["seed_dependent"])):
            for k, x in group.items():
                md.append(f"* {label}: `{k}`: original {_seq(x['from'])} → {_seq(x['to'])}")
        md.append("")

    md += ["## 6. B5: AA excess left after shuffling each line", "",
           "The claim stands if the tablets' lower bound is above every reference text's upper bound in most seeds.", "",
           "| Transcription | Arm | Tablets, lower bound | Highest reference upper bound | Stands |",
           "|---|---|---|---|---|"]
    for v in VERSIONS:
        for arm, claim in out["B5"].items():
            c = claim[v]
            md.append(f"| {v} | {arm} | {', '.join(f'{x:.2f}' for x in c['tablets_lo'])} | "
                      + ", ".join(f"{h:.2f} ({t})" for h, t in zip(c["top_ref_hi"], c["top_ref"]))
                      + f" | {_yn(c['stands'])} ({_seq(c['per_seed'])}) |")

    md += ["", f"## 7. The genre texts' measures by arm (seed {seeds[0]})", "",
           "| Text | Arm | rep1_excess | rep2_excess | rep1_excess, lines shuffled | rep2_excess, lines shuffled | "
           "adjacency (rep1) | adjacency (rep2) |", "|---|---|---|---|---|---|---|---|"]
    for code in GENRES:
        for arm in ARMS:
            s = out["summary"][arm][0].get(f"ref/{code}/syllable")
            if arm == "cleaning" and code != "quz_ritual":
                continue
            md.append(f"| {code} | {arm} | " + " | ".join(_f(s[k]) for k in (
                *PRIMARY, "rep1_excess_shuffled", "rep2_excess_shuffled",
                "rep1_excess_adjacency_ratio", "rep2_excess_adjacency_ratio")) + " |")

    md += ["", f"Tablets for comparison (the same in every arm; seed {seeds[0]}):", "",
           "| Transcription | rep1_excess | rep2_excess | rep1_excess, lines shuffled | rep2_excess, lines shuffled |",
           "|---|---|---|---|---|"]
    for v in VERSIONS:
        s = out["summary"]["original"][0][f"tablets/{v}/unmasked"]
        md.append(f"| {v} | " + " | ".join(_f(s[k]) for k in (
            *PRIMARY, "rep1_excess_shuffled", "rep2_excess_shuffled")) + " |")

    md += ["", "## 8. H4's decision table in the original and the primary arm (all seeds)", "",
           "| Rule | Transcription | original | both |", "|---|---|---|---|"]
    rows = [("K1 Quechua rejects genre", lambda d: d["K1"]["genre_rejected_by_SA"]),
            ("K1 Kalevala rejects genre", lambda d: d["K1"]["genre_rejected_by_control"]),
            ("S1 genre sufficient", lambda d: d["S1"]["genre_sufficient"]),
            ("G1 genre raises rep1", lambda d: d["G1"]["genre_raises_repetition"]["rep1_excess"]),
            ("G1 genre raises rep2", lambda d: d["G1"]["genre_raises_repetition"]["rep2_excess"]),
            ("K2 calendar contributes (either measure)",
             lambda d: any(d["K2"][k]["calendar_contributes"] for k in PRIMARY)),
            ("K2 masked overlap, rep1", lambda d: d["K2"]["rep1_excess"]["calendar_explains"]),
            ("K2 masked overlap, rep2", lambda d: d["K2"]["rep2_excess"]["calendar_explains"]),
            ("K3 above every reference, rep1", lambda d: d["K3"]["rep1_excess"]["persists"]),
            ("K3 above every reference, rep2", lambda d: d["K3"]["rep2_excess"]["persists"]),
            ("K4 long runs", lambda d: d["K4"]["count_like"]),
            ("K5 word level compatible", lambda d: d["K5"]["compatible_any"]),
            ("K6 sequential, rep1", lambda d: d["K6"]["rep1_excess"]["sequential"]),
            ("K6 sequential, rep2", lambda d: d["K6"]["rep2_excess"]["sequential"]),
            ("Rule 4 control does as well", lambda d: d["rule4"]["control_does_as_well"])]
    for name, get in rows:
        for v in VERSIONS:
            md.append(f"| {name} | {v} | " + " | ".join(
                _seq([get(d[v]) for d in out["decisions"][arm]]) for arm in ("original", PRIMARY_ARM)) + " |")
    md += ["", "Rule 4 (Kalevala / best Polynesian chant, rep2; the same in every transcription):", ""]
    for arm in ARMS:
        md.append(f"* {arm}: " + ", ".join(
            f"{_f(d['raw']['rule4']['kalevala_vs_best_polynesian_rep2'])} ({d['raw']['rule4']['best_polynesian_genre']})"
            for d in out["decisions"][arm]))
    ok = all(r["substitution_invariant"] for arm in ARMS for s in out["summary"][arm] for r in s.values())
    md += ["", f"Plain substitution cipher leaves every measure unchanged, for every text and arm: {_yn(ok)}.", ""]
    return "\n".join(md)
