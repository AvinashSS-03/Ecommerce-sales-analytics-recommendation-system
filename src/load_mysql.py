"""Phase 5: create the schema and load cleaned data with SQLAlchemy."""
import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import URL, Engine, create_engine, text

from src.config import PROCESSED_DIR, PROJECT_ROOT


def get_engine() -> Engine:
    """Build the connection from environment variables (.env). No secrets in code."""
    load_dotenv(PROJECT_ROOT / ".env")
    url = URL.create("mysql+pymysql", username=os.environ["MYSQL_USER"],
                     password=os.environ["MYSQL_PASSWORD"],
                     host=os.getenv("MYSQL_HOST", "localhost"),
                     port=int(os.getenv("MYSQL_PORT", "3306")),
                     database=os.environ["MYSQL_DATABASE"])
    return create_engine(url)


def build_tables(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Normalise the flat data into four tables (parents first)."""
    customers = (df["CustomerID"].dropna().drop_duplicates()
                 .to_frame().rename(columns={"CustomerID": "customer_id"}))
    products = (df[["StockCode", "Description"]].drop_duplicates("StockCode")
                .rename(columns={"StockCode": "stock_code", "Description": "description"}))
    orders = (df.groupby("InvoiceNo")
              .agg(customer_id=("CustomerID", "first"), order_date=("InvoiceDate", "min"),
                   country=("Country", "first"))
              .reset_index().rename(columns={"InvoiceNo": "invoice_no"}))
    orders["is_cancelled"] = orders["invoice_no"].str.startswith("C").astype(int)
    items = df[["InvoiceNo", "StockCode", "Quantity", "UnitPrice", "TransactionValue"]].copy()
    items.columns = ["invoice_no", "stock_code", "quantity", "unit_price", "line_value"]
    return {"customers": customers, "products": products, "orders": orders, "order_items": items}


def main() -> None:
    engine = get_engine()
    schema = (PROJECT_ROOT / "sql" / "schema.sql").read_text()
    lines = [line.split("--")[0] for line in schema.splitlines()]  # strip comments
    with engine.begin() as connection:
        for statement in "\n".join(lines).split(";"):
            if statement.strip():
                connection.execute(text(statement))
    tables = build_tables(pd.read_pickle(PROCESSED_DIR / "transactions.pkl.gz"))
    for name, table in tables.items():
        table.to_sql(name, engine, if_exists="append", index=False, chunksize=5000)
        print(f"{name}: {len(table):,} rows")


if __name__ == "__main__":
    main()
