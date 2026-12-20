"""Codex CLI in non-interactive mode (`codex exec`), signed in with the ChatGPT subscription.

Note: ChatGPT-included API credits cannot pay for API-key Codex usage, so this worker relies on
the signed-in subscription (`codex login --device-auth` on the server).
"""

from __future__ import annotations

import json
import os
import tempfile

from .config import resolve
from .worker_base import Worker, WorkerResult, extract_report, rate_limit_wait, run_cli


class CodexWorker(Worker):
    name = "codex"

    def workdir(self) -> str:
        return str(resolve(self.cfg, self.cfg["workers"]["codex"]["worktree"]))

    def command(self, prompt: str, last_message_file: str) -> list[str]:
        w = self.cfg["workers"]["codex"]
        cmd = [w["command"], "exec", "--json", "--sandbox", w.get("sandbox", "workspace-write"),
               "--cd", self.workdir(), "--output-last-message", last_message_file]
        if w.get("model"):
            cmd += ["--model", w["model"]]
        return cmd + [prompt]

    def run(self, prompt: str, task: dict) -> WorkerResult:
        w = self.cfg["workers"]["codex"]
        pause = self.cfg["retry"].get("rate_limit_pause_seconds", 3600)
        fd, last = tempfile.mkstemp(prefix="codex-last-", suffix=".txt")
        os.close(fd)
        try:
            code, out, err = run_cli(self.command(prompt, last), cwd=self.workdir(),
                                     timeout=w.get("timeout_seconds", 1800))
            final = open(last, encoding="utf-8", errors="replace").read()
        finally:
            os.unlink(last)
        if code is None:
            return WorkerResult("timeout", text=(final or out[-4000:]) + err[-2000:])
        in_tok = out_tok = 0
        messages = []
        for line in out.splitlines():
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            usage = ev.get("usage") or (ev.get("msg") or {}).get("usage") or {}
            in_tok += int(usage.get("input_tokens") or 0)
            out_tok += int(usage.get("output_tokens") or 0)
            item = ev.get("item") or ev.get("msg") or {}
            if isinstance(item, dict) and item.get("type") in ("agent_message", "assistant_message"):
                messages.append(item.get("text") or item.get("message") or "")
        text = final or (messages[-1] if messages else "")
        if code != 0:
            wait = rate_limit_wait(text + out[-4000:] + err, pause)
            return WorkerResult("rate_limited" if wait else "error",
                                text=text or err[-3000:], retry_after=wait,
                                input_tokens=in_tok, output_tokens=out_tok)
        return WorkerResult("ok", text=text, report=extract_report(text),
                            input_tokens=in_tok, output_tokens=out_tok)
