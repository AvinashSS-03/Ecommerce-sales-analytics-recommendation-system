"""Phase 10: write a star schema as CSV files for Power BI."""
import pandas as pd

from src.config import PROCESSED_DIR, PROJECT_ROOT, REPORTS_DIR


def main() -> None:
    out = PROJECT_ROOT / "dashboard" / "data"
    out.mkdir(parents=True, exist_ok=True)
    df = pd.read_pickle(PROCESSED_DIR / "transactions.pkl.gz")
    fact = df[["InvoiceNo", "StockCode", "CustomerID", "Country", "Quantity", "UnitPrice",
               "TransactionValue", "TransactionType", "Hour"]].copy()
    fact["Date"] = df["InvoiceDate"].dt.date
    fact.to_csv(out / "fact_sales.csv", index=False)
    dates = pd.DataFrame({"Date": pd.date_range(df["InvoiceDate"].min().normalize(),
                                                df["InvoiceDate"].max().normalize())})
    dates["Year"] = dates["Date"].dt.year
    dates["Quarter"] = "Q" + dates["Date"].dt.quarter.astype(str)
    dates["MonthStart"] = dates["Date"].dt.to_period("M").dt.to_timestamp()
    dates["DayName"] = dates["Date"].dt.day_name()
    dates["DayNo"] = dates["Date"].dt.dayofweek + 1
    dates.to_csv(out / "dim_date.csv", index=False)
    df[["StockCode", "Description"]].drop_duplicates("StockCode").to_csv(out / "dim_product.csv", index=False)
    # Every customer in the fact table, including those without a segment.
    customers = df[["CustomerID"]].dropna().drop_duplicates()
    segments = pd.read_csv(PROCESSED_DIR / "customer_segments.csv")
    customers.merge(segments, on="CustomerID", how="left").fillna({"segment": "Not segmented"}).to_csv(
        out / "dim_customer.csv", index=False)
    pd.read_csv(REPORTS_DIR / "product_pairs.csv").to_csv(out / "product_pairs.csv", index=False)
    print("exported to", out)


if __name__ == "__main__":
    main()
