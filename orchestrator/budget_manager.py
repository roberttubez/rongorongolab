"""Daily spending caps and subscription-limit pauses, enforced before every agent call."""

from __future__ import annotations

import datetime as dt
import time

from .db import get_setting, now, set_setting

# worker -> (usage provider name, config key of its daily cap)
PROVIDERS = {
    "claude": ("claude_subscription", "claude_subscription_notional_usd_per_day"),
    "codex": ("codex_subscription", None),  # no per-call cost reported; capped by OpenAI's limits
    "anthropic_api": ("anthropic_api", "anthropic_api_usd_per_day"),
    "openai_api": ("openai_api", "openai_api_usd_per_day"),
    "experiment": ("local", None),
}


def _day_start(ts: float | None = None) -> float:
    d = dt.datetime.fromtimestamp(ts or time.time()).date()
    return dt.datetime.combine(d, dt.time()).timestamp()


class BudgetManager:
    def __init__(self, conn, cfg: dict):
        self.conn = conn
        self.cfg = cfg.get("budget", {})

    # --- spending ---------------------------------------------------------------------------
    def spent_today(self, provider: str) -> float:
        row = self.conn.execute(
            "SELECT COALESCE(SUM(cost_usd),0) s FROM usage WHERE provider=? AND created_at>=?",
            (provider, _day_start())).fetchone()
        return float(row["s"])

    def cap(self, worker: str) -> float | None:
        _, key = PROVIDERS.get(worker, (worker, None))
        return float(self.cfg[key]) if key and key in self.cfg else None

    def can_run(self, worker: str) -> tuple[bool, str]:
        if self.paused_until(worker) > now():
            until = dt.datetime.fromtimestamp(self.paused_until(worker)).isoformat(timespec="minutes")
            return False, f"{worker} paused until {until} (usage limit)"
        cap = self.cap(worker)
        if cap is not None:
            provider = PROVIDERS[worker][0]
            spent = self.spent_today(provider)
            if spent >= cap:
                return False, f"{worker} daily cap reached (${spent:.2f} of ${cap:.2f})"
        return True, ""

    def record(self, task_id, worker: str, cost_usd: float = 0.0, input_tokens: int = 0,
               output_tokens: int = 0) -> None:
        provider = PROVIDERS.get(worker, (worker, None))[0]
        self.conn.execute(
            "INSERT INTO usage(task_id, provider, cost_usd, input_tokens, output_tokens, created_at) VALUES (?,?,?,?,?,?)",
            (task_id, provider, cost_usd, input_tokens, output_tokens, now()))
        self.conn.commit()

    # --- subscription limits ----------------------------------------------------------------
    def paused_until(self, worker: str) -> float:
        return float(get_setting(self.conn, f"paused_until:{worker}", "0"))

    def pause(self, worker: str, seconds: float) -> None:
        set_setting(self.conn, f"paused_until:{worker}", str(now() + seconds))

    def summary(self) -> dict:
        out = {}
        for worker, (provider, _) in PROVIDERS.items():
            out[worker] = {"spent_today_usd": round(self.spent_today(provider), 4),
                           "cap_usd": self.cap(worker),
                           "paused_until": self.paused_until(worker) or None}
        return out
