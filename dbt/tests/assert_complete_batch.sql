select 1 as invalid_batch
where (select count(*) from {{ ref('stg_team_seasons') }}) = 0
 or (select count(*) from {{ ref('stg_team_seasons') }}) <>
    (select rows_loaded from {{ source('ops', 'pipeline_runs') }} where run_id='{{ var("run_id") }}'::uuid)
