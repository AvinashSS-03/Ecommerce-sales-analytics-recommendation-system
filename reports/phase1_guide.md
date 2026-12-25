# Phase 1 guide: data understanding

## Objective and business relevance
Find out what the data can and cannot tell us. A revenue figure that counts postage,
bad-debt adjustments or duplicate lines wrongly will mislead every later decision.

## Concepts
Grain (one row is one product line on an invoice, not one order), missing values,
exact duplicates, nullable data types, boolean masks, percentiles.

## Columns
| Column | Meaning | Business use | What to check |
|---|---|---|---|
| InvoiceNo | Transaction number; C prefix marks a cancellation | Orders, frequency, baskets | C and other prefixes |
| StockCode | Item code | Product analysis, recommendations | Postage, fees, manual entries |
| Description | Item name | Readable output | Blanks, notes such as "damaged", several names per code |
| Quantity | Units on the line | Volume, revenue | Negative and extreme values |
| InvoiceDate | Date and time | Trends, recency, time split | Range, partial months |
| UnitPrice | Price per unit in GBP | Revenue | Zero and negative values |
| CustomerID | Customer identifier | RFM, segments, personalisation | Blanks |
| Country | Customer's country | Market analysis | Unspecified values, dominance of one market |

## Code walkthrough

### data_loader.py
- `path.exists()`: fail early with a message that says how to fix the problem.
- cache check: Excel parsing is slow, so later runs read a pickle. The modification
  time check stops a stale cache being used. Only open pickles you created yourself.
- `dtype={c: object ...}`: codes are labels, not numbers. Guessing types would mix them.
- `astype("string")`: keeps blanks as `<NA>`.
- `astype("Int64")`: capital I. It allows missing values; plain int64 does not,
  and floats would show IDs as 17850.0.

### data_quality.py
- `issue_flags`: each problem is a True/False column, so flags can be counted and combined.
- `duplicated(keep="first")`: counts surplus copies only. A repeat may be a real second
  scan of the same item, so Phase 2 must justify removing it.
- `str.fullmatch`: the whole code must fit the pattern. Misses are reviewed by hand,
  because some may be real products.
- `consistency_checks`: if one invoice has two timestamps, InvoiceDate in the Orders
  table needs a rule. Better to learn that now than during loading.
- `describe(percentiles=...)`: the 1st and 99th percentiles against min and max show
  how extreme the tails are.

## Validation checklist
- [ ] `pytest -q` passes
- [ ] Row and column counts compared with 541,909 and 8
- [ ] Date range noted, including whether the last month is complete
- [ ] Every non-standard stock code with many rows classified
- [ ] Largest positive and negative quantities inspected
- [ ] No rows removed yet

## Common errors
| Error | Fix |
|---|---|
| `ModuleNotFoundError: src` | Run from the project root with `python -m src.data_quality` |
| `FileNotFoundError` | Put the file in `data/raw/` with the exact name |
| `ModuleNotFoundError: openpyxl` | `pip install -r requirements.txt` inside the virtual environment |
| `MemoryError` or very slow load | Close other programs; the first load is the slow one |
| `PermissionError` on Windows | Close the workbook in Excel |

## Interview questions
1. **What is the grain of this data?** One row per product line on an invoice. Order
   counts need distinct InvoiceNo, not row counts.
2. **Why not drop rows without CustomerID?** They are still sales. They are unusable for
   customer-level analysis only.
3. **Why is StockCode text?** It is an identifier and can contain letters.
4. **Is every duplicate an error?** No. Without a line ID we cannot tell, so we state
   an assumption and measure its revenue effect.
5. **Is a negative quantity always a return?** No. It may be a cancellation or a stock
   write-off. Check the invoice prefix, price and description.
6. **Why profile before cleaning?** To base rules on evidence and have a "before"
   baseline to compare against.
