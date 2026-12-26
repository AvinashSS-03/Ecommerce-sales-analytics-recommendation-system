"""Cleaning, revenue, RFM, clustering, recommender and leakage tests."""
import numpy as np
import pandas as pd
import pytest

from src.features import add_features, revenue_summary
from src.preprocessing import clean, split_datasets
from src.recommender import ItemRecommender, ranking_metrics, time_split
from src.rfm import compute_rfm
from src.segmentation import make_pipeline


def raw_frame() -> pd.DataFrame:
    rows = [
        ["1", "10001", "CUP", 2, "2011-01-01", 5.0, 1, "UK"],
        ["1", "10001", "CUP", 2, "2011-01-01", 5.0, 1, "UK"],     # duplicate
        ["2", "10002", "PLATE", 1, "2011-02-01", 20.0, 1, "UK"],
        ["C3", "10001", "CUP", -1, "2011-03-01", 5.0, 1, "UK"],   # return
        ["4", "10001", "CUP", 3, "2011-04-01", 5.0, None, "UK"],  # no customer
        ["5", "POST", "POSTAGE", 1, "2011-04-01", 9.0, 2, "UK"],  # not a product
        ["6", "10002", None, 1, "2011-04-01", 0.0, 2, "UK"],      # zero price
    ]
    frame = pd.DataFrame(rows, columns=["InvoiceNo", "StockCode", "Description", "Quantity",
                                        "InvoiceDate", "UnitPrice", "CustomerID", "Country"])
    frame["InvoiceDate"] = pd.to_datetime(frame["InvoiceDate"])
    frame["CustomerID"] = frame["CustomerID"].astype("Int64")
    return frame


@pytest.fixture
def cleaned():
    return add_features(clean(raw_frame())[0])


def test_cleaning_and_missing_customers(cleaned):
    data = split_datasets(cleaned)
    assert len(cleaned) == 4
    assert cleaned["CustomerID"].isna().sum() == 1
    assert len(data["sales"]) == 3 and len(data["returns"]) == 1
    assert data["interactions"]["CustomerID"].notna().all()


def test_revenue(cleaned):
    assert revenue_summary(cleaned) == {"gross_revenue": 45.0, "returns_value": 5.0, "net_revenue": 40.0}


def test_rfm(cleaned):
    row = compute_rfm(cleaned, pd.Timestamp("2011-04-02")).loc[1]
    assert (row["Recency"], row["Frequency"], row["Monetary"]) == (60, 2, 25.0)


def test_rfm_ignores_future_rows(cleaned):
    row = compute_rfm(cleaned, pd.Timestamp("2011-01-15")).loc[1]
    assert (row["Frequency"], row["Monetary"]) == (1, 10.0)


def test_segmentation_pipeline():
    rng = np.random.default_rng(0)
    x = pd.DataFrame(rng.integers(1, 100, (80, 3)), columns=["Recency", "Frequency", "Monetary"])
    assert len(set(make_pipeline(4).fit(x).predict(x))) == 4


@pytest.fixture
def model():
    data = pd.DataFrame({"CustomerID": [1, 1, 2, 2, 3], "StockCode": ["A", "B", "A", "B", "A"]})
    return ItemRecommender().fit(data)


def test_recommendations(model):
    assert model.similar_products("A") == ["B"]
    assert model.recommend(3, 1) == ["B"]
    assert "A" not in model.recommend(3)


def test_cold_start_and_invalid_product(model):
    assert model.recommend(999, 2) == ["A", "B"]
    with pytest.raises(KeyError):
        model.similar_products("ZZZ")


def test_time_split_has_no_leakage():
    data = pd.DataFrame({"InvoiceDate": pd.to_datetime(["2011-09-08", "2011-09-09", "2011-10-01"])})
    train, test = time_split(data)
    assert train["InvoiceDate"].max() < test["InvoiceDate"].min()
    assert (len(train), len(test)) == (1, 2)


def test_ranking_metrics():
    result = ranking_metrics(["x", "y"], {"y"}, k=2)
    assert result["precision"] == 0.5 and result["recall"] == 1.0
    assert result["ndcg"] == pytest.approx(1 / np.log2(3))


def test_invalid_ranking_inputs():
    with pytest.raises(ValueError):
        ranking_metrics(["x"], set())
    with pytest.raises(ValueError):
        ranking_metrics(["x"], {"x"}, k=0)


def test_recommender_rejects_empty_interactions():
    with pytest.raises(ValueError):
        ItemRecommender().fit(pd.DataFrame(columns=["CustomerID", "StockCode"]))


def test_database_reset_requires_opt_in():
    from src.load_mysql import check_existing_tables

    with pytest.raises(RuntimeError, match="--reset"):
        check_existing_tables({"orders", "unrelated_table"}, reset=False)
    check_existing_tables({"unrelated_table"}, reset=False)
    check_existing_tables({"orders"}, reset=True)
