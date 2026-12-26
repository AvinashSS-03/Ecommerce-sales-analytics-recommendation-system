"""Project-wide paths and constants. All paths are relative to the project root."""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "Online Retail.xlsx"
CACHE_PATH = PROJECT_ROOT / "data" / "processed" / "raw_cache.pkl.gz"
REPORTS_DIR = PROJECT_ROOT / "reports"

EXPECTED_COLUMNS = [
    "InvoiceNo", "StockCode", "Description", "Quantity",
    "InvoiceDate", "UnitPrice", "CustomerID", "Country",
]
EXPECTED_ROWS = 541_909

# Usual product codes: 5 digits plus optional letters, e.g. 85123A.
# Codes that do not match are *candidates* for review, not automatic removals.
PRODUCT_CODE_PATTERN = r"\d{5}[A-Za-z]*"

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
MODELS_DIR = PROJECT_ROOT / "models"
FIGURES_DIR = REPORTS_DIR / "figures"
RANDOM_STATE = 42
# Non-standard codes that are real merchandise (reviewed during the data quality assessment).
KEEP_CODE_PREFIXES = ("DCGS", "PADS")
