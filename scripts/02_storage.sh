#!/usr/bin/env bash
# Fase 3: clase Standard y ciclo de vida a Nearline
set -euo pipefail
BUCKET="certs-de-test-1"

gcloud storage buckets update "gs://$BUCKET" --default-storage-class=STANDARD
gcloud storage objects update "gs://$BUCKET/retail-landing/**" --storage-class=STANDARD
gcloud storage buckets update "gs://$BUCKET" --lifecycle-file=config/lifecycle.json
gcloud storage buckets describe "gs://$BUCKET" --format="yaml(default_storage_class,lifecycle_config)"
