"""Create the schema and load cleaned data with SQLAlchemy."""
import argparse
import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import URL, Engine, create_engine, inspect, text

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


PROJECT_TABLES = ("order_items", "orders", "products", "customers")


def check_existing_tables(existing: set[str], reset: bool) -> None:
    """Refuse to overwrite project tables unless the caller explicitly opts in."""
    overlap = existing.intersection(PROJECT_TABLES)
    if overlap and not reset:
        raise RuntimeError(
            f"Existing project tables: {', '.join(sorted(overlap))}. "
            "Back up your project database, then use --reset to rebuild them."
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Load cleaned data into a dedicated MySQL database.")
    parser.add_argument("--reset", action="store_true", help="Drop and rebuild existing project tables.")
    args = parser.parse_args()

    # Validate local inputs before connecting or changing tables.
    tables = build_tables(pd.read_pickle(PROCESSED_DIR / "transactions.pkl.gz"))
    schema = (PROJECT_ROOT / "sql" / "schema.sql").read_text(encoding="utf-8")
    lines = [line.split("--")[0] for line in schema.splitlines()]
    engine = get_engine()
    try:
        check_existing_tables(set(inspect(engine).get_table_names()), args.reset)
        # MySQL DDL can implicitly commit. Only reset a dedicated, backed-up database.
        with engine.begin() as connection:
            if args.reset:
                for name in PROJECT_TABLES:
                    connection.execute(text(f"DROP TABLE IF EXISTS {name}"))
            for statement in "\n".join(lines).split(";"):
                if statement.strip():
                    connection.execute(text(statement))
        # Use one connection and transaction for the data inserts.
        with engine.begin() as connection:
            for name, table in tables.items():
                table.to_sql(name, connection, if_exists="append", index=False, chunksize=5000)
                print(f"{name}: {len(table):,} rows")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
