
-- 1. View all mutual funds
SELECT *
FROM dim_fund
LIMIT 10;


-- 2. Count the total number of mutual funds
SELECT COUNT(*) AS total_funds
FROM dim_fund;



-- 3. Find the top 10 funds by assets under management (AUM)
SELECT
    f.scheme_name,
    f.fund_house,
    p.aum_crore
FROM fact_performance AS p
JOIN dim_fund AS f
    ON p.amfi_code = f.amfi_code
ORDER BY p.aum_crore DESC
LIMIT 10;



-- 4. Find funds with an expense ratio below 1%
SELECT scheme_name, fund_house, expense_ratio_pct
FROM dim_fund
WHERE expense_ratio_pct < 1
ORDER BY expense_ratio_pct ASC;


-- 5. Count transactions by transaction type
SELECT transaction_type, COUNT(*) AS total_transactions
FROM fact_transactions
GROUP BY transaction_type
ORDER BY total_transactions DESC;

-- 6. Count funds in each category
SELECT category, COUNT(*) AS total_funds
FROM dim_fund
GROUP BY category
ORDER BY total_funds DESC;


-- 7. Analyze transactions by state
SELECT state,
       COUNT(*) AS total_transactions,
       ROUND(SUM(amount_inr), 2) AS total_amount_inr
FROM fact_transactions
GROUP BY state
ORDER BY total_amount_inr DESC;


-- 8. Calculate average 1-year returns by category
SELECT f.category,
       ROUND(AVG(p.return_1yr_pct), 2) AS avg_1yr_return_pct
FROM dim_fund AS f
JOIN fact_performance AS p
    ON f.amfi_code = p.amfi_code
GROUP BY f.category
ORDER BY avg_1yr_return_pct DESC;


-- 9. Find monthly SIP inflows
SELECT month, sip_inflow_crore, yoy_growth_pct
FROM fact_sip_inflows
ORDER BY month;


-- 10. Find the most common investor payment modes
SELECT payment_mode,
       COUNT(*) AS total_transactions
FROM fact_transactions
GROUP BY payment_mode
ORDER BY total_transactions DESC;

