# How the parts connect

    data/raw/Online Retail.xlsx
      -> src.data_quality    -> reports/data_quality_report.md
      -> src.preprocessing   -> data/processed/*.pkl.gz   (uses src.features)
      -> src.eda             -> reports/metrics.json, figures, product_pairs.csv
      -> src.rfm             -> data/processed/rfm.csv
      -> src.segmentation    -> models/segmentation.joblib, customer_segments.csv
      -> src.recommender     -> models/recommender.joblib
      -> src.export_powerbi  -> dashboard/data/*.csv      -> Power BI
      -> src.load_mysql      -> MySQL                     -> sql/queries.sql
    app.py reads data/processed and models.

## 1. Setup (Python 3.11 or newer)
    python -m venv .venv
    .venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
    pip install -r requirements.txt
Put the dataset at data/raw/Online Retail.xlsx.

## 2. Run the pipeline
    python run_pipeline.py
    pytest -q

## 3. MySQL
In a MySQL root session:

    CREATE DATABASE ecommerce_analytics;
    CREATE USER 'ecom'@'localhost' IDENTIFIED BY 'choose_a_password';
    GRANT ALL ON ecommerce_analytics.* TO 'ecom'@'localhost';

Copy .env.example to .env, fill in these values, then:

    python -m src.load_mysql        # First load; refuses to overwrite existing project tables
    python -m src.run_queries

To reload existing project tables, back up the dedicated database first, then run:

    python -m src.load_mysql --reset

Or run both pipeline and database: `python run_pipeline.py --with-db`.
To explicitly reset the database during that run, add `--reset-db`. MySQL DDL is not fully transactional.

## 4. App
    streamlit run app.py

## 5. Power BI
Follow dashboard/powerbi_guide.md.

## Updating data
Replace the Excel file (same columns), run the pipeline again, restart Streamlit
(or clear its cache), refresh Power BI. Review the time split and segment names. To evaluate a different cutoff, run
`python -m src.recommender --cutoff YYYY-MM-DD` after preprocessing. This regenerates evaluation outputs; record the cutoff with results.

## Git
Keep local credentials, datasets, virtual environments, generated models, and private notes out of Git. Commit only source, tests, documentation and aggregate reports.
