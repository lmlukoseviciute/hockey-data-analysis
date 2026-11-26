# Ice Ledger — Historical Hockey Analytics

[![Pipeline checks](https://github.com/lmlukoseviciute/hockey-data-analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/lmlukoseviciute/hockey-data-analysis/actions/workflows/ci.yml)

A Python → PostgreSQL → dbt analytics pipeline, orchestrated with Airflow, with a ready-to-use interactive Streamlit dashboard. Explore which source team labels performed consistently well and how scoring relates to winning. Optional Metabase connects to the same analytical tables and uses PostgreSQL for its application storage.

This is ELT: load the source fields first, then clean and model them inside PostgreSQL. Source: [Scrape This Site's hockey sandbox](https://www.scrapethissite.com/pages/forms/).

## Run locally

Install Docker Desktop with Compose v2 (on Windows, enable its WSL2 backend). Allocate approximately 6 GB RAM if using Airflow and Metabase together. In PowerShell or a terminal:

```bash
git clone https://github.com/lmlukoseviciute/hockey-data-analysis.git
cd hockey-data-analysis
cp .env.example .env
docker compose up -d --build postgres dashboard
docker compose run --rm pipeline
```

PowerShell also supports `Copy-Item .env.example .env`. The repository is private: authenticate Git with an account that can access it.

Open **http://localhost:8501** for the dashboard. Until the first successful build, it displays setup instructions. Use **Refresh data** after a run. Refreshing the browser alone may reuse the 30-second data cache.

A full refresh discovers pagination automatically, fetches with concurrency limited to three, loads a complete batch, builds four dbt models, and runs data-quality checks. Normal runs use real website data. The small saved fixture is only for deterministic tests.

## Dashboard

- **Season overview:** team and year filters, coverage indicators, win-percentage ranking and scoring scatterplot.
- **Team performance:** historical trajectory, consistency versus average performance, minimum-season filter.
- **Pipeline health:** run outcomes, page coverage, row counts, times and failure information.
- Inspect observations and download the filtered CSV.

The application queries PostgreSQL live; it does not fabricate data or depend on a committed database file.

## Airflow

```bash
docker compose --profile orchestration up -d --build airflow
```

Open **http://localhost:8080**, sign in as `hockeyadmin` with `AIRFLOW_ADMIN_PASSWORD` from `.env`, enable `hockey_pipeline`, and trigger it. The DAG runs manually by default because the source is historical. A single task invokes the same pipeline entry point used from the CLI; dbt manages its model-level dependency graph. Retries use a deterministic run ID and wait two minutes, up to twice. A PostgreSQL advisory lock prevents manual and scheduled runs from overlapping.

Airflow is a local learning deployment with scheduler and webserver in one container. Its metadata lives in `airflow_metadata`. Task logs can be inspected with `docker compose logs airflow`; this starter does not implement durable remote log storage.

## Optional Metabase

```bash
docker compose --profile metabase up -d metabase
```

Open **http://localhost:3000**, complete Metabase's initial account setup, and add PostgreSQL with host `postgres`, port `5432`, database `hockey_analytics`, user `dashboard_reader`, and the `POSTGRES_PASSWORD` from `.env`. Explore the `marts` schema. This optional BI service starts without saved Metabase charts; the complete supplied dashboard is Streamlit.

Metabase's own users, questions and dashboards are stored separately in `metabase_app`. All three databases use the same local PostgreSQL server. The dashboard role has read-only analytical access. The pipeline and local orchestration use the PostgreSQL administrator account for easy setup; split service privileges before deploying externally.

## Architecture and structure

```mermaid
flowchart TD
  Source[Hockey sandbox] --> Python[Python extraction and loading]
  Python --> Raw[PostgreSQL raw]
  Raw --> Staging[dbt staging]
  Staging --> Marts[dbt marts]
  Marts --> Dashboard[Streamlit dashboard]
  Marts --> BI[Optional Metabase]
  Airflow[Airflow] -.-> Python
  Airflow -.-> Staging
```

| Directory | Responsibility |
|---|---|
| `scraper/` | Async HTTP, HTML parsing, transactional load and pipeline runner |
| `sql/` | PostgreSQL bootstrap and ingestion/run tables |
| `dbt/` | Sources, staging, dimensions, facts, summaries and tests |
| `airflow/` | Container, startup script and manual DAG |
| `dashboards/` | Interactive PostgreSQL dashboard |
| `notebooks/` | Reproducible exploratory analysis |
| `tests/` | Real HTML fixture, parser, PostgreSQL retry and UI checks |
| `docs/` | Data dictionary, design choices and analysis guide |
| `.github/workflows/` | PostgreSQL integration checks and Docker builds |

## Test and develop

Python 3.12 is the tested runtime. Install `requirements-dev.txt` in a virtual environment. Set `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, and `PGPASSWORD` to your local PostgreSQL service. Compose supplies these inside containers; host-side Python does not automatically load `.env`.

```bash
python -m pytest -q
ruff check .
python -m scraper.main
```

Enable the database integration test with `TEST_DATABASE=1`; enable dashboard checks after a successful pipeline with `DASHBOARD_TEST=1`. In PowerShell set variables with `$env:TEST_DATABASE="1"`. Tests without those variables skip the corresponding integration checks.

Offline pipeline smoke test, in a disposable database only:

```bash
python -m scraper.main --fixture tests/fixtures/hockey_page.html
```

This replaces the current marts with the 25-row test fixture. Restore the full data with a normal pipeline run afterward. `--run-id <uuid>` reuses an ingestion identity for retry testing. Raw rows from other runs are retained; marts represent only the current selected batch.

`dbt/profiles.yml` contains environment references, not credentials. For standalone dbt commands, supply the exact successful ingestion `run_id` via `--vars`. The local schema-name macro intentionally uses fixed `staging` and `marts` names; isolate developer databases if sharing a server.

## Data quality and limitations

- Missing overtime losses remain NULL. Source fields omit historical ties: do not infer games played by adding the displayed result columns.
- Win percentage comes from the source. A change from 0.50 to 0.55 is five percentage points.
- A source label is not a researched franchise identity. Renames and reused names affect longitudinal interpretation.
- Season lengths differ. Totals and unweighted average seasonal percentages need careful interpretation.
- Previous-season changes require consecutive source years; gaps do not become one-year changes.
- A retry transaction replaces only its own raw batch. Parsing failures never publish an incomplete raw snapshot.
- dbt publishes each model separately. A failure can leave mixed model versions; pipeline warnings make this visible. Atomic promotion is a future improvement.
- Raw field text is preserved, not a full HTML archive. The committed HTML fixture is a small source sample for parser tests.
- GitHub stores code and runs CI; it does not host the PostgreSQL/Airflow/Streamlit services. The Compose setup runs on your computer or a Docker-capable server.

Use URL-safe development passwords for the Airflow database URI. All web and database ports bind to localhost. Change example passwords and add proper authentication/TLS before an external deployment.

`docker compose down` preserves the database volume. `docker compose down -v` deletes all local databases. Initialization scripts run only for a new volume; future schema changes need migrations.

See [data dictionary](docs/data_dictionary.md), [architecture](docs/architecture.md) and [analysis guide](docs/findings.md).
