\set p random(1, :events)
\set w random(0, 99)
SELECT position, athlete_id, finish_seconds, age_group, age_grade, achievement
  FROM finishes WHERE parkrun_id = :p AND event_date = DATE '2025-01-04' + 7 * :w ORDER BY position;
