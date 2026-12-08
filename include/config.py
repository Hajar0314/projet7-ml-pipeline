import os
DATA_DIR = "/opt/airflow/data"
REPORT_DIR = "/opt/airflow/reports"
LOG_DIR = "/opt/airflow/logs"
MLFLOW_URI = os.getenv("MLFLOW_TRACKING_URI", "http://mlflow:5000")
API_URL = os.getenv("MODEL_API_URL", "http://model-api:8000")
MODEL_NAME = "churn_model"
EXPERIMENT = "churn_training"
LABEL = "churn"
NUM_FEATURES = ["age", "tenure_months", "monthly_charges", "num_support_calls"]
CAT_FEATURE = "contract_type"
