"""The research cycle: who does what, in which order, and what each agent is told.

    1 propose    Claude   hypothesis + test design with a kill criterion
    2 critique   Codex    attack the design before anything is built
    3 revise     Claude   final design, written to research/hypotheses/
    4 implement  Codex    code + tests on its branch; names the experiment to run
    5 run        Python   deterministic experiment (the only source of numbers)
    6 interpret  Claude   reads results/<run>/, drafts a finding
    7 verify     Codex    re-runs with another seed, checks every number, gives a verdict
    8 record     Python   stores the finding (draft) with both agents' names

A cycle stops early if a step fails permanently, or if the verifier's verdict is "reject".

Duel mode (the default: Claude and Codex work against each other). Roles alternate by cycle:
odd cycles Claude claims and Codex attacks, even cycles the other way round.

    1 claim      claimant   one claim from existing results: numbers, run dir, what would break it
    2 attack     attacker   tries to break it with its own code and a named experiment
    3 run        Python     the attacker's experiment (numbers only come from here)
    4 defend     claimant   concedes, or rebuts with evidence; may not move the kill criterion
    5 verify     attacker   verdict "survived" or "broken"
    6 record     Python     survived -> claimant scores; broken + conceded -> attacker scores;
                            broken but not conceded -> "disputed", a human decides
"""

from __future__ import annotations

import json

from . import db

STEPS = [
    ("propose", "claude"),
    ("critique", "codex"),
    ("revise", "claude"),
    ("implement", "codex"),
    ("run", "experiment"),
    ("interpret", "claude"),
    ("verify", "codex"),
    ("record", "orchestrator"),
]

DUEL_KINDS = ["claim", "attack", "run", "defend", "verify", "record"]
MODES = ("duel", "collab")


def other(agent: str) -> str:
    return "codex" if agent == "claude" else "claude"


def duel_steps(claimant: str) -> list[tuple[str, str]]:
    a, b = claimant, other(claimant)
    return [("claim", a), ("attack", b), ("run", "experiment"), ("defend", a), ("verify", b),
            ("record", "orchestrator")]


def cycle_info(conn, cycle_id: int) -> dict:
    row = conn.execute("SELECT * FROM cycles WHERE id=?", (cycle_id,)).fetchone()
    return dict(row) if row else {}


def steps_for(conn, cycle_id: int | None) -> list[tuple[str, str]]:
    info = cycle_info(conn, cycle_id) if cycle_id else {}
    if info.get("mode") == "duel":
        return duel_steps(info.get("claimant") or "claude")
    return STEPS


ROLE = {
    "claude": "You are the lead researcher of the Rongorongo Lab.",
    "codex": "You are the computational engineer and independent reviewer of the Rongorongo Lab.",
}

INSTRUCTIONS = {
    "propose": (
        "Propose ONE hypothesis that advances the lab's question, given the current findings. "
        "State: the claim, a quantitative prediction, the exact test (which rongolab engine, "
        "which transcriptions, which null and control languages), and a kill criterion that "
        "would make you abandon it. Prefer tests that can fail. Do not write code."),
    "critique": (
        "Critique the proposed hypothesis and test design. Look for leakage, confounds "
        "(genre, translation, corpus size, transcription), missing nulls or controls, "
        "flexibility that is not penalised, and whether the benchmark already shows the engine "
        "can detect the effect. List concrete changes. Do not write code."),
    "revise": (
        "Revise the design in light of the critique. Write the final design to "
        "research/hypotheses/<short-slug>.md (claim, prediction, test, kill criterion, known "
        "confounds) and commit it on your branch. Say which critique points you rejected and why."),
    "implement": (
        "Implement the approved design in rongolab/ with pytest tests on synthetic data with a "
        "known answer. Run `.venv/bin/python -m pytest -q` and commit on your branch. In your "
        "JSON report include \"experiment\": {\"command\": <rongolab subcommand>, \"args\": [...]} "
        "naming exactly what to run."),
    "interpret": (
        "Interpret the experiment results. Read the run directory listed below (report.md and "
        "the JSON files). Report the numbers with their intervals and the benchmark accuracy "
        "of the engine used. Say plainly whether the kill criterion was met. Draft the finding "
        "text (what was tested, result, confounds, what it does NOT show)."),
    "verify": (
        "Independently verify the interpretation. Re-run the same experiment with a different "
        "seed (`bin/rongolab <command> --seed <n>`), recompute the key numbers from the JSON "
        "files yourself, and check every claim in the draft finding. In your JSON report set "
        "\"verdict\" to \"confirm\", \"revise\" or \"reject\" and explain."),
}

DUEL_INSTRUCTIONS = {
    "claim": (
        "You are the CLAIMANT in a duel against {opponent}, who will try to break your claim. "
        "Make ONE claim that the existing results in results/ support, ideally one that matters "
        "for the lab's question. Quote the exact numbers with their intervals and the run "
        "directory they come from, the benchmark accuracy of the method, and the kill criterion: "
        "the specific result that would show the claim is wrong. Weak claims that cannot fail "
        "are worth nothing. Do not write code."),
    "attack": (
        "You are the ATTACKER in a duel against {opponent}. Try to break the claim above. Good "
        "attacks: an independent re-implementation that disagrees, a bug, leakage, a confound "
        "(genre, translation, corpus size, transcription), a null or control language that does "
        "as well, a different seed or transcription where it fails. Write any code you need in "
        "your own worktree, with tests, and commit it on your branch. Your evidence must come "
        "from an experiment: include \"experiment\": {{\"command\": <rongolab subcommand>, "
        "\"args\": [...]}} in your JSON report. An attack without evidence does not count."),
    "defend": (
        "You are the CLAIMANT. Read the attack and the results of the attacker's experiment "
        "above (open the run directory). If the kill criterion was met, concede. Otherwise rebut "
        "with numbers from results/ only. You may not change the kill criterion. In your JSON "
        "report set \"concede\": true or false and explain."),
    "verify": (
        "You are the ATTACKER. Read the defence. Re-check the key numbers yourself from the JSON "
        "files. Decide honestly whether the claim survived. In your JSON report set "
        "\"verdict\" to \"survived\" or \"broken\" and say exactly which number decides it. "
        "If you say broken and the claimant did not concede, a human will judge, so be precise."),
}

REPORT_FORMAT = (
    "End your answer with a fenced ```json block: {\"status\": \"done\" | \"failed\" | "
    "\"needs_review\", \"summary\": \"...\", \"files_changed\": [...], \"result_paths\": [...], "
    "\"follow_up_tasks\": [...]} plus any fields this step asks for.")


def start_cycle(conn, topic: str, priority: int = 50, mode: str = "duel",
                claimant: str | None = None) -> int:
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    cur = conn.execute("INSERT INTO cycles(topic, created_at, mode) VALUES (?,?,?)",
                       (topic, db.now(), mode))
    cycle_id = cur.lastrowid
    if mode == "duel":
        # alternate sides so neither agent is always the one under attack
        claimant = claimant or ("claude" if cycle_id % 2 == 1 else "codex")
        conn.execute("UPDATE cycles SET claimant=? WHERE id=?", (claimant, cycle_id))
    conn.commit()
    kind, who = steps_for(conn, cycle_id)[0]
    db.add_task(conn, f"[cycle {cycle_id}] {kind}: {topic}", kind, who, topic,
                priority=priority, reviewer=other(who), cycle_id=cycle_id, step=0)
    return cycle_id


def cycle_history(conn, cycle_id: int) -> list[dict]:
    rows = conn.execute(
        "SELECT * FROM tasks WHERE cycle_id=? AND status='done' ORDER BY step", (cycle_id,)).fetchall()
    return [dict(r) for r in rows]


def build_prompt(conn, task: dict, char_limit: int = 12000) -> str:
    kind, who = task["kind"], task["assigned_to"]
    parts = [ROLE.get(who, ""), "Follow AGENTS.md exactly.", "",
             f"## Task {task['id']} ({kind})", task["title"], "", task["body"] or "", ""]
    info = cycle_info(conn, task["cycle_id"]) if task.get("cycle_id") else {}
    if info.get("mode") == "duel" and kind in DUEL_INSTRUCTIONS:
        parts += ["## What to do", DUEL_INSTRUCTIONS[kind].format(opponent=other(who).title()), ""]
    elif kind in INSTRUCTIONS:
        parts += ["## What to do", INSTRUCTIONS[kind], ""]
    if task.get("cycle_id"):
        topic = conn.execute("SELECT topic FROM cycles WHERE id=?", (task["cycle_id"],)).fetchone()
        parts += ["## Research cycle topic", topic["topic"] if topic else "", ""]
        history = cycle_history(conn, task["cycle_id"])
        if history:
            parts.append("## Earlier steps of this cycle (most recent last)")
            budget = char_limit
            blocks = []
            for h in reversed(history):
                text = (h["output"] or "")[-max(budget, 0):]
                budget -= len(text)
                blocks.append(f"### step {h['step'] + 1}: {h['kind']} by {h['assigned_to']}\n{text}")
                if budget <= 0:
                    break
            parts += list(reversed(blocks)) + [""]
    findings = conn.execute(
        "SELECT title, verdict, summary FROM findings ORDER BY id DESC LIMIT 5").fetchall()
    if findings:
        parts.append("## Recent findings (drafts until a human promotes them)")
        parts += [f"* {f['title']} [{f['verdict']}]: {(f['summary'] or '')[:300]}" for f in findings]
        parts.append("")
    parts.append(REPORT_FORMAT)
    return "\n".join(parts)


def next_step(conn, task: dict, report: dict | None) -> int | None:
    """Enqueue the next step of a cycle after ``task`` finished. Returns the new task id."""
    if task.get("cycle_id") is None or task.get("step") is None:
        return None
    step = task["step"] + 1
    steps = steps_for(conn, task["cycle_id"])
    if step >= len(steps):
        conn.execute("UPDATE cycles SET status='done', finished_at=? WHERE id=?", (db.now(), task["cycle_id"]))
        conn.commit()
        return None
    # a "reject" verdict still goes to the record step: negative results are results
    kind, who = steps[step]
    payload = {}
    if kind == "run":
        exp = (report or {}).get("experiment")
        if not exp or "command" not in exp:
            db.log_error(conn, task["id"], "orchestrator", "pipeline",
                         f"{task['kind']} step did not name an experiment; cycle paused for a human")
            return db.add_task(conn, f"[cycle {task['cycle_id']}] human: choose experiment",
                               "review", "human", f"The {task['kind']} step gave no experiment to run.",
                               cycle_id=task["cycle_id"], step=step - 1, parent_id=task["id"])
        payload = {"command": exp["command"], "args": exp.get("args", []),
                   "workdir": exp.get("workdir", task["assigned_to"]
                                      if task["assigned_to"] in ("claude", "codex") else "codex")}
    title = f"[cycle {task['cycle_id']}] {kind}"
    return db.add_task(conn, title, kind, who, "", priority=60, cycle_id=task["cycle_id"],
                       step=step, parent_id=task["id"], hypothesis_id=task.get("hypothesis_id"),
                       payload=payload)


def duel_outcome(conceded: bool, verdict: str) -> str:
    """survived | broken | disputed. Only agreement settles a duel; a disagreement goes to a human."""
    verdict = {"confirm": "survived", "reject": "broken", "revise": "disputed"}.get(verdict, verdict)
    if verdict == "survived":
        return "survived"
    if verdict == "broken":
        return "broken" if conceded else "disputed"
    return "disputed"


def record_duel(conn, task: dict) -> dict:
    hist = {h["kind"]: h for h in cycle_history(conn, task["cycle_id"])}
    info = cycle_info(conn, task["cycle_id"])
    claimant = info.get("claimant") or "claude"
    claim = json.loads(hist.get("claim", {}).get("report") or "{}")
    defend = json.loads(hist.get("defend", {}).get("report") or "{}")
    verify = json.loads(hist.get("verify", {}).get("report") or "{}")
    run = json.loads(hist.get("run", {}).get("report") or "{}")
    outcome = duel_outcome(bool(defend.get("concede")), verify.get("verdict", "disputed"))
    cur = conn.execute(
        """INSERT INTO findings(title, summary, verdict, run_dirs, proposed_by, verified_by, status, created_at)
           VALUES (?,?,?,?,?,?,?,?)""",
        (f"Duel {task['cycle_id']}: {info.get('topic', '')}", claim.get("summary", ""), outcome,
         json.dumps(run.get("result_paths", [])), claimant, other(claimant),
         "draft" if outcome != "disputed" else "disputed", db.now()))
    conn.commit()
    return {"status": "done", "summary": f"duel {task['cycle_id']} recorded: {outcome}"}


def scoreboard(conn) -> dict:
    """Points from duels: a claim that survives scores for the claimant, a conceded break for
    the attacker. Disputed duels score nothing until a human settles them."""
    score = {"claude": 0, "codex": 0}
    tally = {"survived": 0, "broken": 0, "disputed": 0}
    for f in conn.execute("SELECT * FROM findings WHERE title LIKE 'Duel %'"):
        tally[f["verdict"]] = tally.get(f["verdict"], 0) + 1
        if f["verdict"] == "survived":
            score[f["proposed_by"]] += 1
        elif f["verdict"] == "broken":
            score[f["verified_by"]] += 1
    return {"points": score, "duels": tally}


def record_finding(conn, task: dict) -> dict:
    if cycle_info(conn, task["cycle_id"]).get("mode") == "duel":
        return record_duel(conn, task)
    hist = {h["kind"]: h for h in cycle_history(conn, task["cycle_id"])}
    interp = json.loads(hist.get("interpret", {}).get("report") or "{}")
    verify = json.loads(hist.get("verify", {}).get("report") or "{}")
    run = json.loads(hist.get("run", {}).get("report") or "{}")
    topic = conn.execute("SELECT topic FROM cycles WHERE id=?", (task["cycle_id"],)).fetchone()["topic"]
    verdict = verify.get("verdict", "unverified")
    cur = conn.execute(
        """INSERT INTO findings(title, summary, verdict, run_dirs, proposed_by, verified_by, status, created_at)
           VALUES (?,?,?,?,?,?,?,?)""",
        (f"Cycle {task['cycle_id']}: {topic}", interp.get("summary", ""), verdict,
         json.dumps(run.get("result_paths", [])), "claude", "codex",
         "draft" if verdict == "confirm" else "disputed", db.now()))
    conn.commit()
    return {"status": "done", "summary": f"finding {cur.lastrowid} recorded ({verdict})"}
