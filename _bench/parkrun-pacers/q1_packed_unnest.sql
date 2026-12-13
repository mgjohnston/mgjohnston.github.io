\set p random(1, :events)
\set w random(0, 99)
SELECT u.position, u.athlete_id, u.finish_seconds, u.age_group, u.age_grade, u.achievement
  FROM results r
 CROSS JOIN LATERAL unnest(r.athlete_ids, r.finish_seconds, r.age_groups, r.age_grades, r.achievements)
      WITH ORDINALITY AS u(athlete_id, finish_seconds, age_group, age_grade, achievement, position)
 WHERE r.parkrun_id = :p AND r.event_date = DATE '2025-01-04' + 7 * :w;
