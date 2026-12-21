"""H6: would Test A notice South American loans, and what do doubled sequences say?

Rules: research/hypotheses/H6-south-american-influence.md (committed before this file).

Part A mixes a known share of foreign words into known Polynesian texts, writes them in fake scripts
and records the South American share of Test A's vote. Part B counts sequences that are written twice
in a row (AA, ABAB, ABCABC, ...) and asks whether they identify a language group.
"""

from __future__ import annotations

import hashlib
import random
from collections import Counter

import numpy as np

from ..classify import ReferenceCloud, build_reference, knn_votes, sample_features
from ..cipher import Distortion, encipher
from ..corpus import GAP, Corpus
from ..corpus.genre import GENRES, load_genre
from ..corpus.languages import GROUPS, LANGUAGES, load_language
from ..corpus.rongorongo import VERSIONS, load_corpus
from ..paths import ROOT
from ..results import mark_latest, new_run, save
from ..stats import FEATURES, feature_vector
from .common import pmap
from .repetition import CALENDAR, mask_lines
from .structural import REPETITION

DESIGN = ROOT / "research" / "hypotheses" / "H6-south-american-influence.md"
BASES = [c for c, s in LANGUAGES.items() if s.group == "polynesian"]
SA = [c for c, s in LANGUAGES.items() if s.group == "south_american"]
CONTROLS = [c for c, s in LANGUAGES.items() if s.group == "control"]
KINDS = ("loans", "adapted", "passages")
SHARES = (0.10, 0.25, 0.50, 0.75, 1.0)
FEATURE_SETS = {"all": np.ones(len(FEATURES), bool),
                "no_repetition": np.array([f not in REPETITION for f in FEATURES])}
N_TOKENS, K = 1500, 25
POWER_NEEDED, RULED_OUT = 0.8, 0.05
KILL_SHARE = 0.25
PERIODS = (1, 2, 3, 4)
GATE_CHANCE, GENRES_NEEDED = 1 / 3, 3


# ------------------------------------------------------------------------------------------
# Part A: mixing
# ------------------------------------------------------------------------------------------

def adapt(phonemes: tuple[str, ...], vowels: str) -> tuple[str, ...]:
    """Fit a word to open syllables: a consonant without a vowel gets the vowel before it (or, at the
    start of the word, the next one). kumar -> ku ma ra."""
    out, last = [], None
    for i, p in enumerate(phonemes):
        if p in vowels:
            if i == 0 or phonemes[i - 1] in vowels:
                out.append(p)
            last = p
            continue
        nxt = phonemes[i + 1] if i + 1 < len(phonemes) else None
        if nxt is not None and nxt in vowels:
            out.append(p + nxt)
        else:
            echo = last or next((q for q in phonemes[i:] if q in vowels), None)
            if echo is None:
                return ()
            out.append(p + echo)
    return tuple(out)


def adapted_corpus(code: str) -> Corpus:
    if code == "jpn":  # kana are open syllables already
        return load_language(code)
    vowels = LANGUAGES[code].vowels
    c = load_language(code, "phoneme")
    lines = [[a for a in (adapt(w, vowels) for w in line) if a] for line in c.lines]
    return Corpus(code, c.group, [l for l in lines if l], c.meta)


def mix_loans(base: Corpus, donor: Corpus, share: float, rng: random.Random) -> tuple[Corpus, float]:
    """Replace random word types, covering ``share`` of the words, each by one donor word."""
    counts = Counter(w for l in base.lines for w in l)
    total = sum(counts.values())
    types = sorted(counts)
    rng.shuffle(types)
    chosen, covered = [], 0
    for t in types:
        if covered + counts[t] <= (share + 0.005) * total:
            chosen.append(t)
            covered += counts[t]
    dcount = Counter(w for l in donor.lines for w in l)
    dtypes = sorted(dcount)
    # weighted order without replacement (Efraimidis-Spirakis)
    dtypes.sort(key=lambda w: rng.random() ** (1 / dcount[w]), reverse=True)
    loan = {t: dtypes[i % len(dtypes)] for i, t in enumerate(chosen)}
    lines = [[loan.get(w, w) for w in l] for l in base.lines]
    return Corpus(base.name, base.group, lines, {}), covered / total


def mix_passages(base: Corpus, donor: Corpus, share: float, rng: random.Random) -> tuple[Corpus, float]:
    """Replace whole lines by consecutive donor lines until ``share`` of the units is foreign."""
    lines = list(base.lines)
    size = [sum(map(len, l)) for l in lines]
    order = list(range(len(lines)))
    rng.shuffle(order)
    d, own, foreign = rng.randrange(len(donor.lines)), sum(size), 0
    for i in order:
        if foreign >= share * (own + foreign):
            break
        lines[i] = donor.lines[d % len(donor.lines)]
        foreign += sum(map(len, lines[i]))
        own -= size[i]
        d += 1
    return Corpus(base.name, base.group, lines, {}), foreign / (own + foreign)


def mixed_text(kind: str, base: Corpus, donor: Corpus, share: float,
               rng: random.Random) -> tuple[Corpus, float]:
    if share >= 1:
        return donor, 1.0
    return (mix_passages if kind == "passages" else mix_loans)(base, donor, share, rng)


def removed(*codes: str) -> set[str]:
    """Languages taken out of the reference texts; the two Quechuas go together."""
    out = set(codes)
    return out | {"quz", "quy"} if out & {"quz", "quy"} else out


def sub_cloud(cloud: ReferenceCloud, keep: np.ndarray) -> ReferenceCloud:
    raw = cloud.raw[:, keep]
    return ReferenceCloud(raw, cloud.langs, cloud.groups, raw.mean(0), raw.std(0).clip(1e-9),
                          cloud.n_tokens)


def sa_share(cloud: ReferenceCloud, x: np.ndarray, exclude: set[str]) -> float:
    return knn_votes(cloud, x, K, exclude)[1].get("south_american", 0.0)


def _pure_job(job: dict) -> dict:
    """Unmixed texts of one base language: feature vectors only (the donor matters for the vote)."""
    rng = random.Random(f"H6:{job['seed']}:pure:{job['base']}")
    base = load_language(job["base"])
    return {"base": job["base"], "x": [sample_features(base, N_TOKENS, rng, True, p_none=0.0)
                                       for _ in range(job["n"])]}


def _mix_job(job: dict) -> list[dict]:
    base_code, donor_code, clouds = job["base"], job["donor"], job["clouds"]
    base, exclude = load_language(base_code), removed(base_code, donor_code)
    donors = {"loans": load_language(donor_code), "adapted": adapted_corpus(donor_code)}
    donors["passages"] = donors["loans"]
    rows = []
    for kind in KINDS:
        for share in SHARES:
            rng = random.Random(f"H6:{job['seed']}:mix:{base_code}:{donor_code}:{kind}:{share}")
            for _ in range(job["n"]):
                text, real = mixed_text(kind, base, donors[kind], share, rng)
                x = sample_features(text, N_TOKENS, rng, True, p_none=0.0)
                rows.append({"base": base_code, "donor": donor_code, "kind": kind, "share": share,
                             "real_share": real,
                             **{fs: sa_share(clouds[fs], x[keep], exclude)
                                for fs, keep in FEATURE_SETS.items()}})
    return rows


def _pure_votes(job: dict) -> dict:
    out = {}
    for fs, keep in FEATURE_SETS.items():
        out[fs] = [[sa_share(job["clouds"][fs], x[keep], removed(p["base"], job["donor"]))
                    for x in p["x"]] for p in job["pure"]]
    return {"donor": job["donor"], **out}


def _tablet_votes(job: dict) -> dict:
    rng = random.Random(f"H6:{job['seed']}:tablets:{job['version']}")
    c = load_corpus(job["version"])
    xs = [feature_vector(c.subsample(N_TOKENS, rng).unit_lines()) for _ in range(job["n"])]
    return {"version": job["version"],
            **{fs: {d: [sa_share(job["clouds"][fs], x[keep], removed(d)) for x in xs] for d in SA}
               for fs, keep in FEATURE_SETS.items()}}


def grid_ci(cells: np.ndarray, n_boot: int = 2000, seed: int = 0) -> list[float]:
    """Mean of a base x donor table with a 95% interval that resamples bases and donors."""
    rs = np.random.default_rng(seed)
    b = rs.integers(0, cells.shape[0], (n_boot, cells.shape[0]))
    d = rs.integers(0, cells.shape[1], (n_boot, cells.shape[1]))
    boots = cells[b[:, :, None], d[:, None, :]].mean((1, 2))
    return [float(cells.mean()), *map(float, np.percentile(boots, [2.5, 97.5]))]


def diff_ci(a: np.ndarray, b: np.ndarray, n_boot: int = 2000, seed: int = 0) -> list[float]:
    """Difference of two base x donor tables that share their bases."""
    rs = np.random.default_rng(seed)
    i = rs.integers(0, a.shape[0], (n_boot, a.shape[0]))
    da = rs.integers(0, a.shape[1], (n_boot, a.shape[1]))
    db = rs.integers(0, b.shape[1], (n_boot, b.shape[1]))
    boots = a[i[:, :, None], da[:, None, :]].mean((1, 2)) - b[i[:, :, None], db[:, None, :]].mean((1, 2))
    return [float(a.mean() - b.mean()), *map(float, np.percentile(boots, [2.5, 97.5]))]


def analyse_mixing(rows: list[dict], pure: dict[str, dict], tablets: dict[str, dict],
                   n_test: int) -> dict:
    out = {}
    for fs in FEATURE_SETS:
        cal = {d: np.array([v[n_test:] for v in p[fs]]) for d, p in pure.items()}
        test = {d: np.array([v[:n_test] for v in p[fs]]) for d, p in pure.items()}
        cut = {d: float(np.percentile(v, 95)) for d, v in cal.items()}
        tab = {v: {d: float(np.median(t[fs][d])) for d in SA} for v, t in tablets.items()}
        shares: dict[tuple, list[float]] = {}
        for r in rows:
            shares.setdefault((r["kind"], r["share"], r["base"], r["donor"]), []).append(r[fs])

        def table(donors: list[str], fn) -> np.ndarray:
            return np.array([[fn(b, d) for d in donors] for b in BASES])

        res = {"threshold": cut, "tablets_median_share": tab, "kinds": {},
               "false_alarms": grid_ci(np.array([[(test[d][i] > cut[d]).mean() for d in SA]
                                                 for i in range(len(BASES))])),
               "compatible_at_0": {v: grid_ci(np.array(
                   [[(test[d][i] <= tab[v][d]).mean() for d in SA] for i in range(len(BASES))]))
                   for v in tab}}
        for kind in KINDS:
            curve = []
            for f in SHARES:
                def hit(b, d):
                    return (np.array(shares[kind, f, b, d]) > cut[d]).mean()
                psa, pc = table(SA, hit), table(CONTROLS, hit)
                comp = {v: grid_ci(table(SA, lambda b, d: (np.array(shares[kind, f, b, d]) <= tab[v][d]).mean()))
                        for v in tab}
                curve.append({"share": f, "power": grid_ci(psa), "power_control_donors": grid_ci(pc),
                              "difference": diff_ci(psa, pc), "compatible": comp,
                              "power_by_donor": dict(zip(SA + CONTROLS,
                                                         [*psa.mean(0).tolist(), *pc.mean(0).tolist()]))})
            limit = next((c["share"] for c in curve if c["power"][0] >= POWER_NEEDED), None)
            res["kinds"][kind] = {
                "curve": curve, "detection_limit": limit,
                "ruled_out": {v: [c["share"] for c in curve if c["compatible"][v][0] <= RULED_OUT]
                              for v in tab}}
        out[fs] = res
    ruled = {k: [v for v, fs in out["all"]["kinds"][k]["ruled_out"].items() if KILL_SHARE in fs]
             for k in KINDS}
    out["quarter_ruled_out_in"] = ruled
    out["claim_killed"] = any(len(v) >= 2 for v in ruled.values())
    return out


# ------------------------------------------------------------------------------------------
# Part B: doubled sequences
# ------------------------------------------------------------------------------------------

def stretches(lines: list[list[str]]) -> tuple[np.ndarray, np.ndarray, list[tuple[int, int]]]:
    """Readable signs as numbers, the unbroken stretch each belongs to, and its (line, place)."""
    names: dict[str, int] = {}
    ids, seg, place, s = [], [], [], 0
    for li, line in enumerate(lines):
        s += 1
        for i, t in enumerate(line):
            if t == GAP:
                s += 1
                continue
            ids.append(names.setdefault(t, len(names)))
            seg.append(s)
            place.append((li, i))
    return np.array(ids), np.array(seg), place


def doubled(x: np.ndarray, seg: np.ndarray, p: int) -> np.ndarray:
    """``x``: texts as rows. True where a block of p signs is followed at once by the same block, the
    block is not itself a repetition, and the place is the first of its unbroken chain."""
    n = x.shape[1]
    m = n - 2 * p + 1
    if m <= 0:
        return np.zeros((x.shape[0], 0), bool)
    ok = np.broadcast_to(seg[:m] == seg[2 * p - 1:], (x.shape[0], m)).copy()
    for j in range(p):
        ok &= x[:, j:j + m] == x[:, j + p:j + p + m]
    for q in range(1, p):
        if p % q == 0:
            inner = np.ones_like(ok)
            for j in range(p - q):
                inner &= x[:, j:j + m] == x[:, j + q:j + q + m]
            ok &= ~inner
    first = ok.copy()
    first[:, 1:] &= ~ok[:, :-1]
    return first


def shuffles(x: np.ndarray, seg: np.ndarray, n: int, rng: np.random.Generator) -> np.ndarray:
    """``n`` copies with the signs in random order inside each unbroken stretch."""
    return x[np.argsort(seg + rng.random((n, len(x))), axis=1)]


def doubling_features(lines: list[list[str]], rng: np.random.Generator, n_null: int = 20) -> np.ndarray:
    x, seg, _ = stretches(lines)
    null = shuffles(x, seg, n_null, rng)
    out = []
    for p in PERIODS:
        c = doubled(x[None], seg, p).sum()
        out += [np.log1p(1000 * c / len(x)),
                np.log2((c + 0.5) / (doubled(null, seg, p).sum(1).mean() + 0.5))]
    return np.array(out)


def _shuffle_lines(corpus: Corpus, rng: random.Random) -> Corpus:
    """The units of each line in random order (one unit per word)."""
    lines = []
    for l in corpus.unit_lines():
        rng.shuffle(l)
        lines.append([(u,) for u in l])
    return Corpus(corpus.name, corpus.group, lines, {})


def _doubling_job(job: dict) -> dict:
    code, role = job["code"], job["role"]
    rng = random.Random(f"H6:{job['seed']}:double:{role}:{code}")
    nrng = np.random.default_rng(rng.getrandbits(64))
    if role == "tablets":
        c = load_corpus(code)
    else:
        c = load_genre(code) if code in GENRES else load_language(code)
    xs = []
    for _ in range(job["n"]):
        s = c.subsample(N_TOKENS, rng)
        if role == "shuffled":
            s = _shuffle_lines(s, rng)
        if role != "tablets":
            s = encipher(s, rng, Distortion.sample(rng, p_none=0.25 if role == "reference" else 0.0)).corpus
        xs.append(doubling_features(s.unit_lines(), nrng))
    return {"code": code, "role": role, "group": c.group, "x": np.array(xs)}


def group_votes(cloud: ReferenceCloud, xs: np.ndarray, exclude: set[str]) -> dict:
    votes = [knn_votes(cloud, x, K, exclude)[1] for x in xs]
    wins = Counter(max(GROUPS, key=lambda g: v.get(g, 0.0)) for v in votes)
    return {"share": {g: float(np.mean([v.get(g, 0.0) for v in votes])) for g in GROUPS},
            "wins": {g: wins[g] / len(votes) for g in GROUPS}}


def balanced_accuracy(acc: dict[str, float], n_boot: int = 2000, seed: int = 0) -> list[float]:
    """Mean over groups of the mean over languages; languages are resampled within groups."""
    rs = np.random.default_rng(seed)
    by = [np.array([a for c, a in acc.items() if LANGUAGES[c].group == g]) for g in GROUPS]
    boots = np.mean([rs.choice(v, (n_boot, len(v))).mean(1) for v in by], 0)
    return [float(np.mean([v.mean() for v in by])), *map(float, np.percentile(boots, [2.5, 97.5]))]


def analyse_doubling(jobs: list[dict]) -> dict:
    by = {(j["role"], j["code"]): j for j in jobs}
    ref = [j for j in jobs if j["role"] == "reference"]
    raw = np.vstack([j["x"] for j in ref])
    cloud = ReferenceCloud(raw, [j["code"] for j in ref for _ in j["x"]],
                           [j["group"] for j in ref for _ in j["x"]],
                           raw.mean(0), raw.std(0).clip(1e-9), N_TOKENS)
    out = {}
    for role in ("known", "shuffled"):
        votes = {c: group_votes(cloud, by[role, c]["x"], {c}) for c in LANGUAGES}
        acc = {c: v["wins"][LANGUAGES[c].group] for c, v in votes.items()}
        out[role] = {"votes": votes, "accuracy": acc, "balanced_accuracy": balanced_accuracy(acc)}
    genre = {}
    for c, g in GENRES.items():
        v = group_votes(cloud, by["known", c]["x"], {g.base})
        genre[c] = {**v, "right": max(v["wins"], key=v["wins"].get) == by["known", c]["group"]}
    passed = (out["known"]["balanced_accuracy"][1] > GATE_CHANCE
              and sum(v["right"] for v in genre.values()) >= GENRES_NEEDED)
    return {**out, "genre": genre, "gate_passed": bool(passed),
            "tablets": {v: group_votes(cloud, by["tablets", v]["x"], set()) for v in VERSIONS}}


def _catalogue_job(job: dict) -> dict:
    version, masked = job["version"], job["masked"]
    c = load_corpus(version)
    if masked:
        c = mask_lines(c, CALENDAR)
    lines, ids = c.unit_lines(), c.meta["line_ids"]
    x, seg, place = stretches(lines)
    code = int(hashlib.sha256(f"H6:{job['seed']}:catalogue:{version}:{masked}".encode()).hexdigest()[:16], 16)
    rng = np.random.default_rng(code)
    out = {"version": version, "masked": masked, "n_signs": len(x), "periods": {}}
    null = {p: [] for p in range(1, 7)}
    for _ in range(job["n"] // 50):
        sh = shuffles(x, seg, 50, rng)
        for p in null:
            null[p].append(doubled(sh, seg, p).sum(1))
    for p, chunks in null.items():
        counts = np.concatenate(chunks)
        where = np.flatnonzero(doubled(x[None], seg, p)[0])
        items = []
        for i in where:
            li, k = place[i]
            block, copies = lines[li][k:k + p], 2
            while lines[li][k + copies * p:k + (copies + 1) * p] == block:
                copies += 1
            items.append({"line": ids[li], "place": k + 1, "block": "-".join(block), "copies": copies})
        out["periods"][p] = {
            "found": len(where), "null_mean": float(counts.mean()),
            "null_95": [float(q) for q in np.percentile(counts, [2.5, 97.5])],
            "p_more": float((1 + (counts >= len(where)).sum()) / (1 + len(counts))),
            "tablets": dict(Counter(it["line"][0] for it in items)), "items": items}
    return out


# ------------------------------------------------------------------------------------------
# run and report
# ------------------------------------------------------------------------------------------

def run_influence(seed: int = 0, n_ref: int = 150, n_mix: int = 20, n_cal: int = 60, n_gate: int = 40,
                  n_tablets: int = 200, n_shuffles: int = 1000) -> str:
    cfg = dict(seed=seed, n_tokens=N_TOKENS, k=K, n_ref=n_ref, n_mix=n_mix, n_cal=n_cal, n_gate=n_gate,
               n_tablets=n_tablets, n_shuffles=n_shuffles,
               design_sha256=hashlib.sha256(DESIGN.read_bytes()).hexdigest())
    run = new_run("influence", cfg)
    langs = {c: load_language(c) for c in LANGUAGES}
    cloud = build_reference(langs, N_TOKENS, n_ref, random.Random(f"H6:{seed}:reference"))
    clouds = {fs: sub_cloud(cloud, keep) for fs, keep in FEATURE_SETS.items()}

    pure = pmap(_pure_job, [dict(seed=seed, base=b, n=n_mix + n_cal) for b in BASES])
    votes = pmap(_pure_votes, [dict(donor=d, pure=pure, clouds=clouds) for d in SA + CONTROLS])
    rows = [r for rs in pmap(_mix_job, [dict(seed=seed, base=b, donor=d, n=n_mix, clouds=clouds)
                                        for b in BASES for d in SA + CONTROLS]) for r in rs]
    tablets = pmap(_tablet_votes, [dict(seed=seed, version=v, n=n_tablets, clouds=clouds) for v in VERSIONS])
    mixing = analyse_mixing(rows, {v["donor"]: v for v in votes}, {t["version"]: t for t in tablets}, n_mix)
    save(run, "mixing.json", {"summary": mixing, "rows": rows, "pure": votes, "tablets": tablets})

    jobs = [dict(seed=seed, role="reference", code=c, n=n_ref) for c in LANGUAGES]
    jobs += [dict(seed=seed, role="known", code=c, n=n_gate) for c in [*LANGUAGES, *GENRES]]
    jobs += [dict(seed=seed, role="shuffled", code=c, n=n_gate) for c in LANGUAGES]
    jobs += [dict(seed=seed, role="tablets", code=v, n=n_tablets) for v in VERSIONS]
    doubling = analyse_doubling(pmap(_doubling_job, jobs))
    save(run, "doubling.json", doubling)

    catalogue = pmap(_catalogue_job, [dict(seed=seed, version=v, masked=m, n=n_shuffles)
                                      for v in VERSIONS for m in (False, True)])
    save(run, "catalogue.json", catalogue)
    save(run, "report.md", report(mixing, doubling, catalogue, cfg))
    mark_latest(run, "influence")
    return str(run)


def _ci(v: list[float]) -> str:
    return f"{v[0]:.2f} [{v[1]:.2f}, {v[2]:.2f}]"


def report(mix: dict, dbl: dict, cat: list[dict], cfg: dict) -> str:
    md = ["# H6: South American influence and doubled sequences", "",
          f"Seed {cfg['seed']}. Rules: `research/hypotheses/H6-south-american-influence.md` "
          f"(SHA-256 `{cfg['design_sha256'][:12]}`).", "", "## Part A: would Test A notice loans?", "",
          f"A quarter ruled out in: {mix['quarter_ruled_out_in']}. "
          f"**Claim {'KILLED' if mix['claim_killed'] else 'survives'}.**", ""]
    for fs in FEATURE_SETS:
        r = mix[fs]
        md += [f"### Features: {fs}", "", f"False alarms at f = 0: {_ci(r['false_alarms'])}. Tablets as low at f = 0: "
               + ", ".join(f"{v} {_ci(c)}" for v, c in r["compatible_at_0"].items()) + ".", "",
               "| Mixing | f | Power, South American donors | Power, control donors | Difference | "
               "As low as raw | As low as clean | As low as simple |", "|---|---|---|---|---|---|---|---|"]
        for kind, k in r["kinds"].items():
            for c in k["curve"]:
                md.append(f"| {kind} | {c['share']:.2f} | {_ci(c['power'])} | {_ci(c['power_control_donors'])} | "
                          f"{_ci(c['difference'])} | " + " | ".join(_ci(c["compatible"][v]) for v in VERSIONS) + " |")
        md += [""] + [f"* {kind}: detection limit {k['detection_limit']}, ruled out {k['ruled_out']}"
                      for kind, k in r["kinds"].items()] + [""]
    md += ["## Part B: doubled sequences", "",
           f"Balanced accuracy {_ci(dbl['known']['balanced_accuracy'])} (chance 0.33); texts shuffled within lines "
           f"{_ci(dbl['shuffled']['balanced_accuracy'])}. **Gate {'passed' if dbl['gate_passed'] else 'FAILED'}.**",
           "", "| Text | True group | Polynesian | South American | Control |", "|---|---|---|---|---|"]
    for c, v in dbl["known"]["votes"].items():
        md.append(f"| {c} | {LANGUAGES[c].group} | " + " | ".join(f"{v['wins'][g]:.2f}" for g in GROUPS) + " |")
    for c, v in dbl["genre"].items():
        md.append(f"| {c} | {LANGUAGES[GENRES[c].base].group} | "
                  + " | ".join(f"{v['wins'][g]:.2f}" for g in GROUPS) + f" | {'right' if v['right'] else 'wrong'} |")
    label = "" if dbl["gate_passed"] else " (NOT VALIDATED)"
    for v, t in dbl["tablets"].items():
        md.append(f"| tablets {v}{label} | ? | " + " | ".join(f"{t['wins'][g]:.2f}" for g in GROUPS) + " |")
    md += ["", "Share of samples won by each group.", "", "## Catalogue of doubled sequences on the tablets", "",
           "| Transcription | Calendar | Signs doubled | Found | Shuffled mean [95%] | p | By tablet |",
           "|---|---|---|---|---|---|---|"]
    for c in cat:
        for p, r in c["periods"].items():
            md.append(f"| {c['version']} | {'masked' if c['masked'] else 'kept'} | {p} | {r['found']} | "
                      f"{r['null_mean']:.1f} [{r['null_95'][0]:.0f}, {r['null_95'][1]:.0f}] | {r['p_more']:.3f} | "
                      + " ".join(f"{t}:{n}" for t, n in sorted(r["tablets"].items())) + " |")
    md += ["", "Places and signs of every doubled sequence: `catalogue.json`.", ""]
    return "\n".join(md)
