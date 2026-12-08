import datetime
import json
import os
import time
import requests
from airflow.exceptions import AirflowFailException
from include.config import API_URL, REPORT_DIR

SAMPLE = [{"customer_id": 1, "age": 40, "tenure_months": 5, "monthly_charges": 95.0,
           "num_support_calls": 6, "contract_type": "monthly"}]

def monitor(run_id: str):
    h = requests.get(f"{API_URL}/health", timeout=30)
    if h.status_code != 200:
        raise AirflowFailException(f"Service indisponible : {h.status_code}")
    t0 = time.time()
    p = requests.post(f"{API_URL}/predict", json=SAMPLE, timeout=60)
    latency = time.time() - t0
    p.raise_for_status()
    preds = p.json()["predictions"]
    ok = len(preds) == 1 and preds[0] in (0.0, 1.0) and latency < 10
    rep = {"time": datetime.datetime.now().isoformat(), "run_id": run_id, "health": h.json(),
           "latency_s": round(latency, 3), "prediction": preds, "ok": ok}
    os.makedirs(REPORT_DIR, exist_ok=True)
    with open(f"{REPORT_DIR}/monitoring_{run_id.replace(':', '_').replace('+', '_')}.json", "w") as f:
        json.dump(rep, f, indent=2)
    print(rep)
    if not ok:
        raise AirflowFailException("Monitoring KO")
