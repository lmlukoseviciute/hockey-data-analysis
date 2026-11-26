#!/usr/bin/env bash
set -euo pipefail
airflow db migrate
if ! airflow users list | grep -q hockeyadmin; then
 airflow users create --username hockeyadmin --password "$AIRFLOW_ADMIN_PASSWORD" --firstname Hockey --lastname Admin --role Admin --email admin@example.local
fi
airflow scheduler &
scheduler_pid=$!
trap 'kill "$scheduler_pid" 2>/dev/null || true' EXIT TERM INT
airflow webserver &
web_pid=$!
trap 'kill "$scheduler_pid" "$web_pid" 2>/dev/null || true' EXIT TERM INT
wait -n "$scheduler_pid" "$web_pid"
