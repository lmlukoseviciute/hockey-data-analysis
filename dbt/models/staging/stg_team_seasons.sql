select
 regexp_replace(trim(team_name_raw), '\s+', ' ', 'g') as team_name,
 season_year_raw::integer as season_year, wins_raw::integer as wins,
 losses_raw::integer as losses, nullif(ot_losses_raw, '')::integer as ot_losses,
 win_pct_raw::numeric(6,5) as win_pct, goals_for_raw::integer as goals_for,
 goals_against_raw::integer as goals_against,
 goal_difference_raw::integer as source_goal_difference,
 r.run_id, r.scraped_at, r.source_url, r.source_row
from {{ source('raw', 'team_season_records') }} r
join {{ source('ops', 'pipeline_runs') }} p using (run_id)
where r.run_id = '{{ var("run_id") }}'::uuid and p.ingestion_status = 'succeeded'
