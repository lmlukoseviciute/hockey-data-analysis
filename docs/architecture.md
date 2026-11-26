# Architecture decisions

One PostgreSQL 16 server contains hockey_analytics, airflow_metadata and metabase_app. Docker named volumes persist storage. Raw and ops are created by SQL; dbt owns staging and marts. Dashboard connections use a read-only role.

Python collects the small source dataset in memory with three concurrent HTTP requests, request timeouts, bounded retries and page-level parsing validation. It refuses empty pages and duplicate source team-season keys. Pagination is discovered from the source controls.

The runner holds a session-level PostgreSQL advisory lock for the entire execution. A UUID identifies one logical run; Airflow derives it deterministically from the DAG run ID. The loader transaction replaces that run's existing raw rows and commits ingestion metadata together. Other runs remain intact.

The run UUID is passed explicitly to dbt. Source values are type-converted, whitespace is normalised, blank overtime losses become NULL, and tests enforce completeness, ranges, uniqueness, goal difference and dimension relationships. The pipeline marks success only after dbt exits successfully. Exceptions record failure with a short safe message; detailed stack traces stay in CLI/Airflow logs.

The first release uses full table rebuilds because the dataset is small. dbt models are not atomically promoted together. For production, build run-specific tables, test them, then switch published views in one transaction. Add per-service database privileges, versioned migrations, durable log storage and secret management before external deployment.

Streamlit provides the immediately usable dashboard. Metabase remains optional for practising BI tool connections. All persistent application storage uses PostgreSQL.

Airflow invokes the pipeline through a dedicated virtual environment inside its container. This isolates dbt and dashboard dependencies from Airflow dependencies while retaining the same tested pipeline code.
