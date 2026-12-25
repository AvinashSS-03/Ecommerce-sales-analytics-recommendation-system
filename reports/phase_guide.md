# Phases 2 to 13: reasoning, code notes, errors, commits
(Phase 1 is in phase1_guide.md.)

## 2 Cleaning
Raw 541,909 rows; removed 5,268 duplicates, 2,512 non-positive prices, 2,921 non-product codes; 531,208 remain.
- `keep()` logs every removal so the before/after counts are auditable.
- Returns stay in, so net revenue is correct. Missing CustomerID stays in sales.
- Outliers stay: they are real transactions. Clustering uses log transforms instead.
Error: KeyError on a column means the file headers differ. Commit: `feat: add cleaning pipeline`

## 3 Features
Calendar parts come from `.dt`; TransactionValue = Quantity x UnitPrice; TransactionType from the sign.
Commit: `feat: add transaction features`

## 4 EDA
`revenue_summary` is the single revenue definition. Pairs use a sparse invoice x product matrix;
X'X counts co-occurrence; lift = observed / expected if independent. Minimum support 1%.
Commit: `feat: add EDA and product associations`

## 5 SQL
Orders hold the header, order_items the lines. NULL customer_id means unidentified.
Window functions (LAG, RANK, NTILE) keep rows while computing across them.
Error: "Access denied" means wrong .env values. Commit: `feat: add MySQL schema, loader and queries`

## 6 RFM
`reference_date` defaults to the day after the last transaction; rows on or after it are excluded.
Commit: `feat: add RFM analysis`

## 7 Segmentation
Pipeline: log1p, StandardScaler, KMeans(n_init=10, fixed seed).
Silhouette: K=2 0.432 (best), K=4 0.334. Bootstrap ARI: K=2 0.98, K=4 0.88.
K=4 is a business trade-off for more actionable groups, not the statistical optimum. Say so.
No alternative algorithm was tested. Commit: `feat: add customer segmentation`

## 8 Recommender
Binary customer x product matrix; normalise columns; X'X gives cosine similarity; keep 50 neighbours.
Train before 2011-09-09, test after. 974 of 2,893 test customers were unseen (cold start).
Commit: `feat: add item-based recommender with time-split evaluation`

## 9 Marketing: see business_report.md. Commit: `docs: add marketing hypotheses`
## 10 Power BI: see ../dashboard/powerbi_guide.md. Commit: `feat: add Power BI exports`
## 11 Streamlit
`cache_data` for tables, `cache_resource` for the model. Input is checked with `isdecimal`.
Commit: `feat: add Streamlit app`
## 12 Testing
13 tests on small hand-made data; run_queries compares SQL with Python. Commit: `test: add pipeline tests`
## 13 Documentation: README.md and INTEGRATION.md. Commit: `docs: complete README`
