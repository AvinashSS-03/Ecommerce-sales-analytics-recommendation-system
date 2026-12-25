"""Phase 2: clean the data and create one dataset per analytical purpose."""
import json

import pandas as pd

from src.config import (KEEP_CODE_PREFIXES, PROCESSED_DIR, PRODUCT_CODE_PATTERN,
                        REPORTS_DIR)
from src.data_loader import load_raw_data
from src.features import add_features


def clean(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Return valid product lines (sales and returns) and a log of removed rows."""
    log = {"raw_rows": len(raw)}

    def keep(frame: pd.DataFrame, mask: pd.Series, reason: str) -> pd.DataFrame:
        log[f"removed_{reason}"] = int((~mask).sum())
        return frame[mask]

    # Assumption: identical rows are double loads. There is no line ID to prove it.
    df = keep(raw, ~raw.duplicated(), "exact_duplicates").copy()
    # 85123a and 85123A are the same item.
    df["StockCode"] = df["StockCode"].str.strip().str.upper()
    df["InvoiceNo"] = df["InvoiceNo"].str.strip().str.upper()
    # Zero price: no money changed hands. Negative price: bad-debt adjustment.
    df = keep(df, df["UnitPrice"] > 0, "non_positive_price")
    code = df["StockCode"]
    is_product = (code.str.fullmatch(PRODUCT_CODE_PATTERN).astype(bool)
                  | code.str.startswith(KEEP_CODE_PREFIXES).astype(bool))
    df = keep(df, is_product, "non_product_codes")
    df = df.copy()

    # One description per product: the most frequent one.
    names = (df.dropna(subset=["Description"])
               .groupby(["StockCode", "Description"]).size()
               .sort_values(ascending=False).reset_index()
               .drop_duplicates("StockCode").set_index("StockCode")["Description"])
    df["Description"] = df["StockCode"].map(names).fillna("UNKNOWN").str.strip()
    log["clean_rows"] = len(df)
    return df.reset_index(drop=True), log


def split_datasets(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Separate datasets. Rows without CustomerID stay in overall sales."""
    sales = df[df["TransactionType"] == "Sale"]
    returns = df[df["TransactionType"] == "Return"]
    identified = df[df["CustomerID"].notna()]
    interactions = (sales.dropna(subset=["CustomerID"])
                    [["CustomerID", "StockCode", "InvoiceDate"]])
    return {"transactions": df, "sales": sales, "returns": returns,
            "customers": identified, "interactions": interactions}


def main() -> None:
    cleaned, log = clean(load_raw_data())
    data = split_datasets(add_features(cleaned))
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    for name, frame in data.items():
        frame.to_pickle(PROCESSED_DIR / f"{name}.pkl.gz")
        log[f"dataset_{name}"] = len(frame)
    (REPORTS_DIR / "cleaning_log.json").write_text(json.dumps(log, indent=2))
    print(json.dumps(log, indent=2))


if __name__ == "__main__":
    main()
