CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS marts;
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS ops;
CREATE TABLE IF NOT EXISTS ops.pipeline_runs (
 run_id uuid PRIMARY KEY, started_at timestamptz NOT NULL DEFAULT now(),
 finished_at timestamptz, ingestion_status text NOT NULL DEFAULT 'running'
 CHECK (ingestion_status IN ('running','succeeded','failed')),
 pipeline_status text NOT NULL DEFAULT 'running'
 CHECK (pipeline_status IN ('running','succeeded','failed')),
 pages_expected integer NOT NULL DEFAULT 0, pages_fetched integer NOT NULL DEFAULT 0,
 rows_loaded integer NOT NULL DEFAULT 0, error_message text
);
CREATE TABLE IF NOT EXISTS raw.team_season_records (
 run_id uuid REFERENCES ops.pipeline_runs, source_url text NOT NULL,
 source_row integer NOT NULL CHECK(source_row > 0), scraped_at timestamptz NOT NULL DEFAULT now(),
 team_name_raw text, season_year_raw text, wins_raw text, losses_raw text,
 ot_losses_raw text, win_pct_raw text, goals_for_raw text, goals_against_raw text,
 goal_difference_raw text, PRIMARY KEY(run_id,source_url,source_row)
);
