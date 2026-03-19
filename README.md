# Credit Analytics

This project shows a full credit analytics workflow using SQL Server and Python.
It starts from two CSV files (`Loans` and `customers`), builds a clean analytics model, and trains a simple loan approval model with tracked runs in MLflow.

## What this project answers

How do customer profile and savings behavior relate to loan approval?

The output is not only a trained model, but also practical SQL views and prediction tables that can be used for business review.

## Data used

- `datasets/Loans.csv`
- `datasets/customers.csv`
- Join key: `MemNo`

## Technical flow

1. Validate source data (`python/validate.py`)
2. Load to staging tables (`python/ingest.py`)
3. Build analytics tables (`python/transform.py`)
4. Train logistic regression + log metrics in MLflow (`python/train.py`)
5. Generate inference table with approval probabilities (`python/infer.py`)

## SQL model (what gets created)

- Staging: `stg.Loans`, `stg.Customers`
- Dimensions: `dim.Date`, `dim.Member`, `dim.LoanType`
- Fact: `fact.Loans`
- KPI views:
  - `kpi.ApprovalRates`
  - `kpi.LoanVolumeByMonth`
  - `kpi.MemberSummary`
- Inference output:
  - `dbo.LoanApprovalPredictions`

## Quick start

### 1) Install dependencies

```bash
pip install -r requirements.txt
```

### 2) Run SQL setup in SSMS (in this order)

1. `sql/01_create_database.sql`
2. `sql/02_oltp_staging.sql`
3. `sql/03_olap_star_schema.sql`
4. `sql/06_kpi_views.sql`

### 3) Run the pipeline

From project root:

```bash
python python/run_pipeline.py
```

### 4) Run inference evidence

```bash
python python/infer.py
```

Then execute:

- `sql/07_inference_checks.sql`

to review predicted probabilities by loan, employment status, and loan type.

## MLflow (experiment tracking)

From project root:

```bash
python -m mlflow ui --backend-store-uri .\mlruns --port 5000
```

Open `http://127.0.0.1:5000` and check experiment `credit_approval`.

## Why this project is useful

- Demonstrates end-to-end thinking: data quality, modeling, analytics, and ML
- Uses practical SQL design (staging + star schema + KPI views)
- Produces interpretable outputs for decision-making, not just model accuracy

## Notes

- Dataset is small and built for learning/demo.
- Results are meaningful for portfolio presentation, but not production risk scoring.
