"""Deterministic experiment runner: the only place numbers come from.

Runs a whitelisted ``rongolab`` subcommand with the repository's virtualenv, inside a chosen
worktree (by default Codex's, where newly implemented code lives).
"""

from __future__ import annotations

import os
import re
import shutil
from pathlib import Path

from .config import resolve
from .worker_base import Worker, WorkerResult, run_cli

SAFE_ARG = re.compile(r"^[\w\-=.,:/]+$")


class ExperimentWorker(Worker):
    name = "experiment"

    def run(self, prompt: str, task: dict) -> WorkerResult:
        w = self.cfg["workers"]["experiment"]
        payload = task.get("payload") or {}
        command = payload.get("command")
        args = [str(a) for a in payload.get("args", [])]
        if command not in w.get("allowed_commands", []):
            return WorkerResult("error", text=f"experiment command {command!r} is not allowed; "
                                              f"allowed: {w.get('allowed_commands')}",
                                extra={"permanent": True})
        bad = [a for a in args if not SAFE_ARG.match(a) or ".." in a]
        if bad:
            return WorkerResult("error", text=f"rejected unsafe arguments: {bad}",
                                extra={"permanent": True})
        where = payload.get("workdir", "codex")
        workdir = (resolve(self.cfg, self.cfg["workers"][where]["worktree"])
                   if where in ("claude", "codex") else Path(self.cfg["_root"]))
        if not workdir.exists():
            return WorkerResult("error", text=f"workdir {workdir} does not exist; run `rongo-orchestrator worktrees`")
        python = str(resolve(self.cfg, w.get("python", ".venv/bin/python")))
        env = {**os.environ, "PYTHONPATH": str(workdir), "PYTHONUNBUFFERED": "1"}
        code, out, err = run_cli([python, "-m", "rongolab.cli", command, *args], cwd=str(workdir),
                                 timeout=w.get("timeout_seconds", 7200), env=env)
        if code is None:
            return WorkerResult("timeout", text=(out + err)[-4000:])
        run_dir = next((l.strip() for l in out.splitlines() if "/results/" in l and Path(l.strip()).is_dir()), None)
        copies = []
        if run_dir:
            for name in ("claude", "codex"):  # make the results readable from both worktrees
                dest_root = resolve(self.cfg, self.cfg["workers"][name]["worktree"]) / "results"
                dest = dest_root / Path(run_dir).name
                if dest_root.parent.exists() and not dest.exists() and Path(run_dir).resolve() != dest.resolve():
                    dest_root.mkdir(exist_ok=True)
                    shutil.copytree(run_dir, dest)
                    copies.append(str(dest))
        status = "ok" if code == 0 else "error"
        report = {"status": "done" if code == 0 else "failed", "summary": f"rongolab {command} exit {code}",
                  "result_paths": [run_dir] if run_dir else [], "copies": copies}
        return WorkerResult(status, text=(out[-8000:] + ("\n" + err[-2000:] if code else "")),
                            report=report, extra={"run_dir": run_dir, "exit_code": code,
                                                  "command": command, "args": args})
