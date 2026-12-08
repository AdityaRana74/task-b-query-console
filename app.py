import time

import duckdb
import pandas as pd
import streamlit as st


# ---------------------------------
# Page configuration
# ---------------------------------

st.set_page_config(
    page_title="SQL Query Console",
    page_icon="🗄️",
    layout="wide"
)

st.title("SQL Query Console")
st.write("Run saved business queries or write your own SQL using DuckDB.")


DATA_FILE = "data/transactions.parquet"
SQL_FILE = "queries/business_queries.sql"
MAX_DISPLAY_ROWS = 10000


# ---------------------------------
# Load saved SQL queries
# ---------------------------------

with open(SQL_FILE, "r") as file:
    sql_content = file.read()

saved_queries = [
    query.strip()
    for query in sql_content.split(";")
    if query.strip()
]

query_names = [
    "Query 1 - Monthly successful transactions",
    "Query 2 - Monthly active accounts",
    "Query 3 - Failure rate by category",
    "Query 4 - Top 10 accounts",
    "Query 5 - Daily transaction count",
]

if len(saved_queries) != 5:
    st.error("Expected 5 saved queries in business_queries.sql")
    st.stop()


# ---------------------------------
# Query selection
# ---------------------------------

options = query_names + ["Custom SQL"]

selected_query = st.selectbox(
    "Choose a saved business query:",
    options
)

if selected_query == "Custom SQL":
    default_query = "SELECT * FROM read_parquet('data/transactions.parquet') LIMIT 10;"
else:
    query_index = query_names.index(selected_query)
    default_query = saved_queries[query_index]


# ---------------------------------
# SQL editor
# ---------------------------------

sql_query = st.text_area(
    "Write or edit your SQL query:",
    value=default_query,
    height=250,
    key=f"sql_editor_{selected_query}"
)


# ---------------------------------
# Execute query
# ---------------------------------

if st.button("Run Query", type="primary"):

    if not sql_query.strip():
        st.warning("Please enter a SQL query.")

    else:
        con = None

        try:
            # Validate SQL statement
            statements = duckdb.extract_statements(sql_query)

            if len(statements) != 1:
                st.error("Please enter exactly one SQL statement.")

            elif statements[0].type != duckdb.StatementType.SELECT:
                st.error("Only SELECT queries are allowed.")

            else:
                # Create DuckDB connection
                con = duckdb.connect(
                    config={"memory_limit": "2GB"}
                )

                # Start timer
                start_time = time.perf_counter()

                # Execute query
                cursor = con.execute(sql_query)

                columns = [
                    column[0] for column in cursor.description
                ]

                rows = cursor.fetchmany(MAX_DISPLAY_ROWS + 1)

                execution_time = time.perf_counter() - start_time

                truncated = len(rows) > MAX_DISPLAY_ROWS
                rows = rows[:MAX_DISPLAY_ROWS]

                result_df = pd.DataFrame(
                    rows,
                    columns=columns
                )

                st.success("Query executed successfully!")

                st.metric(
                    "Execution time",
                    f"{execution_time:.3f} seconds"
                )

                st.write(f"Rows displayed: {len(result_df)}")

                if truncated:
                    st.warning(
                        "Only the first 10,000 rows are displayed."
                    )

                st.subheader("Query Result")

                st.dataframe(
                    result_df,
                    use_container_width=True
                )

        except Exception as error:
            st.error(f"Query error: {error}")

        finally:
            if con is not None:
                con.close()
