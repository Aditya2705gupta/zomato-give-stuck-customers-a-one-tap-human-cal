# Give stuck customers a one-tap human callback

An independent project on **Zomato**, built with public information by Aditya Gupta, B.Tech, NSUT.
It is not affiliated with or endorsed by Zomato.

**Live prototype:** https://zomato-give-stuck-customers-a-one-t.vercel.app  ·  **Deck:** [report/report.pdf](report/report.pdf)

> Synthetic data, generated to match public facts. Findings are illustrative, not the company's real numbers.

## Problem

A customer whose order is late opens support and meets a bot. When the bot cannot help, there is no way to reach
a person. In the recent Play Store reviews collected for this project, support that is automated, unreachable or
gives no fix came up in about 6 of 15, tied with late delivery as the top complaint
([chrome-stats](https://chrome-stats.com/d/com.application.zomato),
[Google Play](https://play.google.com/store/apps/details?id=com.application.zomato)). The same Play Store listing
promises 24×7 support.

## The customer

Someone whose food is already late, who is hungry and checking the app every few minutes. Their path to help,
from my walk through the app on 18 Dec 2026 ([research/teardown.md](research/teardown.md)):

1. Home has no help entry. In the profile, help is "Online ordering help", the 6th row under "Food delivery".
   "More" has no help entry at all. Home to the first support question took 3 taps and about 6 swipes.
2. From an order's page, "Support" is a small link, and the bot then asks them to "select the order" again.
3. The support chat has order cards and "End chat". No text box, no call, no "talk to a person".
4. What happens next comes from reviews: the bot loops and ends at "drop an email".

> "Whenever there is a critical issue like missing items or poor food quality, there is zero live support
> available. You are forced into an automated loop that just tells you to 'drop an email.'"
> (Google Play, 18 Sep 2026)

> "When I tried to reach the customer service, no one picked the call." (Google Play, Nov 2026)

Email is the wrong channel for a live order: by the time someone replies, the food has arrived or it has not.

## Findings

On 20,810 synthetic support chats over 8 weeks (rates in `generate_dataset.py` are my assumptions):

1. **15.9% of chats are callback-eligible**: an active order where the bot failed twice or more. Weekly it runs
   14.8–19.1%, peaking in week 6, a simulated rainy week. That is about 1 in 6 chats.
2. **53.7% of eligible chats are still unresolved 48 hours later.** Late delivery is 61.3% of them, then cancel
   requests (16.0%).
3. **They reorder less**: 40.4% order again within 30 days, against 65.3% when the bot fixed the issue on a retry.
   This gap is an input I set in the generator, so it shows how the sizing works, not a fact about real customers.
4. **The cost** at a 2-failure trigger, per 10,000 chats: 953 callbacks, 95.3 agent hours, 102.2 reorders
   protected, about 56 agent-minutes per reorder protected (60% take-up, 6 minutes per call, 80% fixed).
5. **The queue is peaky**: 48.5% of eligible chats fall in 5 hours (12–13 and 19–21).

## Recommendation

1. **Add a "Request a callback" card to the support chat** for active orders after the second failed bot answer.
   Owner: product manager for support experience. Expected impact in this sample: about 102 reorders protected
   per 10,000 chats for 95 agent hours. Test: the A/B plan below, after a week in shadow mode.
2. **Staff the callback queue for lunch and dinner peaks first.** Owner: CX operations. Nearly half the load
   lands in 5 hours; a late callback on a late order makes things worse.

## Product thinking

- **Why this first:** the failure is narrow and easy to detect. A customer who answers "No" twice on a live order
  is almost certainly stuck, and the review quotes point at exactly this moment.
- **Success metric:** share of callback-eligible chats resolved within 48 hours (46.3% today in the sample).
- **Guardrails:** agent-minutes per 1,000 chats stays within budget, and the bot's first-try fix rate does not
  fall, which would mean people are failing the bot on purpose to get a call.
- **Smallest version worth shipping:** one card, active orders only, one callback per order. Delivered orders,
  missing items and refunds stay as they are.
- **Trade-off:** I chose 2 failed answers, not 3. Three is cheaper per reorder (44.9 agent-minutes against 56.0)
  but makes someone with late food fail the bot three times. One failure nearly doubles the load (179.2 agent hours).
- **A/B plan:** eligible customers split 50/50, control sees today's chat. 389 eligible chats per arm detects a
  10-point rise in 48-hour resolution at 5% significance and 80% power. Run at least 2 weeks. Ship if resolution
  rises at least 10 points and both guardrails hold.
- **Next:** rerun on real chat logs, then try the same trigger for delivered orders with missing items.

## SQL queries

| Query | Purpose | Rows |
|---|---|---|
| `weekly_callback_pool` | Headline: eligible chats and their share per week, change vs last week (LAG) | 8 |
| `failure_funnel` | How chats end by number of failed bot answers, active orders vs the rest | 10 |
| `eligible_by_issue` | What stuck customers were trying to fix, ranked (RANK) | 5 |
| `reorder_by_outcome` | 30-day reorder rate by how the chat ended | 4 |
| `eligible_by_hour` | Eligible chats per week by hour, with a running share busiest-first | 24 |

## Walkthrough

Open `app/index.html` (or the live link). "Guide me" walks through the steps below.

1. The support chat for a late order sits in the phone. With "Today's app" selected, tap the replies. After two
   "No" answers the bot says "drop us an email" and the chat ends.
2. Switch to "With callback" and tap through again. After the second "No", the "Talk to a person about this
   order" card appears. Tap "Request a callback" to see the confirmation; "Cancel callback" undoes it.
3. Flip the switch to the Zomato team view. In the sidebar, change "Show it after this many failed bot answers"
   to 1 or 3, tick "Delivered", or move the take-up and minutes sliders. The eligible chats, callbacks, agent
   hours, reorders protected and the hour chart recompute. The defaults show the README numbers.
4. "Support chats, last week" lists the 1,491 chats in week 8 where the bot failed at least once. Search by chat
   ID or issue, filter by order state, issue, or chats that get the card under the rule, and sort any column.

The design notes (references, design system, states) are in [design/DESIGN.md](design/DESIGN.md).

## Tested with

`pytest` (tests/test_project.py), on hand-built data that differs from the main sample:

1. **Threshold edge:** chats with 0–4 failures on active and delivered orders. Only active orders with 2 or more
   failures qualify; widening to 1 failure or to delivered orders adds exactly the expected rows. Passes.
2. **A bot that never fails:** 0 eligible, 0 callbacks, 0 reorders, and no divide-by-zero. Passes (it failed
   at first; see below).
3. **An outage week:** every chat a late live order, half of them stuck. 2,500 callbacks and 250 agent hours per
   10,000 at 50% take-up, doubling to 500 at 100%. Passes.

Also: the SQL headline query and the Python `eligible()` rule count the same 3,306 chats on the main data, and
every query returns rows on Neon.

## How I used AI and how I checked it

Claude (an AI assistant) wrote the data generator, the SQL, `analysis.py`, the prototype and the deck from my
plan, the teardown and the research file. I checked:

- The SQL eligible count against the Python rule (a test).
- Each number in this README, the deck and `project.json` against the output of `python analysis.py` and the
  queries.
- Every cropped screen in `report/screens/` by eye, for names, addresses and orders.

One correction: the first version of `size()` returned NaN for "reorders protected" when no chat had been fixed by
the bot on a retry (the "bot never fails" test caught it). It now treats that rate as 0.

## Decisions

- **Product track, one table.** `bot_sessions` holds everything the sizing needs; no separate orders table.
- **"Failed" means the customer answered "No" to "Did this help?"** after a bot flow. The real event name would
  come from the bot logs.
- **Numbers per 10,000 chats**, not per week at Zomato's scale: the research has no public support-volume figure,
  so I did not invent one.
- **No rupee figures.** The cost is in agent-minutes and reorders, because the research has no agent cost or
  order value I could cite.
- **Wait time left out of the card.** Any minutes shown would be made up; the card says an agent will call.
- **Only support screens in the deck.** The cart and checkout crops from the teardown are not about this problem.

## Limitations

- Synthetic data: every rate (bot fix rate per issue, retry rate, reorder rates) is my assumption. Real numbers
  will differ, and the reorder gap in particular is an input, not a finding.
- The walk-through stopped at the bot's first question, so the failed answers in the mock are taken from reviews,
  not seen on screen.
- The review evidence is about 15 reviews, too few to size the problem; it only shows the pattern.
- Take-up, minutes per call and the 80% callback fix rate are guesses; the prototype lets you change the first two.
- The A/B sample size assumes 46.3% baseline resolution from the synthetic data.

## Reproduce

Needs a Postgres connection string in `.env` as `DATABASE_URL` (a free Neon database works).

```bash
pip install -r requirements.txt
python generate_dataset.py && python analysis.py   # data/bot_sessions.csv, app/sizing.json, the Tableau extract
python helpers.py                                  # loads the CSV into Postgres and runs every query
python -m pytest -q
```
