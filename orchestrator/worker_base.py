from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass, field

RATE_LIMIT = re.compile(
    r"(rate.?limit|usage limit|limit reached|too many requests|\b429\b|quota exceeded|"
    r"out of (credits|usage)|hit your limit)", re.I)
RETRY_IN = re.compile(r"(?:try again|retry|resets?)\s+in\s+(\d+)\s*(second|minute|hour)s?", re.I)


@dataclass
class WorkerResult:
    status: str  # ok | error | rate_limited | timeout
    text: str = ""
    report: dict | None = None
    cost_usd: float = 0.0
    input_tokens: int = 0
    output_tokens: int = 0
    retry_after: float | None = None
    extra: dict = field(default_factory=dict)


def extract_report(text: str) -> dict | None:
    """The last JSON object in the text that has a "status" key (fenced or bare)."""
    candidates = re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.S)
    if not candidates:
        # bare objects: scan from each '{' and try to decode
        dec = json.JSONDecoder()
        for i in [m.start() for m in re.finditer(r"\{", text)]:
            try:
                obj, _ = dec.raw_decode(text[i:])
                candidates.append(json.dumps(obj))
            except json.JSONDecodeError:
                continue
    for c in reversed(candidates):
        try:
            obj = json.loads(c)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and "status" in obj:
            return obj
    return None


def rate_limit_wait(text: str, default: float) -> float | None:
    """Seconds to wait if the text reports a usage/rate limit, else None."""
    if not RATE_LIMIT.search(text or ""):
        return None
    m = RETRY_IN.search(text)
    if m:
        n, unit = int(m.group(1)), m.group(2).lower()
        return n * {"second": 1, "minute": 60, "hour": 3600}[unit]
    return default


def run_cli(cmd: list[str], *, cwd: str, timeout: float, stdin: str | None = None,
            env: dict | None = None) -> tuple[int | None, str, str]:
    """Run a command; returns (exit code or None on timeout, stdout, stderr)."""
    try:
        p = subprocess.run(cmd, cwd=cwd, input=stdin, capture_output=True, text=True,
                           timeout=timeout, env=env)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        err = e.stderr.decode() if isinstance(e.stderr, bytes) else (e.stderr or "")
        return None, out, err
    except FileNotFoundError as e:
        return 127, "", str(e)


class Worker:
    name = "base"

    def __init__(self, cfg: dict):
        self.cfg = cfg

    def run(self, prompt: str, task: dict) -> WorkerResult:  # pragma: no cover - interface
        raise NotImplementedError
