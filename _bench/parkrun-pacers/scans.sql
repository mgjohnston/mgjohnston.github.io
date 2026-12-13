-- Whole-archive questions, on one core (as on a small shared VM). Each runs three times.
\pset pager off
\timing on
SET max_parallel_workers_per_gather = 0;
SET work_mem = '256MB';
\echo == sub-20 finishes: rows
SELECT count(*), round(avg(finish_seconds)) FROM finishes WHERE finish_seconds BETWEEN 1 AND 1199;
SELECT count(*), round(avg(finish_seconds)) FROM finishes WHERE finish_seconds BETWEEN 1 AND 1199;
SELECT count(*), round(avg(finish_seconds)) FROM finishes WHERE finish_seconds BETWEEN 1 AND 1199;
\echo == sub-20 finishes: packed
SELECT count(*), round(avg(s)) FROM results r CROSS JOIN LATERAL unnest(r.finish_seconds) s WHERE s BETWEEN 1 AND 1199;
SELECT count(*), round(avg(s)) FROM results r CROSS JOIN LATERAL unnest(r.finish_seconds) s WHERE s BETWEEN 1 AND 1199;
SELECT count(*), round(avg(s)) FROM results r CROSS JOIN LATERAL unnest(r.finish_seconds) s WHERE s BETWEEN 1 AND 1199;
\echo == every finish of 6,000 athletes: rows
SELECT count(*), min(f.finish_seconds) FROM finishes f JOIN sample s USING (athlete_id) WHERE s.n <= 6000;
SELECT count(*), min(f.finish_seconds) FROM finishes f JOIN sample s USING (athlete_id) WHERE s.n <= 6000;
SELECT count(*), min(f.finish_seconds) FROM finishes f JOIN sample s USING (athlete_id) WHERE s.n <= 6000;
\echo == every finish of 6,000 athletes: packed
SELECT count(*), min(u.finish_seconds) FROM results r
 CROSS JOIN LATERAL unnest(r.athlete_ids, r.finish_seconds) AS u(athlete_id, finish_seconds)
  JOIN sample s ON s.athlete_id = u.athlete_id WHERE s.n <= 6000;
SELECT count(*), min(u.finish_seconds) FROM results r
 CROSS JOIN LATERAL unnest(r.athlete_ids, r.finish_seconds) AS u(athlete_id, finish_seconds)
  JOIN sample s ON s.athlete_id = u.athlete_id WHERE s.n <= 6000;
SELECT count(*), min(u.finish_seconds) FROM results r
 CROSS JOIN LATERAL unnest(r.athlete_ids, r.finish_seconds) AS u(athlete_id, finish_seconds)
  JOIN sample s ON s.athlete_id = u.athlete_id WHERE s.n <= 6000;
