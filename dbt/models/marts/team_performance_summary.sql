select team_id, max(team_name) as team_name, count(*) as seasons_played,
 min(season_year) as first_season, max(season_year) as last_season,
 avg(win_pct) as avg_win_pct, max(win_pct) as best_win_pct,
 (array_agg(season_year order by win_pct desc, season_year))[1] as best_season_year,
 stddev_samp(win_pct) as win_pct_stddev, avg(goal_difference) as avg_goal_difference
from {{ ref('fct_team_seasons') }} group by team_id
