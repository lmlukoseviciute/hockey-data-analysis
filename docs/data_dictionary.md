# Data dictionary

| Object | Grain | Key | Measures / attributes |
|---|---|---|---|
| `ops.pipeline_runs` | One logical execution | run_id UUID | ingestion_status, pipeline_status, start/end times, pages_expected, pages_fetched, rows_loaded, error_message |
| `raw.team_season_records` | One source row in one extraction | run_id, source_url, source_row | Source text fields with `_raw` suffix, extraction timestamp |
| `staging.stg_team_seasons` | One cleaned source team-season in selected run | team_name, season_year | wins, losses, nullable ot_losses, win_pct, goals_for, goals_against, source_goal_difference, provenance |
| `marts.dim_teams` | One cleaned source label | team_id | MD5 of cleaned label; team_name |
| `marts.fct_team_seasons` | One source label and season | team_id, season_year | typed results, goal_difference, season_win_pct_rank, previous_season_win_pct, win_pct_change_pp, run_id, scraped_at |
| `marts.team_performance_summary` | One label across observed seasons | team_id | seasons_played, first/last_season, avg_win_pct, best_win_pct/year, win_pct_stddev, avg_goal_difference |

Raw measures are text. Counts and season years become PostgreSQL integers; win proportions are numeric(6,5); DENSE_RANK and counts are bigint. Extraction times are timestamptz. Metadata primary/foreign keys are physical constraints. dbt keys are logical, checked through tests. The fact table includes team_name to simplify dashboard queries.

Summary mean is unweighted by games. Standard deviation is sample standard deviation and NULL with fewer than two observations. Best-season ties use the earliest source year. Rank is by win percentage, not league points. The source Year field is used as labelled; no season-end date is inferred.
