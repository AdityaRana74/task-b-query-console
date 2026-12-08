
-- =====================================================
-- QUERY 1:
-- Successful transactions and total value for a month
-- Change the month and currency as required.
-- Results are separated by currency.
-- =====================================================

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


-- =====================================================
-- QUERY 2:
-- Active accounts per month over the full period
-- Active = at least one completed transaction.
-- =====================================================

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


-- =====================================================
-- QUERY 3:
-- Failure rate by merchant category
-- Failure = status 'failed'.
-- Denominator = all transactions in that category.
-- =====================================================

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


-- =====================================================
-- QUERY 4:
-- Top 10 accounts by successful transaction value
-- Example currency: USD. Change currency if required.
-- =====================================================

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


-- =====================================================
-- QUERY 5:
-- Daily transaction count for a selected month
-- Includes all statuses.
-- =====================================================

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

