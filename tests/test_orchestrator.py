"""Orchestrator tests with fake workers: no real Claude/Codex calls are made."""

import json

import pytest

from orchestrator import db, pipeline
from orchestrator.budget_manager import BudgetManager
from orchestrator.config import load_config
from orchestrator.experiment_worker import ExperimentWorker
from orchestrator.scheduler import Scheduler
from orchestrator.worker_base import Worker, WorkerResult, extract_report, rate_limit_wait


class FakeWorker(Worker):
    """Answers every task with a canned report; can be told to fail or hit a limit."""

    def __init__(self, name, script=None):
        self.name = name
        self.script = list(script or [])
        self.prompts = []

    def run(self, prompt, task):
        self.prompts.append(prompt)
        if self.script:
            return self.script.pop(0)
        report = {"status": "done", "summary": f"{self.name} did {task['kind']}"}
        if task["kind"] in ("implement", "attack"):
            report["experiment"] = {"command": "benchmark", "args": ["--quick"]}
        if task["kind"] == "verify":
            report["verdict"] = "confirm"
        if task["kind"] == "run":
            report["result_paths"] = ["results/fake-run"]
        return WorkerResult("ok", text=f"work...\n```json\n{json.dumps(report)}\n```", report=report,
                            cost_usd=0.10)


@pytest.fixture
def setup(tmp_path):
    cfg = load_config(overrides={"orchestrator": {"db_path": str(tmp_path / "lab.sqlite")}})
    workers = {"claude": FakeWorker("claude"), "codex": FakeWorker("codex"),
               "experiment": FakeWorker("experiment")}
    sched = Scheduler(cfg, workers)
    conn = db.connect(sched.db_path)
    return cfg, sched, conn, workers


def drain(sched, n=20):
    for _ in range(n):
        if not sched.run_once():
            return


def test_full_research_cycle_runs_in_order(setup):
    cfg, sched, conn, workers = setup
    cid = pipeline.start_cycle(conn, "Does reduplication separate Polynesian from Quechua?",
                               mode="collab")
    drain(sched)
    rows = conn.execute("SELECT kind, assigned_to, status FROM tasks WHERE cycle_id=? ORDER BY step",
                        (cid,)).fetchall()
    assert [(r["kind"], r["assigned_to"]) for r in rows] == pipeline.STEPS
    assert all(r["status"] == "done" for r in rows)
    f = conn.execute("SELECT * FROM findings").fetchone()
    assert f["verdict"] == "confirm" and f["proposed_by"] == "claude" and f["verified_by"] == "codex"
    # later steps see earlier steps' output
    assert "propose by claude" in workers["codex"].prompts[0]


def test_retry_with_backoff_then_permanent_failure(setup):
    cfg, sched, conn, workers = setup
    workers["codex"].script = [WorkerResult("error", text="boom")] * 3
    tid = db.add_task(conn, "implement x", "implement", "codex", max_attempts=3)
    sched.run_once()
    t = conn.execute("SELECT * FROM tasks WHERE id=?", (tid,)).fetchone()
    assert t["status"] == "pending" and t["attempts"] == 1 and t["next_attempt_at"] > db.now()
    for _ in range(2):
        conn.execute("UPDATE tasks SET next_attempt_at=0 WHERE id=?", (tid,))
        conn.commit()
        sched.run_once()
    t = conn.execute("SELECT * FROM tasks WHERE id=?", (tid,)).fetchone()
    assert t["status"] == "failed" and t["attempts"] == 3


def test_usage_limit_pauses_the_worker_without_using_an_attempt(setup):
    cfg, sched, conn, workers = setup
    workers["claude"].script = [WorkerResult("rate_limited", text="usage limit", retry_after=600)]
    tid = db.add_task(conn, "propose", "propose", "claude")
    sched.run_once()
    t = conn.execute("SELECT * FROM tasks WHERE id=?", (tid,)).fetchone()
    assert t["status"] == "pending" and t["attempts"] == 0
    ok, why = BudgetManager(conn, cfg).can_run("claude")
    assert not ok and "paused" in why
    assert sched.run_once() == []  # nothing runs while paused


def test_daily_budget_cap_blocks_calls(setup):
    cfg, sched, conn, workers = setup
    bm = BudgetManager(conn, cfg)
    bm.record(None, "claude", cost_usd=cfg["budget"]["claude_subscription_notional_usd_per_day"])
    db.add_task(conn, "propose", "propose", "claude")
    assert sched.run_once() == []
    assert not bm.can_run("claude")[0]


def test_duplicate_open_tasks_are_rejected(setup):
    _, _, conn, _ = setup
    assert db.add_task(conn, "Same task", "implement", "codex", "body")
    assert db.add_task(conn, "same task ", "implement", "codex", "body") is None


def test_agent_follow_ups_wait_for_human_approval(setup):
    cfg, sched, conn, workers = setup
    report = {"status": "done", "summary": "x",
              "follow_up_tasks": [{"title": "Add Mochica corpus", "assigned_to": "codex"}]}
    workers["codex"].script = [WorkerResult("ok", text="", report=report)]
    db.add_task(conn, "implement", "implement", "codex")
    sched.run_once()
    t = conn.execute("SELECT * FROM tasks WHERE title='Add Mochica corpus'").fetchone()
    assert t["status"] == "awaiting_approval"
    sched.run_once()
    assert conn.execute("SELECT status FROM tasks WHERE id=?", (t["id"],)).fetchone()[0] == "awaiting_approval"


def test_global_pause(setup):
    _, sched, conn, _ = setup
    db.add_task(conn, "propose", "propose", "claude")
    db.set_setting(conn, "paused", "1")
    assert sched.run_once() == []
    db.set_setting(conn, "paused", "0")
    assert len(sched.run_once()) == 1


def test_experiment_worker_whitelist(tmp_path):
    cfg = load_config()
    w = ExperimentWorker(cfg)
    assert w.run("", {"payload": {"command": "rm", "args": ["-rf", "/"]}}).status == "error"
    bad = w.run("", {"payload": {"command": "benchmark", "args": ["--seed=1;rm -rf ~"], "workdir": "root"}})
    assert bad.status == "error" and "unsafe" in bad.text


def test_disallowed_experiment_fails_without_retrying(tmp_path):
    cfg = load_config(overrides={"orchestrator": {"db_path": str(tmp_path / "lab.sqlite")}})
    sched = Scheduler(cfg)  # real experiment worker; the command is rejected before running
    conn = db.connect(sched.db_path)
    tid = db.add_task(conn, "bad", "run", "experiment", payload={"command": "rm"})
    sched.run_once()
    assert conn.execute("SELECT status FROM tasks WHERE id=?", (tid,)).fetchone()[0] == "failed"


def test_resolve_does_not_follow_the_venv_symlink():
    from orchestrator.config import resolve
    cfg = load_config()
    assert str(resolve(cfg, ".venv/bin/python")).endswith(".venv/bin/python")
    assert ".." not in str(resolve(cfg, "../rongorongo-claude"))


def test_report_extraction():
    text = 'blah {"x": 1}\n```json\n{"status": "done", "summary": "ok"}\n```\n'
    assert extract_report(text)["summary"] == "ok"
    assert extract_report('final: {"status": "failed", "summary": "no"}')["status"] == "failed"
    assert extract_report("no json here") is None


def test_rate_limit_parsing():
    assert rate_limit_wait("Usage limit reached. Try again in 2 hours", 60) == 7200
    assert rate_limit_wait("429 Too Many Requests", 60) == 60
    assert rate_limit_wait("all good", 60) is None


def test_duel_alternates_sides_and_scores(setup):
    cfg, sched, conn, workers = setup
    c1 = pipeline.start_cycle(conn, "Test A vote is Polynesian")
    drain(sched)
    c2 = pipeline.start_cycle(conn, "Letters separate languages best")
    drain(sched)
    for cid, claimant in ((c1, "claude"), (c2, "codex")):
        rows = conn.execute("SELECT kind, assigned_to, status FROM tasks WHERE cycle_id=? ORDER BY step",
                            (cid,)).fetchall()
        assert [(r["kind"], r["assigned_to"]) for r in rows] == pipeline.duel_steps(claimant)
        assert all(r["status"] == "done" for r in rows)
    # the attack's experiment ran in the attacker's worktree
    run1 = conn.execute("SELECT payload FROM tasks WHERE cycle_id=? AND kind='run'", (c1,)).fetchone()
    assert json.loads(run1["payload"])["workdir"] == "codex"
    # fake verifier says "confirm" -> both claims survived -> one point each
    assert pipeline.scoreboard(conn) == {"points": {"claude": 1, "codex": 1},
                                         "duels": {"survived": 2, "broken": 0, "disputed": 0}}
    attack_prompt = next(p for p in workers["codex"].prompts if "ATTACKER" in p)
    assert "claim by claude" in attack_prompt


def test_duel_outcome_needs_agreement():
    assert pipeline.duel_outcome(conceded=False, verdict="survived") == "survived"
    assert pipeline.duel_outcome(conceded=True, verdict="broken") == "broken"
    assert pipeline.duel_outcome(conceded=False, verdict="broken") == "disputed"
    assert pipeline.duel_outcome(conceded=False, verdict="maybe") == "disputed"


def test_old_database_gets_duel_columns(tmp_path):
    import sqlite3

    path = tmp_path / "old.sqlite"
    old = sqlite3.connect(path)
    old.execute("CREATE TABLE cycles (id INTEGER PRIMARY KEY, topic TEXT NOT NULL, "
                "status TEXT NOT NULL DEFAULT 'active', created_at REAL NOT NULL, finished_at REAL)")
    old.execute("INSERT INTO cycles(topic, created_at) VALUES ('x', 0)")
    old.commit()
    old.close()
    conn = db.connect(path)
    row = conn.execute("SELECT mode, claimant FROM cycles").fetchone()
    assert row["mode"] == "collab" and row["claimant"] is None
