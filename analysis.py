"""Sizing the one-tap callback on the SYNTHETIC chat sessions in data/bot_sessions.csv.

Run: python analysis.py  → prints the numbers used in README and the deck, writes app/sizing.json (what the
prototype recomputes from) and tableau/eligible_by_hour.csv (the Tableau extract).
"""
import json
from pathlib import Path
from statistics import NormalDist

import pandas as pd

ROOT = Path(__file__).parent

# Assumptions for the callback itself (not in the data). The prototype lets you change the first two.
TAKE_UP = 0.60          # share of eligible customers who tap "Request a callback"
MINUTES_PER_CALL = 6    # agent minutes per callback, including notes
CALLBACK_FIX = 0.80     # share of callbacks that fix the issue
PER = 10_000            # numbers are per 10,000 chats, so they scale to any real volume


def eligible(df: pd.DataFrame, min_failed: int = 2, states=("active",)) -> pd.Series:
    """The trigger rule: the chat is about an order in `states` and the bot failed at least `min_failed` times."""
    return df["order_state"].isin(states) & (df["failed_attempts"] >= min_failed)


def size(df: pd.DataFrame, take_up=TAKE_UP, minutes=MINUTES_PER_CALL, fix=CALLBACK_FIX, **rule) -> dict:
    pool = df[eligible(df, **rule)]
    fixed_rate = df.loc[(df.resolved_by == "bot") & (df.failed_attempts > 0), "ordered_again_30d"].mean()
    fixed_rate = 0.0 if pd.isna(fixed_rate) else fixed_rate  # no retried-and-fixed chats in this data
    stuck = pool[~pool.resolved_48h]
    stuck_rate = stuck.ordered_again_30d.mean() if len(stuck) else 0.0
    scale = PER / len(df)
    callbacks = len(pool) * take_up * scale
    # only customers who would otherwise stay unresolved gain; they move to the "bot fixed it later" reorder rate
    protected = len(stuck) * scale * take_up * fix * max(fixed_rate - stuck_rate, 0)
    agent_min = callbacks * minutes
    return {
        "eligible_pct": round(100 * len(pool) / len(df), 1),
        "eligible_per_10k": round(len(pool) * scale),
        "unresolved_in_pool_pct": round(100 * len(stuck) / len(pool), 1) if len(pool) else 0.0,
        "reorder_fixed_pct": round(100 * fixed_rate, 1),
        "reorder_stuck_pct": round(100 * stuck_rate, 1),
        "callbacks_per_10k": round(callbacks),
        "agent_hours_per_10k": round(agent_min / 60, 1),
        "reorders_protected_per_10k": round(protected, 1),
        "agent_min_per_reorder": round(agent_min / protected, 1) if protected else None,
    }


def ab_sample_size(p0: float, lift_pts: float, alpha=0.05, power=0.8) -> int:
    """Eligible chats needed per arm to detect a lift in the 48-hour resolution rate (two-sided z-test)."""
    p1 = p0 + lift_pts
    z = NormalDist().inv_cdf(1 - alpha / 2) + NormalDist().inv_cdf(power)
    return int(-(-(z ** 2) * (p0 * (1 - p0) + p1 * (1 - p1)) // (lift_pts ** 2)))


def main():
    df = pd.read_csv(ROOT / "data" / "bot_sessions.csv")
    weekly = df.assign(e=eligible(df)).groupby("week").e.mean() * 100
    pool = df[eligible(df)]
    base = size(df)
    p0 = pool.resolved_48h.mean()
    out = {
        "sessions": len(df), "weeks": int(df.week.nunique()),
        "weekly_eligible_pct_min": round(weekly.min(), 1), "weekly_eligible_pct_max": round(weekly.max(), 1),
        "spike_week": int(weekly.idxmax()),
        "pool_resolved_48h_pct": round(100 * p0, 1),
        "pool_top_issue": pool.issue_type.value_counts().index[0],
        "pool_top_issue_pct": round(100 * pool.issue_type.value_counts(normalize=True).iloc[0], 1),
        "active_failed_twice_retry_pct": round(100 * (df[df.order_state == "active"].failed_attempts >= 2).mean(), 1),
        "peak_hours_share_pct": round(100 * pool.started_hour.isin([12, 13, 19, 20, 21]).mean(), 1),
        **base,
        "threshold_1": size(df, min_failed=1),
        "threshold_3": size(df, min_failed=3),
        "with_delivered": size(df, states=("active", "delivered")),
        "ab_per_arm": ab_sample_size(p0, 0.10),
        "assumptions": {"take_up": TAKE_UP, "minutes_per_call": MINUTES_PER_CALL, "callback_fix": CALLBACK_FIX},
    }
    # prototype data: counts per (state, failed, hour, resolved), so the page can re-apply any trigger rule
    cells = (df.groupby(["order_state", "failed_attempts", "started_hour", "resolved_48h"])
               .agg(n=("session_id", "size"), reordered=("ordered_again_30d", "sum")).reset_index())
    (ROOT / "app" / "sizing.json").write_text(json.dumps({
        "sessions": len(df), "weeks": out["weeks"], "reorder_fixed_rate": df.loc[(df.resolved_by == "bot") & (df.failed_attempts > 0), "ordered_again_30d"].mean(),
        "callback_fix": CALLBACK_FIX, "cells": cells.values.tolist(),
        # the team view's table: every chat in the last week where the bot failed at least once
        "chat_fields": ["session_id", "started_hour", "order_state", "issue_type", "failed_attempts", "resolved_by",
                        "resolved_48h", "ordered_again_30d"],
        "chats": df[(df.week == df.week.max()) & (df.failed_attempts >= 1)][[
            "session_id", "started_hour", "order_state", "issue_type", "failed_attempts", "resolved_by",
            "resolved_48h", "ordered_again_30d"]].values.tolist()}, default=int, separators=(",", ":")))
    (ROOT / "tableau").mkdir(exist_ok=True)
    (pool.groupby(["week", "started_hour", "issue_type"]).size().rename("eligible_sessions").reset_index()
         .to_csv(ROOT / "tableau" / "eligible_by_hour.csv", index=False))
    return out


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
