select * from {{ ref('stg_team_seasons') }}
where source_goal_difference <> goals_for - goals_against
 or source_goal_difference is null or goals_for is null or goals_against is null
