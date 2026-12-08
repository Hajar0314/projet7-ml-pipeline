"""DAG : ingest_data >> validate_data (GX) >> train_model (MLlib+MLflow) >> deploy_model >> monitor_model"""
from datetime import datetime, timedelta
from airflow import DAG
from airflow.models.param import Param
from airflow.operators.python import PythonOperator
from include.alerts import notify_failure

def _ingest(run_id, params, **_):
    from include import ingestion
    return ingestion.ingest(params["data_file"], run_id)

def _validate(ti, run_id, **_):
    from include import validation
    return validation.validate(ti.xcom_pull(task_ids="ingest_data"), run_id)

def _train(ti, run_id, **_):
    from include import training
    return training.train(ti.xcom_pull(task_ids="ingest_data"),
                          ti.xcom_pull(task_ids="validate_data"), run_id)

def _deploy(ti, **_):
    from include import deployment
    return deployment.deploy(ti.xcom_pull(task_ids="train_model"))

def _monitor(run_id, **_):
    from include import monitoring
    return monitoring.monitor(run_id)

default_args = {
    "owner": "mlops",
    "retries": 2,                      # erreurs techniques transitoires uniquement
    "retry_delay": timedelta(minutes=1),
    "on_failure_callback": notify_failure,
}

with DAG(
    dag_id="churn_ml_pipeline",
    start_date=datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False,
    max_active_runs=1,
    default_args=default_args,
    params={"data_file": Param("churn_good.csv", type="string")},
    tags=["projet7", "mlops"],
) as dag:
    t_ingest = PythonOperator(task_id="ingest_data", python_callable=_ingest)
    t_validate = PythonOperator(task_id="validate_data", python_callable=_validate)  # AirflowFailException => pas de retry
    t_train = PythonOperator(task_id="train_model", python_callable=_train, execution_timeout=timedelta(minutes=20))
    t_deploy = PythonOperator(task_id="deploy_model", python_callable=_deploy)
    t_monitor = PythonOperator(task_id="monitor_model", python_callable=_monitor)

    t_ingest >> t_validate >> t_train >> t_deploy >> t_monitor
