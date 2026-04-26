#!/usr/bin/env python3
"""Schema discovery and business language mapping for BigQuery tables."""

import argparse
import json
import os
import re

TABLE_MAPPINGS = {
    'fct_transactions': {
        'business_name': 'Transactions',
        'description': 'All transaction records including completed, pending, and refunded',
        'columns': {
            'transaction_id': {'type': 'STRING', 'business': 'Transaction ID', 'description': 'Unique identifier'},
            'date': {'type': 'DATE', 'business': 'Date', 'description': 'Transaction date'},
            'customer_id': {'type': 'STRING', 'business': 'Customer ID', 'description': 'Customer reference'},
            'product_id': {'type': 'STRING', 'business': 'Product ID', 'description': 'Product reference'},
            'amount': {'type': 'FLOAT', 'business': 'Amount', 'description': 'Transaction value in USD'},
            'status': {'type': 'STRING', 'business': 'Status', 'description': 'completed, pending, refunded, failed'},
            'payment_method': {'type': 'STRING', 'business': 'Payment Method', 'description': 'credit_card, bank_transfer, digital_wallet'},
            'region': {'type': 'STRING', 'business': 'Region', 'description': 'US-East, US-West, EU, APAC'}
        }
    },
    'dim_products': {
        'business_name': 'Products',
        'description': 'Product catalog with pricing and categorization',
        'columns': {
            'product_id': {'type': 'STRING', 'business': 'Product ID', 'description': 'Unique identifier'},
            'name': {'type': 'STRING', 'business': 'Product Name', 'description': 'Display name'},
            'category': {'type': 'STRING', 'business': 'Category', 'description': 'Electronics, Software, Services, Hardware'},
            'subcategory': {'type': 'STRING', 'business': 'Subcategory', 'description': 'Detailed classification'},
            'price': {'type': 'FLOAT', 'business': 'Price', 'description': 'List price in USD'},
            'cost': {'type': 'FLOAT', 'business': 'Cost', 'description': 'Unit cost in USD'}
        }
    },
    'dim_customers': {
        'business_name': 'Customers',
        'description': 'Customer profiles and segmentation',
        'columns': {
            'customer_id': {'type': 'STRING', 'business': 'Customer ID', 'description': 'Unique identifier'},
            'name': {'type': 'STRING', 'business': 'Customer Name', 'description': 'Display name'},
            'segment': {'type': 'STRING', 'business': 'Segment', 'description': 'Enterprise, SMB, Consumer'},
            'region': {'type': 'STRING', 'business': 'Region', 'description': 'US-East, US-West, EU, APAC'},
            'signup_date': {'type': 'DATE', 'business': 'Signup Date', 'description': 'Account creation date'},
            'lifetime_value': {'type': 'FLOAT', 'business': 'Lifetime Value', 'description': 'Total revenue from customer'}
        }
    },
    'fct_daily_metrics': {
        'business_name': 'Daily Metrics',
        'description': 'Aggregated daily business performance metrics',
        'columns': {
            'date': {'type': 'DATE', 'business': 'Date', 'description': 'Metric date'},
            'total_revenue': {'type': 'FLOAT', 'business': 'Total Revenue', 'description': 'Sum of completed transaction amounts'},
            'total_gmv': {'type': 'FLOAT', 'business': 'Total GMV', 'description': 'Gross merchandise value (all transactions)'},
            'transaction_count': {'type': 'INTEGER', 'business': 'Transaction Count', 'description': 'Number of transactions'},
            'active_customers': {'type': 'INTEGER', 'business': 'Active Customers', 'description': 'Unique customers with transactions'}
        }
    }
}

BUSINESS_METRICS = {
    'revenue': {'sql': 'SUM(amount)', 'filter': "status = 'completed'", 'table': 'fct_transactions'},
    'gmv': {'sql': 'SUM(amount)', 'filter': None, 'table': 'fct_transactions'},
    'aov': {'sql': 'AVG(amount)', 'filter': "status = 'completed'", 'table': 'fct_transactions'},
    'transaction_count': {'sql': 'COUNT(*)', 'filter': None, 'table': 'fct_transactions'},
    'active_customers': {'sql': 'COUNT(DISTINCT customer_id)', 'filter': None, 'table': 'fct_transactions'},
    'refunded_amount': {'sql': 'SUM(amount)', 'filter': "status = 'refunded'", 'table': 'fct_transactions'},
    'conversion_rate': {'sql': 'SUM(CASE WHEN status = \'completed\' THEN 1 ELSE 0 END) * 100.0 / COUNT(*)', 'filter': None, 'table': 'fct_transactions'},
    'total_revenue': {'sql': 'SUM(total_revenue)', 'filter': None, 'table': 'fct_daily_metrics'},
    'total_gmv': {'sql': 'SUM(total_gmv)', 'filter': None, 'table': 'fct_daily_metrics'},
}

def list_tables():
    result = {'tables': []}
    for table_id, info in TABLE_MAPPINGS.items():
        result['tables'].append({
            'id': table_id,
            'name': info['business_name'],
            'description': info['description'],
            'column_count': len(info['columns'])
        })
    return result

def get_table_schema(table_id):
    table_id = table_id.lower().replace('analytics.', '')
    if table_id not in TABLE_MAPPINGS:
        return {'error': f'Table not found: {table_id}', 'available': list(TABLE_MAPPINGS.keys())}
    info = TABLE_MAPPINGS[table_id]
    return {
        'table': table_id,
        'business_name': info['business_name'],
        'description': info['description'],
        'columns': [
            {'name': col, **details}
            for col, details in info['columns'].items()
        ]
    }

def translate_metric(metric_name):
    metric_name = metric_name.lower().replace(' ', '_')
    if metric_name in BUSINESS_METRICS:
        m = BUSINESS_METRICS[metric_name]
        return {
            'metric': metric_name,
            'sql_expression': m['sql'],
            'table': m['table'],
            'filter': m['filter']
        }
    return {'error': f'Metric not found: {metric_name}', 'available': list(BUSINESS_METRICS.keys())}

def list_metrics():
    return {
        'metrics': [
            {'name': k, 'sql_expression': v['sql'], 'table': v['table'], 'filter': v.get('filter')}
            for k, v in BUSINESS_METRICS.items()
        ]
    }

def main():
    parser = argparse.ArgumentParser(description='Schema discovery and business mapping')
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--list-tables', action='store_true', help='List all available tables')
    group.add_argument('--table', type=str, help='Get schema for specific table')
    group.add_argument('--list-metrics', action='store_true', help='List all business metrics')
    group.add_argument('--metric', type=str, help='Get SQL for a business metric')
    parser.add_argument('--format', choices=['json', 'text'], default='json')
    args = parser.parse_args()
    if args.list_tables:
        result = list_tables()
    elif args.table:
        result = get_table_schema(args.table)
    elif args.list_metrics:
        result = list_metrics()
    elif args.metric:
        result = translate_metric(args.metric)
    if args.format == 'json':
        print(json.dumps(result, indent=2))
    else:
        if 'tables' in result:
            print("Available Tables:")
            for t in result['tables']:
                print(f"  - {t['id']} ({t['name']}): {t['description']}")
        elif 'error' in result and 'available' in result:
            print(f"Error: {result['error']}")
            print(f"Available: {', '.join(result['available'])}")
        elif 'columns' in result:
            print(f"Table: {result['table']} ({result['business_name']})")
            print(f"Description: {result['description']}")
            print("Columns:")
            for col in result['columns']:
                print(f"  - {col['name']} ({col['type']}): {col['business']} - {col['description']}")
        elif 'metrics' in result:
            print("Available Metrics:")
            for m in result['metrics']:
                print(f"  - {m['name']}: {m['sql_expression']} from {m['table']}")
        elif 'metric' in result:
            print(f"Metric: {result['metric']}")
            print(f"SQL: {result['sql_expression']}")
            print(f"Table: {result['table']}")
            if result.get('filter'):
                print(f"Filter: {result['filter']}")
        else:
            print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()
