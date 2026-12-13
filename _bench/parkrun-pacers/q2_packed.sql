\set n random(1, 10000)
SELECT athlete_id AS a FROM sample WHERE n = :n \gset
SELECT r.parkrun_id, r.event_date, u.position, u.finish_seconds, u.age_group, u.age_grade
  FROM results r
 CROSS JOIN LATERAL unnest(r.athlete_ids, r.finish_seconds, r.age_groups, r.age_grades)
      WITH ORDINALITY AS u(athlete_id, finish_seconds, age_group, age_grade, position)
 WHERE r.athlete_ids @> ARRAY[:a]::integer[] AND u.athlete_id = :a ORDER BY r.event_date DESC;
