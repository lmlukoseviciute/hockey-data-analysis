select team_name, season_year from {{ ref('stg_team_seasons') }}
group by 1,2 having count(*) <> 1
