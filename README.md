# E-Commerce Sales Analytics and Recommendation System

An end-to-end data science and machine learning project that transforms historical e-commerce transactions into actionable business insights through sales analytics, customer segmentation, personalised product recommendations, SQL reporting and an interactive Streamlit application.

## Project Objectives

- Analyse sales trends and revenue performance.
- Identify high-value, loyal and inactive customers.
- Segment customers using RFM analysis and K-Means clustering.
- Generate personalised recommendations using item-based collaborative filtering.
- Discover cross-selling opportunities through market basket analysis.
- Support data-driven marketing and customer retention strategies.

## Dataset

**Source:** [UCI Online Retail Dataset](https://archive.ics.uci.edu/dataset/352/online+retail)

- Records: 541,909
- Features: 8
- Period: December 2010 – December 2011
- Countries: 38
- DOI: 10.24432/C5BW33
- License: CC BY 4.0

The raw dataset is excluded from this repository.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy, SciPy |
| Machine Learning | Scikit-learn |
| Visualisation | Matplotlib, Seaborn |
| Database | MySQL, SQLAlchemy |
| Application | Streamlit |
| Business Intelligence | Power BI (in progress) |
| Testing | Pytest |

## Project Architecture

```mermaid
flowchart TD
    A[UCI Online Retail Dataset] --> B[Data Quality Assessment]
    B --> C[Data Cleaning and Feature Engineering]
    C --> D[Exploratory Data Analysis]
    C --> E[RFM Analysis]
    C --> F[Item-Based Collaborative Filtering]
    C --> G[MySQL Database]
    E --> H[K-Means Customer Segmentation]
    G --> I[SQL Business Analytics]
    D --> J[Streamlit Application]
    H --> J
    F --> J
    C --> K[Power BI Data Export]
```

## Data Preprocessing Results

| Metric | Result |
|---|---:|
| Original records | 541,909 |
| Cleaned records | 531,208 |
| Removed records | 10,701 |
| Duplicate records removed | 5,268 |
| Non-positive price records removed | 2,512 |
| Non-product records removed | 2,921 |
| Data retention rate | 98.03% |
| Sales records | 522,540 |
| Return records | 8,668 |
| Automated tests passed | 13/13 |

Transactions without CustomerID were retained for overall sales analytics while customer-dependent analyses used identified customers.

## Business Analytics Results

| Key Performance Indicator | Result |
|---|---:|
| Gross Revenue | £10,247,219.32 |
| Returns Value | £475,901.16 |
| Net Revenue | £9,771,318.16 |
| Total Sales Orders | 19,773 |
| Identified Customers | 4,334 |
| Average Order Value | £518.24 |
| Median Order Value | £302.20 |
| Repeat Customer Rate | 65.27% |
| UK Net Revenue Contribution | 84.75% |
| Top 20% Customer Revenue Contribution | 73.77% |

### Key Business Insights

- November 2011 recorded the highest monthly net revenue of approximately £1.43 million.
- The United Kingdom contributed 84.75% of total net revenue.
- Thursday generated the highest aggregate gross revenue.
- Noon was the highest revenue-generating hour.
- The Regency Cakestand 3 Tier generated approximately £164,459 in net revenue.
- Unidentified customers accounted for 14.74% of gross revenue, demonstrating the importance of retaining these transactions during preprocessing.

![Monthly Revenue](reports/figures/monthly_revenue.png)

## RFM Customer Segmentation

Customers were segmented using Recency, Frequency and Monetary features with K-Means clustering.

### Model Evaluation

| Metric | Result |
|---|---:|
| Customers segmented | 4,320 |
| Number of clusters | 4 |
| Silhouette score | 0.334 |
| Cluster stability (ARI) | 0.883 |

Although K=2 achieved a higher silhouette score, K=4 was selected for more actionable business segmentation.

### Customer Segments

| Segment | Customers | Average Recency | Average Frequency | Average Monetary | Revenue Share |
|---|---:|---:|---:|---:|---:|
| Recent low-spend | 886 | 22.4 | 1.9 | £471.70 | 5.1% |
| Mid-value regulars | 1,186 | 64.8 | 4.2 | £1,673.80 | 24.0% |
| High-value loyal | 706 | 12.1 | 13.7 | £7,541.20 | 64.4% |
| Lapsed low-value | 1,542 | 192.5 | 1.3 | £351.80 | 6.6% |

**Key finding:** Approximately 16.34% of segmented customers contribute 64.4% of segmented customer monetary value.

![Customer Clustering](reports/figures/clustering.png)

## Product Recommendation System

An item-based collaborative filtering model generates personalised product recommendations using historical customer-product interactions.

### Features

- Item-based cosine similarity.
- Personalised customer recommendations.
- Similar product recommendations.
- Popularity-based cold-start recommendations.
- Sparse interaction matrices.
- Chronological train-test evaluation.

### Model Evaluation

Recommendations were evaluated at K=10 using a chronological split at September 9, 2011, for eligible returning customers.

#### Repeat Purchases Allowed

| Metric | Popularity Baseline | Item-Based CF | Relative Improvement |
|---|---:|---:|---:|
| Precision@10 | 10.22% | 21.30% | +108.4% |
| Recall@10 | 2.95% | 7.19% | +143.7% |
| Hit Rate@10 | 55.13% | **63.26%** | +14.7% |
| NDCG@10 | 0.1114 | 0.2244 | +101.4% |
| Catalog Coverage | 0.29% | 53.82% | +53.53 percentage points |

Evaluated on 1,919 eligible returning customers.

#### New Products Only

| Metric | Popularity Baseline | Item-Based CF |
|---|---:|---:|
| Precision@10 | 4.69% | 9.42% |
| Recall@10 | 1.68% | 4.38% |
| Hit Rate@10 | 32.31% | **46.56%** |
| NDCG@10 | 0.0502 | 0.1080 |
| Catalog Coverage | 1.84% | 45.08% |

Evaluated on 1,860 eligible returning customers.

The collaborative filtering model outperformed the popularity-based baseline across all five metrics under both evaluation protocols.

### Evaluation Metric Definitions

- **Precision@10:** Proportion of recommended products purchased during the test period.
- **Recall@10:** Proportion of relevant test products successfully recommended.
- **Hit Rate@10:** Proportion of evaluated customers receiving at least one relevant recommendation.
- **NDCG@10:** Ranking quality, giving greater importance to relevant products appearing higher in the recommendation list.
- **Catalog Coverage:** Proportion of the training product catalogue appearing in recommendations.

## Market Basket Analysis

Market basket analysis identifies products frequently purchased together using support, confidence and lift.

| Product A | Product B | Co-Purchases | Confidence | Lift |
|---|---|---:|---:|---:|
| Herb Marker Rosemary | Herb Marker Thyme | 221 | 92.08% | 76.83 |
| Herb Marker Parsley | Herb Marker Thyme | 213 | 89.50% | 74.67 |
| Herb Marker Rosemary | Herb Marker Parsley | 215 | 89.58% | 74.43 |
| Herb Marker Mint | Herb Marker Parsley | 212 | 88.33% | 73.39 |

These associations identify potential product bundling and cross-selling opportunities.

## SQL Business Analytics

The project includes 28 SQL business analytics queries covering:

- Revenue aggregation.
- Customer purchasing behaviour.
- Product performance.
- Common Table Expressions.
- Window functions.
- Monthly revenue growth.
- Customer retention.
- Geographical sales analysis.

## Streamlit Application

The interactive application provides:

- Sales performance analytics.
- Customer segmentation insights.
- Customer RFM profiles.
- Personalised product recommendations.
- Similar product recommendations.
- Popular product recommendations for new customers.

## Installation and Execution

Clone the repository:

```bash
git clone https://github.com/AvinashSS-03/Ecommerce-sales-analytics-recommendation-system.git
cd Ecommerce-sales-analytics-recommendation-system
```

Install dependencies:

```bash
python -m venv .venv
```

Activate the virtual environment on Windows:

```bash
.venv\Scripts\activate
```

```bash
python -m pip install -r requirements.txt
```

Download the UCI Online Retail dataset and place it at:

```text
data/raw/Online Retail.xlsx
```

Run the complete data processing and machine learning pipeline:

```bash
python run_pipeline.py
```

Run automated tests:

```bash
python -m pytest -q
```

Configure MySQL using the `.env.example` template and follow the database setup instructions in [INTEGRATION.md](INTEGRATION.md).

Load the processed data and execute SQL queries:

```bash
python -m src.load_mysql
python -m src.run_queries
```

Use a dedicated project database because the loader recreates the project tables.

Launch the Streamlit application:

```bash
streamlit run app.py
```

## Project Verification

- Data processing pipeline executed successfully.
- All 13 automated tests passed.
- Streamlit application executed successfully.
- SQL queries previously validated on MariaDB; MySQL integration subsequently executed locally.
- Power BI data exported successfully.
- Power BI dashboard development is in progress.

## Limitations

- The dataset represents a historical UK-based online retailer.
- Approximately 24.93% of original transactions contain missing CustomerID values.
- Recommendation evaluation focuses on eligible returning customers.
- Cold-start users require popularity-based recommendations.
- Customer segmentation exhibits modest cluster separation.
- Promotional effectiveness requires controlled A/B testing.
- December 2011 contains only partial-month data.

## Future Improvements

- Rolling time-window recommendation evaluation.
- Matrix factorisation and hybrid recommendation models.
- Customer lifetime value prediction.
- Customer churn prediction.
- Automated data refresh.
- Complete Power BI dashboard integration.
- Cloud deployment.

## Documentation

- [Integration Guide](INTEGRATION.md)
- [Business Analysis Report](reports/business_report.md)

## Author

**Avinash SS**

B.E. Electronics and Communication Engineering | Data Science | Machine Learning | Python | SQL

[GitHub Profile](https://github.com/AvinashSS-03)
