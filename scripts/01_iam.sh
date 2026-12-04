#!/usr/bin/env bash
# Fase 2: APIs y cuenta de servicio con permisos mínimos
set -euo pipefail

PROJECT_ID="proyecto-final-cn"
BUCKET="certs-de-test-1"
SA_NAME="sa-dataflow-retail"
SA_EMAIL="${SA_NAME}@${PROJECT_ID}.iam.gserviceaccount.com"

# 1. Activar las APIs
gcloud services enable compute.googleapis.com dataflow.googleapis.com \
  bigquery.googleapis.com logging.googleapis.com iam.googleapis.com \
  storage.googleapis.com --project="$PROJECT_ID"

# 2. Crear la cuenta de servicio (si no existe)
gcloud iam service-accounts describe "$SA_EMAIL" --project="$PROJECT_ID" >/dev/null 2>&1 ||
  gcloud iam service-accounts create "$SA_NAME" \
    --display-name="Dataflow retail" --project="$PROJECT_ID"

# 3. Roles en el proyecto
for ROL in dataflow.worker bigquery.dataEditor bigquery.jobUser logging.logWriter; do
  gcloud projects add-iam-policy-binding "$PROJECT_ID" \
    --member="serviceAccount:$SA_EMAIL" --role="roles/$ROL" \
    --condition=None >/dev/null
done

# 4. Acceso solo a este bucket
gcloud storage buckets add-iam-policy-binding "gs://$BUCKET" \
  --member="serviceAccount:$SA_EMAIL" --role="roles/storage.objectAdmin" >/dev/null

# 5. Verificar los roles
gcloud projects get-iam-policy "$PROJECT_ID" \
  --flatten="bindings[].members" \
  --filter="bindings.members:$SA_EMAIL" \
  --format="value(bindings.role)"
