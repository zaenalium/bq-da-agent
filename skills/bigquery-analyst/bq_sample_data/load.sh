#!/bin/bash
# Load sample data into BigQuery
# Requires: gcloud auth login && gcloud config set project good-doctor-titan-38960

PROJECT="good-doctor-titan-38960"
DATASET="analytics"

echo "Creating dataset..."
bq mk --dataset --if_not_exists ${PROJECT}:${DATASET}

echo "Loading tables..."
bq load --source_format=CSV --skip_leading_rows=1 --replace   ${PROJECT}:${DATASET}.dim_products dim_products.csv

bq load --source_format=CSV --skip_leading_rows=1 --replace   ${PROJECT}:${DATASET}.dim_customers dim_customers.csv

bq load --source_format=CSV --skip_leading_rows=1 --replace   ${PROJECT}:${DATASET}.fct_transactions fct_transactions.csv

bq load --source_format=CSV --skip_leading_rows=1 --replace   ${PROJECT}:${DATASET}.fct_daily_metrics fct_daily_metrics.csv

echo "Done! Tables loaded into ${PROJECT}:${DATASET}"
