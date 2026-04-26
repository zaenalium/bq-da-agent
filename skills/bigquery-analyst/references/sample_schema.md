# Sample Schema

## analytics.fct_transactions

Main fact table for all transaction events.

| Column | Type | Description |
|--------|------|-------------|
| transaction_id | STRING | Unique identifier (TXN-00001) |
| date | DATE | Transaction date |
| customer_id | STRING | Customer reference (CUST-001) |
| product_id | STRING | Product reference (PROD-001) |
| amount | FLOAT | Transaction value in USD |
| status | STRING | completed, pending, refunded, failed |
| payment_method | STRING | credit_card, bank_transfer, digital_wallet |
| region | STRING | US-East, US-West, EU, APAC |

## analytics.dim_products

Product catalog dimension table.

| Column | Type | Description |
|--------|------|-------------|
| product_id | STRING | Unique identifier (PROD-001) |
| name | STRING | Product display name |
| category | STRING | Electronics, Software, Services, Hardware |
| subcategory | STRING | Subcategory classification |
| price | FLOAT | List price in USD |
| cost | FLOAT | Unit cost in USD |

## analytics.dim_customers

Customer dimension table.

| Column | Type | Description |
|--------|------|-------------|
| customer_id | STRING | Unique identifier (CUST-001) |
| name | STRING | Customer display name |
| segment | STRING | Enterprise, SMB, Consumer |
| region | STRING | US-East, US-West, EU, APAC |
| signup_date | DATE | Account creation date |
| lifetime_value | FLOAT | Total revenue from customer |

## analytics.fct_daily_metrics

Pre-aggregated daily metrics.

| Column | Type | Description |
|--------|------|-------------|
| date | DATE | Metric date |
| total_revenue | FLOAT | Sum of completed transactions |
| total_gmv | FLOAT | Sum of all transactions |
| transaction_count | INTEGER | Number of transactions |
| active_customers | INTEGER | Unique customers |

## Sample Data Generation

Run `bq_query.py` in SQLite mode to automatically generate sample data:

```bash
python3 scripts/bq_query.py --query "SELECT * FROM fct_transactions LIMIT 5" --mode sqlite
```

The sample database is created automatically at `sample_data.db` with:
- 500 transactions across 115 days
- 50 customers across 4 regions and 3 segments
- 20 products across 4 categories
- Daily metrics aggregated from transactions
