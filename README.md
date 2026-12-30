# OrderLens · Retail Analytics Lab

An independent, AI-assisted junior data analytics portfolio prototype. All data is fictional and all code is intended for review, learning, and demonstration. There is no association with a named employer or client.

## Explore the workflow
- **Overview:** filter by month, segment, and channel; inspect completed order revenue, cost-based gross profit, average order value, active customers, category contribution, return rate and descriptive signals.
- **Segments & cohorts:** compare channel/segment performance; first-observed-purchase cohorts use the full validated dataset.
- **Data quality:** import a CSV with the exact template schema, normalize categorical case, inspect all duplicate IDs and invalid values, edit working records and revalidate them, export clean rows or exception list. Intake snapshot retains normalized data before manual corrections.
- **SQL & Python:** read or download the reproducible examples and data dictionary.

## Run locally
No package installation or build step is required:
```sh
python3 -m http.server 8000 --directory .
```
Open http://localhost:8000. The app uses browser memory only, no data leaves the browser, and reload resets to the original synthetic dataset. Never use sensitive customer records in a portfolio demo.

## Reproduce
```sh
node test.cjs
python3 analysis.py demo-clean.csv
```
The first command runs assertion tests and regenerates the sample intake and clean CSVs. The second runs Python decimal calculations and independent SQLite queries for KPI totals, monthly revenue and observed purchase cohorts. Export a clean filtered CSV from the app to reproduce a specific filtered view; clear filters first to reproduce full dataset totals.

## Baseline QA
175 synthetic records, 168 valid, 150 completed, 12 returned, 6 cancelled. Seven flagged records contain two duplicate-ID rows, missing quantity, out-of-range discount, negative unit price, invalid calendar date and missing customer ID. Completed sales KSh 674,320; gross profit KSh 289,680; 42 distinct completed-order customers. AOV KSh 4,495.47; return rate 7.41%. All figures describe a synthetic exercise, not real performance.

## Analysis definitions
- One row per order. Net sales = completed quantity × unit price × (1 − discount % / 100), rounded half-up to cents per order. Gross profit = net sales − quantity × unit cost; overhead, taxes and shipping are excluded.
- AOV = net sales / completed order count. Return rate = returned / (completed + returned). Denominator zero yields N/A.
- Cohort retention = customers with a completed order in a relative month / original cohort customer count. First observed month is not necessarily first-ever purchase. Zero indicates observed no return; an em dash indicates future/unobserved month. Cohort display is capped at 12 months.
- All rows sharing a case-insensitive duplicate order ID are blocked rather than selecting a winner. Review source evidence before corrections. Imported fields are trimmed; categories normalized case-insensitively; raw numeric values are not inferred.
- No forecast, attribution, causal inference, real customer data, authentication, backend or live BI integration.


## Live demo
https://orderlens-analytics.centeredmug64.chatgpt.site
