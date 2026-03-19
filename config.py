"""
Credit Analytics - configuration.
SQL Server: ERICOH\\SQLEXPRESS, Windows Authentication.
"""
import os
from urllib.parse import quote_plus

# Project paths
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
DATASETS_DIR = os.path.join(PROJECT_ROOT, "datasets")
SQL_DIR = os.path.join(PROJECT_ROOT, "sql")
PYTHON_DIR = os.path.join(PROJECT_ROOT, "python")

# Data files
LOANS_CSV = os.path.join(DATASETS_DIR, "Loans.csv")
CUSTOMERS_CSV = os.path.join(DATASETS_DIR, "customers.csv")

# SQL Server (Windows Authentication)
SQL_SERVER = "ERICOH\\SQLEXPRESS"
SQL_DATABASE = "CreditAnalytics"
SQL_DRIVER = "ODBC Driver 17 for SQL Server"
# Connection string for pyodbc (Trusted_Connection=yes for Windows Auth)
SQL_CONNECTION_STRING = (
    f"DRIVER={{{SQL_DRIVER}}};"
    f"SERVER={SQL_SERVER};"
    f"DATABASE={SQL_DATABASE};"
    "Trusted_Connection=yes;"
)

# SQLAlchemy URL for pandas.to_sql using a working pyodbc connection string.
# Using odbc_connect avoids URL-encoding issues with the instance name.
SQL_ALCHEMY_URL = (
    "mssql+pyodbc:///?odbc_connect="
    + quote_plus(SQL_CONNECTION_STRING)
)

# MLflow
MLFLOW_TRACKING_URI = os.path.join(PROJECT_ROOT, "mlruns")
MLFLOW_EXPERIMENT_NAME = "credit_approval"
