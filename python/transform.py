"""
Transform: Build OLAP star schema from staging.
Runs SQL scripts 04 and 05 (populate dimensions and fact) via pyodbc.
Assumes 01–03 have been run (database, staging, star DDL) and staging is loaded.
"""
import sys
import os
import pyodbc

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

SQL_DIR = config.SQL_DIR

def run_sql_file(conn, filename):
    path = os.path.join(SQL_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        sql = f.read()
    for batch in sql.split("GO"):
        batch = batch.strip()
        if batch:
            # SQL Server allows comments inside a batch; do not skip batches
            # just because they start with "--".
            conn.execute(batch)
    print(f"  Ran {filename}")

def transform():
    conn = pyodbc.connect(config.SQL_CONNECTION_STRING)
    run_sql_file(conn, "04_populate_dimensions.sql")
    run_sql_file(conn, "05_populate_fact.sql")
    conn.commit()
    conn.close()
    print("Transform OK: dimensions and fact populated.")

if __name__ == "__main__":
    transform()
