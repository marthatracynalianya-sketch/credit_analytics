"""
Train: Logistic regression for loan approval (Approved vs not).
- Feature engineering from member + loan
- Standardization (matrix transformation), logistic regression (optimization / MLE)
- MLflow tracking, optional SHAP
"""
import sys
import os
import pandas as pd
import numpy as np
from sklearn.model_selection import cross_val_predict, cross_validate
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, roc_auc_score, classification_report
import pyodbc
import mlflow
import mlflow.sklearn

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

# MLflow
os.makedirs(config.MLFLOW_TRACKING_URI, exist_ok=True)
mlflow.set_tracking_uri("file:///" + config.MLFLOW_TRACKING_URI.replace("\\", "/"))
mlflow.set_experiment(config.MLFLOW_EXPERIMENT_NAME)

def load_training_data():
    conn = pyodbc.connect(config.SQL_CONNECTION_STRING)
    sql = """
    SELECT f.LoanAmount, f.InterestRate, f.RepaymentPeriodMonths, f.ApprovedFlag,
           m.DepositAmount, m.Age, m.EmploymentStatus, m.Gender
    FROM fact.Loans f
    JOIN dim.Member m ON m.MemberKey = f.MemberKey AND m.IsCurrent = 1
    """
    df = pd.read_sql(sql, conn)
    conn.close()
    # Encode categoricals
    df["EmploymentStatus"] = pd.Categorical(df["EmploymentStatus"])
    df["Gender"] = pd.Categorical(df["Gender"])
    df = pd.get_dummies(df, columns=["EmploymentStatus", "Gender"], drop_first=True)
    y = df["ApprovedFlag"].astype(int)
    X = df.drop(columns=["ApprovedFlag"])
    return X, y

def train_and_log():
    X, y = load_training_data()
    pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=1000, random_state=42))
    ])
    with mlflow.start_run(run_name="logistic_approval"):
        mlflow.log_param("model", "LogisticRegression")
        mlflow.log_param("features", list(X.columns))
        cv = cross_validate(pipe, X, y, cv=3, scoring=["accuracy", "roc_auc"], return_train_score=True)
        pipe.fit(X, y)
        pred = pipe.predict(X)
        acc = accuracy_score(y, pred)
        auc = roc_auc_score(y, pipe.predict_proba(X)[:, 1])
        mlflow.log_metric("accuracy", acc)
        mlflow.log_metric("roc_auc", auc)
        mlflow.log_metric("cv_accuracy_mean", float(cv["test_accuracy"].mean()))
        mlflow.log_metric("cv_roc_auc_mean", float(cv["test_roc_auc"].mean()))
        mlflow.sklearn.log_model(pipe, "model")
        print(classification_report(y, pred, target_names=["NotApproved", "Approved"]))
        print("CV accuracy:", cv["test_accuracy"].mean(), "CV AUC:", cv["test_roc_auc"].mean())
        print("MLflow run saved.")
    return pipe, X, y

if __name__ == "__main__":
    train_and_log()
