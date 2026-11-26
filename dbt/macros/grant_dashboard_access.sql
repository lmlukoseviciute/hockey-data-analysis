{% macro grant_dashboard_access() %}
DO $block$
BEGIN
 IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname='dashboard_reader') THEN
  GRANT USAGE ON SCHEMA marts TO dashboard_reader;
  GRANT SELECT ON {{ this }} TO dashboard_reader;
 END IF;
END $block$;
{% endmacro %}
