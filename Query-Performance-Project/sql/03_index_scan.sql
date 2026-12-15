-- Experiment 1: Single-column lookup with a B-tree index

CREATE INDEX IF NOT EXISTS idx_student_id
ON performance_students(student_id);

ANALYZE performance_students;

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM performance_students
WHERE student_id = 750000;
