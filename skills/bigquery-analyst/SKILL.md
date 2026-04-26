---
name: bigquery-analyst
description: BigQuery data analysis skill with business language mapping. Execute SQL queries against BigQuery or SQLite, translate business questions to SQL, and generate formatted reports.
triggers:
  - revenue
  - gmv
  - transaction
  - report
  - sales
  - query
  - analytics
  - metrics
  - dashboard
  - customer
  - product
metadata:
  openclaw:
    requires:
      bins: ["python3"]
      python: ["google-cloud-bigquery"]
---

# BigQuery Analyst Skill

Execute data queries and generate business reports using BigQuery (production) or SQLite (testing).

## Quick Start

1. Check `references/table_mappings.md` for available tables and business mappings
2. Check `references/business_glossary.md` for metric definitions
3. Use `scripts/bq_schema.py` to discover available tables/columns
4. Use `scripts/bq_query.py` to execute queries
5. Use `scripts/generate_report.py` to format results

## Workflow

### 1. Understand the Question
Parse the user's business question. Identify:
- What metric they want (revenue, GMV, transactions, etc.)
- What filters apply (date range, region, product, status)
- What grouping/breakdown they need (by day, by product, by region)

### 2. Map to SQL
Use `references/table_mappings.md` to translate business terms to SQL:

```
Business: "Show me revenue last week by product"
SQL: SELECT product_id, SUM(amount) as revenue
     FROM analytics.fct_transactions
     WHERE status = 'completed'
       AND date >= DATE_SUB(CURRENT_DATE(), INTERVAL 7 DAY)
     GROUP BY product_id
```

### 3. Execute Query
Run the query using the script:

```bash
python3 scripts/bq_query.py --query "SELECT ..." --format json
```

Or for schema discovery:
```bash
python3 scripts/bq_schema.py --list-tables
python3 scripts/bq_schema.py --table fct_transactions --columns
```

### 4. Generate Report
Format results for the user:

```bash
python3 scripts/generate_report.py --input results.json --type summary --title "Revenue Report"
```

## Query Validation Rules

- ONLY allow SELECT queries
- Block DROP, DELETE, INSERT, UPDATE, ALTER, CREATE, TRUNCATE
- Limit result rows to 1000 by default
- Timeout after 60 seconds
- Never expose raw SQL errors to users

## Output Formatting

- **Telegram/WhatsApp**: Use bullet lists, NEVER markdown tables
- **Discord**: Tables OK, wrap links in <>
- **CLI**: Tables OK

## Error Handling

- If BigQuery auth fails, fall back to SQLite sample data mode
- Always notify user when using sample/mock data
- Provide helpful error messages, not stack traces

## Environment Variables

- `BQ_PROJECT_ID`: BigQuery project ID
- `BQ_CREDENTIALS`: Path to service account JSON
- `DB_MODE`: "bigquery" or "sqlite" (default: bigquery, falls back to sqlite)
- `BQ_SAMPLE_DB`: Path to SQLite test database (default: ./sample_data.db)
