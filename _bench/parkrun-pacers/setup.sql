-- Dummy parkrun results, stored twice: one row per finish, and one row of
-- arrays per event day (as parkrun pacers stores them).
-- psql -v events=860 -f setup.sql
\timing on
SET work_mem = '1GB';
SET maintenance_work_mem = '1GB';
SELECT setseed(0.42);

-- Each event has a usual size (median about 200 finishers) and a pool of locals.
CREATE UNLOGGED TABLE events AS
SELECT id::smallint AS parkrun_id, 215 * exp(random_normal(0, 0.65)) AS base
  FROM generate_series(1, :events) id;

-- 100 Saturdays each.
CREATE UNLOGGED TABLE days AS
SELECT e.parkrun_id, DATE '2025-01-04' + 7 * w AS event_date,
       greatest(2, (e.base * exp(random_normal(0, 0.2)))::int) AS n,
       least(19999, (e.base * 9)::int) AS pool
  FROM events e CROSS JOIN generate_series(0, 99) w;

-- One candidate finisher per row: 5% unknown (no barcode), 12% tourists from
-- another event's pool, the rest locals, some far more regular than others.
CREATE UNLOGGED TABLE gen AS
SELECT d.parkrun_id, d.event_date, g.i,
       CASE WHEN g.kind < 0.05 THEN 0
            WHEN g.kind < 0.17 THEN (1 + floor(g.u1 * :events))::int * 20000 + floor(1800 * power(g.u2, 2.5))::int
            ELSE d.parkrun_id * 20000 + floor(d.pool * power(g.u2, 2.5))::int END AS athlete_id,
       greatest(840, random_normal(1900, 420))::int AS secs,
       (1 + floor(g.u3 * 35))::smallint AS age_group,
       least(9900, greatest(2000, random_normal(5200, 900)))::smallint AS age_grade,
       (CASE WHEN g.u4 < 0.78 THEN 0 WHEN g.u4 < 0.90 THEN 1 WHEN g.u4 < 0.98 THEN 2 ELSE 3 END)::smallint AS achievement
  FROM days d
 CROSS JOIN LATERAL (SELECT i, random() AS kind, random() AS u1, random() AS u2, random() AS u3, random() AS u4
                       FROM generate_series(1, d.n) i) g;

-- A: ordinary rows. Columns ordered widest first, so no padding is wasted.
CREATE TABLE finishes (
    event_date     date     NOT NULL,
    athlete_id     integer  NOT NULL,
    finish_seconds integer  NOT NULL,
    parkrun_id     smallint NOT NULL,
    position       smallint NOT NULL,
    age_group      smallint NOT NULL,
    age_grade      smallint NOT NULL,
    achievement    smallint NOT NULL
);
-- Nobody finishes the same event twice in a day; unknowns keep a position and nothing else.
INSERT INTO finishes
SELECT event_date, athlete_id, CASE WHEN athlete_id = 0 THEN 0 ELSE secs END, parkrun_id,
       row_number() OVER (PARTITION BY parkrun_id, event_date ORDER BY secs, i),
       CASE WHEN athlete_id = 0 THEN 0 ELSE age_group END,
       CASE WHEN athlete_id = 0 THEN 0 ELSE age_grade END,
       CASE WHEN athlete_id = 0 THEN 0 ELSE achievement END
  FROM (SELECT DISTINCT ON (parkrun_id, event_date, CASE WHEN athlete_id = 0 THEN -i ELSE athlete_id END) *
          FROM gen
         ORDER BY parkrun_id, event_date, CASE WHEN athlete_id = 0 THEN -i ELSE athlete_id END) s;
DROP TABLE gen;
ALTER TABLE finishes ADD PRIMARY KEY (parkrun_id, event_date, position);
CREATE INDEX finishes_athlete ON finishes (athlete_id);

-- B: packed, as in parkrun pacers' schema.sql. Position i is element i of each array.
CREATE TABLE results (
    parkrun_id     smallint   NOT NULL,
    event_date     date       NOT NULL,
    athlete_ids    integer[]  NOT NULL,
    finish_seconds integer[]  NOT NULL,
    age_groups     smallint[] NOT NULL,
    age_grades     smallint[] NOT NULL,
    achievements   smallint[] NOT NULL,
    PRIMARY KEY (parkrun_id, event_date)
);
-- C: the same, with lz4 in place of the default pglz.
CREATE TABLE results_lz4 (LIKE results INCLUDING ALL);
ALTER TABLE results_lz4
    ALTER athlete_ids SET COMPRESSION lz4, ALTER finish_seconds SET COMPRESSION lz4,
    ALTER age_groups SET COMPRESSION lz4, ALTER age_grades SET COMPRESSION lz4,
    ALTER achievements SET COMPRESSION lz4;

INSERT INTO results
SELECT parkrun_id, event_date, array_agg(athlete_id ORDER BY position), array_agg(finish_seconds ORDER BY position),
       array_agg(age_group ORDER BY position), array_agg(age_grade ORDER BY position),
       array_agg(achievement ORDER BY position)
  FROM finishes GROUP BY parkrun_id, event_date;
INSERT INTO results_lz4
SELECT parkrun_id, event_date, array_agg(athlete_id ORDER BY position), array_agg(finish_seconds ORDER BY position),
       array_agg(age_group ORDER BY position), array_agg(age_grade ORDER BY position),
       array_agg(achievement ORDER BY position)
  FROM finishes GROUP BY parkrun_id, event_date;
CREATE INDEX results_athletes ON results USING gin (athlete_ids);

-- 10,000 athletes to look up, picked by finish, so regulars are likelier (as pacers are).
CREATE TABLE sample AS
SELECT row_number() OVER ()::int AS n, athlete_id
  FROM (SELECT athlete_id FROM finishes TABLESAMPLE BERNOULLI (:sample_pct) WHERE athlete_id <> 0
         ORDER BY random() LIMIT 10000) s;
ALTER TABLE sample ADD PRIMARY KEY (n);

VACUUM (ANALYZE) finishes, results, results_lz4, sample;
CHECKPOINT;
