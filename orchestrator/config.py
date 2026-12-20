from __future__ import annotations

import copy
import os
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = ROOT / "configs" / "orchestrator.toml"


def load_config(path: Path | str | None = None, overrides: dict | None = None) -> dict:
    cfg = tomllib.loads(Path(path or DEFAULT_CONFIG).read_text())
    if overrides:
        cfg = _merge(cfg, overrides)
    cfg["_root"] = str(ROOT)
    return cfg


def _merge(a: dict, b: dict) -> dict:
    out = copy.deepcopy(a)
    for k, v in b.items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def resolve(cfg: dict, rel: str) -> Path:
    """Absolute, normalised path. Symlinks are deliberately *not* followed: `.venv/bin/python`
    is a symlink, and following it would escape the virtualenv."""
    p = Path(rel)
    return Path(os.path.normpath(p if p.is_absolute() else Path(cfg["_root"]) / p))
