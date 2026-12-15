-- Experiment 2: Composite index on department_id and score

DROP INDEX IF EXISTS idx_department_score;

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM performance_students
WHERE department_id = 25
AND score >= 95;

CREATE INDEX idx_department_score
ON performance_students(department_id, score);

ANALYZE performance_students;

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM performance_students
WHERE department_id = 25
AND score >= 95;
