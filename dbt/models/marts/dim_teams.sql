select distinct md5(team_name) as team_id, team_name
from {{ ref('stg_team_seasons') }}
