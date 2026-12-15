-- Experiment 4: JOIN performance

-- Remove the composite index

DROP INDEX IF EXISTS idx_department_score;

-- JOIN before optimization

EXPLAIN (ANALYZE, BUFFERS)
SELECT
    s.student_id,
    s.student_name,
    d.department_name,
    s.score
FROM performance_students s
JOIN departments d
ON s.department_id = d.department_id
WHERE d.department_id = 25
AND s.score >= 95;

-- Create index

CREATE INDEX idx_department_score
ON performance_students(department_id, score);

ANALYZE performance_students;

-- JOIN after optimization

EXPLAIN (ANALYZE, BUFFERS)
SELECT
    s.student_id,
    s.student_name,
    d.department_name,
    s.score
FROM performance_students s
JOIN departments d
ON s.department_id = d.department_id
WHERE d.department_id = 25
AND s.score >= 95;
