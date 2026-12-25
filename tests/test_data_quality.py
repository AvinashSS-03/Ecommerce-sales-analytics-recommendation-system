"""Tests use a small hand-made sample, so every expected count is known."""
import pandas as pd
import pytest

from src.data_loader import load_raw_data
from src.data_quality import build_report, consistency_checks, issue_summary


@pytest.fixture
def sample_path(tmp_path):
    rows = [
        [536365, "85123A", "HOLDER", 6, "2010-12-01 08:26", 2.55, 17850, "United Kingdom"],
        [536365, "85123A", "HOLDER", 6, "2010-12-01 08:26", 2.55, 17850, "United Kingdom"],
        ["C536379", "D", "Discount", -1, "2010-12-01 09:41", 27.5, 14527, "United Kingdom"],
        [536414, 22139, None, 56, "2010-12-01 11:52", 0.0, None, "United Kingdom"],
        ["A563185", "B", "Adjust bad debt", 1, "2011-08-12 14:50", -11062.06, None, "United Kingdom"],
        [536589, "21777", "damaged", -10, "2010-12-01 16:50", 0.0, None, "United Kingdom"],
    ]
    columns = ["InvoiceNo", "StockCode", "Description", "Quantity",
               "InvoiceDate", "UnitPrice", "CustomerID", "Country"]
    frame = pd.DataFrame(rows, columns=columns)
    frame["InvoiceDate"] = pd.to_datetime(frame["InvoiceDate"])
    path = tmp_path / "sample.xlsx"
    frame.to_excel(path, index=False)
    return path


def test_loader_keeps_rows_and_types(sample_path):
    df = load_raw_data(sample_path, cache_path=None)
    assert len(df) == 6
    assert str(df["CustomerID"].dtype) == "Int64"
    assert df["StockCode"].iloc[3] == "22139"
    assert pd.isna(df["Description"].iloc[3])


def test_issue_counts(sample_path):
    summary = issue_summary(load_raw_data(sample_path, cache_path=None)).set_index("issue")["rows"]
    assert summary["Missing CustomerID"] == 3
    assert summary["Exact duplicate (extra copies)"] == 1
    assert summary["Cancelled invoice (C prefix)"] == 1
    assert summary["Negative quantity, not cancelled"] == 1
    assert summary["Zero unit price"] == 2
    assert summary["Negative unit price"] == 1
    assert summary["Non-standard stock code"] == 2


def test_report_is_written(sample_path, tmp_path):
    df = load_raw_data(sample_path, cache_path=None)
    report = build_report(df, tmp_path / "reports")
    assert "DOES NOT match" in report.read_text(encoding="utf-8")
    assert consistency_checks(df)["count"].iloc[0] == 0


def test_missing_file_gives_clear_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_raw_data(tmp_path / "nope.xlsx")
