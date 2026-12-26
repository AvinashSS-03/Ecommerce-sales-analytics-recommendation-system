"""Run the local analytics pipeline with optional database loading."""
import argparse
import subprocess
import sys

STEPS = ["data_quality", "preprocessing", "eda", "rfm", "segmentation", "recommender", "export_powerbi"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--with-db", action="store_true", help="Load MySQL and execute SQL reports.")
    parser.add_argument("--reset-db", action="store_true", help="Explicitly rebuild existing project tables.")
    args = parser.parse_args()
    if args.reset_db and not args.with_db:
        parser.error("--reset-db requires --with-db")

    steps = STEPS + (["load_mysql", "run_queries"] if args.with_db else [])
    for step in steps:
        print(f"\n=== {step} ===", flush=True)
        options = ["--reset"] if step == "load_mysql" and args.reset_db else []
        subprocess.run([sys.executable, "-m", f"src.{step}", *options], check=True)


if __name__ == "__main__":
    main()
