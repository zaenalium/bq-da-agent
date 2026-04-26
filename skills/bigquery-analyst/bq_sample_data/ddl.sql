-- BigQuery DDL for sample data
-- Project: good-doctor-titan-38960
-- Dataset: analytics

CREATE SCHEMA IF NOT EXISTS analytics;

CREATE TABLE IF NOT EXISTS analytics.dim_products (
    product_id STRING NOT NULL,
    name STRING,
    category STRING,
    subcategory STRING,
    price FLOAT64,
    cost FLOAT64
);

CREATE TABLE IF NOT EXISTS analytics.dim_customers (
    customer_id STRING NOT NULL,
    name STRING,
    segment STRING,
    region STRING,
    signup_date DATE,
    lifetime_value FLOAT64
);

CREATE TABLE IF NOT EXISTS analytics.fct_transactions (
    transaction_id STRING NOT NULL,
    date DATE,
    customer_id STRING,
    product_id STRING,
    amount FLOAT64,
    status STRING,
    payment_method STRING,
    region STRING
);

CREATE TABLE IF NOT EXISTS analytics.fct_daily_metrics (
    date DATE NOT NULL,
    total_revenue FLOAT64,
    total_gmv FLOAT64,
    transaction_count INT64,
    active_customers INT64
);
