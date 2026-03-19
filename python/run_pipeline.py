"""
Run full pipeline: validate -> ingest -> transform -> train.
Run SQL 01, 02, 03 once in SSMS before first run.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def main():
    print("1. Validate...")
    from validate import run_validation
    run_validation()

    print("2. Ingest...")
    from ingest import ingest_to_sql
    ingest_to_sql()

    print("3. Transform...")
    from transform import transform
    transform()

    print("4. Train...")
    from train import train_and_log
    train_and_log()

    print("Pipeline complete.")

if __name__ == "__main__":
    main()
