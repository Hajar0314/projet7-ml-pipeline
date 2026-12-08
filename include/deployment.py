import mlflow
import requests
from mlflow.tracking import MlflowClient
from include.config import MLFLOW_URI, MODEL_NAME, API_URL

def deploy(candidate: dict) -> str:
    """Promotion du candidat en alias 'champion' s'il bat le champion actuel, puis rechargement de l'API."""
    mlflow.set_tracking_uri(MLFLOW_URI)
    client = MlflowClient()
    try:
        champ = client.get_model_version_by_alias(MODEL_NAME, "champion")
        champ_auc = client.get_run(champ.run_id).data.metrics.get("auc", 0.0)
    except Exception:
        champ_auc = -1.0  # pas encore de champion

    print(f"Candidat v{candidate['version']} AUC={candidate['auc']:.4f} | champion AUC={champ_auc:.4f}")
    if candidate["auc"] <= champ_auc:
        print("Candidat NON promu : le champion actuel reste en service.")
        return "not_promoted"

    client.set_registered_model_alias(MODEL_NAME, "champion", candidate["version"])
    r = requests.post(f"{API_URL}/reload", timeout=180)
    r.raise_for_status()
    print("Service recharge :", r.json())
    return f"promoted_v{candidate['version']}"
