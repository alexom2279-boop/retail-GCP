#!/usr/bin/env bash
# Fase 6: conteos en BigQuery y descartes en Cloud Logging
set -euo pipefail
bq --project_id=proyecto-final-cn --location=us-central1 query \
  --use_legacy_sql=false < sql/02_validacion.sql

gcloud logging read \
  'resource.type="dataflow_step" AND jsonPayload.message:"RESUMEN_DESCARTES"' \
  --project=proyecto-final-cn --freshness=1d \
  --format='value(jsonPayload.message)'
