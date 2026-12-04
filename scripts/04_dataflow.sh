#!/usr/bin/env bash
# Fase 5: ejecutar el pipeline en Dataflow
set -euo pipefail
PROJECT_ID="proyecto-final-cn"
REGION="us-central1"
BUCKET="certs-de-test-1"

python3 pipeline/main.py \
  --entrada="gs://$BUCKET/retail-landing" \
  --runner=DataflowRunner \
  --project="$PROJECT_ID" \
  --region="$REGION" \
  --job_name="retail-etl-$(date +%Y%m%d-%H%M%S)" \
  --temp_location="gs://$BUCKET/temp" \
  --staging_location="gs://$BUCKET/staging" \
  --service_account_email="sa-dataflow-retail@$PROJECT_ID.iam.gserviceaccount.com" \
  --machine_type=n1-standard-2 \
  --max_num_workers=4 \
  --setup_file=./pipeline/setup.py
