import os
import pandas as pd
from airflow.exceptions import AirflowFailException
from include.config import DATA_DIR

def safe_id(run_id: str) -> str:
    return run_id.replace(":", "_").replace("+", "_")

def ingest(data_file: str, run_id: str) -> str:
    src = os.path.join(DATA_DIR, "incoming", data_file)
    if not os.path.exists(src):
        raise AirflowFailException(f"Fichier introuvable : {src}")
    df = pd.read_csv(src)
    os.makedirs(os.path.join(DATA_DIR, "staging"), exist_ok=True)
    out = os.path.join(DATA_DIR, "staging", f"churn_{safe_id(run_id)}.parquet")  # 1 fichier par run = idempotent
    df.to_parquet(out, index=False)
    print(f"{len(df)} lignes ingerees -> {out}")
    return out
