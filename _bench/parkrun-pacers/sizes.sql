\pset pager off
SELECT (SELECT count(*) FROM finishes) AS finishes, (SELECT count(*) FROM results) AS days,
       (SELECT count(DISTINCT athlete_id) FROM finishes) AS athletes,
       (SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY cardinality(athlete_ids)) FROM results) AS median_day;

SELECT c.relname, round(pg_relation_size(c.oid) / 1e6, 1) AS heap_mb,
       round(coalesce(pg_relation_size(nullif(c.reltoastrelid, 0)), 0) / 1e6, 1) AS toast_mb,
       round(pg_indexes_size(c.oid) / 1e6, 1) AS index_mb, round(pg_total_relation_size(c.oid) / 1e6, 1) AS total_mb
  FROM pg_class c WHERE c.relname IN ('finishes', 'results', 'results_lz4') ORDER BY 1;

SELECT indexrelname, round(pg_relation_size(indexrelid) / 1e6, 1) AS mb
  FROM pg_stat_user_indexes WHERE relname IN ('finishes', 'results') ORDER BY 1;

-- What each packed column takes as stored, against its bare size, and how many days got compressed.
SELECT t, col, round(sum(stored) / 1e6, 1) AS stored_mb, round(sum(bare) / 1e6, 1) AS bare_mb, count(comp) AS compressed_days
  FROM (SELECT 'pglz' AS t, * FROM results UNION ALL SELECT 'lz4', * FROM results_lz4) r
 CROSS JOIN LATERAL (VALUES
        ('athlete_ids', pg_column_size(athlete_ids), 4 * cardinality(athlete_ids), pg_column_compression(athlete_ids)),
        ('finish_seconds', pg_column_size(finish_seconds), 4 * cardinality(athlete_ids), pg_column_compression(finish_seconds)),
        ('age_groups', pg_column_size(age_groups), 2 * cardinality(athlete_ids), pg_column_compression(age_groups)),
        ('age_grades', pg_column_size(age_grades), 2 * cardinality(athlete_ids), pg_column_compression(age_grades)),
        ('achievements', pg_column_size(achievements), 2 * cardinality(athlete_ids), pg_column_compression(achievements))
      ) v(col, stored, bare, comp)
 GROUP BY t, col ORDER BY t DESC, col;

-- How many arrays were moved out of their row into the TOAST table, and in how many chunks.
SELECT reltoastrelid::regclass AS toast FROM pg_class WHERE relname = 'results' \gset
SELECT count(DISTINCT chunk_id) AS arrays_moved_out, count(*) AS chunks FROM :toast;
