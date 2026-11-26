with previous as (
 select *, lag(season_year) over w as previous_year, lag(win_pct) over w as previous_pct
 from {{ ref('stg_team_seasons') }}
 window w as (partition by team_name order by season_year)
)
select md5(team_name) as team_id, team_name, season_year, wins, losses, ot_losses,
 win_pct, goals_for, goals_against, goals_for - goals_against as goal_difference,
 dense_rank() over (partition by season_year order by win_pct desc) as season_win_pct_rank,
 case when previous_year = season_year - 1 then previous_pct end as previous_season_win_pct,
 case when previous_year = season_year - 1 then 100 * (win_pct - previous_pct) end as win_pct_change_pp,
 run_id, scraped_at
from previous
