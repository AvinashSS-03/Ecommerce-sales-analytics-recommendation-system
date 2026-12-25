"""Phase 11: Streamlit app. Loads saved files and models; never retrains."""
import joblib
import pandas as pd
import streamlit as st

from src.config import MODELS_DIR, PROCESSED_DIR
from src.features import revenue_summary

st.set_page_config(page_title="E-Commerce Analytics", layout="wide")


@st.cache_data
def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    sales = pd.read_pickle(PROCESSED_DIR / "transactions.pkl.gz")[
        ["InvoiceNo", "Country", "InvoiceDate", "Description", "TransactionValue"]]
    segments = pd.read_csv(PROCESSED_DIR / "customer_segments.csv", index_col="CustomerID")
    return sales, segments


@st.cache_resource
def load_recommender() -> dict:
    # joblib files can run code: load only files you created.
    return joblib.load(MODELS_DIR / "recommender.joblib")


try:
    data, segments = load_data()
    bundle = load_recommender()
except FileNotFoundError as error:
    st.error(f"Missing file: {error.filename}. Run `python run_pipeline.py` first.")
    st.stop()

model, names = bundle["model"], bundle["names"]


def show_products(codes: list[str]) -> None:
    if not codes:
        st.info("No similar products found.")
        return
    st.dataframe(pd.DataFrame({"StockCode": codes, "Product": [names.get(c, c) for c in codes]}),
                 hide_index=True)


st.title("E-Commerce Sales Analytics")
sales_tab, segment_tab, customer_tab, product_tab = st.tabs(
    ["Sales", "Segments", "Customer", "Recommendations"])

with sales_tab:
    countries = st.multiselect("Country (empty = all)", sorted(data["Country"].unique()))
    first, last = data["InvoiceDate"].min().date(), data["InvoiceDate"].max().date()
    period = st.date_input("Period", (first, last), min_value=first, max_value=last)
    view = data[data["Country"].isin(countries)] if countries else data
    if len(period) == 2:
        view = view[view["InvoiceDate"].dt.date.between(*period)]
    if view.empty:
        st.warning("No transactions match these filters.")
    else:
        totals = revenue_summary(view)
        columns = st.columns(3)
        for column, (label, value) in zip(columns, totals.items()):
            column.metric(label.replace("_", " ").title(), f"£{value:,.0f}")
        monthly = view.groupby(view["InvoiceDate"].dt.to_period("M").astype(str))["TransactionValue"].sum()
        st.line_chart(monthly)
        st.subheader("Top products by net revenue")
        st.bar_chart(view.groupby("Description")["TransactionValue"].sum().nlargest(10))

with segment_tab:
    summary = segments.groupby("segment").agg(
        customers=("Recency", "size"), recency=("Recency", "mean"),
        frequency=("Frequency", "mean"), monetary=("Monetary", "mean"),
        revenue=("Monetary", "sum"))
    st.dataframe(summary.round(1))
    st.bar_chart(summary["revenue"])
    chosen = st.selectbox("List customers in segment", summary.index)
    st.dataframe(segments[segments["segment"] == chosen].drop(columns="cluster"))

with customer_tab:
    text = st.text_input("CustomerID", placeholder="for example 17850").strip()
    if text:
        if not text.isdecimal():
            st.error("CustomerID must contain digits only.")
        else:
            customer = int(text)
            if customer in segments.index:
                row = segments.loc[customer]
                st.write(f"**Segment:** {row['segment']}")
                a, b, c = st.columns(3)
                a.metric("Recency (days)", int(row["Recency"]))
                b.metric("Frequency", int(row["Frequency"]))
                c.metric("Net spend", f"£{row['Monetary']:,.2f}")
            else:
                st.info("No RFM profile for this ID.")
            if customer in model.users:
                st.subheader("Recommended products")
            else:
                st.subheader("New customer: popular products")
            show_products(model.recommend(customer))

with product_tab:
    options = sorted(model.items, key=lambda c: names.get(c, c))
    code = st.selectbox("Product", options, format_func=lambda c: f"{names.get(c, c)} ({c})")
    st.subheader("Similar products")
    show_products(model.similar_products(code))
    st.subheader("Popular products for new customers")
    show_products(model.popular_items())
