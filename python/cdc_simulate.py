"""
CDC (Change Data Capture) simulation: compare two extracts and apply deltas.
Demonstrates CDC pattern without SQL Server CDC: load "previous" and "current"
snapshots, compute inserts/updates, apply to staging and SCD2 dimension.
For this project we have one snapshot; a second can be generated (e.g. copy
customers with small changes) to simulate CDC.
"""
import sys
import os
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def load_current_customers():
    return pd.read_csv(config.CUSTOMERS_CSV)

def diff_customers(prev: pd.DataFrame, curr: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Returns (inserted_rows, updated_rows) by MemNo.
    Inserted: in curr not in prev. Updated: in both but row changed.
    """
    prev = prev.set_index("MemNo")
    curr = curr.set_index("MemNo")
    inserted = curr.loc[curr.index.difference(prev.index)] if len(prev) else curr
    common = curr.index.intersection(prev.index)
    updated = curr.loc[common][curr.loc[common].ne(prev.loc[common]).any(axis=1)]
    return inserted.reset_index(), updated.reset_index()

def apply_cdc_to_staging(inserted: pd.DataFrame, updated: pd.DataFrame):
    """
    Apply CDC result to stg.Customers: insert new, update existing.
    Requires DB connection; for demo we only compute and print.
    """
    print("CDC simulation:")
    print("  Inserts:", len(inserted), "rows")
    print("  Updates:", len(updated), "rows")
    # In full implementation: DELETE/INSERT or MERGE into stg.Customers,
    # then refresh SCD2 (close current row, insert new row for updated members).
    return len(inserted), len(updated)

if __name__ == "__main__":
    curr = load_current_customers()
    # Simulate "previous" = current with one row dropped (simulate new member)
    prev = curr.iloc[:-1].copy()
    inserted, updated = diff_customers(prev, curr)
    apply_cdc_to_staging(inserted, updated)
