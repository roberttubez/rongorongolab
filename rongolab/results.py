"""Run directories with provenance: every result can be traced to code, data and seed."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path

from . import __version__
from .paths import DATA_RAW, RESULTS, ROOT


def _git(*args: str) -> str | None:
    try:
        p = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=10)
    except Exception:
        return None
    return p.stdout.strip() if p.returncode == 0 else None


def data_fingerprint() -> str:
    h = hashlib.sha256()
    for p in sorted(DATA_RAW.rglob("*")):
        if p.is_file() and p.name != "CHECKSUMS.sha256":
            h.update(str(p.relative_to(DATA_RAW)).encode())
            h.update(p.read_bytes())
    return h.hexdigest()[:16]


def provenance(config: dict) -> dict:
    commit = _git("rev-parse", "--verify", "HEAD")
    return {
        "created": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "rongolab_version": __version__,
        "git_commit": commit,
        "git_dirty": (bool(_git("status", "--porcelain")) if commit else None),
        "data_fingerprint": data_fingerprint(),
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "config": config,
    }


def new_run(kind: str, config: dict) -> Path:
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    run = RESULTS / f"{stamp}-{kind}"
    run.mkdir(parents=True, exist_ok=False)
    (run / "provenance.json").write_text(json.dumps(provenance(config), indent=2))
    return run


def save(run: Path, name: str, obj) -> Path:
    p = run / name
    if name.endswith(".json"):
        p.write_text(json.dumps(obj, indent=2, default=float))
    else:
        p.write_text(obj)
    return p


def mark_latest(run: Path, kind: str) -> None:
    (RESULTS / f"latest-{kind}.txt").write_text(run.name + "\n")


def latest(kind: str) -> Path | None:
    p = RESULTS / f"latest-{kind}.txt"
    if not p.exists():
        return None
    run = RESULTS / p.read_text().strip()
    return run if run.exists() else None


def write_checksums() -> Path:
    lines = []
    for p in sorted(DATA_RAW.rglob("*")):
        if p.is_file() and p.name != "CHECKSUMS.sha256":
            lines.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(DATA_RAW)}")
    out = DATA_RAW / "CHECKSUMS.sha256"
    out.write_text("\n".join(lines) + "\n")
    return out


def verify_checksums() -> list[str]:
    """Return a list of problems (empty if every raw file matches its recorded checksum)."""
    out = DATA_RAW / "CHECKSUMS.sha256"
    if not out.exists():
        return ["no CHECKSUMS.sha256; run `rongolab verify-data --write`"]
    problems = []
    for line in out.read_text().splitlines():
        digest, rel = line.split("  ", 1)
        p = DATA_RAW / rel
        if not p.exists():
            problems.append(f"missing: {rel}")
        elif hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            problems.append(f"changed: {rel}")
    return problems
