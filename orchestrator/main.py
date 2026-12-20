"""rongo-orchestrator: control the research orchestrator.

    rongo-orchestrator init                       create the database
    rongo-orchestrator worktrees                  create agent worktrees (needs one commit)
    rongo-orchestrator cycle "topic"              start a duel: one agent claims, the other attacks
    rongo-orchestrator cycle "topic" --mode collab   the cooperative 8-step cycle instead
    rongo-orchestrator scoreboard                 duel points: Claude vs Codex
    rongo-orchestrator add "title" --to codex --kind implement [--body ...] [--approval]
    rongo-orchestrator experiment benchmark --args --seed=1
    rongo-orchestrator list [--all]               show tasks
    rongo-orchestrator show ID                    show one task with its output
    rongo-orchestrator approve ID                 release a task waiting for approval
    rongo-orchestrator cancel ID
    rongo-orchestrator pause [WORKER] / resume [WORKER]
    rongo-orchestrator budget                     today's spending and pauses
    rongo-orchestrator findings
    rongo-orchestrator run-once                   one task per worker, then exit
    rongo-orchestrator serve                      run until stopped (systemd)
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

from . import db, pipeline
from .budget_manager import BudgetManager
from .config import load_config, resolve


def _conn(cfg):
    return db.connect(resolve(cfg, cfg["orchestrator"]["db_path"]))


def cmd_init(cfg, _a):
    _conn(cfg).close()
    print(f"database ready: {resolve(cfg, cfg['orchestrator']['db_path'])}")


def cmd_worktrees(cfg, _a):
    root = Path(cfg["_root"])
    if subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True).returncode:
        sys.exit("the repository needs at least one commit before worktrees can be created")
    for name in ("claude", "codex"):
        w = cfg["workers"][name]
        path = resolve(cfg, w["worktree"])
        if path.exists():
            print(f"{name}: {path} exists")
        else:
            branch = w["branch"]
            exists = subprocess.run(["git", "rev-parse", "--verify", branch], cwd=root,
                                    capture_output=True).returncode == 0
            cmd = ["git", "worktree", "add", str(path)] + ([branch] if exists else ["-b", branch])
            subprocess.run(cmd, cwd=root, check=True)
            print(f"{name}: created {path} on {branch}")
        venv = path / ".venv"
        if not venv.exists() and (root / ".venv").exists():
            venv.symlink_to(root / ".venv")  # share the interpreter; code comes from the worktree
            print(f"{name}: linked .venv")


def cmd_cycle(cfg, a):
    conn = _conn(cfg)
    cid = pipeline.start_cycle(conn, a.topic, priority=a.priority, mode=a.mode,
                               claimant=a.claimant)
    info = pipeline.cycle_info(conn, cid)
    if info.get("mode") == "duel":
        print(f"duel {cid} started: {info['claimant']} claims, "
              f"{pipeline.other(info['claimant'])} attacks")
    else:
        print(f"cycle {cid} started")


def cmd_scoreboard(cfg, _a):
    print(json.dumps(pipeline.scoreboard(_conn(cfg)), indent=2))


def cmd_add(cfg, a):
    conn = _conn(cfg)
    tid = db.add_task(conn, a.title, a.kind, a.to, a.body or "", priority=a.priority,
                      requires_approval=a.approval)
    print(f"task {tid}" if tid else "an identical open task already exists")


def cmd_experiment(cfg, a):
    conn = _conn(cfg)
    payload = {"command": a.command, "args": a.args or [], "workdir": a.workdir}
    tid = db.add_task(conn, f"run rongolab {a.command} {' '.join(a.args or [])}".strip(), "run",
                      "experiment", payload=payload, priority=a.priority)
    print(f"task {tid}" if tid else "an identical open task already exists")


def cmd_list(cfg, a):
    conn = _conn(cfg)
    q = "SELECT id, status, assigned_to, kind, priority, attempts, title FROM tasks"
    if not a.all:
        q += " WHERE status NOT IN ('done','cancelled')"
    for r in conn.execute(q + " ORDER BY id"):
        print(f"{r['id']:>4} {r['status']:<17} {r['assigned_to']:<10} {r['kind']:<10} p{r['priority']:<3} "
              f"a{r['attempts']} {r['title'][:70]}")


def cmd_show(cfg, a):
    conn = _conn(cfg)
    r = conn.execute("SELECT * FROM tasks WHERE id=?", (a.id,)).fetchone()
    if not r:
        sys.exit("no such task")
    for k in r.keys():
        if k not in ("output",):
            print(f"{k}: {r[k]}")
    print("\n--- output ---\n" + (r["output"] or ""))


def cmd_approve(cfg, a):
    conn = _conn(cfg)
    n = conn.execute("UPDATE tasks SET status='pending', approved_by=? WHERE id=? AND status='awaiting_approval'",
                     (os.environ.get("USER", "human"), a.id)).rowcount
    conn.commit()
    print("approved" if n else "task is not awaiting approval")


def cmd_cancel(cfg, a):
    conn = _conn(cfg)
    conn.execute("UPDATE tasks SET status='cancelled', finished_at=? WHERE id=? AND status NOT IN ('done')",
                 (db.now(), a.id))
    conn.commit()
    print("cancelled")


def cmd_pause(cfg, a):
    db.set_setting(_conn(cfg), f"paused:{a.worker}" if a.worker else "paused", "1")
    print(f"paused {a.worker or 'everything'}")


def cmd_resume(cfg, a):
    conn = _conn(cfg)
    db.set_setting(conn, f"paused:{a.worker}" if a.worker else "paused", "0")
    if a.worker:
        db.set_setting(conn, f"paused_until:{a.worker}", "0")
    print(f"resumed {a.worker or 'everything'}")


def cmd_budget(cfg, _a):
    print(json.dumps(BudgetManager(_conn(cfg), cfg).summary(), indent=2))


def cmd_findings(cfg, _a):
    for r in _conn(cfg).execute("SELECT * FROM findings ORDER BY id"):
        print(f"{r['id']:>3} [{r['status']}/{r['verdict']}] {r['title']}\n    {(r['summary'] or '')[:300]}")


def cmd_run_once(cfg, _a):
    from .scheduler import Scheduler

    for tid, status in Scheduler(cfg).run_once():
        print(f"task {tid}: {status}")


def cmd_serve(cfg, _a):
    from .scheduler import Scheduler

    s = Scheduler(cfg)
    signal.signal(signal.SIGTERM, lambda *_: s.stop_event.set())
    signal.signal(signal.SIGINT, lambda *_: s.stop_event.set())
    s.serve()


def main(argv=None):
    p = argparse.ArgumentParser(prog="rongo-orchestrator", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", help="path to orchestrator.toml")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    sub.add_parser("worktrees")
    c = sub.add_parser("cycle")
    c.add_argument("topic")
    c.add_argument("--priority", type=int, default=50)
    c.add_argument("--mode", choices=list(pipeline.MODES), default="duel")
    c.add_argument("--claimant", choices=["claude", "codex"],
                   help="duel only; default alternates by cycle number")
    ad = sub.add_parser("add")
    ad.add_argument("title")
    ad.add_argument("--to", choices=["claude", "codex", "human"], required=True)
    ad.add_argument("--kind", default="implement")
    ad.add_argument("--body")
    ad.add_argument("--priority", type=int, default=50)
    ad.add_argument("--approval", action="store_true", help="hold until `approve`")
    ex = sub.add_parser("experiment")
    ex.add_argument("command")
    ex.add_argument("--args", nargs="*")
    ex.add_argument("--workdir", default="root", choices=["root", "claude", "codex"])
    ex.add_argument("--priority", type=int, default=50)
    ls = sub.add_parser("list")
    ls.add_argument("--all", action="store_true")
    for name in ("show", "approve", "cancel"):
        s = sub.add_parser(name)
        s.add_argument("id", type=int)
    for name in ("pause", "resume"):
        s = sub.add_parser(name)
        s.add_argument("worker", nargs="?", choices=["claude", "codex", "experiment"])
    for name in ("budget", "findings", "scoreboard", "run-once", "serve"):
        sub.add_parser(name)
    a = p.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    cfg = load_config(a.config)
    globals()["cmd_" + a.cmd.replace("-", "_")](cfg, a)


if __name__ == "__main__":
    main()
