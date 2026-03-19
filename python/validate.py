"""
Data validation (Pandera): schema and business rules on staging data.
Ensures data quality before transform and model training.
"""
import sys
import os
import pandas as pd
import pandera.pandas as pa
from pandera import Column, Check

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

# --- Schemas ---
SchemaLoans = pa.DataFrameSchema({
    "LoanID": Column(str, nullable=False),
    "MemNo": Column(str, nullable=False),
    "LoanAmount": Column(float, Check.greater_than(0), nullable=False),
    "LoanStatus": Column(str, pa.Check.isin(["Approved", "Pending", "Rejected"])),
    "LoanType": Column(str, nullable=False),
    "DateRequested": Column("datetime64[ns]", nullable=False),
    "InterestRate": Column(float, Check.greater_than_or_equal_to(0), nullable=False),
    "RepaymentPeriodMonths": Column("Int64", Check.greater_than(0), nullable=False),
})

SchemaCustomers = pa.DataFrameSchema({
    "MemberID": Column("Int64", nullable=False),
    "FirstName": Column(str, nullable=False),
    "LastName": Column(str, nullable=False),
    "EmploymentStatus": Column(str, nullable=False),
    "Occupation": Column(str, nullable=False),
    "MemNo": Column(str, nullable=False),
    "DepositAmount": Column(float, Check.greater_than_or_equal_to(0), nullable=False),
    "DateOfDeposit": Column("datetime64[ns]", nullable=False),
    "Gender": Column(str, pa.Check.isin(["Male", "Female"])),
    "Age": Column("Int64", Check.greater_than_or_equal_to(18), nullable=False),
})

def validate_loans(df: pd.DataFrame) -> None:
    SchemaLoans.validate(df)
    print("Loans: validation OK")

def validate_customers(df: pd.DataFrame) -> None:
    SchemaCustomers.validate(df)
    print("Customers: validation OK")

def validate_referential(loans: pd.DataFrame, customers: pd.DataFrame) -> None:
    """Every MemNo in Loans must exist in Customers."""
    cust_mem = set(customers["MemNo"].astype(str))
    loan_mem = set(loans["MemNo"].astype(str))
    missing = loan_mem - cust_mem
    if missing:
        raise ValueError(f"Loans reference MemNo not in Customers: {missing}")
    print("Referential integrity: OK")

def run_validation():
    loans = pd.read_csv(config.LOANS_CSV)
    customers = pd.read_csv(config.CUSTOMERS_CSV)
    loans["DateRequested"] = pd.to_datetime(loans["DateRequested"], format="mixed", dayfirst=True)
    # Pandera schema uses float64, so we cast explicitly to avoid int64 mismatch.
    loans["LoanAmount"] = pd.to_numeric(loans["LoanAmount"], errors="coerce").astype("float64")
    loans["InterestRate"] = pd.to_numeric(loans["InterestRate"], errors="coerce").astype("float64")
    loans["RepaymentPeriodMonths"] = pd.to_numeric(loans["RepaymentPeriodMonths"], errors="coerce").astype("Int64")
    customers["DateOfDeposit"] = pd.to_datetime(customers["DateOfDeposit"], format="mixed", dayfirst=True)
    customers["DepositAmount"] = pd.to_numeric(customers["DepositAmount"], errors="coerce").astype("float64")
    customers["Age"] = pd.to_numeric(customers["Age"], errors="coerce").astype("Int64")
    validate_loans(loans)
    validate_customers(customers)
    validate_referential(loans, customers)
    print("All validations passed.")

if __name__ == "__main__":
    run_validation()
