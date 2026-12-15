-- PostgreSQL Performance Analyzer
-- Cleon Sequeira and Jashant Sharma
-- Experiment database setup

CREATE TABLE departments (
    department_id INT PRIMARY KEY,
    department_name VARCHAR(100) NOT NULL
);

CREATE TABLE performance_students (
    student_id INT NOT NULL,
    student_name VARCHAR(100) NOT NULL,
    department_id INT REFERENCES departments(department_id),
    score INT CHECK (score BETWEEN 0 AND 100)
);

-- Generate 100 departments

INSERT INTO departments
SELECT
    id,
    'Department ' || id
FROM GENERATE_SERIES(1, 100) AS g(id);

-- Generate 1,000,000 student records

INSERT INTO performance_students
SELECT
    id,
    'Student ' || id,
    ((id - 1) % 100) + 1,
    (id / 100) % 101
FROM GENERATE_SERIES(1, 1000000) AS g(id);

-- Update PostgreSQL table statistics

ANALYZE departments;
ANALYZE performance_students;

-- Verify the number of records

SELECT COUNT(*) AS total_students
FROM performance_students;

SELECT COUNT(*) AS total_departments
FROM departments;