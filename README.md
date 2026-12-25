# E-Commerce Sales Analytics and Recommendation System

Turns one year of online retail transactions into sales analysis, customer segments,
product recommendations, SQL reporting, Power BI data and a Streamlit app.

## Problem and objectives
Understand revenue, find valuable and inactive customers, recommend products and
identify cross-selling opportunities.

## Data
UCI Online Retail, DOI 10.24432/C5BW33, CC BY 4.0. 541,909 rows, 8 columns. Not committed.

## Stack
Python, pandas, NumPy, SciPy, scikit-learn, Matplotlib, Seaborn, MySQL, SQLAlchemy, Power BI, Streamlit, pytest.

## Install, database and run
See [INTEGRATION.md](INTEGRATION.md).

## Results
Net product revenue £9,771,318 across 19,773 sales orders; repeat customer rate 65.3%.
Findings and recommendations: [business report](reports/business_report.md).

![Monthly revenue](reports/figures/monthly_revenue.png)
![Clustering](reports/figures/clustering.png)

## Recommender evaluation (top 10, time split at 2011-09-09, returning customers)
| Protocol | Model | Precision | Recall | Hit rate | NDCG | Coverage |
|---|---|---|---|---|---|---|
| New items only | Item CF | 0.094 | 0.044 | 0.466 | 0.108 | 0.451 |
| New items only | Popularity | 0.047 | 0.017 | 0.323 | 0.050 | 0.018 |
| Repeats allowed | Item CF | 0.213 | 0.072 | 0.633 | 0.224 | 0.540 |
| Repeats allowed | Popularity | 0.102 | 0.030 | 0.551 | 0.111 | 0.003 |

Precision: share of the 10 suggestions bought. Recall: share of purchases found. Hit rate: customers
with at least one hit. NDCG: rewards hits ranked higher. Coverage: share of training catalogue ever suggested.

## Segmentation
K-Means on RFM, K=4 (silhouette 0.33, bootstrap ARI 0.88; K=2 scores higher but is less actionable).

## Screenshots
Add after running: Power BI pages and the Streamlit tabs.

## Limitations and future work
See the business report. Next: rolling time-window evaluation, matrix factorisation
comparison, A/B testing, scheduled refresh.

## Verification status
Pipeline, 13 tests and the app checked. 28 SQL queries ran on MariaDB (not MySQL itself).
Power BI report has to be built and checked in Power BI Desktop.
