# Pipeline de datos retail en Google Cloud

Cloud Storage -> Dataflow (Apache Beam) -> BigQuery -> Data Studio.
Permisos con Cloud IAM y registro de descartes en Cloud Logging.
Los datos son sinteticos y no se incluyen en el repositorio.

## Orden de ejecucion
1. bash scripts/01_iam.sh
2. bash scripts/02_storage.sh
3. bash scripts/03_bigquery.sh
4. pip install "apache-beam[gcp]" setuptools build
5. bash scripts/04_dataflow.sh
6. bash scripts/05_validar.sh
7. bq --location=us-central1 query --use_legacy_sql=false < sql/03_vista.sql
