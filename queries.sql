-- Completed sales only. orders is the validated CSV loaded into SQLite by analysis.py.
-- Monetary values rounded per order to match the dashboard.
WITH sales AS (
  SELECT *, ROUND(quantity * unit_price * (1 - discount_pct / 100.0), 2) AS net_sales,
            ROUND(quantity * unit_cost, 2) AS cogs
  FROM orders WHERE status = 'Completed'
)
SELECT COUNT(*) AS completed_orders,
       ROUND(SUM(net_sales), 2) AS revenue_ksh,
       ROUND(SUM(net_sales - cogs), 2) AS gross_profit_ksh,
       ROUND(AVG(net_sales), 2) AS aov_ksh,
       COUNT(DISTINCT customer_id) AS active_customers
FROM sales;
-- Monthly revenue
SELECT SUBSTR(order_date,1,7) AS month,
       COUNT(*) AS completed_orders,
       ROUND(SUM(ROUND(quantity * unit_price * (1-discount_pct/100.0),2)),2) AS revenue_ksh
FROM orders WHERE status='Completed'
GROUP BY month ORDER BY month;
-- Observed purchase cohort activity, counts by cohort and relative-month offset
WITH purchases AS (
 SELECT DISTINCT customer_id, SUBSTR(order_date,1,7) AS month
 FROM orders WHERE status='Completed'
), firsts AS (
 SELECT customer_id, MIN(month) AS cohort FROM purchases GROUP BY customer_id
), sizes AS (
 SELECT cohort,COUNT(*) AS cohort_size FROM firsts GROUP BY cohort
)
SELECT f.cohort,
 (CAST(SUBSTR(p.month,1,4) AS INTEGER)-CAST(SUBSTR(f.cohort,1,4) AS INTEGER))*12 +
 (CAST(SUBSTR(p.month,6,2) AS INTEGER)-CAST(SUBSTR(f.cohort,6,2) AS INTEGER)) AS month_offset,
 COUNT(*) AS active_customers, s.cohort_size,
 ROUND(100.0*COUNT(*)/s.cohort_size,1) AS retention_pct
FROM purchases p JOIN firsts f USING(customer_id) JOIN sizes s USING(cohort)
GROUP BY f.cohort,month_offset ORDER BY f.cohort,month_offset;
