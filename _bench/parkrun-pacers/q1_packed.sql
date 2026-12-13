\set p random(1, :events)
\set w random(0, 99)
SELECT athlete_ids, finish_seconds, age_groups, age_grades, achievements
  FROM results WHERE parkrun_id = :p AND event_date = DATE '2025-01-04' + 7 * :w;
