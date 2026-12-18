-- Every query starts with "-- name: <query_name>". helpers.py runs them by name.
-- Postgres (Neon). helpers.py sets the search_path to this project's schema, so use bare table names.
-- Callback-eligible = the chat is about an active order AND the bot failed at least twice.
-- The same rule lives in analysis.py (eligible()); tests check they agree.

-- name: weekly_callback_pool
-- Headline: share of each week's chats that are callback-eligible, and the change from last week.
WITH weekly AS (
  SELECT week,
         COUNT(*) AS sessions,
         COUNT(*) FILTER (WHERE order_state = 'active' AND failed_attempts >= 2) AS eligible
  FROM bot_sessions
  GROUP BY week
)
SELECT week, sessions, eligible,
       ROUND(100.0 * eligible / sessions, 1) AS eligible_pct,
       eligible - LAG(eligible) OVER (ORDER BY week) AS change_vs_last_week
FROM weekly
ORDER BY week;

-- name: failure_funnel
-- How chats end, by how many bot flows failed first (active orders vs the rest).
WITH grouped AS (
  SELECT CASE WHEN order_state = 'active' THEN 'active order' ELSE 'other' END AS order_group,
         failed_attempts,
         COUNT(*) AS sessions,
         ROUND(100.0 * AVG(CASE WHEN resolved_48h THEN 1 ELSE 0 END), 1) AS resolved_48h_pct
  FROM bot_sessions
  GROUP BY 1, 2
)
SELECT order_group, failed_attempts, sessions, resolved_48h_pct,
       ROUND(100.0 * sessions / SUM(sessions) OVER (PARTITION BY order_group), 1) AS share_of_group_pct
FROM grouped
ORDER BY order_group, failed_attempts;

-- name: eligible_by_issue
-- What the stuck customers were trying to fix, ranked.
SELECT issue_type,
       COUNT(*) AS eligible_sessions,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_pct,
       ROUND(100.0 * AVG(CASE WHEN resolved_48h THEN 1 ELSE 0 END), 1) AS resolved_48h_pct,
       RANK() OVER (ORDER BY COUNT(*) DESC) AS rank
FROM bot_sessions
WHERE order_state = 'active' AND failed_attempts >= 2
GROUP BY issue_type
ORDER BY rank;

-- name: reorder_by_outcome
-- 30-day reorder rate: customers the bot fixed vs callback-eligible customers left unresolved.
WITH tagged AS (
  SELECT CASE
           WHEN resolved_by = 'bot' AND failed_attempts = 0 THEN '1 bot fixed it first try'
           WHEN resolved_by = 'bot' THEN '2 bot fixed it after a retry'
           WHEN order_state = 'active' AND failed_attempts >= 2 AND NOT resolved_48h THEN '3 eligible, still unresolved'
           ELSE '4 everything else'
         END AS outcome,
         ordered_again_30d
  FROM bot_sessions
)
SELECT outcome, COUNT(*) AS sessions,
       ROUND(100.0 * AVG(CASE WHEN ordered_again_30d THEN 1 ELSE 0 END), 1) AS reorder_30d_pct
FROM tagged
GROUP BY outcome
ORDER BY outcome;

-- name: eligible_by_hour
-- When the callback queue would fill up: average eligible chats per week by hour, with the running share.
WITH hourly AS (
  SELECT started_hour,
         COUNT(*)::numeric / (SELECT COUNT(DISTINCT week) FROM bot_sessions) AS per_week
  FROM bot_sessions
  WHERE order_state = 'active' AND failed_attempts >= 2
  GROUP BY started_hour
)
SELECT started_hour,
       ROUND(per_week, 1) AS eligible_per_week,
       ROUND(100 * SUM(per_week) OVER (ORDER BY per_week DESC, started_hour) / SUM(per_week) OVER (), 1)
         AS cumulative_pct_busiest_first
FROM hourly
ORDER BY started_hour;
