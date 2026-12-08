import datetime
import os

def notify_failure(context):
    """Callback d'echec : ecrit une alerte dans logs/alerts.log (extensible Slack/email)."""
    ti = context["task_instance"]
    msg = (f"[{datetime.datetime.now().isoformat()}] ECHEC dag={ti.dag_id} task={ti.task_id} "
           f"run={context['run_id']} try={ti.try_number} erreur={context.get('exception')}\n")
    os.makedirs("/opt/airflow/logs", exist_ok=True)
    with open("/opt/airflow/logs/alerts.log", "a") as f:
        f.write(msg)
    print(msg)
    # Option : requests.post(os.getenv("ALERT_WEBHOOK"), json={"text": msg})
