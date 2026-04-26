# TOOLS.md - Local Notes

Skills define _how_ tools work. This file is for _your_ specifics — the stuff that's unique to your setup.

## BigQuery Analyst

- **Skill path:** `~/.openclaw/workspace/skills/bigquery-analyst/`
- **Credentials:** `~/.openclaw/cred_bq.json` (placeholder — replace with real service account for production)
- **Project ID:** `good-doctor-titan-38960`
- **Sample database:** `~/.openclaw/workspace/skills/bigquery-analyst/sample_data.db` (auto-generated SQLite)

### Scripts
- `scripts/bq_query.py` — Execute SQL queries (auto-falls back to SQLite when BQ unavailable)
- `scripts/bq_schema.py` — Discover tables, columns, and business metrics
- `scripts/generate_report.py` — Format query results as reports

### Usage
```bash
# Run a query
python3 ~/.openclaw/workspace/skills/bigquery-analyst/scripts/bq_query.py --query "SELECT SUM(amount) as revenue FROM fct_transactions WHERE status='completed'" --mode sqlite --format text

# List available tables
python3 ~/.openclaw/workspace/skills/bigquery-analyst/scripts/bq_schema.py --list-tables --format text

# Generate a report from query results
python3 ~/.openclaw/workspace/skills/bigquery-analyst/scripts/bq_query.py --mode sqlite --query "SELECT * FROM fct_daily_metrics ORDER BY date DESC LIMIT 7" --format json > /tmp/results.json
python3 ~/.openclaw/workspace/skills/bigquery-analyst/scripts/generate_report.py --input /tmp/results.json --type bullet --title "Last 7 Days"
```

### Tables
- `fct_transactions` — transaction_id, date, customer_id, product_id, amount, status, payment_method, region
- `dim_products` — product_id, name, category, subcategory, price, cost
- `dim_customers` — customer_id, name, segment, region, signup_date, lifetime_value
- `fct_daily_metrics` — date, total_revenue, total_gmv, transaction_count, active_customers

### Key Metrics
- **Revenue** = SUM(amount) WHERE status = 'completed'
- **GMV** = SUM(amount) (all statuses)
- **AOV** = AVG(amount) WHERE status = 'completed'
- **Refund rate** = refunded / total transactions

### Environment Variables
- `BQ_PROJECT_ID` — BigQuery project
- `BQ_CREDENTIALS` — path to service account JSON
- `DB_MODE` — `bigquery` or `sqlite` (auto-detects and falls back)

---

Add whatever helps you do your job. This is your cheat sheet.
