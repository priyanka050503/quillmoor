# Data card: Quillmoor (FICTITIOUS firm, SYNTHETIC data)

All data is synthetic, made by generate.py with SEED = 2026.
Recreate with: `python generate.py`
Versions used: Python 3.13.18, pandas 2.2.3, numpy 2.4.6 (Google Colab).

Story: see world.md. Rules: see planted.md. Anchors: see anchors.md.

## Tables

| File | Rows | Columns | One row is |
|---|---|---|---|
| data/alerts.csv (main) | 202,341 | 16 | one transaction-monitoring alert, reviewed by one analyst |
| data/analysts.csv | 12 | 3 | one analyst |
| data/voices.csv | 300 | 4 | one fictitious comment, tied to an alert |

## Data dictionary: alerts.csv

| Column | Type | Meaning | Allowed values |
|---|---|---|---|
| alert_id | text | alert identifier | AL000001 ... |
| created_date | date | day the alert was raised | 2024-12-18 to 2026-06-30 (early ones raised before the period) |
| decided_date | date | day the analyst decided | 2025-01-01 to 2026-06-30 |
| scenario | text | monitoring rule that raised it | sanctions_name_match, rapid_movement, unusual_inflow, high_risk_corridor, structuring (some dirty upper-case) |
| customer_segment | text | type of customer | remitter, domestic, business |
| customer_language | text | language the customer uses in the app | english, other |
| team | text | who reviewed it | in_house, vendor |
| analyst_id | text | analyst (joins analysts.csv) | A001 to A012 |
| minutes_spent | number | minutes spent reviewing | > 0 (some dirty negatives) |
| decision | text | analyst's decision | cleared, escalated |
| str_filed | 0/1 | suspicious transaction report filed | 0, 1 |
| account_restricted | 0/1 | account restricted during review | 0, 1 |
| rfi_sent | 0/1 | request for information sent to customer | 0, 1 |
| restriction_hours | number | hours the account was restricted | 0 if not restricted |
| qa_sampled | 0/1 | re-checked by quality assurance | 0, 1 |
| qa_result | text | QA verdict (blank if not sampled) | agree, should_have_escalated, blank |

## analysts.csv
analyst_id (A001-A012), team (in_house / vendor), tenure_months (at 1 Jan 2025).

## voices.csv
alert_id, source (customer / in_house_staff_pulse), comment, label (always "fictitious").

## Base mixes and rates

- Scenario mix, in-house: sanctions 12%, rapid 18%, inflow 20%, corridor 28%, structuring 22%
- Scenario mix, vendor: sanctions 33%, rapid 38%, inflow 20%, corridor 6%, structuring 3%
- Analysts: 5 in-house, 7 vendor
- Alerts per analyst-day: Poisson mean 31 before 1 Apr 2025, 45 after
- Segment by scenario: corridor 95% remitter; structuring 50% remitter, 35% domestic, 15% business; others 35% remitter, 55% domestic, 10% business

## Generator check (anchors against data, before analysis)

| Anchor | Source figure | In the data |
|---|---|---|
| A1 alerts cleared (false positives) | c.70-95% / 90-95% | 94.7% |
| A2 alerts ending in an STR | 2-10% | 2.7% |
| A3 other-language customers | 12% | 12.0% |
