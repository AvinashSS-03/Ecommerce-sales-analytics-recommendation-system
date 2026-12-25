"""Phase 3: row-level features. None of them uses future rows, so they cannot leak."""
import pandas as pd


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add value, calendar and status columns."""
    out = df.copy()
    date = out["InvoiceDate"].dt
    out["TransactionValue"] = (out["Quantity"] * out["UnitPrice"]).round(2)
    out["Year"] = date.year
    out["Month"] = date.month
    out["MonthName"] = date.month_name()
    out["Quarter"] = date.quarter
    out["Day"] = date.day
    out["DayOfWeek"] = date.day_name()
    out["Hour"] = date.hour
    out["IsWeekend"] = date.day_of_week >= 5
    out["CustomerStatus"] = out["CustomerID"].notna().map(
        {True: "Identified", False: "Unidentified"})
    # After cleaning, a negative quantity is a return or cancellation.
    out["TransactionType"] = (out["Quantity"] > 0).map({True: "Sale", False: "Return"})
    return out


def revenue_summary(df: pd.DataFrame) -> dict[str, float]:
    """Single definition of revenue, used everywhere."""
    value = df["TransactionValue"]
    gross = float(value[value > 0].sum())
    returns = float(-value[value < 0].sum())
    return {"gross_revenue": round(gross, 2), "returns_value": round(returns, 2),
            "net_revenue": round(gross - returns, 2)}
