"""SQLite research record. One file, safe to copy, easy to move to Postgres/Supabase later."""

from __future__ import annotations

import hashlib
import json
import sqlite3
import time
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    body TEXT NOT NULL DEFAULT '',
    kind TEXT NOT NULL,              -- propose|critique|revise|implement|run|interpret|verify|review|record
    assigned_to TEXT NOT NULL,       -- claude|codex|experiment|human
    reviewer TEXT,
    priority INTEGER NOT NULL DEFAULT 50,   -- higher runs first
    status TEXT NOT NULL DEFAULT 'pending', -- pending|awaiting_approval|running|done|failed|cancelled
    requires_approval INTEGER NOT NULL DEFAULT 0,
    approved_by TEXT,
    cycle_id INTEGER,
    step INTEGER,
    parent_id INTEGER,
    hypothesis_id INTEGER,
    payload TEXT NOT NULL DEFAULT '{}',     -- JSON: e.g. {"command": "benchmark"} for experiments
    attempts INTEGER NOT NULL DEFAULT 0,
    max_attempts INTEGER NOT NULL DEFAULT 3,
    next_attempt_at REAL NOT NULL DEFAULT 0,
    dedup_key TEXT,
    created_at REAL NOT NULL,
    started_at REAL,
    finished_at REAL,
    output TEXT,
    report TEXT                              -- parsed JSON report from the agent
);
CREATE UNIQUE INDEX IF NOT EXISTS tasks_dedup ON tasks(dedup_key)
    WHERE status IN ('pending','awaiting_approval','running');
CREATE TABLE IF NOT EXISTS cycles (
    id INTEGER PRIMARY KEY, topic TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'active',
    created_at REAL NOT NULL, finished_at REAL
);
CREATE TABLE IF NOT EXISTS hypotheses (
    id INTEGER PRIMARY KEY, title TEXT NOT NULL, statement TEXT NOT NULL,
    prediction TEXT, kill_criterion TEXT, status TEXT NOT NULL DEFAULT 'open',
    created_by TEXT, created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS experiments (
    id INTEGER PRIMARY KEY, task_id INTEGER, command TEXT NOT NULL, config TEXT,
    run_dir TEXT, exit_code INTEGER, started_at REAL, finished_at REAL
);
CREATE TABLE IF NOT EXISTS results (
    id INTEGER PRIMARY KEY, experiment_id INTEGER, name TEXT, value REAL, detail TEXT
);
CREATE TABLE IF NOT EXISTS agent_messages (
    id INTEGER PRIMARY KEY, task_id INTEGER, sender TEXT, recipient TEXT, content TEXT,
    created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS findings (
    id INTEGER PRIMARY KEY, title TEXT NOT NULL, summary TEXT, verdict TEXT,
    hypothesis_id INTEGER, run_dirs TEXT, proposed_by TEXT, verified_by TEXT,
    status TEXT NOT NULL DEFAULT 'draft', created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS artifacts (
    id INTEGER PRIMARY KEY, task_id INTEGER, kind TEXT, path TEXT, git_commit TEXT,
    created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS usage (
    id INTEGER PRIMARY KEY, task_id INTEGER, provider TEXT NOT NULL, cost_usd REAL NOT NULL DEFAULT 0,
    input_tokens INTEGER DEFAULT 0, output_tokens INTEGER DEFAULT 0, created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS errors (
    id INTEGER PRIMARY KEY, task_id INTEGER, worker TEXT, kind TEXT, message TEXT,
    created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
"""

TERMINAL = ("done", "failed", "cancelled")


def connect(path: Path | str) -> sqlite3.Connection:
    path = Path(path)
    if str(path) != ":memory:":
        path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.executescript(SCHEMA)
    _migrate(conn)
    return conn


def _migrate(conn: sqlite3.Connection) -> None:
    """Add columns introduced after a database was first created."""
    cols = {r["name"] for r in conn.execute("PRAGMA table_info(cycles)")}
    if "mode" not in cols:
        conn.execute("ALTER TABLE cycles ADD COLUMN mode TEXT NOT NULL DEFAULT 'collab'")
    if "claimant" not in cols:
        conn.execute("ALTER TABLE cycles ADD COLUMN claimant TEXT")
    conn.commit()


def now() -> float:
    return time.time()


def dedup_key(kind: str, assigned_to: str, title: str, body: str, cycle_id=None) -> str:
    raw = json.dumps([kind, assigned_to, title.strip().lower(), body.strip(), cycle_id])
    return hashlib.sha256(raw.encode()).hexdigest()[:24]


def add_task(conn, title: str, kind: str, assigned_to: str, body: str = "", *, priority: int = 50,
             reviewer: str | None = None, requires_approval: bool = False, cycle_id=None,
             step=None, parent_id=None, hypothesis_id=None, payload: dict | None = None,
             max_attempts: int = 3) -> int | None:
    """Insert a task; returns its id, or None if an identical open task already exists."""
    key = dedup_key(kind, assigned_to, title, body, cycle_id)
    status = "awaiting_approval" if requires_approval else "pending"
    try:
        cur = conn.execute(
            """INSERT INTO tasks (title, body, kind, assigned_to, reviewer, priority, status,
               requires_approval, cycle_id, step, parent_id, hypothesis_id, payload, max_attempts,
               dedup_key, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (title, body, kind, assigned_to, reviewer, priority, status, int(requires_approval),
             cycle_id, step, parent_id, hypothesis_id, json.dumps(payload or {}), max_attempts,
             key, now()))
    except sqlite3.IntegrityError:
        return None
    conn.commit()
    return cur.lastrowid


def get_setting(conn, key: str, default: str | None = None) -> str | None:
    row = conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return row["value"] if row else default


def set_setting(conn, key: str, value: str) -> None:
    conn.execute("INSERT INTO settings(key, value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                 (key, value))
    conn.commit()


def log_error(conn, task_id, worker: str, kind: str, message: str) -> None:
    conn.execute("INSERT INTO errors(task_id, worker, kind, message, created_at) VALUES (?,?,?,?,?)",
                 (task_id, worker, kind, message[:4000], now()))
    conn.commit()


def log_message(conn, task_id, sender: str, recipient: str, content: str) -> None:
    conn.execute("INSERT INTO agent_messages(task_id, sender, recipient, content, created_at) VALUES (?,?,?,?,?)",
                 (task_id, sender, recipient, content, now()))
    conn.commit()
