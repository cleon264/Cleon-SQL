
# PostgreSQL Performance Analyzer

## Project Information

University: Hochschule Fresenius

Module: M.000.404.vze - Databases (SQL)

Topic 13: Understanding PostgreSQL Query Plans
with EXPLAIN ANALYZE

## Authors

- Cleon Sequeira
- Jashant Sharma

## Project Overview

This project investigates PostgreSQL query
performance using execution plans and indexing.

An interactive Streamlit dashboard allows users
to conduct performance experiments using up to
one million synthetic student records.

## Research Question

How can PostgreSQL query execution plans be used
to understand and improve SQL performance?

## Objectives

- Understand PostgreSQL query execution plans.
- Compare sequential scans and index scans.
- Investigate B-tree indexes.
- Evaluate composite indexes.
- Analyze JOIN performance.
- Compare estimated and actual result rows.
- Investigate index storage costs.
- Understand the limitations of indexing.

## Technologies

- PostgreSQL
- SQL
- Python
- Streamlit
- Psycopg
- Pandas
- pgAdmin
- Visual Studio Code
- GitHub

## Database Design

The database contains two related tables:

- departments
- performance_students

One department can contain multiple students.

Synthetic records are generated using
PostgreSQL GENERATE_SERIES.

The student_id column intentionally has no
primary key index during baseline experiments.

## Experiments

### Experiment 1: Single Column Index

Compare a selective student search before
and after creating a B-tree index.

### Experiment 2: Composite Index

Compare queries filtering by department
and student score.

### Experiment 3: JOIN Performance

Analyze execution plans when joining
students and departments.

### Experiment 4: Low Selectivity Search

Investigate why indexes may not improve
queries retrieving large proportions of data.

## Performance Metrics

- Median execution time
- Individual execution times
- Planning time
- Speedup factor
- Percentage time reduction
- Shared buffer hits
- Shared buffer reads
- Estimated and actual rows
- Index storage size

## Methodology

Each configuration receives one warm-up run.

The query is then executed multiple times.

Median execution time is used for comparison.

Index creation time is excluded from query
execution measurements.

## Installation

Create a PostgreSQL database named performance_lab.

Create a Python virtual environment:

    python3 -m venv .venv

Activate the virtual environment:

    source .venv/bin/activate

Install dependencies:

    python -m pip install -r requirements.txt

Create the local configuration file:

    cp .env.example .env

Update the PostgreSQL credentials in .env.

Run the Streamlit application:

    python -m streamlit run app.py

Open the application:

    http://localhost:8501

Generate the dataset using the sidebar.

## Limitations

Performance depends on hardware, caching,
database statistics and query selectivity.

The project uses synthetic data.

Indexes require additional storage and may
increase the cost of database write operations.

The application is intended for local
educational use with a dedicated database.

## Conclusion

PostgreSQL execution plans help developers
understand and optimize SQL queries.

Indexes can significantly improve selective
queries but are not beneficial in every situation.

Actual performance measurements are required
to evaluate optimization techniques.

## References

PostgreSQL - Using EXPLAIN
https://www.postgresql.org/docs/current/using-explain.html

PostgreSQL - Indexes
https://www.postgresql.org/docs/current/indexes.html

Streamlit Documentation
https://docs.streamlit.io/

Psycopg Documentation
https://www.psycopg.org/psycopg3/docs/
