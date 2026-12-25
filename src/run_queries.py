"""Run every query in sql/queries.sql and check revenue against the Python result."""
import json
import re

import pandas as pd
from sqlalchemy import text

from src.config import PROJECT_ROOT, REPORTS_DIR
from src.load_mysql import get_engine


def main() -> None:
    script = (PROJECT_ROOT / "sql" / "queries.sql").read_text()
    blocks = re.findall(r"-- (Q\d+): (.+?)\n(.+?);\n", script, flags=re.S)
    output = ["# SQL results (first 8 rows of each)"]
    engine = get_engine()
    with engine.connect() as connection:
        results = {}
        for number, title, sql in blocks:
            # exec_driver_sql + doubled % keeps DATE_FORMAT patterns intact.
            cursor = connection.exec_driver_sql(sql.replace("%", "%%"))
            frame = pd.DataFrame(cursor.fetchall(), columns=list(cursor.keys()))
            results[number] = frame
            output.append(f"## {number}: {title} ({len(frame)} rows)\n```\n"
                          f"{frame.head(8).to_string(index=False)}\n```")
    (REPORTS_DIR / "sql_results.md").write_text("\n\n".join(output))
    metrics = json.loads((REPORTS_DIR / "metrics.json").read_text())
    for column, key in [("gross", "gross_revenue"), ("returns_value", "returns_value"), ("net", "net_revenue")]:
        difference = abs(float(results["Q1"][column].iloc[0]) - metrics[key])
        print(f"{key}: SQL vs Python difference = {difference:.2f}")
    print("repeat %:", results["Q19"].iloc[0, 0], "| python:", metrics["repeat_customer_pct"])
    print("orders:", results["Q2"].iloc[0, 0], "| python:", metrics["orders"])
    print(f"{len(blocks)} queries ran")


if __name__ == "__main__":
    main()
