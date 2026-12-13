\set n random(1, 10000)
SELECT athlete_id AS a FROM sample WHERE n = :n \gset
SELECT parkrun_id, event_date, position, finish_seconds, age_group, age_grade
  FROM finishes WHERE athlete_id = :a ORDER BY event_date DESC;
