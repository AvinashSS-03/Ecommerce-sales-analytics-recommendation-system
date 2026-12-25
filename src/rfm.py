"""Phase 6: Recency, Frequency, Monetary per customer."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.config import FIGURES_DIR, PROCESSED_DIR


def compute_rfm(df: pd.DataFrame, reference_date: pd.Timestamp | None = None) -> pd.DataFrame:
    """Recency: days since last purchase. Frequency: purchase invoices.
    Monetary: purchases minus returns. Rows on/after reference_date are ignored."""
    if reference_date is None:
        reference_date = df["InvoiceDate"].max().normalize() + pd.Timedelta(days=1)
    past = df[(df["InvoiceDate"] < reference_date) & df["CustomerID"].notna()]
    sales = past[past["TransactionValue"] > 0]
    rfm = sales.groupby("CustomerID").agg(last=("InvoiceDate", "max"),
                                          Frequency=("InvoiceNo", "nunique"))
    rfm["Recency"] = (reference_date - rfm.pop("last").dt.normalize()).dt.days
    rfm["Monetary"] = past.groupby("CustomerID")["TransactionValue"].sum().round(2)
    # Fully refunded customers have no spending to segment.
    return rfm.loc[rfm["Monetary"] > 0, ["Recency", "Frequency", "Monetary"]]


def main() -> None:
    rfm = compute_rfm(pd.read_pickle(PROCESSED_DIR / "transactions.pkl.gz"))
    rfm.to_csv(PROCESSED_DIR / "rfm.csv")
    fig, axes = plt.subplots(2, 3, figsize=(14, 7))
    for i, column in enumerate(rfm.columns):
        axes[0, i].hist(rfm[column], bins=50)
        axes[0, i].set_title(column)
        axes[1, i].hist(rfm[column].clip(lower=0.01).apply("log10"), bins=50)
        axes[1, i].set_title(f"log10 {column}")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "rfm_distributions.png", dpi=100)
    print(rfm.describe().round(1))


if __name__ == "__main__":
    main()
