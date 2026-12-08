"""Copie les preuves du dernier run reussi et du dernier run echoue dans evidence/.
Usage (depuis la racine du projet, venv actif) :  python scripts/collect_evidence.py
Ne necessite aucune bibliotheque externe."""
import json, shutil, sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
reports, evidence = root / "reports", root / "evidence"
evidence.mkdir(exist_ok=True)

def newest(files):
    return max(files, key=lambda f: f.stat().st_mtime) if files else None

ok, ko = [], []
for f in reports.glob("validation_*.json"):
    try:
        (ok if json.loads(f.read_text())["success"] else ko).append(f)
    except Exception as e:
        print("Illisible :", f.name, e)

def copy(src, name):
    if src is None:
        print(f"[manquant] {name} : lancez d'abord le scenario correspondant")
        return
    shutil.copy(src, evidence / name)
    print(f"[ok] {src.name} -> evidence/{name}")

copy(newest(ok), "validation_succes.json")
copy(newest(ko), "validation_echec.json")
copy(newest(list(reports.glob("monitoring_*.json"))), "monitoring.json")
alerts = root / "logs" / "alerts.log"
copy(alerts if alerts.exists() else None, "alerts.log")
print("\nPensez aussi a copier l'export MLflow (Download CSV) en evidence/mlflow_runs.csv")
print("et vos captures dans screenshots/.")
