# Task B -- SQL Query Console

## 1. Project overview

Task B implements a browser-based SQL Query Console for analysing a
large financial transactions dataset stored in Parquet format.

The application uses:

-   **Python** -- application logic.
-   **Streamlit** -- browser-based user interface.
-   **DuckDB** -- SQL query engine that reads Parquet directly.
-   **Parquet** -- columnar file format used for the source dataset.
-   **Pandas** -- converts query results into a table for display.

A separate database server is not required. DuckDB reads
`data/transactions.parquet` directly.

## 2. Objectives and requirements

The application provides:

1.  A SQL editor in the browser.
2.  A **Run Query** button to execute SQL.
3.  A result table for query output.
4.  Error handling so invalid SQL displays an error instead of stopping
    the application.
5.  Basic protection against data-changing SQL statements by allowing
    only one statement whose parsed type is `SELECT`.
6.  Query execution-time display.
7.  A configured DuckDB memory limit of `2GB`.
8.  Five saved business queries in `queries/business_queries.sql`.
9.  A dropdown to load any of the five saved queries, plus a **Custom
    SQL** option.

The application displays up to 10,000 result rows. If a query returns
more, the UI warns that the displayed result is truncated.

## 3. Folder structure

``` text
task-b-query-console/
├── app.py
├── data/
│   └── transactions.parquet
├── queries/
│   └── business_queries.sql
├── docs/
│   └── README.md
├── requirements.txt
└── .venv/                 # Local virtual environment
```

  -----------------------------------------------------------------------
  File or folder                      Purpose
  ----------------------------------- -----------------------------------
  `app.py`                            Main Streamlit application. Loads
                                      saved SQL, displays the query
                                      dropdown and editor, validates and
                                      executes queries, and displays
                                      results and execution time.

  `data/`                             Stores the source dataset.

  `data/transactions.parquet`         Financial transactions dataset
                                      containing 50 million rows.

  `queries/`                          Stores reusable SQL statements.

  `queries/business_queries.sql`      Contains the five business SQL
                                      queries.

  `docs/`                             Stores project documentation.

  `docs/README.md`                    Describes the project, setup,
                                      workflow, assumptions and
                                      performance analysis.

  `requirements.txt`                  Lists Python package dependencies.

  `.venv/`                            Local Python virtual environment;
                                      it is not source code and normally
                                      should not be committed.
  -----------------------------------------------------------------------

## 4. Dataset description

The dataset file is `data/transactions.parquet`.

### Observed metadata

  Property                            Observed value
  -------------------------- -----------------------
  Rows                                    50,000,000
  Columns                                          9
  Parquet row groups                              50
  Distinct transaction IDs                50,000,000
  Distinct accounts                        1,000,000
  Earliest transaction         `2024-01-01 00:00:03`
  Latest transaction           `2026-07-31 23:59:59`

### Columns

  -----------------------------------------------------------------------
  Column                              Description
  ----------------------------------- -----------------------------------
  `transaction_id`                    Unique transaction identifier

  `account_id`                        Account identifier

  `transaction_type`                  Transaction type, such as debit,
                                      credit, deposit or withdrawal

  `amount`                            Transaction amount

  `currency`                          Currency code

  `merchant_category`                 Merchant or transaction category

  `balance_after`                     Account balance after the
                                      transaction

  `transaction_timestamp`             Transaction timestamp stored as
                                      text

  `status`                            Transaction status
  -----------------------------------------------------------------------

The timestamp values are stored as strings in the format
`YYYY-MM-DD HH:MM:SS`. Queries parse them when a date or month value is
required.

### Observed status distribution

  Status                Rows   Approximate share
  ------------- ------------ -------------------
  `completed`     45,999,107               92.0%
  `pending`        2,250,253                4.5%
  `failed`         1,250,047                2.5%
  `reversed`         500,593                1.0%

Other observed values:

-   Currencies: AUD, CAD, EUR, GBP, JPY and USD.
-   Merchant categories: cash, dining, education, entertainment,
    groceries, healthcare, insurance, other, retail, subscription,
    transfer, transport, travel and utilities.
-   Transaction types: credit, debit, deposit, fee, interest, refund,
    transfer and withdrawal.

## 5. Setup and implementation commands

Run commands from the project directory unless mentioned otherwise.

### 5.1 Move to the project directory

``` bash
cd ~/task-b-query-console
```

`cd` means change directory. `~` represents the current user's home
directory. Running from the project root ensures relative paths such as
`data/transactions.parquet` work correctly.

### 5.2 Create and activate a virtual environment

``` bash
python3 -m venv .venv
source .venv/bin/activate
```

-   `python3 -m venv .venv` creates an isolated Python environment named
    `.venv`.
-   `source .venv/bin/activate` activates it in the current terminal.
-   The terminal prompt normally displays `(.venv)` after activation.

This keeps project dependencies separate from system Python packages.

### 5.3 Install dependencies

``` bash
pip install -r requirements.txt
```

`pip` installs Python packages. `-r` tells it to read dependency names
from `requirements.txt`.

The application uses Streamlit, DuckDB and Pandas. PyArrow was also used
for Parquet metadata inspection.

### 5.4 Inspect the project files

``` bash
ls -lh
ls -lh data/
ls -lh queries/
```

-   `ls` lists files and folders.
-   `-l` displays detailed information.
-   `-h` displays file sizes in human-readable units.

### 5.5 View the saved business queries

``` bash
cat queries/business_queries.sql
```

`cat` prints the contents of the SQL file in the terminal. The five
business queries are stored in this file.

### 5.6 Verify the number of saved SQL statements

``` bash
python - <<'PY'
import duckdb

with open("queries/business_queries.sql", "r") as file:
    sql_content = file.read()

queries = [
    query.strip()
    for query in sql_content.split(";")
    if query.strip()
]

con = duckdb.connect()

print("Total SQL queries found:", len(queries))

for index, query in enumerate(queries, start=1):
    print(f"\n========== QUERY {index} ==========")
    result = con.execute(query).fetchdf()
    print(result.head(5).to_string(index=False))
    print("Total result rows:", len(result))

con.close()
PY
```

Explanation:

-   `open(...).read()` reads the SQL file as text.
-   `split(";")` separates the statements using their terminating
    semicolons. This is suitable for the current SQL file, where
    semicolons are not embedded in string literals.
-   `duckdb.connect()` creates an in-memory DuckDB connection.
-   `con.execute(query)` executes each query.
-   `fetchdf()` fetches the result into a Pandas DataFrame.
-   `head(5)` prints the first five rows.
-   `len(result)` reports the complete number of result rows.
-   `con.close()` closes the connection.

Observed output: **5 queries found**. Their result row counts were 6,
31, 14, 10 and 31.

### 5.7 Start the Streamlit application

``` bash
streamlit run app.py
```

This starts the Streamlit development server and runs `app.py`. Open the
local URL shown in the terminal, normally:

``` text
http://localhost:8501
```

To stop the server, press `Ctrl+C` in the terminal where Streamlit is
running.

## 6. Application workflow

``` text
Open the Streamlit page in a browser
              |
              v
Choose Query 1–5 or Custom SQL
              |
              v
Selected SQL appears in the editor
              |
              v
User clicks Run Query
              |
              v
Check that exactly one SQL statement was entered
              |
              v
Check that the statement type is SELECT
        /                       \
       /                         \
Not valid                       Valid
   |                              |
Show error                       v
   |                    Create DuckDB connection
   |                    with 2GB memory setting
   |                              |
   |                              v
   |                    Execute query on Parquet
   |                              |
   |                              v
   |                    Fetch up to 10,001 rows
   |                              |
   |                              v
   |                    Display up to 10,000 rows,
   |                    execution time and result
   |                              |
   +------ App remains usable ---+
```

### Main implementation components in `app.py`

  --------------------------------------------------------------------------------------
  Component                                          Purpose
  -------------------------------------------------- -----------------------------------
  `st.set_page_config()`                             Sets the page title, icon and
                                                     layout.

  `st.title()` / `st.write()`                        Displays headings and explanatory
                                                     text.

  `open(SQL_FILE)`                                   Reads
                                                     `queries/business_queries.sql`.

  `split(";")`                                       Separates the five saved SQL
                                                     statements in the current file.

  `st.selectbox()`                                   Displays the five saved queries and
                                                     Custom SQL option.

  `st.text_area()`                                   Provides the SQL editor.

  `st.button()`                                      Starts query execution when
                                                     clicked.

  `duckdb.extract_statements()`                      Parses SQL and identifies statement
                                                     types before execution.

  `duckdb.StatementType.SELECT`                      Allows only a SELECT statement in
                                                     the current implementation.

  `duckdb.connect(config={"memory_limit": "2GB"})`   Creates the DuckDB connection with
                                                     a configured memory budget.

  `time.perf_counter()`                              Measures elapsed query execution
                                                     and result-fetch time.

  `fetchmany(10001)`                                 Fetches at most 10,001 rows to
                                                     detect whether the result exceeds
                                                     the display limit.

  `pd.DataFrame()`                                   Converts fetched rows into a
                                                     DataFrame.

  `st.metric()`                                      Displays execution time.

  `st.dataframe()`                                   Displays the query result.

  `try/except/finally`                               Shows query errors and closes the
                                                     connection when it has been
                                                     created.
  --------------------------------------------------------------------------------------

## 7. Business SQL queries

All five saved queries read the Parquet dataset using:

``` sql
FROM read_parquet('data/transactions.parquet')
```

### Query 1 -- Successful transactions and total value for a month

**Purpose:** Count successful transactions and calculate their total
amount for a selected month, separately for each currency.

**Main logic:**

1.  Read transactions from the Parquet file.
2.  Keep only rows where `status = 'completed'`.
3.  Filter January 2026 using `>= '2026-01-01'` and `< '2026-02-01'`.
4.  Group by transaction month and currency.
5.  Count transactions and sum the amount.
6.  Sort by currency.

**SQL:**

``` sql
SELECT
    STRFTIME(
        TRY_STRPTIME(transaction_timestamp, '%Y-%m-%d %H:%M:%S'),
        '%Y-%m'
    ) AS transaction_month,
    currency,
    COUNT(*) AS successful_transactions,
    ROUND(SUM(amount), 2) AS total_transaction_value
FROM read_parquet('data/transactions.parquet')
WHERE status = 'completed'
  AND transaction_timestamp >= '2026-01-01'
  AND transaction_timestamp < '2026-02-01'
GROUP BY transaction_month, currency
ORDER BY currency;
```

**Observed result:** 6 currency rows. For USD, there were 830,869
successful transactions with a total amount of 45,624,539.54. The total
is in USD; totals for other currencies are reported separately.

### Query 2 -- Active accounts per month

**Purpose:** Count distinct active accounts for every month in the
dataset.

**Business definition:** An account is active in a month if it has at
least one `completed` transaction in that month.

**Main logic:**

1.  Read the Parquet data.
2.  Keep completed transactions.
3.  Parse the timestamp and format it as `YYYY-MM`.
4.  Group records by month.
5.  Count distinct account IDs in each month.
6.  Sort months chronologically.

**SQL:**

``` sql
SELECT
    STRFTIME(
        TRY_STRPTIME(transaction_timestamp, '%Y-%m-%d %H:%M:%S'),
        '%Y-%m'
    ) AS transaction_month,
    COUNT(DISTINCT account_id) AS active_accounts
FROM read_parquet('data/transactions.parquet')
WHERE status = 'completed'
GROUP BY transaction_month
ORDER BY transaction_month;
```

**Observed result:** 31 monthly rows, from January 2024 through July
2026. January 2024 had 779,276 active accounts.

### Query 3 -- Failure rate by merchant category

**Purpose:** Calculate the percentage of failed transactions in each
merchant category.

**Business definition:** Failure rate = failed transactions / all
transactions in the category × 100.

**Main logic:**

1.  Read all transactions.
2.  Group by `merchant_category`.
3.  Count all transactions.
4.  Count only rows with `status = 'failed'` using aggregate `FILTER`.
5.  Calculate the percentage and sort from highest to lowest.

**SQL:**

``` sql
SELECT
    merchant_category,
    COUNT(*) AS total_transactions,
    COUNT(*) FILTER (
        WHERE status = 'failed'
    ) AS failed_transactions,
    ROUND(
        COUNT(*) FILTER (WHERE status = 'failed') * 100.0
        / COUNT(*),
        2
    ) AS failure_rate_percentage
FROM read_parquet('data/transactions.parquet')
GROUP BY merchant_category
ORDER BY failure_rate_percentage DESC;
```

**Observed result:** 14 merchant categories. Entertainment had the
highest observed failure rate at 2.52%; dining was 2.51%.

### Query 4 -- Top 10 accounts by successful transaction value

**Purpose:** Find the ten accounts with the highest total successful
transaction value in USD.

**Main logic:**

1.  Read the Parquet data.
2.  Keep completed transactions.
3.  Keep USD rows so different currencies are not mixed.
4.  Group by account and currency.
5.  Count successful transactions and sum their amounts.
6.  Sort the totals descending and return the first ten rows.

**SQL:**

``` sql
SELECT
    account_id,
    currency,
    COUNT(*) AS successful_transactions,
    ROUND(SUM(amount), 2) AS successful_transaction_value
FROM read_parquet('data/transactions.parquet')
WHERE status = 'completed'
  AND currency = 'USD'
GROUP BY account_id, currency
ORDER BY successful_transaction_value DESC
LIMIT 10;
```

**Observed result:** 10 accounts. The highest listed account was
`ACC-000145798`, with 37 successful USD transactions totalling
10,195.56.

### Query 5 -- Daily transaction count for a month

**Purpose:** Count all transactions for each day in a selected month.

**Important:** This query includes every status because it does not
filter on `status`.

**Main logic:**

1.  Read the Parquet data.
2.  Filter January 2026.
3.  Parse the timestamp and cast it to a date.
4.  Group by transaction date.
5.  Count transactions per day.
6.  Sort dates chronologically.

**SQL:**

``` sql
SELECT
    CAST(
        TRY_STRPTIME(transaction_timestamp, '%Y-%m-%d %H:%M:%S')
        AS DATE
    ) AS transaction_date,
    COUNT(*) AS total_transactions
FROM read_parquet('data/transactions.parquet')
WHERE transaction_timestamp >= '2026-01-01'
  AND transaction_timestamp < '2026-02-01'
GROUP BY transaction_date
ORDER BY transaction_date;
```

**Observed result:** 31 daily rows. January 2026 contained 1,642,980
transactions. The highest day was January 2 (53,329 transactions), and
the lowest was January 1 (52,488).

## 8. Important SQL concepts

  -----------------------------------------------------------------------
  SQL function / clause               Meaning
  ----------------------------------- -----------------------------------
  `read_parquet()`                    Reads a Parquet file as a queryable
                                      relation in DuckDB.

  `WHERE`                             Filters rows before grouping and
                                      aggregation.

  `COUNT(*)`                          Counts rows.

  `COUNT(DISTINCT account_id)`        Counts unique account IDs.

  `SUM(amount)`                       Adds amount values within each
                                      group.

  `ROUND(value, 2)`                   Rounds a numeric value to two
                                      decimal places.

  `GROUP BY`                          Creates groups for aggregation.

  `ORDER BY`                          Sorts the output.

  `DESC`                              Sorts in descending order.

  `LIMIT 10`                          Returns at most ten rows.

  `FILTER (WHERE ...)`                Applies a condition to an aggregate
                                      function.

  `TRY_STRPTIME()`                    Parses timestamp text; invalid
                                      values return NULL instead of
                                      raising a parse error.

  `STRFTIME()`                        Formats a parsed timestamp, for
                                      example as year-month.

  `CAST(... AS DATE)`                 Converts a timestamp to a date.
  -----------------------------------------------------------------------

## 9. Assumptions and business definitions

1.  **Successful transaction:** `status = 'completed'`.
2.  **Failed transaction:** `status = 'failed'`. `pending` and
    `reversed` are not treated as failed.
3.  **Failure-rate denominator:** All transactions in the relevant
    merchant category. The numerator includes only failed transactions.
4.  **Active account:** An account with at least one completed
    transaction in a month.
5.  **Currency handling:** Amounts in different currencies are not added
    together. Query 1 groups by currency and Query 4 uses USD. The
    dataset does not contain an exchange-rate table.
6.  **Daily count:** Query 5 includes all statuses because the requested
    metric is total daily transactions.
7.  **Timestamp parsing:** `transaction_timestamp` is stored as text in
    `YYYY-MM-DD HH:MM:SS` format.
8.  **Date boundaries:** Monthly filters use the first day of the month
    inclusive and the first day of the next month exclusive. This
    includes all timestamps in the selected month.
9.  **Example month:** Queries 1 and 5 use January 2026 as an example.
    Change both date boundaries to analyse another month.

## 10. Query validation and safety

Before execution, the application uses `duckdb.extract_statements()` to
parse the SQL.

The current application checks:

-   Exactly one SQL statement must be provided.
-   The parsed statement type must be `duckdb.StatementType.SELECT`.
-   Other statement types, such as `DELETE` and `DROP`, are rejected
    before execution.
-   Errors are caught and displayed in the Streamlit page.

A test with DuckDB 2.0.1 identified:

  SQL example             Parsed type
  ----------------------- ------------------------
  `SELECT ...`            `StatementType.SELECT`
  `WITH ... SELECT ...`   `StatementType.SELECT`
  `DELETE ...`            `StatementType.DELETE`
  `DROP TABLE ...`        `StatementType.DROP`

**Security limitation:** This is basic statement-type validation, not a
complete SQL security sandbox. A permitted `SELECT` statement may still
be able to read other accessible files through supported DuckDB
functions. For production or untrusted multi-user use, also restrict
filesystem access and isolate query execution.

## 11. Memory and result handling

The DuckDB connection is created with:

``` python
duckdb.connect(config={"memory_limit": "2GB"})
```

This configures a 2GB memory budget. In the tested environment, DuckDB
reported an effective memory limit of 1.8 GiB. The effective value can
differ from the configured value based on DuckDB's memory calculation
and available system resources.

The application fetches up to 10,001 rows:

``` python
rows = cursor.fetchmany(10001)
```

It displays at most 10,000 rows. The extra row is used to determine
whether more results exist and whether the UI should show a truncation
warning.

The execution timer uses `time.perf_counter()`. The measured interval
includes query execution and fetching the displayed result rows; it is
not strictly only the SQL engine's planning time.

## 12. Performance analysis

The project should compare representative queries over three date
scopes:

  -----------------------------------------------------------------------
  Test                    Scope                   What it measures
  ----------------------- ----------------------- -----------------------
  One-day query           One selected day        Performance when
                                                  filtering a narrow date
                                                  range

  One-month query         One complete month      Performance over a
                                                  medium date range

  Full-period query       All available dates     Performance when
                                                  scanning the full
                                                  dataset
  -----------------------------------------------------------------------

Record measured values from the actual application or benchmark
terminal. Do not enter estimated values as measured results.

  -----------------------------------------------------------------------
  Query scope             Execution time          Result / notes
  ----------------------- ----------------------- -----------------------
  One day                 To be measured          Record date filter,
                                                  returned rows and
                                                  timing

  One month               To be measured          Record month filter,
                                                  returned rows and
                                                  timing

  Full period             To be measured          Record full-period
                                                  filter, returned rows
                                                  and timing
  -----------------------------------------------------------------------

### Why date partitioning can improve a one-day query

The current dataset is stored as a single Parquet file. A one-day query
may still need to inspect metadata and relevant column chunks across
multiple row groups.

The data could be reorganized into date-based folders, for example:

``` text
transactions_partitioned/
├── year=2026/
│   ├── month=01/
│   │   ├── day=01/
│   │   ├── day=02/
│   │   └── ...
│   └── month=02/
└── ...
```

When a query filters for a particular date, DuckDB can potentially skip
unrelated partition folders. This is called **partition pruning**.

Other possible optimizations include:

-   Sorting or clustering rows by transaction date before writing
    Parquet.
-   Choosing sensible Parquet file and row-group sizes.
-   Reading only the columns required by the query.
-   Benchmarking the same query before and after reorganizing the data.

Partitioning is not guaranteed to improve every workload. Too many tiny
files or poorly chosen partitions can add overhead. Measure the actual
workload before choosing a layout.

## 13. Testing checklist

  -----------------------------------------------------------------------
  Test                    Expected behaviour      Status
  ----------------------- ----------------------- -----------------------
  Execute saved SQL file  Five queries are found  Passed
                          and execute             

  Run default UI query    Status totals appear in Tested in UI
                          the result table        

  Run Query 1--5 from     Corresponding SQL loads Verify in browser
  dropdown                and executes            

  Run Custom SQL          A valid SELECT executes Verify in browser

  Enter invalid SQL       Error is displayed; app Verify in browser
                          remains usable          

  Try DELETE or DROP      App rejects non-SELECT  Verify in browser
                          statement               

  Execution time          Time appears after      Implemented
                          query execution         

  Large result            UI displays at most     Implemented
                          10,000 rows and warns   
                          if truncated            

  Performance comparison  One-day, one-month and  To be measured
                          full-period timings     
                          recorded                
  -----------------------------------------------------------------------

## 14. Known limitations

-   The saved-query loader separates statements using semicolons. This
    works for the current SQL file, but a general SQL parser would be
    preferable if semicolons were used inside string literals or more
    complex SQL scripts.
-   Only one `SELECT` statement is accepted at a time.
-   The UI displays a maximum of 10,000 rows.
-   The current SQL validation is not a complete security sandbox.
-   The application uses relative paths. Start Streamlit from the
    project root so the Parquet and SQL file paths resolve correctly.
-   Performance timings can vary due to operating-system and DuckDB file
    caching. Record whether a timing is a first run or a repeated run.

## 15. Conclusion

Task B provides a working Streamlit SQL Query Console over a
50-million-row Parquet dataset. DuckDB reads the Parquet file directly
and executes the five business queries. The interface supports
saved-query selection, custom SQL, result display, basic SELECT-only
validation, error handling, execution-time reporting and a configured
memory limit.

The five business queries report monthly successful transaction totals
by currency, monthly active accounts, failure rate by merchant category,
top ten USD accounts and daily transaction counts. Dataset assumptions
and benchmark results should be kept up to date as testing continues.
