#!/usr/bin/env python3
"""Generate formatted reports from query results."""

import argparse
import json
import sys
from datetime import datetime

def format_table_text(columns, rows, max_rows=20):
    if not rows:
        return "No data found."
    display_rows = rows[:max_rows]
    col_widths = {col: len(str(col)) for col in columns}
    for row in display_rows:
        for col in columns:
            val = str(row.get(col, ''))
            col_widths[col] = max(col_widths[col], len(val))
    header = ' | '.join(col.ljust(col_widths[col]) for col in columns)
    separator = '-+-'.join('-' * col_widths[col] for col in columns)
    lines = [header, separator]
    for row in display_rows:
        line = ' | '.join(str(row.get(col, '')).ljust(col_widths[col]) for col in columns)
        lines.append(line)
    if len(rows) > max_rows:
        lines.append(f"... and {len(rows) - max_rows} more rows")
    return '\n'.join(lines)

def format_bullet_list(columns, rows, max_rows=20):
    if not rows:
        return "No data found."
    display_rows = rows[:max_rows]
    lines = []
    for i, row in enumerate(display_rows, 1):
        parts = []
        for col in columns:
            val = row.get(col, '')
            if isinstance(val, float):
                val = f"{val:,.2f}"
            parts.append(f"{col}: {val}")
        lines.append(f"{i}. " + " | ".join(parts))
    if len(rows) > max_rows:
        lines.append(f"... and {len(rows) - max_rows} more rows")
    return '\n'.join(lines)

def generate_summary(columns, rows):
    if not rows:
        return "No data to summarize."
    summary = []
    summary.append(f"Total rows: {len(rows)}")
    summary.append(f"Columns: {', '.join(columns)}")
    numeric_cols = []
    for col in columns:
        if rows and isinstance(rows[0].get(col), (int, float)):
            numeric_cols.append(col)
    if numeric_cols:
        summary.append("\nNumeric Summary:")
        for col in numeric_cols:
            values = [r[col] for r in rows if r.get(col) is not None]
            if values:
                total = sum(values)
                avg = total / len(values)
                min_val = min(values)
                max_val = max(values)
                summary.append(f"  {col}:")
                summary.append(f"    Sum: {total:,.2f}")
                summary.append(f"    Average: {avg:,.2f}")
                summary.append(f"    Min: {min_val:,.2f}")
                summary.append(f"    Max: {max_val:,.2f}")
    return '\n'.join(summary)

def generate_report(data, report_type='summary', title=None, columns=None, output_format='text'):
    if isinstance(data, str):
        data = json.loads(data)
    if not data.get('success'):
        return f"Error: {data.get('error', 'Unknown error')}"
    rows = data.get('rows', [])
    cols = columns or data.get('columns', [])
    if not cols and rows:
        cols = list(rows[0].keys())
    output = []
    if title:
        output.append(f"{'=' * 50}")
        output.append(f"  {title}")
        output.append(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        output.append(f"{'=' * 50}")
    mode = data.get('mode', 'unknown')
    if mode == 'sqlite_sample':
        output.append(f"Note: Using sample data ({data.get('note', '')})")
        output.append("")
    if report_type == 'summary':
        output.append(generate_summary(cols, rows))
    elif report_type == 'table':
        output.append(format_table_text(cols, rows))
    elif report_type == 'bullet':
        output.append(format_bullet_list(cols, rows))
    elif report_type == 'full':
        output.append(generate_summary(cols, rows))
        output.append("")
        output.append("--- Detailed Results ---")
        output.append(format_bullet_list(cols, rows))
    return '\n'.join(output)

def main():
    parser = argparse.ArgumentParser(description='Generate formatted reports from query results')
    parser.add_argument('--input', required=True, help='JSON file with query results or JSON string')
    parser.add_argument('--type', choices=['summary', 'table', 'bullet', 'full'], default='summary')
    parser.add_argument('--title', type=str, help='Report title')
    parser.add_argument('--columns', type=str, help='Comma-separated column names')
    parser.add_argument('--format', choices=['text', 'json'], default='text')
    args = parser.parse_args()
    try:
        if args.input.endswith('.json') and not args.input.startswith('{'):
            with open(args.input, 'r') as f:
                data = f.read()
        else:
            data = args.input
    except FileNotFoundError:
        print(json.dumps({'success': False, 'error': f'File not found: {args.input}'}))
        sys.exit(1)
    columns = args.columns.split(',') if args.columns else None
    report = generate_report(data, args.type, args.title, columns, args.format)
    if args.format == 'json':
        print(json.dumps({'report': report, 'type': args.type}))
    else:
        print(report)

if __name__ == '__main__':
    main()
