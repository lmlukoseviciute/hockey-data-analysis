select * from {{ ref('stg_team_seasons') }}
where win_pct not between 0 and 1 or win_pct is null
 or wins < 0 or wins is null or losses < 0 or losses is null
 or ot_losses < 0 or goals_for < 0 or goals_against < 0 or team_name = ''
