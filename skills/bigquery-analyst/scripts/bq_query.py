#!/usr/bin/env python3
"""BigQuery query execution with SQLite fallback for testing."""

import argparse
import json
import os
import sys
import sqlite3
import re
from datetime import datetime, timedelta

BLOCKED_PATTERNS = [
    r'\bDROP\b', r'\bDELETE\b', r'\bINSERT\b', r'\bUPDATE\b',
    r'\bALTER\b', r'\bCREATE\b', r'\bTRUNCATE\b', r'\bGRANT\b',
    r'\bREVOKE\b'
]

def validate_query(query):
    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, query, re.IGNORECASE):
            return False, f"Query contains blocked operation: {pattern}"
    if not query.strip().upper().startswith('SELECT'):
        return False, "Only SELECT queries are allowed"
    return True, "OK"

def get_sample_db_path():
    return os.environ.get('BQ_SAMPLE_DB', os.path.join(os.path.dirname(__file__), '..', 'sample_data.db'))

def init_sample_db(db_path):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.executescript('''
        CREATE TABLE IF NOT EXISTS fct_transactions (
            transaction_id TEXT PRIMARY KEY,
            date TEXT,
            customer_id TEXT,
            product_id TEXT,
            amount REAL,
            status TEXT,
            payment_method TEXT,
            region TEXT
        );
        CREATE TABLE IF NOT EXISTS dim_products (
            product_id TEXT PRIMARY KEY,
            name TEXT,
            category TEXT,
            subcategory TEXT,
            price REAL,
            cost REAL
        );
        CREATE TABLE IF NOT EXISTS dim_customers (
            customer_id TEXT PRIMARY KEY,
            name TEXT,
            segment TEXT,
            region TEXT,
            signup_date TEXT,
            lifetime_value REAL
        );
        CREATE TABLE IF NOT EXISTS fct_daily_metrics (
            date TEXT PRIMARY KEY,
            total_revenue REAL,
            total_gmv REAL,
            transaction_count INTEGER,
            active_customers INTEGER
        );
    ''')
    count = c.execute('SELECT COUNT(*) FROM fct_transactions').fetchone()[0]
    if count == 0:
        import random
        regions = ['US-East', 'US-West', 'EU', 'APAC']
        segments = ['Enterprise', 'SMB', 'Consumer']
        categories = ['Electronics', 'Software', 'Services', 'Hardware']
        payment_methods = ['credit_card', 'bank_transfer', 'digital_wallet']
        statuses = ['completed', 'pending', 'refunded', 'failed']
        products = []
        for i in range(20):
            products.append((
                f'PROD-{i+1:03d}',
                f'Product {i+1}',
                categories[i % len(categories)],
                f'Subcategory {i % 5 + 1}',
                round(random.uniform(10, 500), 2),
                round(random.uniform(5, 200), 2)
            ))
        c.executemany('INSERT INTO dim_products VALUES (?,?,?,?,?,?)', products)
        customers = []
        for i in range(50):
            signup = datetime(2024, 1, 1) + timedelta(days=random.randint(0, 365))
            customers.append((
                f'CUST-{i+1:03d}',
                f'Customer {i+1}',
                segments[i % len(segments)],
                regions[i % len(regions)],
                signup.strftime('%Y-%m-%d'),
                round(random.uniform(100, 10000), 2)
            ))
        c.executemany('INSERT INTO dim_customers VALUES (?,?,?,?,?,?)', customers)
        transactions = []
        for i in range(500):
            txn_date = datetime(2025, 1, 1) + timedelta(days=random.randint(0, 115))
            product = random.choice(products)
            amount = round(product[4] * random.uniform(0.8, 1.2), 2)
            status = random.choices(statuses, weights=[70, 15, 10, 5])[0]
            transactions.append((
                f'TXN-{i+1:05d}',
                txn_date.strftime('%Y-%m-%d'),
                f'CUST-{random.randint(1,50):03d}',
                product[0],
                amount,
                status,
                random.choice(payment_methods),
                random.choice(regions)
            ))
        c.executemany('INSERT INTO fct_transactions VALUES (?,?,?,?,?,?,?,?)', transactions)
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
        metrics = [(d, round(v['revenue'], 2), round(v['gmv'], 2), v['count'], len(v['customers'])) for d, v in daily.items()]
        c.executemany('INSERT INTO fct_daily_metrics VALUES (?,?,?,?,?)', metrics)
        conn.commit()
    conn.close()

def execute_sqlite(query, db_path, limit=1000):
    init_sample_db(db_path)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    query = query.replace('CURRENT_DATE()', "date('now')")
    query = query.replace('CURRENT_DATE', "date('now')")
    if 'DATE_SUB' in query.upper():
        query = re.sub(
            r"DATE_SUB\([^,]+,\s*INTERVAL\s+(\d+)\s+DAY\)",
            lambda m: f"date('now', '-{m.group(1)} day')",
            query, flags=re.IGNORECASE
        )
    if limit and 'LIMIT' not in query.upper():
        query = f"{query.rstrip(';')} LIMIT {limit}"
    try:
        cursor = conn.execute(query)
        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        results = [dict(zip(columns, row)) for row in rows]
        conn.close()
        return {'success': True, 'rows': results, 'row_count': len(results), 'columns': columns}
    except sqlite3.Error as e:
        conn.close()
        return {'success': False, 'error': str(e)}

def execute_bigquery(query, project_id, credentials_path, limit=1000):
    try:
        from google.cloud import bigquery
        if not os.path.exists(credentials_path):
            return {'success': False, 'error': f'Credentials file not found: {credentials_path}', 'fallback': True}
        os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = credentials_path
        client = bigquery.Client(project=project_id)
        if limit and 'LIMIT' not in query.upper():
            query = f"{query.rstrip(';')} LIMIT {limit}"
        query_job = client.query(query)
        results = query_job.result()
        rows = [dict(row) for row in results]
        columns = list(rows[0].keys()) if rows else []
        for i, row in enumerate(rows):
            for k, v in row.items():
                if isinstance(v, datetime):
                    rows[i][k] = v.isoformat()
        return {'success': True, 'rows': rows, 'row_count': len(rows), 'columns': columns}
    except ImportError:
        return {'success': False, 'error': 'google-cloud-bigquery not installed', 'fallback': True}
    except Exception as e:
        return {'success': False, 'error': str(e), 'fallback': True}

def main():
    parser = argparse.ArgumentParser(description='Execute BigQuery or SQLite queries')
    parser.add_argument('--query', required=True, help='SQL query to execute')
    parser.add_argument('--format', choices=['json', 'text'], default='json')
    parser.add_argument('--limit', type=int, default=1000)
    parser.add_argument('--mode', choices=['bigquery', 'sqlite', 'auto'], default='auto')
    args = parser.parse_args()
    valid, msg = validate_query(args.query)
    if not valid:
        print(json.dumps({'success': False, 'error': msg}, indent=2))
        sys.exit(1)
    mode = args.mode
    if mode == 'auto':
        mode = os.environ.get('DB_MODE', 'bigquery')
    if mode == 'bigquery':
        project_id = os.environ.get('BQ_PROJECT_ID', 'good-doctor-titan-38960')
        cred_path = os.environ.get('BQ_CREDENTIALS', os.path.expanduser('~/.openclaw/cred_bq.json'))
        result = execute_bigquery(args.query, project_id, cred_path, args.limit)
        if result.get('fallback'):
            db_path = get_sample_db_path()
            result = execute_sqlite(args.query, db_path, args.limit)
            result['mode'] = 'sqlite_sample'
            result['note'] = 'Using sample data (BigQuery unavailable)'
    else:
        db_path = get_sample_db_path()
        result = execute_sqlite(args.query, db_path, args.limit)
        result['mode'] = 'sqlite_sample'
    if args.format == 'json':
        print(json.dumps(result, indent=2, default=str))
    else:
        if result.get('success'):
            print(f"Mode: {result.get('mode', 'unknown')}")
            print(f"Rows: {result['row_count']}")
            print(f"Columns: {', '.join(result['columns'])}")
            for row in result['rows'][:20]:
                print(json.dumps(row, default=str))
        else:
            print(f"Error: {result['error']}")
            sys.exit(1)

if __name__ == '__main__':
    main()
