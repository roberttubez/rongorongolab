"""Claude Code in headless mode (`claude -p`), signed in with the Claude subscription."""

from __future__ import annotations

import json

from .config import resolve
from .worker_base import Worker, WorkerResult, extract_report, rate_limit_wait, run_cli


class ClaudeWorker(Worker):
    name = "claude"

    def command(self, task: dict) -> list[str]:
        w = self.cfg["workers"]["claude"]
        cmd = [w["command"], "-p", "--output-format", "json",
               "--permission-mode", "acceptEdits",
               "--no-session-persistence",
               "--max-budget-usd", str(self.cfg["budget"].get("claude_max_usd_per_task", 2.0)),
               "--allowedTools", ",".join(w.get("allowed_tools", []))]
        if w.get("model"):
            cmd += ["--model", w["model"]]
        return cmd

    def workdir(self) -> str:
        return str(resolve(self.cfg, self.cfg["workers"]["claude"]["worktree"]))

    def run(self, prompt: str, task: dict) -> WorkerResult:
        w = self.cfg["workers"]["claude"]
        code, out, err = run_cli(self.command(task), cwd=self.workdir(),
                                 timeout=w.get("timeout_seconds", 1800), stdin=prompt)
        pause = self.cfg["retry"].get("rate_limit_pause_seconds", 3600)
        if code is None:
            return WorkerResult("timeout", text=out[-4000:] + err[-2000:])
        try:
            data = json.loads(out)
        except json.JSONDecodeError:
            wait = rate_limit_wait(out + err, pause)
            if wait:
                return WorkerResult("rate_limited", text=(out + err)[-4000:], retry_after=wait)
            return WorkerResult("error", text=f"exit {code}: non-JSON output\n{out[-3000:]}\n{err[-2000:]}")
        text = data.get("result") or ""
        usage = data.get("usage") or {}
        res = WorkerResult(
            "ok", text=text, report=extract_report(text),
            cost_usd=float(data.get("total_cost_usd") or 0.0),
            input_tokens=int(usage.get("input_tokens") or 0),
            output_tokens=int(usage.get("output_tokens") or 0),
            extra={"session_id": data.get("session_id"), "subtype": data.get("subtype")})
        if data.get("is_error") or code != 0:
            wait = rate_limit_wait(text + err, pause)
            res.status = "rate_limited" if wait else "error"
            res.retry_after = wait
            if not res.text:
                res.text = err[-3000:]
        return res
