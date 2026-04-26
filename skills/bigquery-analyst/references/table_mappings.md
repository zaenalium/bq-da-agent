# Table Mappings

## Overview

This document maps technical BigQuery table names and columns to business concepts that non-technical users understand.

## Tables

### fct_transactions → "Transactions"

The main fact table containing all transaction records.

| Column | Business Name | Type | Description |
|--------|--------------|------|-------------|
| transaction_id | Transaction ID | STRING | Unique transaction identifier |
| date | Date | DATE | When the transaction occurred |
| customer_id | Customer ID | STRING | Reference to the customer |
| product_id | Product ID | STRING | Reference to the product |
| amount | Amount | FLOAT | Transaction value in USD |
| status | Status | STRING | completed, pending, refunded, failed |
| payment_method | Payment Method | STRING | credit_card, bank_transfer, digital_wallet |
| region | Region | STRING | US-East, US-West, EU, APAC |

### dim_products → "Products"

Product catalog with pricing and categorization.

| Column | Business Name | Type | Description |
|--------|--------------|------|-------------|
| product_id | Product ID | STRING | Unique product identifier |
| name | Product Name | STRING | Display name |
| category | Category | STRING | Electronics, Software, Services, Hardware |
| subcategory | Subcategory | STRING | Detailed classification |
| price | Price | FLOAT | List price in USD |
| cost | Cost | FLOAT | Unit cost in USD |

### dim_customers → "Customers"

Customer profiles and segmentation data.

| Column | Business Name | Type | Description |
|--------|--------------|------|-------------|
| customer_id | Customer ID | STRING | Unique customer identifier |
| name | Customer Name | STRING | Display name |
| segment | Segment | STRING | Enterprise, SMB, Consumer |
| region | Region | STRING | US-East, US-West, EU, APAC |
| signup_date | Signup Date | DATE | When the customer registered |
| lifetime_value | Lifetime Value | FLOAT | Total revenue from this customer |

### fct_daily_metrics → "Daily Metrics"

Pre-aggregated daily performance metrics.

| Column | Business Name | Type | Description |
|--------|--------------|------|-------------|
| date | Date | DATE | Metric date |
| total_revenue | Total Revenue | FLOAT | Sum of completed transaction amounts |
| total_gmv | Total GMV | FLOAT | Gross merchandise value (all transactions) |
| transaction_count | Transaction Count | INTEGER | Number of transactions that day |
| active_customers | Active Customers | INTEGER | Unique customers with transactions |

## Common Query Patterns

### Revenue by Date Range
```sql
SELECT date, SUM(amount) as revenue
FROM fct_transactions
WHERE status = 'completed'
  AND date BETWEEN '2025-01-01' AND '2025-01-31'
GROUP BY date
ORDER BY date
```

### Top Products by Revenue
```sql
SELECT p.name, SUM(t.amount) as revenue
FROM fct_transactions t
JOIN dim_products p ON t.product_id = p.product_id
WHERE t.status = 'completed'
GROUP BY p.name
ORDER BY revenue DESC
LIMIT 10
```

### Revenue by Region
```sql
SELECT region, SUM(amount) as revenue, COUNT(*) as transactions
FROM fct_transactions
WHERE status = 'completed'
GROUP BY region
ORDER BY revenue DESC
```

### Customer Segment Analysis
```sql
SELECT c.segment, COUNT(DISTINCT t.customer_id) as customers,
       SUM(t.amount) as revenue
FROM fct_transactions t
JOIN dim_customers c ON t.customer_id = c.customer_id
WHERE t.status = 'completed'
GROUP BY c.segment
```

### Daily Trends (using pre-aggregated table)
```sql
SELECT date, total_revenue, total_gmv, transaction_count
FROM fct_daily_metrics
WHERE date >= DATE_SUB(CURRENT_DATE(), INTERVAL 30 DAY)
ORDER BY date
```

### Payment Method Breakdown
```sql
SELECT payment_method, COUNT(*) as transactions,
       SUM(amount) as total_amount,
       AVG(amount) as avg_amount
FROM fct_transactions
WHERE status = 'completed'
GROUP BY payment_method
```
