#!/usr/bin/env bash
set -euo pipefail
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname postgres <<'SQL'
CREATE DATABASE airflow_metadata;
CREATE DATABASE metabase_app;
SQL
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname hockey_analytics -f /schema/init_database.sql
# Dashboard uses a read-only role; password is supplied through psql variable quoting.
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname hockey_analytics -v pass="$POSTGRES_PASSWORD" <<'SQL'
CREATE ROLE dashboard_reader LOGIN PASSWORD :'pass';
GRANT CONNECT ON DATABASE hockey_analytics TO dashboard_reader;
GRANT USAGE ON SCHEMA ops, marts TO dashboard_reader;
GRANT SELECT ON ops.pipeline_runs TO dashboard_reader;
SQL
