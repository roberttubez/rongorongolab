"""Build the website's data files from the lab's results.

    .venv/bin/python -P site/build.py

Reads (never writes) results/, Codex's studio worktree and the orchestrator database, and writes
site/public/data/. Every number on the site comes from these files; the page only formats them.
Images are not copied: the page links Wikimedia Commons originals with their credits.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import re
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
STUDIO = ROOT / "worktrees" / "studio"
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
FREE = re.compile(r"^(Public domain|No restrictions|CC0|CC BY(-SA)? [0-9.]+)$")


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
    out = {"seeds": r["seeds"], "units": units, "source": "worktrees/studio (branch agent/codex)"}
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


def strip_html(s: str | None) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def photos() -> dict:
    cat = STUDIO / "archive" / "catalog.json"
    if not cat.exists():
        return {}
    out: dict = {}
    for tab, files in load(cat).items():
        if tab not in TABLET_NAMES or not isinstance(files, dict):
            continue
        for name, m in files.items():
            lic = (m.get("LicenseShortName") or "").strip()
            if not FREE.match(lic) or not (name.startswith("Rongorongo ") or name.startswith("Barthel ")):
                continue
            title = name.rsplit(".", 1)[0]
            out.setdefault(tab, []).append({
                "title": title.replace("Rongorongo ", ""),
                "kind": "tracing" if name.startswith("Barthel ") else "photo",
                "file": name.replace(" ", "_"),
                "page": m.get("descriptionurl"),
                "width": m.get("width"), "height": m.get("height"),
                "artist": strip_html(m.get("Artist"))[:160],
                "license": lic, "license_url": m.get("LicenseUrl") or "",
            })
    for tab in out:
        out[tab].sort(key=lambda x: (x["kind"] != "photo", x["title"]))
    return out


def scoreboard() -> dict:
    sys.path.insert(0, str(ROOT))
    from orchestrator import pipeline

    path = ROOT / "orchestrator" / "state" / "lab.sqlite"
    if not path.exists():
        return {"points": {"claude": 0, "codex": 0},
                "duels": {"survived": 0, "broken": 0, "disputed": 0}, "history": []}
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    board = pipeline.scoreboard(conn)
    board["history"] = [dict(r) for r in conn.execute(
        "SELECT title, verdict, proposed_by, verified_by, created_at FROM findings "
        "WHERE title LIKE 'Duel %' ORDER BY id DESC LIMIT 20")]
    return board


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rec = latest("recurrence")
    if rec is None:
        sys.exit("no recurrence run: run `bin/rongolab recurrence` first")
    recurrence = load(rec / "recurrence.json")
    for v in recurrence["versions"]:
        shutil.copyfile(rec / f"sequences-{v}.json", OUT / f"sequences-{v}.json")
    lab = {
        "built": dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes"),
        "commit": git("rev-parse", "--short", "HEAD"),
        "tablets": TABLET_NAMES,
        "languages": LANG_NAMES,
        "claude": claude_results(),
        "codex": codex_results(),
        "codex_deltas": codex_deltas(),
        "recurrence": {"run": rec.name, **recurrence},
        "photos": photos(),
        "scoreboard": scoreboard(),
    }
    (OUT / "lab.json").write_text(json.dumps(lab, ensure_ascii=False, separators=(",", ":")))
    sizes = {p.name: f"{p.stat().st_size / 1e6:.2f} MB" for p in sorted(OUT.iterdir())}
    print(json.dumps(sizes, indent=1))


if __name__ == "__main__":
    main()
