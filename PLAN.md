# Plan: Give stuck customers a one-tap human callback

## Who uses it
The product manager for support experience and the CX operations lead at a food-delivery app (Zomato first).
They own the trade-off between deflecting contacts to the bot and actually resolving the customer's problem.

## The one question
How many support sessions per week end with a customer stuck on a live order after the bot failed them twice,
and what would it cost in agent time to offer those customers a callback?

## Evidence
- `research/teardown.md`: help is the 6th row of a profile sub-list; the bot opens with "select the order" even
  from the order's own page; no text box, no "talk to a person", only "End chat".
- RESEARCH.md: support unreachability is a top complaint theme (~6 of ~15 recent reviews); quotes on bot loops
  and "zero live support"; 24×7 support is promised on the Play Store listing.

## Data model (synthetic, fixed seed)
`bot_sessions`, one row per support chat session over 8 weeks:
session_id, week, started_hour, order_state (active / delivered / cancelled / no_order), issue_type,
failed_attempts (bot flows that ended without a fix, 0–4), resolved_by (bot / email / none), resolved_48h,
ordered_again_30d. Bot fix rates per issue, retry rates and reorder rates are my assumptions, written as
constants at the top of `generate_dataset.py`. Week 6 has a demand spike (more late-delivery chats).

## Analysis
- SQL (`sql/queries.sql`): weekly callback-eligible pool (headline), funnel by failed attempts, eligible pool
  by issue type (ranked), 30-day reorder rate by outcome, eligible sessions by hour (staffing).
- Python (`analysis.py`): one `eligible()` rule shared by the sizing; sizing per 10,000 sessions:
  callbacks/week, agent-minutes, reorders protected and agent-minutes per reorder protected, with every
  assumption as a named constant; A/B sample size per arm. Writes `app/sizing.json` and the Tableau extract.

## Prototype screen
One screen. Left: a phone chat mock with a "Today / With callback" toggle. Today: the bot asks to pick the order,
fails twice, and ends at "drop us an email". With callback: after the second failed attempt on an active order,
a "Talk to a person about this order" card with a "Request a callback" button and the wait time.
Right: the trigger rules (failed-attempt threshold, which order states qualify) and the cost inputs (take-up,
minutes per call). They recompute eligible sessions per week, callbacks, agent-hours and reorders protected,
plus a bar chart of eligible sessions by hour.

## Test scenarios (differ from the main data)
1. Threshold edge: sessions with exactly 1, 2 and 3 failures on active and delivered orders. Only active with
   ≥2 count.
2. A bot that never fails (every issue resolved first try): the pool is 0 and no callbacks are sized.
3. An outage week where every chat is a late active order and every bot attempt fails: the pool equals all
   sessions that retried, and agent-minutes scale linearly with take-up.
Plus: the SQL headline query and the Python rule agree on the main data.

## Headline number
Share of all bot sessions in a week that are on an active order and failed the bot twice or more (the
callback-eligible pool), with its 30-day reorder rate against customers the bot fixed.
