-- Experiment 1: Single-column lookup without an index

DROP INDEX IF EXISTS idx_student_id;

ANALYZE performance_students;

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM performance_students
WHERE student_id = 750000;
