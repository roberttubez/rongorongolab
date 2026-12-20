"""Build the website's data files from the lab's results.

    .venv/bin/python -P site/build.py

Reads (never writes) results/, the included studio reports and the orchestrator database, and writes
site/public/data/. Every number on the site comes from these files; the page only formats them.
Images are not copied: the page links Wikimedia Commons originals with their credits.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
STUDIO = ROOT / "studio"
OUT = Path(__file__).resolve().parent / "public" / "data"

TABLET_NAMES = {
    "A": "Tahua", "B": "Aruku Kurenga", "C": "Mamari", "D": "Échancrée", "E": "Keiti",
    "G": "Small Santiago", "H": "Large Santiago", "K": "Small London", "N": "Small Vienna",
    "P": "Great St. Petersburg", "Q": "Small St. Petersburg", "R": "Small Washington",
    "S": "Large Washington",
}
LANG_NAMES = {
    "rap": "Rapa Nui", "mri": "Māori", "tah": "Tahitian", "haw": "Hawaiian", "rar": "Rarotongan",
    "smo": "Samoan", "ton": "Tongan", "quz": "Cusco Quechua", "quy": "Ayacucho Quechua",
    "ayr": "Aymara", "arn": "Mapudungun", "gug": "Guaraní", "fin": "Finnish", "eus": "Basque",
    "tur": "Turkish", "jpn": "Japanese",
}


def latest(kind: str) -> Path | None:
    p = RESULTS / f"latest-{kind}.txt"
    if not p.exists():
        return None
    run = RESULTS / p.read_text().strip()
    return run if run.exists() else None


def load(path: Path):
    return json.loads(path.read_text())


def git(*args: str) -> str | None:
    p = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else None


def mean_ci(d: dict) -> dict:
    return {"mean": d["mean"], "ci95": d["ci95"]}


def claude_results() -> dict:
    out: dict = {}
    b = latest("benchmark")
    if b:
        s = load(b / "structural.json")["summary"]
        d = load(b / "decipher.json")["summary"]
        out["benchmark"] = {
            "run": b.name,
            "testA": {c: {k: mean_ci(s[c][k]) for k in ("lang_ok", "group_ok", "group_ok_lolo")}
                      for c in s},
            "testB": {c: {k: mean_ci(d[c][k]) for k in d[c] if k.startswith("zgain")
                          and isinstance(d[c][k], dict) and "mean" in d[c][k]} for c in d},
        }
    st = latest("structural")
    if st:
        cl = load(st / "structural.json")["classified"]
        out["testA"] = {"run": st.name, "versions": {v: {
            "group_share": r["group_share"], "group_share_ci95": r["group_share_ci95"],
            "typicality": r["typicality_percentile"],
            "top_languages": r["top_languages"],
            "most_unusual": r["atypical_vs_nearest"]["z"][:4],
            "nearest": r["atypical_vs_nearest"]["language"],
            "without_repetition": r["without_repetition"]["group_share"],
        } for v, r in cl.items()}}
    de = latest("decipher")
    if de:
        t = load(de / "decipher.json")["table"]
        out["testB"] = {"run": de.name, "versions": {
            v: {"groups": r["zgain"]["groups"], "ranking": r["zgain"]["ranking"][:5]}
            for v, r in t.items()}}
    return out


def codex_results() -> dict | None:
    rep = STUDIO / "results" / "profiles-41-137-811" / "report.json"
    if not rep.exists():
        return None
    r = load(rep)
    units = {}
    for unit in r["results"]:
        b = r["benchmark"][unit]
        units[unit] = {
            "verdict": r["verdict"][unit],
            "benchmark": {"exact": b["exact"], "chance": b["chance"], "balanced": b["balanced"],
                          "unseen": b["unseen"], "unseen_ci95": b["unseenCI"]},
        }
    out = {"seeds": r["seeds"], "units": units, "source": "studio/results/profiles-41-137-811"}
    for name in ("metric-audit", "loader-audit"):
        p = STUDIO / "results" / f"{name}.json"
        if p.exists():
            out[name.replace("-", "_")] = load(p)
    return out


def codex_deltas() -> dict:
    """Codex's contrast (South American distance minus Polynesian) per unit and transcription.

    Read from its report.md table, which states each value with its interval and order p.
    """
    p = STUDIO / "results" / "profiles-41-137-811" / "report.md"
    if not p.exists():
        return {}
    out: dict = {}
    unit = None
    for line in p.read_text().splitlines():
        if line.startswith("## "):
            unit = line[3:].strip().lower()
            out[unit] = {}
        m = re.match(r"^\|(raw|clean|simple)\|(\d+)\|([-+0-9.]+)\|\[([-+0-9.]+), ([-+0-9.]+)\]\|"
                     r"([0-9.]+)\|(True|False)\|([-+0-9.]+)\|([0-9.]+)\|", line)
        if m and unit:
            v, w, d, lo, hi, op, ctl, bg, bp = m.groups()
            out[unit][v] = {"windows": int(w), "delta": float(d), "ci95": [float(lo), float(hi)],
                            "order_p": float(op), "control_as_close": ctl == "True",
                            "blend_gain": float(bg), "blend_p": float(bp)}
    return out


REP_KEYS = ("rep1", "rep2", "rep1_excess", "rep2_excess", "rep1_excess_shuffled", "rep2_excess_shuffled")


def _iv(e: dict) -> dict:
    return {"median": e["median"], "ci95": [e["lo"], e["hi"]]}


def _flags(x, path=""):
    """Every yes/no decision in a nested decision record, keyed by its path."""
    if isinstance(x, bool):
        return {path: x}
    out = {}
    if isinstance(x, dict):
        for k, v in x.items():
            out.update(_flags(v, f"{path}/{k}" if path else k))
    return out


def h4() -> dict | None:
    """H4 (why the tablets repeat): numbers from the latest `rongolab repetition` run."""
    run = latest("repetition")
    if run is None:
        return None
    d = load(run / "repetition.json")
    if d["config"].get("k2_sampling") != "same_windows_without_refill_v1" or d["config"]["quick"]:
        sys.exit("The website requires a full paired-window repetition run.")
    s = d["summary"]
    pick = lambda e: {k: _iv(e[k]) for k in REP_KEYS if k in e}
    tablets = {}
    for v in ("raw", "clean", "simple"):
        un = s[f"tablets/{v}/unmasked"]
        loo = [s[k] for k in s if k.startswith(f"tablets/{v}/loo_")]
        tablets[v] = {
            "types": un["n_types_text"], "tokens": un["n_tokens_text"], **pick(un),
            "masked": pick(s[f"tablets/{v}/calendar_masked"]),
            "no_C": pick(s[f"tablets/{v}/no_C"]),
            "loo_medians": {k: [min(x[k]["median"] for x in loo), max(x[k]["median"] for x in loo)]
                            for k in ("rep1_excess", "rep2_excess")},
        }
    refs = [{"code": c, **info, **pick(s[f"ref/{c}/syllable"])}
            for c, info in d["texts"].items() if f"ref/{c}/syllable" in s]

    def compact(x):
        if isinstance(x, dict) and "median" in x and "lo" in x:
            return _iv(x)
        if isinstance(x, dict):
            return {k: compact(v) for k, v in x.items()}
        return x

    # The same experiment with other seeds: how many yes/no decisions come out the same.
    mine = _flags(d["decisions"])
    replication = []
    for other in sorted(RESULTS.glob("*-repetition")):
        if other == run or not (other / "repetition.json").exists():
            continue
        o = load(other / "repetition.json")
        if o["config"]["seed"] == d["config"]["seed"] or o["config"].get("quick") or {k: v for k, v in o["config"].items() if k != "seed"} != \
                {k: v for k, v in d["config"].items() if k != "seed"}:
            continue
        theirs = _flags(o["decisions"])
        shared = [k for k in mine if k in theirs]
        replication.append({"run": other.name, "seed": o["config"]["seed"], "compared": len(shared),
                            "differ": sorted(k for k in shared if mine[k] != theirs[k])})
    return {"run": run.name, "seed": d["config"]["seed"], "n_boot": d["config"]["n_boot"],
            "calendar_lines": d["config"]["calendar"], "tablet_subset": d["config"]["tablets"],
            "tablets": tablets, "refs": refs, "decisions": compact(d["decisions"]),
            "replication": replication}


def scoreboard() -> dict:
    sys.path.insert(0, str(ROOT))
    from orchestrator import pipeline

    path = ROOT / "orchestrator" / "state" / "lab.sqlite"
    if not path.exists():
        return {"points": {"claude": 0, "codex": 0},
                "duels": {"survived": 0, "broken": 0, "disputed": 0}}
    conn = sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)
    try:
        conn.row_factory = sqlite3.Row
        return pipeline.scoreboard(conn)
    finally:
        conn.close()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    source_commit = git("rev-parse", "HEAD")
    if not source_commit or git("status", "--porcelain") != "":
        sys.exit("Build from a clean Git checkout so the source commit identifies all inputs.")
    rec = latest("recurrence")
    if rec is None:
        sys.exit("no recurrence run: run `bin/rongolab recurrence` first")
    recurrence = load(rec / "recurrence.json")
    for v in recurrence["versions"]:
        shutil.copyfile(rec / f"sequences-{v}.json", OUT / f"sequences-{v}.json")
    lab = {
        "built": dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes"),
        "commit": source_commit,
        "tablets": TABLET_NAMES,
        "languages": LANG_NAMES,
        "claude": claude_results(),
        "codex": codex_results(),
        "codex_deltas": codex_deltas(),
        "recurrence": {"run": rec.name, **recurrence},
        "h4": h4(),
        "photos": load(ROOT / "site" / "commons.json"),
        "scoreboard": scoreboard(),
    }
    (OUT / "lab.json").write_text(json.dumps(lab, ensure_ascii=False, separators=(",", ":")))
    sizes = {p.name: f"{p.stat().st_size / 1e6:.2f} MB" for p in sorted(OUT.iterdir())}
    print(json.dumps(sizes, indent=1))


if __name__ == "__main__":
    main()
