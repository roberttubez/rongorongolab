"""H5: can the tablets' plain AA rate be used as an argument for a Polynesian-type language?

The AA rate is how often a sign is followed by itself, not divided by chance. The rules are in
research/hypotheses/H5-plain-repeat-rates.md. Names like K1 and M are explained there.

Every text is cut into units in two ways and sampled at its own length in windows of 250 units. The
rules compare the tablets with the known texts and with shuffled copies of them (K1 to K3). A gate
first checks that the same rules recognise known languages, as they are and in fake scripts. Only the
rate of the tablets is used, so nothing here is about the order of their signs.
"""

from __future__ import annotations

import hashlib
import json
import platform
import random
import subprocess
from collections.abc import Callable
from dataclasses import dataclass, replace
from fractions import Fraction
from importlib.metadata import version
from itertools import combinations
from pathlib import Path

import numpy as np

from .. import results
from ..cipher import Cipher, Distortion, encipher
from ..corpus import GAP, Corpus
from ..corpus.genre import GENRES, load_genre
from ..corpus.languages import LANGUAGES, LangSpec, _japanese_line, _raw_lines, line_words
from ..corpus.rongorongo import VERSIONS, load_corpus
from ..paths import ROOT
from ..results import data_fingerprint, mark_latest, new_run, save
from .common import pmap

DESIGN = ROOT / "research" / "hypotheses" / "H5-plain-repeat-rates.md"
POLYNESIAN = [c for c, s in LANGUAGES.items() if s.group == "polynesian"]
OTHER = [c for c, s in LANGUAGES.items() if s.group != "polynesian"]
CONTROLS = [c for c, s in LANGUAGES.items() if s.group == "control"]
RULES = ("K1", "K2", "K3")
FLAGGED = {"quz_ritual": "Quechua liturgy", "fin_chant": "Kalevala"}  # genre texts that could speak against H5
CUTS = ("mora", "diphthong")
KINDS = ("aa", "shuffled", "shuffled_lines")
PACKAGE = Path(__file__).resolve().parent.parent
WINDOW = 250
MIN_WINDOWS = 6
DAMAGED = -1
N_BOOT = 1000
N_SCRIPTS = 10
NEEDED = {"plain": (1, 1), "fake": (6, N_SCRIPTS)}  # targets that must meet no rule, targets in all
POLYNESIAN_NEEDED = 4  # of 7
NOT_VALIDATED = "not evidence: method not validated"
NOT_EVIDENCE = "not evidence"
OPEN = "still open"
UNDECIDED = "undecided"


# ------------------------------------------------------------------------------------------
# texts in two cuts
# ------------------------------------------------------------------------------------------

def cut_spec(spec: LangSpec, cut: str) -> LangSpec:
    return replace(spec, nucleus=cut)


def load_cut(code: str, cut: str) -> Corpus:
    """A known language, cut into units with ``nucleus=cut``. Japanese is kana in both cuts."""
    spec = cut_spec(LANGUAGES[code], cut)
    lines = [_japanese_line(raw, "syllable") if code == "jpn" else line_words(raw, spec)
             for raw in _raw_lines(spec)]
    return Corpus(code, spec.group, [l for l in lines if l], {"cut": cut})


# ------------------------------------------------------------------------------------------
# samples and the AA rate
# ------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Text:
    """A corpus as one row of units. Entry i of ``pair`` and ``equal`` is about units i and i + 1."""
    ids: np.ndarray
    line: np.ndarray
    starts: np.ndarray  # positions where a word begins
    pair: np.ndarray  # both units readable and in the same line
    equal: np.ndarray  # ... and the same


def flatten(corpus: Corpus) -> Text:
    names: dict[str, int] = {}
    ids, line, starts = [], [], []
    for li, words in enumerate(corpus.lines):
        for w in words:
            starts.append(len(ids))
            for u in w:
                ids.append(DAMAGED if u == GAP else names.setdefault(u, len(names)))
                line.append(li)
    if not ids:
        raise ValueError("an empty text has no pair that counts")
    ids, line = np.array(ids), np.array(line)
    nxt = np.roll(ids, -1)
    pair = (ids != DAMAGED) & (nxt != DAMAGED) & (line == np.roll(line, -1))
    pair[-1] = False  # the wrap from the end of the text to its start
    return Text(ids, line, np.array(starts), pair, pair & (ids == nxt))


def n_windows(n_units: int) -> int:
    return max(MIN_WINDOWS, round(n_units / WINDOW))


def draw_windows(text: Text, n_boot: int, rng: np.random.Generator) -> np.ndarray:
    """First positions of the windows, one row for each pseudo-text."""
    return rng.choice(text.starts, size=(n_boot, n_windows(len(text.ids))))


def window_index(text: Text, starts: np.ndarray) -> np.ndarray:
    return (np.asarray(starts)[..., None] + np.arange(WINDOW)) % len(text.ids)


def aa_rates(text: Text, starts: np.ndarray) -> np.ndarray:
    def in_windows(flags: np.ndarray) -> np.ndarray:
        rounds = 1 + -(-WINDOW // len(flags))  # running totals, long enough for the wrap
        total = np.concatenate([[0], np.cumsum(np.tile(flags, rounds))])
        return (total[starts + WINDOW - 1] - total[starts]).sum(-1)
    pairs = in_windows(text.pair)
    if not pairs.all():
        raise ValueError("a pseudo-text has no pair that counts")
    return in_windows(text.equal) / pairs


def shuffle_text(units: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """All readable units in random order; damaged signs stay where they are."""
    out = units.copy()
    readable = units != DAMAGED
    out[readable] = rng.permutation(units[readable])
    return out


def shuffle_lines(units: np.ndarray, line: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """The readable units of each line of each window in random order."""
    out = units.copy()
    readable = units != DAMAGED
    window = np.broadcast_to(np.arange(len(units))[:, None], units.shape)[readable]
    ln, vals = line[readable], units[readable]
    places = np.lexsort((ln, window))
    new = np.empty_like(vals)
    new[places] = vals[np.lexsort((rng.random(vals.size), ln, window))]
    out[readable] = new
    return out


def measure(corpus: Corpus, n_boot: int, rng: np.random.Generator, shuffled: bool = True,
            lines_rng: np.random.Generator | None = None) -> dict[str, np.ndarray]:
    """AA rate of ``n_boot`` pseudo-texts and, for each of them, of its shuffled copies. The copy
    shuffled within lines has a random stream of its own, so asking for it changes nothing else."""
    text = flatten(corpus)
    starts = draw_windows(text, n_boot, rng)
    out = {"aa": aa_rates(text, starts)}
    todo = {}
    if shuffled:
        todo["shuffled"] = lambda units, line: shuffle_text(units, rng)
    if lines_rng is not None:
        todo["shuffled_lines"] = lambda units, line: shuffle_lines(units, line, lines_rng)
    rates: dict[str, list[float]] = {k: [] for k in todo}
    for row in starts if todo else ():
        idx = window_index(text, row)
        units, pair = text.ids[idx], text.pair[idx[:, :-1]]
        for k, fn in todo.items():
            new = fn(units, text.line[idx])
            rates[k].append(((new[:, 1:] == new[:, :-1]) & pair).sum() / pair.sum())
    return out | {k: np.array(v) for k, v in rates.items()}


def stream(seed: int, role: str, text: str, cut: str, script: int | str = "-") -> np.random.Generator:
    """A random stream that depends on nothing but its own name."""
    name = f"H5:{seed}:{role}:{text}:{cut}:{script}"
    return np.random.default_rng(int.from_bytes(hashlib.sha256(name.encode()).digest()[:16], "big"))


def cipher_changes_nothing(corpus: Corpus) -> bool:
    """A one-to-one cipher must leave every rate exactly as it was."""
    text = flatten(corpus)
    names = np.random.default_rng(0).permutation(text.ids.max() + 1)
    ids = np.where(text.ids == DAMAGED, DAMAGED, names[text.ids])
    return bool(np.array_equal(text.equal, text.pair & (ids == np.roll(ids, -1))))


# ------------------------------------------------------------------------------------------
# rules K1 to K3 (one target, one cut)
# ------------------------------------------------------------------------------------------

DOUBT = 1e-12  # closer to 0 than this, a sign is worked out in exact fractions. Not a tolerance.


def exact(rate: float) -> Fraction:
    """The fraction of whole numbers behind a rate. No text here has a million pairs, and fractions
    with smaller denominators lie too far apart to be confused."""
    return Fraction(float(rate)).limit_denominator(10**6)


def spread(x: np.ndarray) -> dict[str, float]:
    lo, med, hi = np.percentile(x, [2.5, 50, 97.5])
    return {"median": float(med), "lo": float(lo), "hi": float(hi)}


def sign_of_limit(x: np.ndarray, per_mille: int, value: float, exactly: Callable[[int], Fraction]) -> int:
    """Sign (-1, 0, 1) of a percentile ``value`` of ``x``. ``exactly(i)`` is draw i without rounding."""
    if abs(value) > DOUBT:
        return 1 if value > 0 else -1
    k, part = divmod(per_mille * (len(x) - 1), 1000)
    ranked = np.sort(x)
    low, high = ranked[k], ranked[min(k + 1, len(x) - 1)]
    # draws that rounding could have put in the wrong order around the two that matter
    near = np.flatnonzero((x >= low - DOUBT) & (x <= high + DOUBT))
    k -= int((x < low - DOUBT).sum())
    order = sorted(exactly(int(i)) for i in near)
    limit = order[k] * (1000 - part) + (order[k + 1] * part if part else 0)
    return (limit > 0) - (limit < 0)


def limits(x: np.ndarray, exactly: Callable[[int], Fraction]) -> dict[str, float]:
    s = spread(x)
    return s | {"lo_sign": sign_of_limit(x, 25, s["lo"], exactly), "hi_sign": sign_of_limit(x, 975, s["hi"], exactly)}


def gain(series: dict, target: np.ndarray) -> np.ndarray:
    """How much closer a text is to the target than its shuffled copy is."""
    return np.abs(series["shuffled"] - target) - np.abs(series["aa"] - target)


def exact_gain(series: dict, target: np.ndarray, i: int) -> Fraction:
    t = exact(target[i])
    return abs(exact(series["shuffled"][i]) - t) - abs(exact(series["aa"][i]) - t)


def difference(series: dict, target: np.ndarray, kind: str = "aa") -> dict[str, float]:
    """D: rate of a text (or of its shuffled copy) minus rate of the target."""
    return limits(series[kind] - target, lambda i: exact(series[kind][i]) - exact(target[i]))


def mean_gain(texts: list[dict], target: np.ndarray, minus: dict | None = None) -> dict[str, float]:
    """M: the mean gain of several texts. With ``minus``, the gain of that text minus M."""
    m = np.mean([gain(s, target) for s in texts], axis=0)
    by_hand = lambda i: sum(exact_gain(s, target, i) for s in texts) / len(texts)
    if minus is None:
        return limits(m, by_hand)
    return limits(gain(minus, target) - m, lambda i: exact_gain(minus, target, i) - by_hand(i))


def judge(target: np.ndarray, polynesian: dict[str, dict], others: dict[str, dict]) -> dict:
    if not polynesian or not others:
        raise ValueError("no comparison texts in one of the groups")
    for name, s in {"target": {"aa": target}, **polynesian, **others}.items():
        if any(v.shape != target.shape for v in s.values()):
            raise ValueError(f"{name}: another number of draws than the target")
        if not all(np.isfinite(v).all() for v in s.values()):
            raise ValueError(f"{name}: a pseudo-text has no readable pair")
    d = {c: difference(s, target) for c, s in {**polynesian, **others}.items()}
    m = mean_gain(list(polynesian.values()), target)
    side = ("above" if all(d[c]["hi_sign"] < 0 for c in polynesian) else
            "below" if all(d[c]["lo_sign"] > 0 for c in polynesian) else None)
    reach = [c for c in others if d[c]["hi_sign"] >= 0]
    return {"K1": {"met": m["lo_sign"] <= 0}, "K2": {"met": side is not None, "side": side},
            "K3": {"met": bool(reach), "texts": reach}, "M": m, "D": d}


def rules_met(judged: dict) -> list[str]:
    return [k for k in RULES if judged[k]["met"]]


def any_met(judged: dict) -> bool:
    return bool(rules_met(judged))


def record(judged: dict) -> dict:
    """What is stored about one target."""
    return {"met": rules_met(judged), "side": judged["K2"]["side"], "texts": judged["K3"]["texts"],
            "M": judged["M"], "D": judged["D"]}


# ------------------------------------------------------------------------------------------
# gate: the same rules on known languages
# ------------------------------------------------------------------------------------------

def script_rules(code: str, seed: int) -> list[Distortion]:
    return [Distortion.sample(random.Random(f"H5:{seed}:script:{code}:-:{j}"), p_none=0) for j in range(N_SCRIPTS)]


def fake_scripts(code: str, texts: dict[str, Corpus], seed: int) -> dict[str, list[Cipher]]:
    """The text in ``N_SCRIPTS`` fake scripts. A script has the same conventions in both cuts, but its
    signs are drawn for each cut on its own."""
    return {cut: [encipher(c, random.Random(f"H5:{seed}:cipher:{code}:{cut_name(code, cut)}:{j}"), d)
                  for j, d in enumerate(script_rules(code, seed))] for cut, c in texts.items()}


def cut_name(code: str, cut: str) -> str:
    """Japanese has one cut, so both rounds use the same random streams."""
    return "kana" if code == "jpn" else cut


def called_in_half(half: str, flags: list[bool]) -> bool:
    need, total = NEEDED[half]
    if len(flags) != total:
        raise ValueError(f"incomplete gate: {len(flags)} of {total} targets in the {half} half")
    return sum(flags) >= need


def gate_rules(library: dict, targets: dict, polynesian: list[str]) -> dict:
    """How the rules judge each known language as a target. ``library[cut][code]`` holds measured
    texts, ``targets[half][cut][code]`` a list of series (one plain text or ten fake scripts)."""
    out: dict = {}
    for half, cuts in targets.items():
        out[half] = {}
        for cut, aims in cuts.items():
            out[half][cut] = {}
            for code, series in aims.items():
                rest = {c: s for c, s in library[cut].items() if c != code}
                pol = {c: s for c, s in rest.items() if c in polynesian}
                oth = {c: s for c, s in rest.items() if c not in polynesian}
                out[half][cut][code] = [record(judge(t, pol, oth)) for t in series]
    return out


def called(rules: dict) -> dict:
    """Who is called Polynesian: no rule met, in the text itself or in enough fake scripts."""
    return {half: {cut: {code: called_in_half(half, [not r["met"] for r in rs]) for code, rs in by_code.items()}
                   for cut, by_code in cuts.items()} for half, cuts in rules.items()}


def gate_calls(library: dict, targets: dict, polynesian: list[str]) -> dict:
    return called(gate_rules(library, targets, polynesian))


def gate_passes(calls: dict, polynesian: list[str], need: int = POLYNESIAN_NEEDED) -> bool:
    if set(calls) != set(NEEDED) or any(set(cuts) != set(CUTS) for cuts in calls.values()):
        raise ValueError("incomplete gate: a half or a cut is missing")
    parts = [one for cuts in calls.values() for one in cuts.values()]
    if any(set(one) != set(parts[0]) or not set(one) > set(polynesian) for one in parts):
        raise ValueError("incomplete gate: a language is missing")
    return all(sum(one[c] for c in polynesian) >= need and
               not any(v for c, v in one.items() if c not in polynesian) for one in parts)


def hit_rates(calls: dict[str, bool], polynesian: list[str], n_boot: int = 2000) -> dict[str, dict]:
    """Correct calls in each group and their mean, with intervals over languages."""
    yes = np.array([calls[c] for c in polynesian], float)
    no = np.array([not v for c, v in calls.items() if c not in polynesian], float)
    r = np.random.default_rng(0)
    draws = {"polynesian": r.choice(yes, (n_boot, yes.size)).mean(1), "other": r.choice(no, (n_boot, no.size)).mean(1)}
    draws["balanced"] = (draws["polynesian"] + draws["other"]) / 2
    value = {"polynesian": yes.mean(), "other": no.mean(), "balanced": (yes.mean() + no.mean()) / 2}
    return {k: {"value": float(value[k]), "lo": spread(x)["lo"], "hi": spread(x)["hi"]} for k, x in draws.items()}


def count_labellings(library: dict, targets: dict, size: int, need: int = POLYNESIAN_NEEDED) -> tuple[int, int]:
    """In how many of all ways to label ``size`` languages "Polynesian" the gate would pass."""
    codes = list(next(iter(library.values())))
    sets = list(combinations(range(len(codes)), size))
    label = np.zeros((len(sets), len(codes)), bool)
    label[np.repeat(np.arange(len(sets)), size), np.ravel(sets)] = True
    ok = np.ones(len(sets), bool)
    for half, cuts in targets.items():
        for cut, aims in cuts.items():
            hit = np.zeros_like(label)
            for i, code in enumerate(codes):
                hits = np.zeros(len(sets), int)
                for t in aims[code]:
                    hits += _not_killed(library[cut], codes, i, t, label)
                hit[:, i] = hits >= NEEDED[half][0]
            ok &= ((hit & label).sum(1) >= need) & ~(hit & ~label).any(1)
    return int(ok.sum()), len(sets)


def _not_killed(lib: dict, codes: list[str], i: int, target: np.ndarray, label: np.ndarray) -> np.ndarray:
    """``judge`` for one target and many labellings at once."""
    d = [difference(lib[c], target) for c in codes]
    lo, hi = np.array([x["lo_sign"] for x in d]), np.array([x["hi_sign"] for x in d])
    g = np.array([gain(lib[c], target) for c in codes])
    pol, oth = label.copy(), ~label
    pol[:, i] = oth[:, i] = False
    k3 = (oth & (hi >= 0)).any(1)
    k2 = ~(pol & (hi >= 0)).any(1) | ~(pol & (lo <= 0)).any(1)
    alive = ~k2 & ~k3
    for rows in np.array_split(np.flatnonzero(alive), max(1, alive.sum() // 2000)):
        if rows.size:
            low = np.percentile(pol[rows] @ g / pol[rows].sum(1, keepdims=True), 2.5, axis=1)
            alive[rows] = low > 0
            for r in rows[np.abs(low) <= DOUBT]:  # too close to 0: the same exact answer as in judge
                alive[r] = mean_gain([lib[c] for c, in_group in zip(codes, pol[r]) if in_group], target)["lo_sign"] > 0
    return alive


# ------------------------------------------------------------------------------------------
# verdicts
# ------------------------------------------------------------------------------------------

def seed_verdict(gate_ok: bool, by_cut: dict | None) -> str:
    if not gate_ok:
        return NOT_VALIDATED
    return NOT_EVIDENCE if any(any_met(j) for j in by_cut.values()) else OPEN


def final_verdict(verdicts: list[str]) -> str:
    return verdicts[0] if len(set(verdicts)) == 1 else UNDECIDED


# ------------------------------------------------------------------------------------------
# the run
# ------------------------------------------------------------------------------------------

@dataclass
class Inputs:
    languages: dict[str, dict[str, Corpus]]  # code -> cut -> text
    genres: dict[str, dict[str, Corpus]]
    tablets: dict[str, Corpus]  # transcription -> tablets


def load_inputs() -> Inputs:
    return Inputs(
        {c: {cut: load_cut(c, cut) for cut in CUTS} for c in LANGUAGES},
        {g: {cut: load_genre(g, blank_breaks=True, fix_cleaning=True, nucleus=cut) for cut in CUTS} for g in GENRES},
        {v: load_corpus(v) for v in VERSIONS})


def design_sha256(path: Path = DESIGN) -> str:
    """Hash of the rules. Refuses if git does not hold exactly this version of the file."""
    def git(*args: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", *args, "--", path.name], cwd=path.parent, capture_output=True, text=True)
    tracked, status = git("ls-files", "--error-unmatch"), git("status", "--porcelain")
    if tracked.returncode or status.returncode or status.stdout.strip():
        raise RuntimeError(f"{path.name} is not committed in its present form: commit the rules before a run")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def uncommitted_code(package: Path = PACKAGE) -> list[str] | None:
    """Code files that differ from the commit named in the provenance, or None if git cannot tell. The
    provenance's own ``git_dirty`` also counts new results, so it is true as soon as a run has saved one."""
    got = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all", "--", "."], cwd=package,
                         capture_output=True, text=True)
    return sorted(line[3:] for line in got.stdout.splitlines()) if got.returncode == 0 else None


def check_rules_unchanged(sha: str) -> None:
    """The first run on real texts fixes the rules. Its provenance is saved before anything is measured,
    so a run that was interrupted counts too."""
    for path in sorted(results.RESULTS.glob("*plain-rates-seed*/provenance.json")):
        cfg = json.loads(path.read_text())["config"]
        if not cfg["made_up_inputs"] and cfg["design_sha256"] != sha:
            raise RuntimeError(f"the rules were fixed by run {path.parent.name} and may not change after it")


def code_sha256(package: Path = PACKAGE) -> str:
    """One hash for the names and contents of all Python files of the package."""
    files = {p.relative_to(package).as_posix(): p for p in package.rglob("*.py")}
    return hashlib.sha256(b"".join(f"{name}\0".encode() + hashlib.sha256(files[name].read_bytes()).digest()
                                   for name in sorted(files))).hexdigest()


def identity(n_boot: int, inputs: Inputs, made_up: bool) -> dict:
    """Everything that must be the same in two runs before their seeds may be combined."""
    texts = [(kind, code, cut, c.lines) for kind, group in (("text", inputs.languages), ("genre", inputs.genres))
             for code, cuts in group.items() for cut, c in cuts.items()]
    texts += [("tablets", v, "-", c.lines) for v, c in inputs.tablets.items()]
    texts_sha = hashlib.sha256(b"".join(hashlib.sha256(json.dumps(x).encode()).digest() for x in texts)).hexdigest()
    return {"n_boot": n_boot, "window": WINDOW, "n_scripts": N_SCRIPTS, "design_sha256": design_sha256(),
            "code_sha256": code_sha256(), "inputs_sha256": texts_sha, "data_fingerprint": data_fingerprint(),
            "made_up_inputs": made_up, "python": platform.python_version(), "numpy": np.__version__,
            "pykakasi": version("pykakasi"), "uncommitted_code": uncommitted_code()}


def check_draws(n_boot: int, made_up: bool) -> None:
    if not made_up and n_boot != N_BOOT:
        raise ValueError(f"a run on real texts has {N_BOOT} pseudo-texts for each text, not {n_boot}")


def checked_config(seed: int, n_boot: int, inputs: Inputs, made_up: bool) -> dict:
    """The settings of a run that may be saved. A run on real texts needs the registered number of draws,
    committed code and the rules of any earlier real run."""
    check_draws(n_boot, made_up)
    check_inputs(inputs)
    config = {"seed": seed, **identity(n_boot, inputs, made_up)}
    if not made_up:
        if config["uncommitted_code"] != []:
            raise RuntimeError("the code is not committed in its present form: commit it before a run")
        check_rules_unchanged(config["design_sha256"])
    return config


def prepare(seed: int, n_boot: int, inputs: Inputs | None) -> tuple[Inputs, dict]:
    """The texts and settings of a run. Without ``inputs`` it is a run on real texts."""
    made_up = inputs is not None
    check_draws(n_boot, made_up)  # before the texts are opened
    inputs = inputs or load_inputs()
    return inputs, checked_config(seed, n_boot, inputs, made_up)


def _measure(job: tuple) -> dict[str, np.ndarray]:
    corpus, n_boot, name, lines_name, shuffled = job
    return measure(corpus, n_boot, stream(*name), shuffled, stream(*lines_name) if lines_name else None)


def check_inputs(inputs: Inputs) -> None:
    wanted = {"language": (inputs.languages, POLYNESIAN + OTHER), "genre text": (inputs.genres, list(GENRES)),
              "transcription": (inputs.tablets, list(VERSIONS))}
    for what, (have, need) in wanted.items():
        if set(have) != set(need):
            raise ValueError(f"incomplete input, {what}: {', '.join(sorted(set(have) ^ set(need)))}")
    for code, cuts in {**inputs.languages, **inputs.genres}.items():
        if set(cuts) != set(CUTS):
            raise ValueError(f"incomplete input, {code}: a cut is missing")


def known_names() -> list[str]:
    """All series of a benchmark run."""
    places = [f"{cut}/{code}" for cut in CUTS for code in POLYNESIAN + OTHER]
    return ([f"text/{p}/{k}" for p in places for k in KINDS] + [f"null/{p}" for p in places]
            + [f"{half}/{p}/{j}" for half, (_, total) in NEEDED.items() for p in places for j in range(total)])


def tablet_names() -> list[str]:
    """All series of a run on the tablets."""
    return ([f"tablets/{v}/{k}" for v in VERSIONS for k in KINDS]
            + [f"genre/{cut}/{g}/{k}" for cut in CUTS for g in GENRES for k in KINDS[:2]])


def _collect(jobs: list[tuple], names: list[dict[str, str]]) -> dict[str, np.ndarray]:
    return {name[k]: x for got, name in zip(pmap(_measure, jobs), names, strict=True)
            for k, x in got.items() if k in name}


def measure_known(inputs: Inputs, seed: int, n_boot: int) -> dict[str, np.ndarray]:
    """The comparison texts, every language as a target (as it is and in fake scripts) and its shuffled
    copy as a target."""
    jobs, names = [], []
    for code, texts in inputs.languages.items():
        fakes = fake_scripts(code, texts, seed)
        for cut, corpus in texts.items():
            name, place = cut_name(code, cut), f"{cut}/{code}"
            jobs += [(corpus, n_boot, (seed, "text", code, name), (seed, "lines", code, name), True),
                     (corpus, n_boot, (seed, "null", code, name), None, True),
                     (corpus, n_boot, (seed, "target", code, name), None, False)]
            names += [{k: f"text/{place}/{k}" for k in KINDS}, {"shuffled": f"null/{place}"}, {"aa": f"plain/{place}/0"}]
            jobs += [(f.corpus, n_boot, (seed, "target", code, name, j), None, False) for j, f in enumerate(fakes[cut])]
            names += [{"aa": f"fake/{place}/{j}"} for j in range(len(fakes[cut]))]
    return _collect(jobs, names)


def measure_tablets(inputs: Inputs, seed: int, n_boot: int) -> dict[str, np.ndarray]:
    jobs = [(c, n_boot, (seed, "tablets", v, "-"), (seed, "lines", v, "-"), True) for v, c in inputs.tablets.items()]
    names = [{k: f"tablets/{v}/{k}" for k in KINDS} for v in inputs.tablets]
    for g, texts in inputs.genres.items():
        jobs += [(texts[cut], n_boot, (seed, "text", g, cut), None, True) for cut in CUTS]
        names += [{k: f"genre/{cut}/{g}/{k}" for k in KINDS} for cut in CUTS]
    return _collect(jobs, names)


def check_series(series: dict[str, np.ndarray], names: list[str], n_boot: int) -> None:
    wrong = sorted(set(series) ^ set(names))
    if wrong:
        raise ValueError(f"missing or unknown series: {', '.join(wrong[:5])}")
    for name, x in series.items():
        if x.shape != (n_boot,) or not np.isfinite(x).all() or x.min() < 0 or x.max() > 1:
            raise ValueError(f"{name} does not hold {n_boot} rates between 0 and 1")


def read_series(run: Path, names: list[str], n_boot: int) -> dict:
    """The checked samples of a run, as a tree in the registered order."""
    with np.load(run / "series.npz") as f:
        series = {k: f[k] for k in f.files}
    check_series(series, names, n_boot)
    tree: dict = {}
    for name in names:
        *path, last = name.split("/")
        node = tree
        for part in path:
            node = node.setdefault(part, {})
        node[last] = series[name]
    return tree


def judge_all(library: dict, target: np.ndarray) -> dict:
    """K1 to K3 against the full panel, as for the tablets."""
    return judge(target, {c: library[c] for c in POLYNESIAN}, {c: library[c] for c in OTHER})


def run_gate(series: dict, seed: int) -> dict:
    """The whole gate record, from the stored samples."""
    library, null = series["text"], series["null"]
    targets = {h: {cut: {c: list(s.values()) for c, s in one.items()} for cut, one in series[h].items()} for h in NEEDED}
    records = gate_rules(library, targets, POLYNESIAN)
    calls = called(records)
    passed, total = count_labellings(library, targets, len(POLYNESIAN))
    shuffled = gate_rules(library, {"plain": {cut: {c: [t] for c, t in null[cut].items()} for cut in CUTS}}, POLYNESIAN)
    return {"passed": gate_passes(calls, POLYNESIAN), "calls": calls,
            "hit_rates": {h: {c: hit_rates(one, POLYNESIAN) for c, one in cuts.items()} for h, cuts in calls.items()},
            "labellings": {"passed": passed, "total": total}, "records": records,
            "shuffled_targets": {cut: {c: r[0] for c, r in one.items()} for cut, one in shuffled["plain"].items()},
            "scripts": {c: [d.as_dict() for d in script_rules(c, seed)] for c in POLYNESIAN + OTHER},
            "rates": {cut: {c: _spreads(s) for c, s in lib.items()} for cut, lib in library.items()}}


def run_benchmark(inputs: Inputs, config: dict) -> Path:
    """The gate: measures, saves the samples and then the record that follows from them. It checks the
    settings again, because it can be called without ``prepare``."""
    if checked_config(config["seed"], config["n_boot"], inputs, config["made_up_inputs"]) != config:
        raise RuntimeError("these settings do not belong to these texts and this code")
    if not all(cipher_changes_nothing(c) for texts in inputs.languages.values() for c in texts.values()):
        raise RuntimeError("a one-to-one cipher changed a rate: the code is wrong")
    run = new_run(f"benchmark-plain-rates-seed{config['seed']}", config)  # from here on the rules are fixed
    names, n_boot = known_names(), config["n_boot"]
    save_series(run, measure_known(inputs, config["seed"], n_boot))
    gate = run_gate(read_series(run, names, n_boot), config["seed"])
    save(run, "gate.json", gate | {"config": config})
    save(run, "report.md", benchmark_report(gate, config))
    mark_latest(run, "benchmark-plain-rates")
    return run


def benchmark_engine(seed: int = 0, quick: bool = False) -> str:
    """``rongolab benchmark --engines plain-rates``. There is no quick version of the gate."""
    return str(run_benchmark(*prepare(seed, 100 if quick else N_BOOT, None)))


def check_folder(run: Path, config: dict, *files: str) -> None:
    for name in ("provenance.json", "report.md", *files):
        if not (run / name).exists():
            raise RuntimeError(f"{run.name}: {name} is missing, so this run does not exist or is not complete")
    if json.loads((run / "provenance.json").read_text())["config"] != config:
        raise RuntimeError(f"{run.name}: its provenance belongs to another run")


def check_replay(run: Path, saved: dict, again: dict) -> None:
    """What was saved must be exactly what the stored samples give."""
    for key, value in json.loads(json.dumps(again, default=float)).items():
        if saved.get(key) != value:
            raise RuntimeError(f"{run.name}: the saved {key} do not follow from its samples")


def check_report(run: Path, text: str) -> None:
    if (run / "report.md").read_text() != text:
        raise RuntimeError(f"{run.name}: its report.md does not follow from its samples")


def read_gate(run: Path, config: dict) -> tuple[dict, dict]:
    """The checked record of a benchmark run, and its comparison texts."""
    check_folder(run, config, "series.npz", "gate.json")
    gate = json.loads((run / "gate.json").read_text())
    series = read_series(run, known_names(), config["n_boot"])
    check_replay(run, gate, run_gate(series, config["seed"]) | {"config": config})
    check_report(run, benchmark_report(gate, config))
    return gate, series["text"]


def assess(run: Path, gate: dict, library: dict, n_boot: int) -> dict:
    """Everything about the tablets that follows from the stored samples. Nothing if the gate failed."""
    found = compare_tablets(library, read_series(run, tablet_names(), n_boot)) if gate["passed"] else {"tablets": None}
    judged = found["tablets"]
    return found | {"verdicts": {v: seed_verdict(gate["passed"], judged[v] if judged else None) for v in VERSIONS},
                    "reasons": {v: _why(judged[v]) if judged else "gate failed" for v in VERSIONS}}


def load_partner(name: str, mine: dict, seed: int) -> dict:
    """The finished run of the other registered seed, worked out again from its samples. Refuses if
    anything but the seed differs, if a file is missing, if a saved result or report does not follow, or
    if that run already has a final verdict."""
    run = results.RESULTS / Path(name).name
    if not (run / "plain_rates.json").exists():
        raise RuntimeError(f"{run.name}: plain_rates.json is missing, so this run does not exist or is not complete")
    done = json.loads((run / "plain_rates.json").read_text())
    config = done["config"]
    if {seed, config["seed"]} != {0, 1}:
        raise RuntimeError(f"{run.name} has seed {config['seed']}: only seeds 0 and 1 are combined")
    other = [k for k in sorted({*mine, *config} - {"seed"}) if k not in mine or k not in config or mine[k] != config[k]]
    if other:
        raise RuntimeError(f"{run.name} differs in {', '.join(other)}: its seed cannot be combined with this run")
    if done["final"] is not None:
        raise RuntimeError(f"{run.name} already has a final verdict: name the first run of a pair")
    gate, library = read_gate(results.RESULTS / Path(done["benchmark"]).name, config)
    check_folder(run, config, *(["series.npz"] if gate["passed"] else []))
    again = {"config": config, "benchmark": done["benchmark"], **assess(run, gate, library, config["n_boot"]), "final": None}
    check_replay(run, done, again)
    check_report(run, report(again, gate))
    return summary(run.name, done, gate)


def influence(library: dict, target: np.ndarray) -> dict:
    """What K1 rests on: each language's gain, M without it, and each control's gain minus M."""
    pol = {c: library[c] for c in POLYNESIAN}
    return {"gains": {c: mean_gain([s], target) for c, s in pol.items()},
            "M_without": {c: mean_gain([s for x, s in pol.items() if x != c], target) for c in pol},
            "control_minus_M": {c: mean_gain(list(pol.values()), target, minus=library[c]) for c in CONTROLS}}


def compare_tablets(library: dict, series: dict) -> dict:
    """The rules, and everything that is only reported, for the tablets."""
    tablets, genres = series["tablets"], series["genre"]
    out: dict = {k: {v: {} for v in tablets} for k in
                 ("tablets", "shuffled_tablets", "influence", "genre_texts_reaching_tablets")}
    for v, t in tablets.items():
        for cut in CUTS:
            lib, aa = library[cut], t["aa"]
            j = judge_all(lib, aa)
            for kind in ("shuffled", "shuffled_lines"):
                j[f"D_{kind}"] = {c: difference(s, aa, kind) for c, s in lib.items()}
            j["D_genre"] = {g: difference(s, aa) for g, s in genres[cut].items()}
            out["tablets"][v][cut] = j
            out["shuffled_tablets"][v][cut] = judge_all(lib, t["shuffled"])
            out["influence"][v][cut] = influence(lib, aa)
            out["genre_texts_reaching_tablets"][v][cut] = [g for g, d in j["D_genre"].items() if d["hi_sign"] >= 0]
    out["tablet_rates"] = {v: _spreads(s) for v, s in tablets.items()}
    out["genre_rates"] = {cut: {g: _spreads(s) for g, s in one.items()} for cut, one in genres.items()}
    return out


def summary(name: str, out: dict, gate: dict) -> dict:
    """What the paired report shows about one seed."""
    return {"run": name, "benchmark": out["benchmark"], "verdicts": out["verdicts"], "reasons": out["reasons"],
            "accuracy": {h: {cut: x["balanced"] for cut, x in cuts.items()} for h, cuts in gate["hit_rates"].items()},
            "flags": {v: _flags(out, v) if out["tablets"] else "skipped" for v in out["verdicts"]}}


def pair(seeds: dict[str, dict]) -> dict:
    return {"seeds": seeds, "verdicts": {v: final_verdict([s["verdicts"][v] for s in seeds.values()])
                                         for v in next(iter(seeds.values()))["verdicts"]}}


def run_plain_rates(seed: int = 0, partner: str | None = None, n_boot: int | None = None,
                    inputs: Inputs | None = None) -> str:
    """The gate, then the tablets. ``partner`` names the finished run of the other registered seed."""
    inputs, config = prepare(seed, n_boot or N_BOOT, inputs)
    other = load_partner(partner, config, seed) if partner else None
    benchmark = run_benchmark(inputs, config)
    gate, library = read_gate(benchmark, config)  # what is on disk decides, not what is in memory

    run = new_run(f"plain-rates-seed{seed}", config)
    if gate["passed"]:
        save_series(run, measure_tablets(inputs, seed, config["n_boot"]))
    out = {"config": config, "benchmark": benchmark.name, **assess(run, gate, library, config["n_boot"]), "final": None}
    if other:
        seeds = {seed: summary(run.name, out, gate), 1 - seed: other}
        out["final"] = pair({str(s): seeds[s] for s in sorted(seeds)})
    save(run, "report.md", report(out, gate))
    save(run, "plain_rates.json", out)  # last: a run without this file is not complete
    mark_latest(run, "plain-rates")
    return str(run)


def save_series(run: Path, series: dict[str, np.ndarray]) -> None:
    """All pseudo-text rates, under names like ``text/mora/rap/aa`` or ``fake/mora/rap/3``. They are
    checked when they are read back, which every run does before it uses them."""
    np.savez_compressed(run / "series.npz", **series)


def _spreads(series: dict) -> dict:
    return {k: spread(x) for k, x in series.items()}


# ------------------------------------------------------------------------------------------
# report
# ------------------------------------------------------------------------------------------

def _end(x: float, sign: int | None = None) -> str:
    text = f"{x:.4f}"
    if float(text) == 0:
        return {1: "+0.0000", -1: "−0.0000"}.get(sign, "0.0000")
    return text.replace("-", "−")


def _f(s: dict) -> str:
    mid = f"{_end(s['median'])} " if "median" in s else f"{s['value']:.2f} "
    return mid + f"[{_end(s['lo'], s.get('lo_sign'))}, {_end(s['hi'], s.get('hi_sign'))}]"


def _d(s: dict) -> str:
    """An interval of D, with its place relative to 0."""
    return f"{_f(s)} {'below' if s['hi_sign'] < 0 else 'above' if s['lo_sign'] > 0 else 'includes 0'}"


def _name(code: str) -> str:
    return LANGUAGES[code].name if code in LANGUAGES else code


def _setting(cfg: dict) -> str:
    code = cfg["uncommitted_code"]
    state = ("unknown whether all was committed" if code is None else "all committed" if not code else
             "not committed: " + ", ".join(f"`{x}`" for x in code))
    return (f"Seed {cfg['seed']}, {cfg['n_boot']} pseudo-texts for each text and cut. Values are medians with 95% "
            f"intervals. A limit shown as +0.0000 or −0.0000 is not 0, only small. Rules: "
            f"`{DESIGN.relative_to(ROOT)}` (SHA-256 `{cfg['design_sha256'][:16]}`). Code: {state} "
            f"(`code_sha256` `{cfg['code_sha256'][:16]}`)."
            + (" **Made-up texts: this is a test and not a result.**" if cfg["made_up_inputs"] else ""))


def _why(judged: dict) -> str:
    """The rules one transcription meets, by cut."""
    parts = []
    for cut, j in judged.items():
        for k in rules_met(j):
            detail = {"K1": f"M {_f(j['M'])}", "K2": f"tablets {j['K2'].get('side')} all seven",
                      "K3": "reached by " + ", ".join(j["K3"].get("texts", []))}[k]
            parts.append(f"{k} in {cut} ({detail})")
    return "; ".join(parts) or "no rule met"


def _control_lines(out: dict, rates: dict) -> list[str]:
    lines = []
    for c in CONTROLS:
        aa = ", ".join(f"{cut} {_f(rates[cut][c]['aa'])}" for cut in CUTS)
        if out["tablets"]:
            hits = [f"{v} ({cut})" for v, cuts in out["tablets"].items() for cut, j in cuts.items() if c in j["K3"]["texts"]]
            k3 = f"reaches the tablets in {', '.join(hits)}" if hits else "does not reach the tablets"
            same = [f"{v} ({cut})" for v, cuts in out["influence"].items() for cut, i in cuts.items()
                    if i["control_minus_M"][c]["hi_sign"] >= 0]
            tail = k3 + ("; no gain advantage (K1's measure) over this control established in " + ", ".join(same)
                         if same else "; its gain is always clearly below the Polynesian average")
        else:
            tail = "not compared with the tablets"
        lines.append(f"* {_name(c)} (`{c}`): AA {aa}; {tail}.")
    return lines


def _flags(out: dict, v: str) -> str:
    reach = out["genre_texts_reaching_tablets"][v]
    found = [f"{label} ({', '.join(cut for cut in CUTS if g in reach[cut])})" for g, label in FLAGGED.items()
             if any(g in reach[cut] for cut in CUTS)]
    return "**reached by the " + " and the ".join(found) + "**" if found else "none"


def gate_report(gate: dict) -> list[str]:
    md = [f"**Gate (lab rule 3): {'passed' if gate['passed'] else 'failed'}.** Each known language takes a turn as the target.",
          "", "| Target | Cut | Polynesian called | Others called | Hit rate, Polynesian | Hit rate, others | "
          "Balanced accuracy (chance 0.50) |", "|---" * 7 + "|"]
    for half, cuts in gate["calls"].items():
        for cut, one in cuts.items():
            h = gate["hit_rates"][half][cut]
            yes, no = [c for c in POLYNESIAN if one[c]], [c for c in OTHER if one[c]]
            rates = " | ".join(f"{h[k]['value']:.2f} [{h[k]['lo']:.2f}, {h[k]['hi']:.2f}]" for k in ("polynesian", "other", "balanced"))
            md.append(f"| {'as it is' if half == 'plain' else 'in fake scripts'} | {cut} | {len(yes)} of {len(POLYNESIAN)} "
                      f"({', '.join(yes) or 'none'}) | {len(no)} of {len(OTHER)} ({', '.join(no) or 'none'}) | {rates} |")
    n = gate["labellings"]
    md += ["", f"Needed in every row: at least {POLYNESIAN_NEEDED} Polynesian and no other language. The gate would also pass "
           f"with {n['passed']:,} of {n['total']:,} ways to label seven languages as Polynesian (not a p-value). The "
           "intervals describe these 16 languages only. A one-to-one cipher changes no rate.", "",
           "Rules met by each target. For fake scripts: scripts that meet no rule, of ten, then how many meet each rule. "
           "Details for every script are in `gate.json` of the benchmark run.", "",
           "| Target | " + " | ".join(f"{'as it is' if h == 'plain' else 'fake scripts'}, {c}" for h in gate["records"] for c in CUTS)
           + " | " + " | ".join(f"shuffled copy, {c}" for c in CUTS) + " |", "|---" * 7 + "|"]
    for code in POLYNESIAN + OTHER:
        cells = []
        for half, cuts in gate["records"].items():
            for cut in CUTS:
                rs = cuts[cut][code]
                n_met = {k: sum(k in r["met"] for r in rs) for k in RULES}
                if half == "plain":
                    cells.append(_one(rs[0]))
                else:
                    cells.append(f"{sum(not r['met'] for r in rs)}; " + (", ".join(f"{k} {n_met[k]}" for k in RULES if n_met[k]) or "none"))
        cells += [_one(gate["shuffled_targets"][cut][code]) for cut in CUTS]
        md.append(f"| {code} | " + " | ".join(cells) + " |")
    return md


def benchmark_report(gate: dict, config: dict) -> str:
    return "\n".join(["# H5 benchmark: does the plain AA rate recognise known languages?", "", _setting(config), "",
                      *gate_report(gate)]) + "\n"


def _one(rec: dict) -> str:
    detail = {"K1": "", "K2": f" ({rec['side']})", "K3": f" ({', '.join(rec['texts'])})"}
    return ", ".join(k + detail[k] for k in rec["met"]) or "none"


MEANING = """"Not evidence" means that the match did not pass this test with these texts, so the plain AA rate may not be quoted \
as an argument for a Polynesian-type language on this basis. It does not show that the tablets are not Polynesian. "Still \
open" means that no rule was met and nothing more. If the gate failed, the comparison with the tablets is not validated. \
"Undecided" means that the two registered seeds gave different labels. Decisions use the paired series of sampled tablet \
rates, so no verdict says anything about the order of the signs, about syllables, or about language family."""


def _accuracy(balanced: dict) -> str:
    return "; ".join(f"{'as it is' if h == 'plain' else 'fake scripts'}, {cut} {x['value']:.2f} [{x['lo']:.2f}, {x['hi']:.2f}]"
                     for h, cuts in balanced.items() for cut, x in cuts.items())


def paired_report(final: dict) -> list[str]:
    """The final verdict with everything each seed found."""
    seeds, verdicts = final["seeds"], final["verdicts"]
    md = ["", "**Final verdict**", "",
          "| Transcription | Final | " + " | ".join(f"Seed {s}" for s in seeds) + " |", "|---" * (2 + len(seeds)) + "|"]
    for v, final_label in verdicts.items():
        cells = [f"{x['verdicts'][v]}: {x['reasons'][v]}. Genre texts that speak against a wider claim: {x['flags'][v]}"
                 for x in seeds.values()]
        md.append(f"| {v} | **{final_label}** | " + " | ".join(cells) + " |")
    md += ["", *(f"* Seed {s}: [`{x['run']}`](../{x['run']}/report.md), benchmark [`{x['benchmark']}`]"
                 f"(../{x['benchmark']}/report.md). Balanced accuracy, chance 0.50: {_accuracy(x['accuracy'])}."
                 for s, x in seeds.items())]
    if len(set(verdicts.values())) > 1:
        md += ["", "The final verdict is **transcription-dependent** (lab rule 6)."]
    return md


def report(out: dict, gate: dict) -> str:
    cfg, rates, judged = out["config"], gate["rates"], out["tablets"]
    accuracy = _accuracy({h: {cut: x["balanced"] for cut, x in cuts.items()} for h, cuts in gate["hit_rates"].items()})
    md = ["# H5: can the tablets' plain AA rate be used as an argument for a Polynesian-type language?", "", _setting(cfg), "",
          "**Control languages** (lab rule 4):", "", *_control_lines(out, rates), "", "## Verdicts", "",
          f"Benchmark `{out['benchmark']}`: gate {'passed' if gate['passed'] else 'failed'}. Balanced accuracy, chance 0.50: "
          f"{accuracy}.", "", "| Transcription | This seed | Why | Genre texts that speak against a wider claim |", "|---|---|---|---|"]
    for v, verdict in out["verdicts"].items():
        md.append(f"| {v} | **{verdict}** | {out['reasons'][v]} | {_flags(out, v) if judged else 'skipped'} |")
    if len(set(out["verdicts"].values())) > 1:
        md += ["", "The verdict of this seed is **transcription-dependent** (lab rule 6)."]
    if out["final"]:
        md += paired_report(out["final"])
    md += ["", MEANING, ""]
    if judged:
        result = lambda j: {cut: rules_met(x) for cut, x in j.items()}
        same = [v for v in judged if result(judged[v]) == result(out["shuffled_tablets"][v])]
        differ = [v for v in judged if v not in same]
        md += ["**Do the same rules fire in each cut after the tablets are shuffled?** "
               + (f"Shuffled tablets get the same result as the real ones: {', '.join(same)}. " if same else "")
               + (f"They get another result: {', '.join(differ)}. " if differ else "")
               + "Agreement does not establish order independence, and disagreement does not show the cause. This is a "
               "check and not a rule.", "", "| Transcription | Real tablets | Shuffled tablets |", "|---|---|---|"]
        md += [f"| {v} | {_why(judged[v])} | {_why(out['shuffled_tablets'][v])} |" for v in judged]
        md.append("")
    else:
        md += ["**Skipped because the gate failed:** rates of the tablets and the genre texts, every comparison with the "
               "tablets, the shuffled tablets, and the flags for the genre texts.", ""]
    md += ["## Gate", "", *gate_report(gate), "", "## Rates", "",
           "| Text | Cut | AA | AA, shuffled | AA, shuffled within lines |", "|---|---|---|---|---|"]
    row = lambda name, cut, s: (f"| {name} | {cut} | {_f(s['aa'])} | {_f(s['shuffled'])} | "
                                f"{_f(s['shuffled_lines']) if 'shuffled_lines' in s else '–'} |")
    md += [row(f"tablets {v}", "–", s) for v, s in out.get("tablet_rates", {}).items()]
    md += [row(_name(c), cut, rates[cut][c]) for c in POLYNESIAN + OTHER for cut in CUTS]
    if judged:
        md += [row(f"{g} (reported only)", cut, out["genre_rates"][cut][g]) for g in out["genre_rates"][CUTS[0]] for cut in CUTS]
        for v in judged:
            md += tablet_report(out, v)
    return "\n".join(md) + "\n"


def tablet_report(out: dict, v: str) -> list[str]:
    cuts, inf = out["tablets"][v], out["influence"][v]
    md = ["", f"## Tablets, {v}", "", "M, the average gain (above 0: real Polynesian text is closer than shuffled text): "
          + ", ".join(f"{cut} {_f(j['M'])}" for cut, j in cuts.items()) + ".", "",
          "| Gain | " + " | ".join(f"{cut}, its own gain | {cut}, M without it" for cut in CUTS) + " |", "|---" * 5 + "|"]
    md += [f"| {_name(c)} | " + " | ".join(f"{_f(inf[k]['gains'][c])} | {_f(inf[k]['M_without'][c])}" for k in CUTS) + " |"
           for c in POLYNESIAN]
    md += ["", "Gain of each control minus M (upper limit 0 or more: no gain advantage over this control established): "
           + "; ".join(f"{_name(c)} " + ", ".join(f"{_f(inf[k]['control_minus_M'][c])} ({k})" for k in CUTS) for c in CONTROLS) + ".",
           "", "D = rate of the text minus rate of the tablets.", "",
           "| Text | " + " | ".join(f"D, {cut} | D of the shuffled copy, {cut}" for cut in CUTS) + " |", "|---" * 5 + "|"]
    md += [f"| {_name(c)} | " + " | ".join(f"{_d(cuts[k]['D'][c])} | {_d(cuts[k]['D_shuffled'][c])}" for k in CUTS) + " |"
           for c in POLYNESIAN + OTHER]
    md += [f"| {g} (reported only) | " + " | ".join(f"{_d(cuts[k]['D_genre'][g])} | –" for k in CUTS) + " |"
           for g in cuts[CUTS[0]]["D_genre"]]
    fits = {kind: [c for c in OTHER if any(j[kind][c]["lo_sign"] <= 0 <= j[kind][c]["hi_sign"] for j in cuts.values())]
            for kind in ("D_shuffled", "D_shuffled_lines")}
    reach = out["genre_texts_reaching_tablets"][v]
    md += ["", "Other texts, shuffled within lines, D: " + "; ".join(
               f"{c} " + ", ".join(f"{_d(cuts[k]['D_shuffled_lines'][c])} ({k})" for k in CUTS) for c in OTHER) + ".",
           "", "Other texts whose interval of D includes 0 in at least one cut when shuffled: "
           f"{', '.join(fits['D_shuffled']) or 'none'}; when shuffled within lines: {', '.join(fits['D_shuffled_lines']) or 'none'}.",
           "", "Genre texts that reach the tablets (reported only, no rule uses them): "
           + "; ".join(f"{cut} {', '.join(reach[cut]) or 'none'}" for cut in CUTS) + "."]
    return md
