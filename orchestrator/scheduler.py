"""Deterministic task scheduler: picks runnable tasks, enforces budgets, retries with backoff."""

from __future__ import annotations

import json
import logging
import threading
import time
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait

from . import db, pipeline
from .budget_manager import BudgetManager
from .claude_worker import ClaudeWorker
from .codex_worker import CodexWorker
from .config import resolve
from .experiment_worker import ExperimentWorker
from .worker_base import Worker, WorkerResult

log = logging.getLogger("orchestrator")

AGENTS = ("claude", "codex")


def default_workers(cfg: dict) -> dict[str, Worker]:
    return {"claude": ClaudeWorker(cfg), "codex": CodexWorker(cfg), "experiment": ExperimentWorker(cfg)}


class Scheduler:
    def __init__(self, cfg: dict, workers: dict[str, Worker] | None = None, db_path: str | None = None):
        self.cfg = cfg
        self.db_path = db_path or str(resolve(cfg, cfg["orchestrator"]["db_path"]))
        self.workers = workers or default_workers(cfg)
        self.stop_event = threading.Event()
        conn = db.connect(self.db_path)
        # crash recovery: anything left "running" by a dead process goes back to the queue
        n = conn.execute("UPDATE tasks SET status='pending' WHERE status='running'").rowcount
        conn.commit()
        if n:
            log.warning("recovered %d task(s) left running by a previous process", n)
        conn.close()

    # --- selection ----------------------------------------------------------------------------
    def _claim(self, conn, worker: str) -> dict | None:
        if db.get_setting(conn, "paused", "0") == "1" or db.get_setting(conn, f"paused:{worker}", "0") == "1":
            return None
        if worker != "orchestrator":
            ok, why = BudgetManager(conn, self.cfg).can_run(worker)
            if not ok:
                log.info("skip %s: %s", worker, why)
                return None
        row = conn.execute(
            """SELECT * FROM tasks WHERE status='pending' AND assigned_to=? AND next_attempt_at<=?
               ORDER BY priority DESC, id ASC LIMIT 1""", (worker, db.now())).fetchone()
        if not row:
            return None
        conn.execute("UPDATE tasks SET status='running', started_at=? WHERE id=? AND status='pending'",
                     (db.now(), row["id"]))
        conn.commit()
        task = dict(row)
        task["payload"] = json.loads(task["payload"] or "{}")
        return task

    # --- execution ------------------------------------------------------------------------------
    def run_task(self, task: dict) -> str:
        conn = db.connect(self.db_path)
        try:
            return self._run(conn, task)
        except Exception:
            import traceback

            log.exception("task %s crashed", task["id"])
            return self._settle(conn, task, WorkerResult("error", text=traceback.format_exc()))
        finally:
            conn.close()

    def _run(self, conn, task: dict) -> str:
        worker = task["assigned_to"]
        log.info("start task %s (%s/%s): %s", task["id"], worker, task["kind"], task["title"])
        if task["kind"] == "record":
            report = pipeline.record_finding(conn, task)
            res = WorkerResult("ok", text=json.dumps(report), report=report)
        else:
            prompt = pipeline.build_prompt(conn, task, self.cfg["orchestrator"].get("context_char_limit", 12000))
            db.log_message(conn, task["id"], "orchestrator", worker, prompt)
            res = self.workers[worker].run(prompt, task)
            db.log_message(conn, task["id"], worker, "orchestrator", res.text[-20000:])
            BudgetManager(conn, self.cfg).record(task["id"], worker, res.cost_usd, res.input_tokens,
                                                 res.output_tokens)
        return self._settle(conn, task, res)

    def _settle(self, conn, task: dict, res: WorkerResult) -> str:
        tid, worker = task["id"], task["assigned_to"]
        retry = self.cfg.get("retry", {})
        if res.status == "rate_limited":
            wait_s = res.retry_after or retry.get("rate_limit_pause_seconds", 3600)
            BudgetManager(conn, self.cfg).pause(worker, wait_s)
            conn.execute("UPDATE tasks SET status='pending', next_attempt_at=? WHERE id=?",
                         (db.now() + wait_s, tid))  # not counted as an attempt
            conn.commit()
            db.log_error(conn, tid, worker, "rate_limited", res.text[-1000:])
            log.warning("%s hit a usage limit; paused %.0f min", worker, wait_s / 60)
            return "rate_limited"
        reported_failed = (res.report or {}).get("status") == "failed"
        if res.status != "ok" or reported_failed:
            attempts = task["max_attempts"] if res.extra.get("permanent") else task["attempts"] + 1
            db.log_error(conn, tid, worker, res.status if res.status != "ok" else "reported_failed",
                         res.text[-3000:])
            if attempts >= task["max_attempts"]:
                conn.execute("UPDATE tasks SET status='failed', attempts=?, finished_at=?, output=? WHERE id=?",
                             (attempts, db.now(), res.text[-20000:], tid))
                conn.commit()
                log.error("task %s failed permanently after %d attempts", tid, attempts)
                return "failed"
            backoff = retry.get("backoff_base_seconds", 120) * 2 ** (attempts - 1)
            conn.execute("UPDATE tasks SET status='pending', attempts=?, next_attempt_at=? WHERE id=?",
                         (attempts, db.now() + backoff, tid))
            conn.commit()
            log.warning("task %s attempt %d failed (%s); retry in %ds", tid, attempts, res.status, backoff)
            return "retry"
        conn.execute("UPDATE tasks SET status='done', finished_at=?, output=?, report=? WHERE id=?",
                     (db.now(), res.text[-20000:], json.dumps(res.report) if res.report else None, tid))
        if worker == "experiment" and res.extra.get("command"):
            conn.execute("INSERT INTO experiments(task_id, command, config, run_dir, exit_code, started_at, finished_at) VALUES (?,?,?,?,?,?,?)",
                         (tid, res.extra["command"], json.dumps(res.extra.get("args")), res.extra.get("run_dir"),
                          res.extra.get("exit_code"), task.get("started_at"), db.now()))
        conn.commit()
        for f in (res.report or {}).get("follow_up_tasks", [])[:5]:
            # agent-suggested work waits for a human: agents cannot grow the queue on their own
            if isinstance(f, dict) and f.get("title"):
                db.add_task(conn, f["title"][:200], f.get("kind", "implement"),
                            f.get("assigned_to", "codex") if f.get("assigned_to") in AGENTS else "codex",
                            f.get("body", ""), requires_approval=True, parent_id=tid)
        pipeline.next_step(conn, task, res.report)
        log.info("task %s done", tid)
        return "done"

    # --- loops ----------------------------------------------------------------------------------
    def run_once(self) -> list[tuple[int, str]]:
        """Run at most one task per worker, sequentially. Useful for cron and tests."""
        conn = db.connect(self.db_path)
        out = []
        try:
            for worker in ("orchestrator", "claude", "codex", "experiment"):
                task = self._claim(conn, worker)
                if task:
                    out.append((task["id"], self.run_task(task)))
        finally:
            conn.close()
        return out

    def serve(self) -> None:
        o = self.cfg["orchestrator"]
        poll = o.get("poll_seconds", 30)
        slots = {"claude": 1, "codex": 1, "experiment": o.get("max_parallel_experiments", 1), "orchestrator": 1}
        max_agents = o.get("max_parallel_agents", 2)
        running: dict[Future, str] = {}
        log.info("orchestrator serving (db=%s)", self.db_path)
        with ThreadPoolExecutor(max_workers=sum(slots.values())) as pool:
            while not self.stop_event.is_set():
                conn = db.connect(self.db_path)
                try:
                    for worker, n in slots.items():
                        busy = sum(1 for w in running.values() if w == worker)
                        agents_busy = sum(1 for w in running.values() if w in AGENTS)
                        if busy >= n or (worker in AGENTS and agents_busy >= max_agents):
                            continue
                        task = self._claim(conn, worker)
                        if task:
                            running[pool.submit(self.run_task, task)] = worker
                finally:
                    conn.close()
                if running:
                    done, _ = wait(list(running), timeout=poll, return_when=FIRST_COMPLETED)
                    for f in done:
                        running.pop(f)
                        try:
                            f.result()
                        except Exception:  # a crashing worker must not kill the loop
                            log.exception("worker crashed")
                else:
                    self.stop_event.wait(poll)
            log.info("stopping: waiting for %d running task(s)", len(running))
