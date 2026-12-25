"""Run every offline step in order. MySQL steps are optional (--with-db)."""
import subprocess
import sys

STEPS = ["data_quality", "preprocessing", "eda", "rfm", "segmentation", "recommender", "export_powerbi"]
if "--with-db" in sys.argv:
    STEPS += ["load_mysql", "run_queries"]

for step in STEPS:
    print(f"\n=== {step} ===", flush=True)
    subprocess.run([sys.executable, "-m", f"src.{step}"], check=True)
