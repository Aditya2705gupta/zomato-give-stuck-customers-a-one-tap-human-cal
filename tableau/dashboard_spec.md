# Tableau dashboard spec: projected callback volume

Aditya publishes this on Tableau Public from the extract below. Until then, the prototype's hour chart shows the
same numbers.

- **Data source:** `tableau/eligible_by_hour.csv` (written by `python analysis.py`). One row per week × hour ×
  issue type, with `eligible_sessions` = chats on an active order where the bot failed twice or more. Synthetic.
- **Calculated fields:**
  - `Take-up` parameter, 0.2–1.0, default 0.6.
  - `Minutes per call` parameter, 3–15, default 6.
  - `Callbacks` = `SUM([eligible_sessions]) * [Take-up]`
  - `Agent hours` = `[Callbacks] * [Minutes per call] / 60`
- **Sheets:**
  1. *Callbacks by hour*: bar chart, columns `started_hour` (discrete), rows `AVG` per week of `Callbacks`
     (`[Callbacks] / COUNTD([week])`), filter `issue_type`.
  2. *Weekly agent hours*: line chart, columns `week`, rows `Agent hours`.
  3. *KPI*: one number, total `Agent hours` per week.
- **Dashboard layout:** KPI across the top, "Callbacks by hour" full width below, "Weekly agent hours" under it.
  Both parameter controls and the issue filter on the right.
- **Click steps:**
  1. Connect → Text file → `eligible_by_hour.csv`.
  2. Create the two parameters and show their controls.
  3. Create `Callbacks` and `Agent hours`.
  4. Build the three sheets as above, then a 1200 × 800 dashboard with that layout.
  5. Publish to Tableau Public and paste the link below.
- **Published link:** not published yet.
