"""Phase 4: business questions, charts and measured results."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import sparse

from src.config import FIGURES_DIR, PROCESSED_DIR, REPORTS_DIR
from src.features import revenue_summary


def save_chart(series: pd.Series, title: str, name: str, kind: str = "bar") -> None:
    fig, ax = plt.subplots(figsize=(10, 5))
    series.plot(kind=kind, ax=ax)
    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / f"{name}.png", dpi=100)
    plt.close(fig)


def product_pairs(sales: pd.DataFrame, min_share: float = 0.01, top: int = 50) -> pd.DataFrame:
    """Products bought on the same invoice, with support, confidence and lift."""
    pairs = sales[["InvoiceNo", "StockCode"]].drop_duplicates()
    rows, _ = pd.factorize(pairs["InvoiceNo"])
    cols, codes = pd.factorize(pairs["StockCode"])
    basket = sparse.csr_matrix((np.ones(len(pairs)), (rows, cols)))
    n = basket.shape[0]
    together = sparse.triu(basket.T @ basket, k=1).tocoo()
    count = np.asarray(basket.sum(axis=0)).ravel()
    out = pd.DataFrame({"a": codes[together.row], "b": codes[together.col],
                        "invoices": together.data.astype(int)})
    out = out[out["invoices"] >= min_share * n]
    a, b = codes.get_indexer(out["a"]), codes.get_indexer(out["b"])
    out["support"] = out["invoices"] / n
    out["confidence_a_to_b"] = out["invoices"] / count[a]
    out["lift"] = out["invoices"] * n / (count[a] * count[b])
    names = sales.drop_duplicates("StockCode").set_index("StockCode")["Description"]
    out["name_a"], out["name_b"] = out["a"].map(names), out["b"].map(names)
    return out.sort_values("lift", ascending=False).head(top)


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")
    df = pd.read_pickle(PROCESSED_DIR / "transactions.pkl.gz")
    sales = df[df["TransactionType"] == "Sale"]
    returns = df[df["TransactionType"] == "Return"]

    month = df["InvoiceDate"].dt.to_period("M").astype(str)
    monthly = df.groupby(month)["TransactionValue"].sum()
    quarterly = df.groupby(df["InvoiceDate"].dt.to_period("Q").astype(str))["TransactionValue"].sum()
    product = df.groupby("Description")["TransactionValue"].sum().nlargest(10)
    volume = df.groupby("Description")["Quantity"].sum().nlargest(10)
    country = df.groupby("Country")["TransactionValue"].sum().nlargest(10)
    by_day = sales.groupby("DayOfWeek")["TransactionValue"].sum()
    by_hour = sales.groupby("Hour")["TransactionValue"].sum()
    orders = sales.groupby("InvoiceNo")["TransactionValue"].sum()

    known = df.dropna(subset=["CustomerID"])
    spend = known.groupby("CustomerID")["TransactionValue"].sum()
    spend = spend[spend > 0].sort_values(ascending=False)
    frequency = sales.dropna(subset=["CustomerID"]).groupby("CustomerID")["InvoiceNo"].nunique()

    units = pd.DataFrame({"sold": sales.groupby("Description")["Quantity"].sum(),
                          "returned": -returns.groupby("Description")["Quantity"].sum()}).fillna(0)
    units = units[units["sold"] >= 500]  # avoid rates based on tiny volumes
    return_rate = (units["returned"] / units["sold"]).nlargest(10)

    save_chart(monthly, "Net product revenue by month (GBP)", "monthly_revenue", "line")
    save_chart(quarterly, "Net revenue by quarter (partial quarters at ends)", "quarterly_revenue")
    save_chart(product, "Top products by net revenue", "top_revenue_products", "barh")
    save_chart(volume, "Top products by net units", "top_volume_products", "barh")
    save_chart(country, "Top countries by net revenue", "countries", "barh")
    save_chart(by_day, "Gross revenue by weekday", "weekday")
    save_chart(by_hour, "Gross revenue by hour", "hour")
    save_chart(return_rate, "Highest unit return rates (500+ sold)", "return_rates", "barh")
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.histplot(spend, log_scale=True, ax=ax)
    ax.set_title("Net spend per customer (log scale)")
    fig.savefig(FIGURES_DIR / "customer_spend.png", dpi=100)
    plt.close(fig)

    pairs = product_pairs(sales)
    pairs.to_csv(REPORTS_DIR / "product_pairs.csv", index=False)

    top20 = int(np.ceil(len(spend) * 0.2))
    metrics = {
        **revenue_summary(df),
        "orders": int(sales["InvoiceNo"].nunique()),
        "identified_customers": int(frequency.size),
        "average_order_value": round(float(orders.mean()), 2),
        "median_order_value": round(float(orders.median()), 2),
        "repeat_customer_pct": round(float((frequency > 1).mean() * 100), 2),
        "top20pct_customer_revenue_share": round(float(spend.head(top20).sum() / spend.sum() * 100), 2),
        "unidentified_gross_share_pct": round(float(
            sales[sales["CustomerID"].isna()]["TransactionValue"].sum()
            / sales["TransactionValue"].sum() * 100), 2),
        "uk_net_share_pct": round(float(country.get("United Kingdom", 0) / df["TransactionValue"].sum() * 100), 2),
        "monthly_net": monthly.round(0).to_dict(),
        "weekday_gross": by_day.round(0).to_dict(),
        "hour_gross": by_hour.round(0).to_dict(),
        "top_revenue_products": product.round(0).to_dict(),
        "top_volume_products": volume.to_dict(),
        "top_countries": country.round(0).to_dict(),
        "top_return_rates": return_rate.round(3).to_dict(),
    }
    (REPORTS_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2))
    print(json.dumps(metrics, indent=1))
    print(pairs.head(8)[["name_a", "name_b", "invoices", "confidence_a_to_b", "lift"]].to_string())


if __name__ == "__main__":
    main()
