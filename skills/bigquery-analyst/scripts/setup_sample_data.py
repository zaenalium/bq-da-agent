#!/usr/bin/env python3
"""Setup sample data for BigQuery analyst skill.

Generates realistic sample data for:
- dim_products (20 products across 4 categories)
- dim_customers (50 customers across 3 segments, 4 regions)
- fct_transactions (500 transactions with realistic distributions)
- fct_daily_metrics (pre-aggregated daily metrics)

Usage:
  # Regenerate SQLite sample database
  python3 setup_sample_data.py --mode sqlite

  # Generate BigQuery DDL + CSV files for loading
  python3 setup_sample_data.py --mode bigquery --output-dir ./bq_load

  # Load directly into BigQuery (requires valid credentials)
  python3 setup_sample_data.py --mode bigquery --load
"""

import argparse
import csv
import json
import os
import random
import sqlite3
import sys
from datetime import datetime, timedelta

# Reproducible seed for consistent sample data
SEED = 42

def generate_products(rng):
    """Generate 20 products across 4 categories."""
    categories = {
        'Electronics': [('Laptop Pro', 1200, 600), ('Wireless Earbuds', 150, 45),
                        ('Smart Watch', 300, 120), ('Tablet Air', 500, 250),
                        ('Bluetooth Speaker', 80, 25)],
        'Software': [('CRM License', 2000, 200), ('Analytics Suite', 1500, 150),
                     ('Security Bundle', 800, 80), ('Cloud Storage', 100, 10),
                     ('Dev Tools Pro', 400, 40)],
        'Services': [('Consulting Hour', 250, 150), ('Training Session', 500, 300),
                     ('Support Plan', 300, 100), ('Implementation', 5000, 3000),
                     ('Audit Package', 1200, 700)],
        'Hardware': [('Server Rack', 8000, 5000), ('Network Switch', 600, 300),
                     ('Storage Array', 3000, 1800), ('Workstation', 2500, 1200),
                     ('UPS System', 400, 200)]
    }
    products = []
    pid = 1
    for category, items in categories.items():
        for name, price, cost in items:
            products.append((
                f'PROD-{pid:03d}', name, category,
                f'{category[:3].upper()}-{pid:02d}',
                round(price * rng.uniform(0.9, 1.1), 2),
                round(cost * rng.uniform(0.9, 1.1), 2)
            ))
            pid += 1
    return products


def generate_customers(rng):
    """Generate 50 customers across segments and regions."""
    regions = ['US-East', 'US-West', 'EU', 'APAC']
    segments = ['Enterprise', 'SMB', 'Consumer']
    first_names = ['Acme', 'Global', 'Tech', 'Smart', 'Blue', 'Green', 'Red', 'Alpha',
                   'Beta', 'Delta', 'Prime', 'Core', 'Neo', 'Apex', 'Star',
                   'Data', 'Cloud', 'Net', 'Web', 'Dev', 'Pro', 'Max', 'Ultra',
                   'Meta', 'Nano', 'Pico', 'Mega', 'Giga', 'Tera', 'Quad',
                   'Nova', 'Solar', 'Lunar', 'Orion', 'Vega', 'Atlas', 'Zen',
                   'Flux', 'Wave', 'Pulse', 'Spark', 'Bolt', 'Swift', 'Agile',
                   'Lean', 'Keen', 'Bold', 'Fast', 'True', 'Real']
    suffixes = {
        'Enterprise': ['Corp', 'Inc', 'Ltd', 'Group', 'Holdings'],
        'SMB': ['Co', 'Lab', 'Works', 'Hub', 'Studio'],
        'Consumer': ['User', 'Member', 'Member', 'Member', 'Member']
    }
    customers = []
    for i in range(50):
        segment = segments[i % len(segments)]
        region = regions[i % len(regions)]
        suffix = rng.choice(suffixes[segment])
        name = f'{first_names[i]} {suffix}'
        signup = datetime(2024, 1, 1) + timedelta(days=rng.randint(0, 365))
        ltv = round(rng.uniform(200, 25000) if segment == 'Enterprise'
                     else rng.uniform(100, 5000) if segment == 'SMB'
                     else rng.uniform(50, 1000), 2)
        customers.append((
            f'CUST-{i+1:03d}', name, segment, region,
            signup.strftime('%Y-%m-%d'), ltv
        ))
    return customers


def generate_transactions(rng, products, customers, count=500):
    """Generate transactions with realistic distributions."""
    statuses = ['completed', 'pending', 'refunded', 'failed']
    status_weights = [70, 15, 10, 5]
    payment_methods = ['credit_card', 'bank_transfer', 'digital_wallet']
    regions = ['US-East', 'US-West', 'EU', 'APAC']

    transactions = []
    for i in range(count):
        txn_date = datetime(2025, 1, 1) + timedelta(days=rng.randint(0, 115))
        product = rng.choice(products)
        customer = rng.choice(customers)
        # Amount varies +/- 20% from product price
        amount = round(product[4] * rng.uniform(0.8, 1.2), 2)
        status = rng.choices(statuses, weights=status_weights, k=1)[0]
        payment = rng.choice(payment_methods)
        region = rng.choice(regions)
        transactions.append((
            f'TXN-{i+1:05d}',
            txn_date.strftime('%Y-%m-%d'),
            customer[0],
            product[0],
            amount,
            status,
            payment,
            region
        ))
    return transactions


def generate_daily_metrics(transactions):
    """Pre-aggregate transactions into daily metrics."""
    daily = {}
    for txn in transactions:
        d = txn[1]
        if d not in daily:
            daily[d] = {'revenue': 0, 'gmv': 0, 'count': 0, 'customers': set()}
        daily[d]['gmv'] += txn[4]
        if txn[5] == 'completed':
            daily[d]['revenue'] += txn[4]
        daily[d]['count'] += 1
        daily[d]['customers'].add(txn[2])

    metrics = []
    for d in sorted(daily.keys()):
        v = daily[d]
        metrics.append((
            d,
            round(v['revenue'], 2),
            round(v['gmv'], 2),
            v['count'],
            len(v['customers'])
        ))
    return metrics


def setup_sqlite(db_path, products, customers, transactions, metrics):
    """Create/recreate SQLite database with sample data."""
    # Remove existing database
    if os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)
    c = conn.cursor()

    c.executescript('''
        CREATE TABLE dim_products (
            product_id TEXT PRIMARY KEY,
            name TEXT,
            category TEXT,
            subcategory TEXT,
            price REAL,
            cost REAL
        );
        CREATE TABLE dim_customers (
            customer_id TEXT PRIMARY KEY,
            name TEXT,
            segment TEXT,
            region TEXT,
            signup_date TEXT,
            lifetime_value REAL
        );
        CREATE TABLE fct_transactions (
            transaction_id TEXT PRIMARY KEY,
            date TEXT,
            customer_id TEXT,
            product_id TEXT,
            amount REAL,
            status TEXT,
            payment_method TEXT,
            region TEXT
        );
        CREATE TABLE fct_daily_metrics (
            date TEXT PRIMARY KEY,
            total_revenue REAL,
            total_gmv REAL,
            transaction_count INTEGER,
            active_customers INTEGER
        );
    ''')

    c.executemany('INSERT INTO dim_products VALUES (?,?,?,?,?,?)', products)
    c.executemany('INSERT INTO dim_customers VALUES (?,?,?,?,?,?)', customers)
    c.executemany('INSERT INTO fct_transactions VALUES (?,?,?,?,?,?,?,?)', transactions)
    c.executemany('INSERT INTO fct_daily_metrics VALUES (?,?,?,?,?)', metrics)

    conn.commit()
    conn.close()
    print(f"SQLite database created: {db_path}")


def setup_bigquery_files(output_dir, products, customers, transactions, metrics):
    """Generate BigQuery DDL and CSV files for loading."""
    os.makedirs(output_dir, exist_ok=True)

    # DDL script
    ddl = """-- BigQuery DDL for sample data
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
"""
    with open(os.path.join(output_dir, 'ddl.sql'), 'w') as f:
        f.write(ddl)

    # CSV files
    tables = {
        'dim_products.csv': {
            'headers': ['product_id', 'name', 'category', 'subcategory', 'price', 'cost'],
            'rows': products
        },
        'dim_customers.csv': {
            'headers': ['customer_id', 'name', 'segment', 'region', 'signup_date', 'lifetime_value'],
            'rows': customers
        },
        'fct_transactions.csv': {
            'headers': ['transaction_id', 'date', 'customer_id', 'product_id',
                        'amount', 'status', 'payment_method', 'region'],
            'rows': transactions
        },
        'fct_daily_metrics.csv': {
            'headers': ['date', 'total_revenue', 'total_gmv', 'transaction_count', 'active_customers'],
            'rows': metrics
        }
    }

    for filename, data in tables.items():
        filepath = os.path.join(output_dir, filename)
        with open(filepath, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(data['headers'])
            writer.writerows(data['rows'])
        print(f"  {filepath} ({len(data['rows'])} rows)")

    # bq load commands
    load_cmds = """#!/bin/bash
# Load sample data into BigQuery
# Requires: gcloud auth login && gcloud config set project good-doctor-titan-38960

PROJECT="good-doctor-titan-38960"
DATASET="analytics"

echo "Creating dataset..."
bq mk --dataset --if_not_exists ${PROJECT}:${DATASET}

echo "Loading tables..."
bq load --source_format=CSV --skip_leading_rows=1 --replace \
  ${PROJECT}:${DATASET}.dim_products dim_products.csv

bq load --source_format=CSV --skip_leading_rows=1 --replace \
  ${PROJECT}:${DATASET}.dim_customers dim_customers.csv

bq load --source_format=CSV --skip_leading_rows=1 --replace \
  ${PROJECT}:${DATASET}.fct_transactions fct_transactions.csv

bq load --source_format=CSV --skip_leading_rows=1 --replace \
  ${PROJECT}:${DATASET}.fct_daily_metrics fct_daily_metrics.csv

echo "Done! Tables loaded into ${PROJECT}:${DATASET}"
"""
    load_path = os.path.join(output_dir, 'load.sh')
    with open(load_path, 'w') as f:
        f.write(load_cmds)
    os.chmod(load_path, 0o755)
    print(f"  {load_path}")

    print(f"\nBigQuery files created in: {output_dir}")
    print(f"To load: cd {output_dir} && bash load.sh")


def load_bigquery(products, customers, transactions, metrics, project_id, credentials_path):
    """Load data directly into BigQuery using Python client."""
    try:
        from google.cloud import bigquery
    except ImportError:
        print("ERROR: google-cloud-bigquery not installed")
        print("Install: pip install google-cloud-bigquery")
        sys.exit(1)

    if not os.path.exists(credentials_path):
        print(f"ERROR: Credentials file not found: {credentials_path}")
        sys.exit(1)

    os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = credentials_path
    client = bigquery.Client(project=project_id)
    dataset_id = f"{project_id}.analytics"

    # Create dataset
    dataset = bigquery.Dataset(dataset_id)
    client.create_dataset(dataset, exists_ok=True)
    print(f"Dataset {dataset_id} ready")

    # Table configs
    tables_config = [
        ('dim_products', ['product_id', 'name', 'category', 'subcategory', 'price', 'cost'], products),
        ('dim_customers', ['customer_id', 'name', 'segment', 'region', 'signup_date', 'lifetime_value'], customers),
        ('fct_transactions', ['transaction_id', 'date', 'customer_id', 'product_id',
                              'amount', 'status', 'payment_method', 'region'], transactions),
        ('fct_daily_metrics', ['date', 'total_revenue', 'total_gmv', 'transaction_count', 'active_customers'], metrics),
    ]

    for table_name, columns, rows in tables_config:
        table_id = f"{dataset_id}.{table_name}"
        table = bigquery.Table(table_id)

        # Truncate and reload
        client.delete_table(table, not_found_ok=True)

        job_config = bigquery.LoadJobConfig(
            write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        )
        load_job = client.load_table_from_json(
            [dict(zip(columns, row)) for row in rows],
            table_id,
            job_config=job_config
        )
        load_job.result()  # Wait
        print(f"  {table_name}: {len(rows)} rows loaded")

    print(f"\nData loaded into {dataset_id}")


def main():
    parser = argparse.ArgumentParser(description='Setup sample data for BigQuery analyst')
    parser.add_argument('--mode', choices=['sqlite', 'bigquery'], default='sqlite',
                        help='Output mode: sqlite (local DB) or bigquery (DDL+CSV)')
    parser.add_argument('--output-dir', default='./bq_sample_data',
                        help='Output directory for BigQuery files (default: ./bq_sample_data)')
    parser.add_argument('--load', action='store_true',
                        help='Load directly into BigQuery (requires valid credentials)')
    parser.add_argument('--seed', type=int, default=42,
                        help='Random seed for reproducible data (default: 42)')
    parser.add_argument('--transactions', type=int, default=500,
                        help='Number of transactions to generate (default: 500)')
    args = parser.parse_args()

    rng = random.Random(args.seed)

    print("Generating sample data...")
    products = generate_products(rng)
    print(f"  Products: {len(products)}")
    customers = generate_customers(rng)
    print(f"  Customers: {len(customers)}")
    transactions = generate_transactions(rng, products, customers, args.transactions)
    print(f"  Transactions: {len(transactions)}")
    metrics = generate_daily_metrics(transactions)
    print(f"  Daily metrics: {len(metrics)}")

    # Summary stats
    completed = [t for t in transactions if t[5] == 'completed']
    total_revenue = sum(t[4] for t in completed)
    total_gmv = sum(t[4] for t in transactions)
    print(f"\n  Revenue (completed): ${total_revenue:,.2f}")
    print(f"  GMV (all): ${total_gmv:,.2f}")
    print(f"  Avg order: ${total_revenue/len(completed):,.2f}" if completed else "")

    if args.mode == 'sqlite':
        db_path = os.path.join(os.path.dirname(__file__), '..', 'sample_data.db')
        setup_sqlite(db_path, products, customers, transactions, metrics)
    elif args.load:
        cred_path = os.environ.get('BQ_CREDENTIALS', os.path.expanduser('~/.openclaw/cred_bq.json'))
        project_id = os.environ.get('BQ_PROJECT_ID', 'good-doctor-titan-38960')
        load_bigquery(products, customers, transactions, metrics, project_id, cred_path)
    else:
        setup_bigquery_files(args.output_dir, products, customers, transactions, metrics)

    print("\nDone!")


if __name__ == '__main__':
    main()
