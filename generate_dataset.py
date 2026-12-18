"""SYNTHETIC support-chat sessions for a food-delivery app. Fixed seed, so it reproduces exactly.

Shaped to public facts in RESEARCH.md, not to real company numbers:
- 24x7 in-app support is a headline promise of the app listing
  (https://play.google.com/store/apps/details?id=com.application.zomato).
- Reviews describe bot loops that never reach a person and "zero live support" for live-order problems
  (https://chrome-stats.com/d/com.application.zomato).
- The teardown (research/teardown.md) shows the bot is the only route: no text box, no call option.
Every rate below is my assumption. Change them here; nothing else hard-codes them.
"""
import csv
import random
from pathlib import Path

SEED = 42
DATA = Path(__file__).parent / "data"
WEEKS = 8
SESSIONS_PER_WEEK = 2500
SPIKE_WEEK, SPIKE_EXTRA = 6, 0.35  # a rainy week: 35% more chats, all of them late live orders

ORDER_STATE = {"active": 0.45, "delivered": 0.40, "cancelled": 0.05, "no_order": 0.10}
ISSUES = {  # issue mix per order state
    "active": {"late_delivery": 0.55, "order_status": 0.15, "cancel_request": 0.15, "payment": 0.05, "other": 0.10},
    "delivered": {"missing_item": 0.35, "wrong_item": 0.15, "quality": 0.25, "refund_status": 0.15, "other": 0.10},
    "cancelled": {"refund_status": 0.60, "cancellation_fee": 0.40},
    "no_order": {"payment": 0.40, "account": 0.30, "other": 0.30},
}
BOT_FIX = {  # chance one bot flow fixes the issue
    "late_delivery": 0.35, "order_status": 0.55, "cancel_request": 0.30, "payment": 0.40, "missing_item": 0.55,
    "wrong_item": 0.45, "quality": 0.35, "refund_status": 0.60, "cancellation_fee": 0.20, "account": 0.50,
    "other": 0.25,
}
RETRY = {"active": 0.80, "other": 0.60}  # chance a customer tries the bot again after a failed flow
MAX_ATTEMPTS = 4
EMAIL_FIX = {"active": 0.15, "other": 0.55}  # unresolved chats that "drop an email" and get fixed in 48 h
EMAIL_SHARE = 0.5  # of unresolved chats, the share the bot sends to email (rest just leave)
REORDER_30D = {"bot_first_try": 0.74, "bot_later": 0.66, "email": 0.58, "none": 0.41}
HOUR_WEIGHTS = [1, 1, 0.5, 0.3, 0.2, 0.2, 0.3, 0.6, 1, 1.5, 2, 3, 6, 7, 5, 3, 2.5, 3, 4, 6, 8, 7, 4.5, 2]


def _pick(rng, weights: dict) -> str:
    return rng.choices(list(weights), list(weights.values()))[0]


def session(rng, sid: int, week: int, spike: bool = False) -> list:
    state = "active" if spike else _pick(rng, ORDER_STATE)
    issue = "late_delivery" if spike else _pick(rng, ISSUES[state])
    kind = "active" if state == "active" else "other"
    failed, fixed = 0, False
    while failed < MAX_ATTEMPTS:
        if rng.random() < BOT_FIX[issue]:
            fixed = True
            break
        failed += 1
        if rng.random() > RETRY[kind]:
            break
    if fixed:
        by = "bot"
    elif rng.random() < EMAIL_SHARE:
        by = "email" if rng.random() < EMAIL_FIX[kind] else "none"
    else:
        by = "none"
    reorder_key = ("bot_first_try" if failed == 0 else "bot_later") if by == "bot" else by
    hour = rng.choices(range(24), HOUR_WEIGHTS)[0]
    return [sid, week, hour, state, issue, failed, by, by != "none", rng.random() < REORDER_30D[reorder_key]]


def generate() -> Path:
    rng = random.Random(SEED)
    DATA.mkdir(exist_ok=True)
    out = DATA / "bot_sessions.csv"
    sid = 0
    with out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["session_id", "week", "started_hour", "order_state", "issue_type", "failed_attempts",
                    "resolved_by", "resolved_48h", "ordered_again_30d"])
        for week in range(1, WEEKS + 1):
            n = SESSIONS_PER_WEEK + rng.randint(-150, 150)
            extra = int(SESSIONS_PER_WEEK * SPIKE_EXTRA) if week == SPIKE_WEEK else 0
            for i in range(n + extra):
                sid += 1
                w.writerow(session(rng, sid, week, spike=i >= n))
    return out


if __name__ == "__main__":
    print(f"wrote {generate()}")
