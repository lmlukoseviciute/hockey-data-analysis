# Dashboard

Start with `docker compose up -d --build postgres dashboard` and `docker compose run --rm pipeline`, then visit http://localhost:8501.

Season and team filters apply to every analytical panel and CSV download. Pipeline history remains unfiltered. Data is cached for 30 seconds with an explicit Refresh data button. Missing tables, empty selections, failed builds and insufficient seasons have visible states.

Metabase is optional; connection instructions are in the root README.
