# E-Commerce Sales Analytics & Recommendation System

A data science portfolio project that uses historical retail transactions to understand sales, segment customers, and recommend relevant products. It combines Python analytics, SQL reporting and a Streamlit app.

![Python tests](https://github.com/AvinashSS-03/Ecommerce-sales-analytics-recommendation-system/actions/workflows/tests.yml/badge.svg)

## Results at a glance

| Transactions processed | Net product revenue | Customers segmented | Recommendation Hit Rate@10 |
|---:|---:|---:|---:|
| 541,909 | £9.77M | 4,320 | 63.26% |

The hit rate is from an offline evaluation of returning customers, with repeat purchases allowed. It is not classification accuracy.

## Dataset

[UCI Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail) — 541,909 invoice lines from 38 countries, December 2010 to December 2011. DOI: [10.24432/C5BW33](https://doi.org/10.24432/C5BW33), CC BY 4.0.

The cleaning pipeline retains 531,208 valid product lines (98.03% of the original rows). Transactions without customer IDs remain in sales analytics; customer-specific models use identified customers. The raw dataset and generated artifacts are not committed.

## How it works

```mermaid
flowchart LR
    A[Retail workbook] --> B[Quality checks and cleaning]
    B --> C[Sales analytics]
    B --> D[RFM and K-Means]
    B --> E[Item-based recommendation]
    B --> F[MySQL reporting]
    C --> G[Streamlit]
    D --> G
    E --> G
    B --> H[Power BI CSV export]
```

### Sales analytics

| KPI | Result |
|---|---:|
| Gross product revenue | £10,247,219.32 |
| Returns | £475,901.16 |
| Net product revenue | £9,771,318.16 |
| Sales orders | 19,773 |
| Identified purchasing customers | 4,334 |
| Average order value | £518.24 |
| Repeat customer rate | 65.27% |

![Monthly revenue](reports/figures/monthly_revenue.png)

November 2011 recorded the highest monthly net revenue (about £1.43M). The UK contributed 84.75% of net revenue. The final December is a partial month.

### Customer segmentation

RFM features use recency, distinct purchase invoices and net spending. Log transformation and standardisation precede K-Means. Four segments were selected for business interpretability, despite stronger statistical scores at K=2.

| Segment | Customers | Share of segmented net spend |
|---|---:|---:|
| High-value loyal | 706 | 64.4% |
| Mid-value regulars | 1,186 | 24.0% |
| Recent low-spend | 886 | 5.1% |
| Lapsed low-value | 1,542 | 6.6% |

Silhouette: **0.334**. Bootstrap stability (adjusted Rand index): **0.883**. See [cluster comparison](reports/cluster_selection.csv).

![Customer segmentation](reports/figures/clustering.png)

### Product recommendation

Item-based collaborative filtering uses binary customer-product interactions, cosine similarity, the strongest item neighbours and a popularity fallback. Evaluation uses a time split on 9 September 2011.

| Protocol | Model | Precision@10 | Recall@10 | Hit Rate@10 | NDCG@10 |
|---|---|---:|---:|---:|---:|
| New items only (1,860 users) | Popularity | 4.69% | 1.68% | 32.31% | 0.0502 |
| New items only | Item CF | 9.42% | 4.38% | 46.56% | 0.1080 |
| Repeats allowed (1,919 users) | Popularity | 10.22% | 2.95% | 55.13% | 0.1114 |
| Repeats allowed | Item CF | **21.30%** | **7.19%** | **63.26%** | **0.2244** |

Precision@10 improved by 108.4% relative to the popularity baseline when repeats were allowed; catalogue coverage was 53.82% versus 0.29%. Cold-start customers are excluded from these offline scores and receive popular products in the app.

Full [recommendation metrics](reports/recommender_evaluation.csv) and [example recommendations](reports/recommendation_examples.json).

## Run locally

Python 3.11 or newer. From the repository root:

```bash
python -m venv .venv
# Windows Command Prompt: .venv\Scripts\activate.bat
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
```

Download the dataset and place it at `data/raw/Online Retail.xlsx`.

```bash
python run_pipeline.py
python -m pytest -q
python -m streamlit run app.py
```

The app supports sales filters, segment exploration, customer RFM profiles and recommendations. It loads locally generated data and models instead of retraining on every startup.

For the optional MySQL integration, configure `.env` from `.env.example` and use the dedicated project database. Database reloads require explicit `--reset` consent. Refer to the [integration guide](INTEGRATION.md) for all commands.

## Repository guide

| Location | Contents |
|---|---|
| `src/` | Cleaning, feature engineering, EDA, RFM, clustering, recommender and SQL integration |
| `notebooks/` | Exploratory data understanding |
| `sql/` | Relational schema and 28 business analytics queries |
| `reports/` | Recorded results, validation tables and charts |
| `tests/` | Unit tests using synthetic fixtures |
| `app.py` | Streamlit interface |

**Stack:** Python, Pandas, NumPy, SciPy, scikit-learn, Matplotlib, Seaborn, MySQL, SQLAlchemy, Streamlit and pytest.

## Validation and limitations

- The original dataset results above are recorded outputs; the cleanup does not retrain or replace these results.
- Unit tests do not require the full dataset or a live database. MySQL loading is optional; SQL results are recorded in [sql_results.md](reports/sql_results.md).
- The recommender uses a single temporal holdout; rolling evaluation and an alternative model would strengthen the comparison. Its item similarity calculation temporarily uses a dense matrix.
- This is a single retailer's historical dataset, not evidence of current retail performance or proven uplift from promotions.
- Power BI export is available; the Power BI report is still in progress.

See the [business findings and recommendations](reports/business_report.md) for the analysis and proposed A/B tests.

**Author:** Avinash SS · [GitHub](https://github.com/AvinashSS-03)
