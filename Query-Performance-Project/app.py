import os
import json
import statistics

import streamlit as st
import pandas as pd
import psycopg

from dotenv import load_dotenv


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

load_dotenv()

st.set_page_config(
    page_title="PostgreSQL Performance Analyzer",
    page_icon="🚀",
    layout="wide"
)

st.title("🚀 PostgreSQL Performance Analyzer")

st.markdown("""
### Understanding PostgreSQL Query Plans
### with EXPLAIN ANALYZE

**Cleon Sequeira & Jashant Sharma**

Hochschule Fresenius | Databases (SQL)
""")

st.divider()


# ==========================================
# 2. DATABASE CONNECTION
# ==========================================

def get_connection():

    return psycopg.connect(
        host=os.getenv("PGHOST", "localhost"),
        port=os.getenv("PGPORT", "5432"),
        dbname=os.getenv(
            "PGDATABASE", "performance_lab"
        ),
        user=os.getenv("PGUSER", "postgres"),
        password=os.getenv("PGPASSWORD"),
        connect_timeout=5,
        autocommit=True
    )


def execute_sql(query, params=None):

    with get_connection() as conn:

        with conn.cursor() as cur:

            cur.execute(query, params)

            if cur.description:
                return cur.fetchall()

    return None


# ==========================================
# 3. CHECK DATABASE CONNECTION
# ==========================================

try:

    version = execute_sql(
        "SELECT version();"
    )[0][0]

    database = execute_sql(
        "SELECT current_database();"
    )[0][0]

    if database != "performance_lab":

        st.error(
            "Connect to the performance_lab database."
        )

        st.stop()

    st.sidebar.success(
        "PostgreSQL connected"
    )

    with st.sidebar.expander(
        "Database Information"
    ):

        st.write(version)
        st.write("Database:", database)

except Exception as error:

    st.error(
        "Database connection failed."
    )

    st.code(str(error))

    st.info(
        "Check PostgreSQL and your .env file."
    )

    st.stop()


# ==========================================
# 4. GENERATE DATASET
# ==========================================

def generate_dataset(number_of_rows):

    with get_connection() as conn:

        with conn.transaction():

            with conn.cursor() as cur:

                cur.execute("""
                    DROP TABLE IF EXISTS
                    performance_students;
                """)

                cur.execute("""
                    DROP TABLE IF EXISTS
                    departments;
                """)

                cur.execute("""
                    CREATE TABLE departments (
                        department_id INT PRIMARY KEY,
                        department_name VARCHAR(100)
                        NOT NULL
                    );
                """)

                cur.execute("""
                    CREATE TABLE performance_students (
                        student_id INT NOT NULL,
                        student_name VARCHAR(100)
                        NOT NULL,
                        department_id INT REFERENCES
                            departments(department_id),
                        score INT CHECK (
                            score BETWEEN 0 AND 100
                        )
                    );
                """)

                cur.execute("""
                    INSERT INTO departments
                    SELECT
                        id,
                        'Department ' || id
                    FROM GENERATE_SERIES(
                        1, 100
                    ) AS g(id);
                """)

                cur.execute("""
                    INSERT INTO performance_students
                    SELECT
                        id,
                        'Student ' || id,
                        ((id - 1) %% 100) + 1,
                        (id / 100) %% 101
                    FROM GENERATE_SERIES(
                        1, %s
                    ) AS g(id);
                """, (number_of_rows,))

                cur.execute(
                    "ANALYZE departments;"
                )

                cur.execute(
                    "ANALYZE performance_students;"
                )


# ==========================================
# 5. SIDEBAR SETTINGS
# ==========================================

st.sidebar.header("Experiment Settings")

dataset_size = st.sidebar.selectbox(
    "Dataset Size",
    [10000, 100000, 500000, 1000000],
    index=3,
    format_func=lambda x: f"{x:,} records"
)

repetitions = st.sidebar.slider(
    "Number of measured executions",
    3,
    10,
    5
)

st.sidebar.warning(
    "Generating a dataset replaces the "
    "existing experimental tables."
)

if st.sidebar.button("Generate Dataset"):

    try:

        with st.spinner(
            "Generating dataset..."
        ):

            generate_dataset(dataset_size)

        st.session_state.pop("results", None)

        st.success(
            "Dataset generated successfully!"
        )

    except Exception as error:

        st.error(str(error))


# ==========================================
# 6. DATASET OVERVIEW
# ==========================================

try:

    total_students = execute_sql("""
        SELECT COUNT(*)
        FROM performance_students;
    """)[0][0]

    total_departments = execute_sql("""
        SELECT COUNT(*)
        FROM departments;
    """)[0][0]

except Exception:

    st.warning(
        "No dataset found. Click Generate Dataset "
        "in the sidebar."
    )

    st.stop()

if total_students == 0:

    st.warning("Generate a dataset first.")

    st.stop()

col1, col2, col3 = st.columns(3)

col1.metric(
    "Student Records",
    f"{total_students:,}"
)

col2.metric(
    "Departments",
    total_departments
)

col3.metric(
    "Database Engine",
    "PostgreSQL"
)

st.divider()


# ==========================================
# 7. EXPLAIN ANALYZE FUNCTION
# ==========================================

def explain_query(query, params):

    explain_sql = (
        "EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) "
        + query
    )

    result = execute_sql(
        explain_sql,
        params
    )

    plan = result[0][0]

    if isinstance(plan, str):

        plan = json.loads(plan)

    return plan[0]


# ==========================================
# 8. BENCHMARK FUNCTION
# ==========================================

def benchmark(query, params, repetitions):

    # Warm-up execution
    explain_query(query, params)

    times = []
    plans = []

    for i in range(repetitions):

        plan = explain_query(query, params)

        times.append(
            plan["Execution Time"]
        )

        plans.append(plan)

    median_time = statistics.median(times)

    closest = min(
        range(len(times)),
        key=lambda i: abs(
            times[i] - median_time
        )
    )

    return median_time, times, plans[closest]


# ==========================================
# 9. EXTRACT EXECUTION PLAN NODES
# ==========================================

def extract_nodes(node):

    nodes = [
        node.get("Node Type", "Unknown")
    ]

    for child in node.get("Plans", []):

        nodes.extend(
            extract_nodes(child)
        )

    return nodes


# ==========================================
# 10. EXPERIMENT SELECTION
# ==========================================

st.header("🔬 Performance Experiments")

experiment = st.selectbox(
    "Choose an Experiment",
    [
        "Single Column Index",
        "Composite Index",
        "JOIN Performance",
        "Low Selectivity Search"
    ]
)


# ==========================================
# EXPERIMENT 1
# ==========================================

if experiment == "Single Column Index":

    st.info(
        "Search for one student with and "
        "without a B-tree index."
    )

    student_id = st.number_input(
        "Student ID",
        min_value=1,
        max_value=total_students,
        value=min(750000, total_students)
    )

    query = """
        SELECT *
        FROM performance_students
        WHERE student_id = %s
    """

    params = (student_id,)

    index_sql = """
        CREATE INDEX idx_student_id
        ON performance_students(student_id);
    """


# ==========================================
# EXPERIMENT 2
# ==========================================

elif experiment == "Composite Index":

    st.info(
        "Compare performance using an index "
        "on two columns."
    )

    department_id = st.number_input(
        "Department ID",
        min_value=1,
        max_value=100,
        value=25
    )

    minimum_score = st.slider(
        "Minimum Score",
        0,
        100,
        95
    )

    query = """
        SELECT *
        FROM performance_students
        WHERE department_id = %s
        AND score >= %s
    """

    params = (
        department_id,
        minimum_score
    )

    index_sql = """
        CREATE INDEX idx_department_score
        ON performance_students(
            department_id,
            score
        );
    """


# ==========================================
# EXPERIMENT 3
# ==========================================

elif experiment == "JOIN Performance":

    st.info(
        "Analyze performance when joining "
        "students and departments."
    )

    department_id = st.number_input(
        "Department ID",
        min_value=1,
        max_value=100,
        value=25
    )

    query = """
        SELECT
            s.student_id,
            s.student_name,
            d.department_name,
            s.score
        FROM performance_students s
        JOIN departments d
        ON s.department_id = d.department_id
        WHERE d.department_id = %s
        AND s.score >= 95
    """

    params = (department_id,)

    index_sql = """
        CREATE INDEX idx_department_score
        ON performance_students(
            department_id,
            score
        );
    """


# ==========================================
# EXPERIMENT 4
# ==========================================

else:

    st.info(
        "Investigate why indexes are not "
        "always beneficial."
    )

    percentage = st.slider(
        "Percentage of records to retrieve",
        1,
        100,
        90
    )

    threshold = max(
        1,
        int(
            total_students * percentage / 100
        )
    )

    query = """
        SELECT *
        FROM performance_students
        WHERE student_id <= %s
    """

    params = (threshold,)

    index_sql = """
        CREATE INDEX idx_student_id
        ON performance_students(student_id);
    """


# ==========================================
# 11. DISPLAY SQL QUERY
# ==========================================

with st.expander(
    "View SQL Query",
    expanded=True
):

    st.code(
        query.strip(),
        language="sql"
    )

    st.write(
        "Query parameters:",
        params
    )

    st.code(
        index_sql.strip(),
        language="sql"
    )


# ==========================================
# 12. RUN EXPERIMENT
# ==========================================

if st.button(
    "🚀 Run Performance Comparison",
    type="primary"
):

    st.session_state.pop("results", None)

    try:

        with st.spinner(
            "Running performance experiments..."
        ):

            # Remove existing experiment indexes

            execute_sql("""
                DROP INDEX IF EXISTS
                idx_student_id;
            """)

            execute_sql("""
                DROP INDEX IF EXISTS
                idx_department_score;
            """)

            execute_sql("""
                ANALYZE performance_students;
            """)

            # Test without index

            before, before_runs, before_plan = benchmark(
                query,
                params,
                repetitions
            )

            # Create index

            execute_sql(index_sql)

            execute_sql("""
                ANALYZE performance_students;
            """)

            # Test with index

            after, after_runs, after_plan = benchmark(
                query,
                params,
                repetitions
            )

            # Save results

            st.session_state["results"] = {

                "experiment": experiment,
                "params": params,
                "dataset": total_students,
                "repetitions": repetitions,
                "before": before,
                "after": after,
                "before_runs": before_runs,
                "after_runs": after_runs,
                "before_plan": before_plan,
                "after_plan": after_plan

            }

        st.success(
            "Experiment completed successfully!"
        )

    except Exception as error:

        st.error(str(error))


# ==========================================
# 13. DISPLAY RESULTS
# ==========================================

results = st.session_state.get("results")

if results and (
    results["experiment"] == experiment
    and results["params"] == params
    and results["dataset"] == total_students
    and results["repetitions"] == repetitions
):

    before = results["before"]
    after = results["after"]

    before_plan = results["before_plan"]
    after_plan = results["after_plan"]

    speedup = (
        before / after
        if after > 0 else None
    )

    reduction = (
        ((before - after) / before) * 100
        if before > 0 else None
    )

    st.divider()

    st.header("📊 Performance Results")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Without Index",
        f"{before:.3f} ms"
    )

    c2.metric(
        "With Index",
        f"{after:.3f} ms"
    )

    c3.metric(
        "Speedup",
        f"{speedup:.2f}x"
        if speedup is not None else "N/A"
    )

    c4.metric(
        "Time Reduction",
        f"{reduction:.2f}%"
        if reduction is not None else "N/A"
    )


    # ======================================
    # 14. PERFORMANCE GRAPH
    # ======================================

    comparison = pd.DataFrame({

        "Configuration": [
            "Without Index",
            "With Index"
        ],

        "Execution Time (ms)": [
            before,
            after
        ]

    })

    st.subheader(
        "Execution Time Comparison"
    )

    st.bar_chart(
        comparison.set_index(
            "Configuration"
        )
    )


    # ======================================
    # 15. REPEATED MEASUREMENTS
    # ======================================

    st.subheader(
        "Repeated Performance Measurements"
    )

    measurements = pd.DataFrame({

        "Run": range(
            1,
            repetitions + 1
        ),

        "Without Index (ms)":
            results["before_runs"],

        "With Index (ms)":
            results["after_runs"]

    })

    st.dataframe(
        measurements,
        use_container_width=True
    )

    st.line_chart(
        measurements.set_index("Run")
    )


    # ======================================
    # 16. EXECUTION PLAN COMPARISON
    # ======================================

    st.header("🔍 Execution Plan Analysis")

    left, right = st.columns(2)

    with left:

        st.subheader("Without Index")

        st.write(
            " → ".join(
                extract_nodes(
                    before_plan["Plan"]
                )
            )
        )

        st.metric(
            "Planning Time",
            f"{before_plan['Planning Time']:.3f} ms"
        )

        with st.expander(
            "Full Execution Plan"
        ):

            st.json(before_plan)

    with right:

        st.subheader("With Index")

        st.write(
            " → ".join(
                extract_nodes(
                    after_plan["Plan"]
                )
            )
        )

        st.metric(
            "Planning Time",
            f"{after_plan['Planning Time']:.3f} ms"
        )

        with st.expander(
            "Full Execution Plan"
        ):

            st.json(after_plan)


    # ======================================
    # 17. BUFFER AND ROW ANALYSIS
    # ======================================

    st.header("💾 Buffer and Row Analysis")

    metrics = [

        "Shared Hit Blocks",
        "Shared Read Blocks",
        "Plan Rows",
        "Actual Rows"

    ]

    buffer_data = pd.DataFrame({

        "Metric": metrics,

        "Without Index": [

            before_plan["Plan"].get(
                metric, 0
            )

            for metric in metrics

        ],

        "With Index": [

            after_plan["Plan"].get(
                metric, 0
            )

            for metric in metrics

        ]

    })

    st.dataframe(
        buffer_data,
        hide_index=True,
        use_container_width=True
    )


    # ======================================
    # 18. RESULT INTERPRETATION
    # ======================================

    st.header("🧠 Result Interpretation")

    if after < before:

        st.success(
            "The indexed configuration achieved "
            "a lower median execution time."
        )

    else:

        st.warning(
            "The index did not improve median "
            "execution time in this experiment."
        )

    st.write("""
        PostgreSQL selects an execution strategy
        based on estimated costs, table statistics,
        query selectivity and available indexes.
    """)

    st.caption(
        "Actual results depend on hardware, "
        "caching and database configuration. "
        "Index creation time is excluded."
    )


    # ======================================
    # 19. DOWNLOAD RESULTS
    # ======================================

    export = measurements.copy()

    export["Experiment"] = experiment

    export["Dataset Size"] = total_students

    export["Parameters"] = str(params)

    st.download_button(

        "📥 Download Results CSV",

        data=export.to_csv(
            index=False
        ),

        file_name="performance_results.csv",

        mime="text/csv"

    )

    st.download_button(

        "📥 Download Execution Plans",

        data=json.dumps({

            "without_index": before_plan,
            "with_index": after_plan

        }, indent=2),

        file_name="execution_plans.json",

        mime="application/json"

    )

elif results:

    st.info(
        "Settings changed. Run a new comparison."
    )


# ==========================================
# 20. STORAGE ANALYSIS
# ==========================================

st.divider()

st.header("📦 Database Storage Analysis")

if st.button("Analyze Storage"):

    try:

        sizes = execute_sql("""
            SELECT

                pg_size_pretty(
                    pg_relation_size(
                        'performance_students'
                    )
                ),

                pg_size_pretty(
                    pg_indexes_size(
                        'performance_students'
                    )
                ),

                pg_size_pretty(
                    pg_total_relation_size(
                        'performance_students'
                    )
                );
        """)[0]

        a, b, c = st.columns(3)

        a.metric(
            "Table Size",
            sizes[0]
        )

        b.metric(
            "Index Size",
            sizes[1]
        )

        c.metric(
            "Total Size",
            sizes[2]
        )

        indexes = execute_sql("""
            SELECT

                indexrelname,

                pg_size_pretty(
                    pg_relation_size(indexrelid)
                )

            FROM pg_stat_user_indexes

            WHERE relname =
                'performance_students';
        """)

        st.dataframe(

            pd.DataFrame(

                indexes,

                columns=[
                    "Index Name",
                    "Index Size"
                ]

            ),

            hide_index=True,

            use_container_width=True

        )

    except Exception as error:

        st.error(str(error))


# ==========================================
# 21. DATASET PREVIEW
# ==========================================

with st.expander(
    "Preview Student Dataset"
):

    preview = execute_sql("""
        SELECT *
        FROM performance_students
        LIMIT 20;
    """)

    st.dataframe(

        pd.DataFrame(

            preview,

            columns=[
                "Student ID",
                "Student Name",
                "Department ID",
                "Score"
            ]

        ),

        use_container_width=True

    )


# ==========================================
# 22. FOOTER
# ==========================================

st.divider()

st.caption(
    "Databases Final Presentation | "
    "Cleon Sequeira & Jashant Sharma | "
    "Hochschule Fresenius"
)
