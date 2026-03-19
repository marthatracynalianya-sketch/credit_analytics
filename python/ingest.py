"""
Ingest: Load CSV data into SQL Server staging (OLTP).
Reads from config paths, writes to stg.Loans and stg.Customers.
"""
import sys
import os
import pandas as pd

# Project root for config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def parse_date_loans(ser):
    """Parse DD/MM/YYYY or D/M/YYYY."""
    return pd.to_datetime(ser, format="mixed", dayfirst=True)

def parse_date_customers(ser):
    """Parse DD/MM/YYYY or D/M/YYYY."""
    return pd.to_datetime(ser, format="mixed", dayfirst=True)

def load_loans():
    df = pd.read_csv(config.LOANS_CSV)
    df["DateRequested"] = parse_date_loans(df["DateRequested"])
    df["LoanAmount"] = pd.to_numeric(df["LoanAmount"], errors="coerce").astype("float64")
    df["InterestRate"] = pd.to_numeric(df["InterestRate"], errors="coerce").astype("float64")
    df["RepaymentPeriodMonths"] = (
        pd.to_numeric(df["RepaymentPeriodMonths"], errors="coerce").astype("int64")
    )
    return df

def load_customers():
    df = pd.read_csv(config.CUSTOMERS_CSV)
    df["DateOfDeposit"] = parse_date_customers(df["DateOfDeposit"])
    df["DepositAmount"] = pd.to_numeric(df["DepositAmount"], errors="coerce").astype("float64")
    df["Age"] = pd.to_numeric(df["Age"], errors="coerce").astype("int64")
    return df

def ingest_to_sql():
    from sqlalchemy import create_engine
    engine = create_engine(config.SQL_ALCHEMY_URL)
    loans = load_loans()
    customers = load_customers()
    loans["DateRequested"] = loans["DateRequested"].dt.date
    customers["DateOfDeposit"] = customers["DateOfDeposit"].dt.date
    loans.to_sql("Loans", engine, schema="stg", if_exists="replace", index=False, method="multi")
    customers.to_sql("Customers", engine, schema="stg", if_exists="replace", index=False, method="multi")
    engine.dispose()
    print("Ingest OK: stg.Loans, stg.Customers")
    return loans, customers

if __name__ == "__main__":
    ingest_to_sql()
