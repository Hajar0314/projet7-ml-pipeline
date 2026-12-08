import os
import mlflow
import pandas as pd
from fastapi import FastAPI, HTTPException
from mlflow.tracking import MlflowClient

URI = os.getenv("MLFLOW_TRACKING_URI", "http://mlflow:5000")
NAME = "churn_model"
app = FastAPI(title="Churn model API")
state = {"model": None, "version": None}

def load():
    mlflow.set_tracking_uri(URI)
    mv = MlflowClient().get_model_version_by_alias(NAME, "champion")
    state["model"] = mlflow.pyfunc.load_model(f"models:/{NAME}@champion")
    state["version"] = mv.version

@app.on_event("startup")
def startup():
    try:
        load()
    except Exception as e:
        print("Pas de champion au demarrage :", e)

@app.get("/health")
def health():
    if state["model"] is None:
        raise HTTPException(503, "no model loaded")
    return {"status": "ok", "model_version": state["version"]}

@app.post("/reload")
def reload():
    load()
    return {"status": "reloaded", "model_version": state["version"]}

@app.post("/predict")
def predict(rows: list[dict]):
    if state["model"] is None:
        raise HTTPException(503, "no model loaded")
    preds = state["model"].predict(pd.DataFrame(rows))
    return {"model_version": state["version"], "predictions": [float(p) for p in list(preds)]}
