import os
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
from analysis import ab_sample_size, eligible, size  # noqa: E402
from generate_dataset import generate  # noqa: E402
from helpers import load, queries, run  # noqa: E402

needs_neon = pytest.mark.skipif(not os.environ.get("DATABASE_URL") and not (Path(__file__).parent.parent / ".env").exists(),
                                reason="needs DATABASE_URL (Neon)")


def chats(rows):
    """Hand-built sessions: (order_state, failed_attempts, resolved_by)."""
    return pd.DataFrame([{"session_id": i, "week": 1, "started_hour": 20, "order_state": s, "issue_type": "late_delivery",
                          "failed_attempts": f, "resolved_by": r, "resolved_48h": r != "none",
                          "ordered_again_30d": r == "bot"} for i, (s, f, r) in enumerate(rows)])


def test_data_reproduces():
    assert generate().read_text() == generate().read_text()


def test_queries_are_named():
    assert queries(), "sql/queries.sql has no '-- name:' queries"


def test_scenario_threshold_edge():
    # only active orders with 2+ failures qualify; 1 failure or a delivered order does not
    df = chats([("active", 1, "none"), ("active", 2, "none"), ("active", 3, "bot"),
                ("delivered", 2, "none"), ("delivered", 4, "none"), ("active", 0, "bot")])
    assert eligible(df).tolist() == [False, True, True, False, False, False]
    assert eligible(df, min_failed=1).sum() == 3
    assert eligible(df, states=("active", "delivered")).sum() == 4


def test_scenario_bot_never_fails():
    df = chats([("active", 0, "bot")] * 50)
    s = size(df)
    assert s["eligible_per_10k"] == 0 and s["callbacks_per_10k"] == 0 and s["reorders_protected_per_10k"] == 0
    assert s["agent_min_per_reorder"] is None


def test_scenario_outage_week():
    # every chat is a late live order that failed the bot twice or more and stayed unresolved
    df = pd.concat([chats([("active", 2, "none")] * 60), chats([("active", 4, "none")] * 40),
                    chats([("active", 1, "bot")] * 100)], ignore_index=True)  # bot-fixed-after-retry gives the reorder rate
    s = size(df, take_up=0.5, minutes=6, fix=1.0)
    assert s["eligible_pct"] == 50.0 and s["unresolved_in_pool_pct"] == 100.0
    assert s["callbacks_per_10k"] == 2500 and s["agent_hours_per_10k"] == 250.0
    # unresolved reorder 0%, fixed 100%: every unresolved callback taker is a protected reorder
    assert s["reorders_protected_per_10k"] == 2500.0
    assert size(df, take_up=1.0, minutes=6, fix=1.0)["agent_hours_per_10k"] == 500.0  # linear in take-up


def test_ab_sample_size_is_sane():
    assert 300 < ab_sample_size(0.46, 0.10) < 500
    assert ab_sample_size(0.46, 0.05) > ab_sample_size(0.46, 0.10)


@needs_neon
def test_every_query_runs_on_neon():
    generate()
    load()
    for name in queries():
        assert len(run(name)), f"{name} returned no rows"


@needs_neon
def test_sql_and_python_rule_agree():
    path = generate()
    load()
    df = pd.read_csv(path)
    sql = run("weekly_callback_pool")
    assert sql.eligible.sum() == eligible(df).sum()
    assert sql.sessions.sum() == len(df)
