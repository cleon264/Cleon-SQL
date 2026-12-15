-- Experiment 4: Low-selectivity query
-- Compare execution plans when retrieving 90% of records.

DROP INDEX IF EXISTS idx_student_id;

ANALYZE performance_students;

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM performance_students
WHERE student_id <= 900000;

CREATE INDEX idx_student_id
ON performance_students(student_id);

ANALYZE performance_students;

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM performance_students
WHERE student_id <= 900000;

-- Check table and index storage sizes

SELECT
    pg_size_pretty(pg_relation_size('performance_students'))
        AS table_size,
    pg_size_pretty(pg_indexes_size('performance_students'))
        AS indexes_size,
    pg_size_pretty(pg_total_relation_size('performance_students'))
        AS total_size;
