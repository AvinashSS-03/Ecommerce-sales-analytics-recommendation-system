"""Load the raw Online Retail workbook with stable data types."""
from pathlib import Path

import pandas as pd

from src.config import CACHE_PATH, EXPECTED_COLUMNS, RAW_DATA_PATH

TEXT_COLUMNS = ["InvoiceNo", "StockCode", "Description", "Country"]


def load_raw_data(path: Path = RAW_DATA_PATH, cache_path: Path | None = CACHE_PATH) -> pd.DataFrame:
    """Read the workbook, using a compressed cache on later runs.

    No rows are removed or repaired here: the data quality assessment needs the original records.
    """
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}. See README.md, section 'Dataset'.")

    # Use the cache only if it is newer than the source file.
    if cache_path and cache_path.exists() and cache_path.stat().st_mtime > path.stat().st_mtime:
        return pd.read_pickle(cache_path)

    # object dtype stops pandas guessing that invoice and stock codes are numbers.
    df = pd.read_excel(path, engine="openpyxl", dtype={c: object for c in TEXT_COLUMNS})

    missing = set(EXPECTED_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    for column in TEXT_COLUMNS:
        # "string" keeps missing values as <NA> instead of the text "nan".
        df[column] = df[column].astype("string")

    # Nullable integer: IDs stay whole numbers and blanks stay blank.
    df["CustomerID"] = pd.to_numeric(df["CustomerID"]).astype("Int64")
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

    if cache_path:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_pickle(cache_path)
    return df
