"""Phase 1: profile the raw data and write a data quality report. Nothing is modified."""
from pathlib import Path

import pandas as pd

from src.config import EXPECTED_ROWS, PRODUCT_CODE_PATTERN, REPORTS_DIR
from src.data_loader import load_raw_data


def column_profile(df: pd.DataFrame) -> pd.DataFrame:
    """One row per column: data type, missing values and distinct values."""
    return pd.DataFrame({
        "column": df.columns,
        "dtype": [str(t) for t in df.dtypes],
        "missing": df.isna().sum().to_numpy(),
        "missing_pct": (df.isna().mean() * 100).round(2).to_numpy(),
        "unique": df.nunique().to_numpy(),
    })


def issue_flags(df: pd.DataFrame) -> dict[str, pd.Series]:
    """Boolean mask per potential problem. One row can carry several flags."""
    invoice = df["InvoiceNo"].fillna("").str.strip().str.upper()
    code = df["StockCode"].fillna("").str.strip()
    cancelled = invoice.str.startswith("C").astype(bool)
    negative_qty = df["Quantity"] < 0

    return {
        "Missing CustomerID": df["CustomerID"].isna(),
        "Missing Description": df["Description"].isna(),
        # keep="first": count only the extra copies, not the original.
        "Exact duplicate (extra copies)": df.duplicated(keep="first"),
        "Cancelled invoice (C prefix)": cancelled,
        "Adjustment invoice (A prefix)": invoice.str.startswith("A").astype(bool),
        "Negative quantity": negative_qty,
        "Negative quantity, not cancelled": negative_qty & ~cancelled,
        "Cancelled, quantity not negative": cancelled & ~negative_qty,
        "Zero quantity": df["Quantity"] == 0,
        "Zero unit price": df["UnitPrice"] == 0,
        "Negative unit price": df["UnitPrice"] < 0,
        "Non-standard stock code": ~code.str.fullmatch(PRODUCT_CODE_PATTERN).astype(bool),
    }


def issue_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Row count and percentage for each flag."""
    rows = [
        {"issue": name, "rows": int(mask.sum()), "pct": round(float(mask.mean()) * 100, 3)}
        for name, mask in issue_flags(df).items()
    ]
    return pd.DataFrame(rows)


def non_standard_codes(df: pd.DataFrame) -> pd.DataFrame:
    """List unusual stock codes so that a person can classify each one."""
    subset = df[issue_flags(df)["Non-standard stock code"]]
    return (
        subset.groupby("StockCode", dropna=False)
        .agg(rows=("InvoiceNo", "size"), example_description=("Description", "first"),
             total_quantity=("Quantity", "sum"))
        .sort_values("rows", ascending=False)
        .reset_index()
    )


def consistency_checks(df: pd.DataFrame) -> pd.DataFrame:
    """Checks that decide how the database can be designed in Phase 5."""
    invoices = df.groupby("InvoiceNo")[["CustomerID", "InvoiceDate", "Country"]].nunique(dropna=False)
    checks = {
        "Invoices with more than one CustomerID": (invoices["CustomerID"] > 1).sum(),
        "Invoices with more than one timestamp": (invoices["InvoiceDate"] > 1).sum(),
        "Invoices with more than one country": (invoices["Country"] > 1).sum(),
        "Stock codes with several descriptions": (df.groupby("StockCode")["Description"].nunique() > 1).sum(),
        "Customers with several countries": (df.groupby("CustomerID")["Country"].nunique() > 1).sum(),
    }
    return pd.DataFrame({"check": list(checks), "count": [int(v) for v in checks.values()]})


def numeric_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Statistics including tail percentiles, which reveal extreme values."""
    stats = df[["Quantity", "UnitPrice"]].describe(percentiles=[0.01, 0.25, 0.5, 0.75, 0.99])
    return stats.round(2).rename_axis("statistic").reset_index()


def to_markdown(table: pd.DataFrame) -> str:
    """Small markdown table writer (avoids an extra dependency)."""
    header = "| " + " | ".join(map(str, table.columns)) + " |"
    divider = "|" + "---|" * len(table.columns)
    body = [
        "| " + " | ".join(str(v).replace("|", "/") for v in row) + " |"
        for row in table.itertuples(index=False, name=None)
    ]
    return "\n".join([header, divider, *body])


def build_report(df: pd.DataFrame, output_dir: Path = REPORTS_DIR) -> Path:
    """Write the markdown report and the stock code review list."""
    output_dir.mkdir(parents=True, exist_ok=True)
    codes = non_standard_codes(df)
    codes.to_csv(output_dir / "non_standard_stock_codes.csv", index=False)

    match = "matches" if len(df) == EXPECTED_ROWS else "DOES NOT match"
    sections = [
        "# Data Quality Report (raw data)",
        f"Rows: {len(df):,} ({match} the expected {EXPECTED_ROWS:,}). Columns: {df.shape[1]}.",
        f"Date range: {df['InvoiceDate'].min()} to {df['InvoiceDate'].max()}.",
        "## Columns", to_markdown(column_profile(df)),
        "## Potential issues (flags overlap, so do not add them up)", to_markdown(issue_summary(df)),
        "## Consistency checks", to_markdown(consistency_checks(df)),
        "## Numeric summary", to_markdown(numeric_summary(df)),
        "## Non-standard stock codes (top 30)", to_markdown(codes.head(30)),
    ]
    report_path = output_dir / "data_quality_report.md"
    report_path.write_text("\n\n".join(sections) + "\n", encoding="utf-8")
    return report_path


def main() -> None:
    path = build_report(load_raw_data())
    print(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
