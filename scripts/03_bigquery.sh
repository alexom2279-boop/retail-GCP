#!/usr/bin/env bash
# Fase 4: dataset, tablas de hechos y dimensiones
set -euo pipefail
PROJECT_ID="proyecto-final-cn"
REGION="us-central1"
RAIZ="gs://certs-de-test-1/retail-landing"
BQ="bq --project_id=$PROJECT_ID --location=$REGION"

$BQ show retail >/dev/null 2>&1 || $BQ mk --dataset retail

$BQ query --use_legacy_sql=false < sql/01_tablas.sql

for T in tiendas productos clientes calendario; do
  $BQ load --replace --autodetect --source_format=CSV \
    "retail.dim_$T" "$RAIZ/referencias/$T.csv"
done

$BQ query --use_legacy_sql=false \
 'SELECT table_id, row_count FROM retail.__TABLES__ ORDER BY table_id'
