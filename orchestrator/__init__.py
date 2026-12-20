"""Persistent research orchestrator: Claude (lead researcher) + Codex (engineer / reviewer).

The orchestrator is deterministic Python. It owns the task queue, budgets, retries, approvals
and the research record; the LLM agents only ever work on one task at a time inside their own
git worktree, and numbers only ever come from the experiment worker.
"""
