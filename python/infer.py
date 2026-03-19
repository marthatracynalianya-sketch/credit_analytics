"""
Inference evidence: predicted approval probability per loan + metadata.
Writes results to SQL Server table: dbo.LoanApprovalPredictions
"""

import os
import sys
import pandas as pd
import numpy as np

from sqlalchemy import create_engine
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


def load_inference_data():
    sql = """
    SELECT
        f.LoanKey,
        f.LoanID,
        f.LoanStatus,
        f.LoanAmount,
        f.InterestRate,
        f.RepaymentPeriodMonths,
        f.ApprovedFlag,

        lt.LoanType,
        m.EmploymentStatus,
        m.Gender,
        m.DepositAmount,
        m.Age
    FROM fact.Loans f
    JOIN dim.Member m
      ON m.MemberKey = f.MemberKey AND m.IsCurrent = 1
    JOIN dim.LoanType lt
      ON lt.LoanTypeKey = f.LoanTypeKey;
    """
    engine = create_engine(config.SQL_ALCHEMY_URL)
    try:
        # pandas prefers SQLAlchemy connectables (engine/connection) for read_sql
        df = pd.read_sql(sql, engine)
        return df
    finally:
        engine.dispose()


def make_features(df: pd.DataFrame):
    # One-hot encode categoricals (same pattern as train.py)
    df = df.copy()
    df["EmploymentStatus"] = pd.Categorical(df["EmploymentStatus"])
    df["Gender"] = pd.Categorical(df["Gender"])

    df_dum = pd.get_dummies(df, columns=["EmploymentStatus", "Gender"], drop_first=True)

    y = df_dum["ApprovedFlag"].astype(int)
    X = df_dum.drop(columns=["ApprovedFlag", "LoanKey", "LoanID", "LoanStatus", "LoanType"])
    return X, y


def main():
    df = load_inference_data()
    X, y = make_features(df)

    pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=1000, random_state=42))
    ])

    # For small data, fitting on full dataset is acceptable for evidence generation.
    pipe.fit(X, y)

    proba_approved = pipe.predict_proba(X)[:, 1]
    predicted_approved = (proba_approved >= 0.5).astype(int)

    out = df[["LoanKey", "LoanID", "LoanStatus", "LoanAmount", "InterestRate", "RepaymentPeriodMonths",
              "LoanType", "EmploymentStatus", "Gender", "DepositAmount", "Age"]].copy()
    out["approval_probability"] = proba_approved
    out["predicted_approved"] = predicted_approved

    # Write to SQL Server (dbo schema)
    engine = create_engine(config.SQL_ALCHEMY_URL)
    out.to_sql("LoanApprovalPredictions", engine, schema="dbo", if_exists="replace", index=False)
    engine.dispose()

    print("Inference OK: wrote dbo.LoanApprovalPredictions")


if __name__ == "__main__":
    main()