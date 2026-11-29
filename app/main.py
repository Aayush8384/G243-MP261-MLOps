"""FastAPI inference service. Requires models/model.joblib after Stage 2."""
import logging
import json
import os
import sys
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field
import yaml


class PredictionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    # The client's constraints must be validated here, before inference.
    cows: int = Field(..., ge=0, le=350)
    buffaloes: int = Field(..., ge=0)
    fodder_price_rs: float = Field(..., ge=0)
    temp_c: float
    vet_visits: int = Field(..., ge=0)
    feed_kg: float = Field(..., ge=50)
    breed_mix: Literal["desi", "crossbred", "mixed"]
    village_cluster: Literal["Cluster A", "Cluster B", "Cluster C"]


class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({"level": record.levelname, "message": record.getMessage()})

logger = logging.getLogger("mp261")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)

app = FastAPI(title="MP261 Village Milk Collection API", version="1.0")
app.mount("/static", StaticFiles(directory="web"), name="static")
MODEL_PATH = Path("models/model.joblib")
_model = None
RUNTIME_BACKEND = os.environ.get("RUNTIME_BACKEND", "render" if os.environ.get("RENDER") == "true" else "docker")


def load_model():
    global _model
    if _model is None and MODEL_PATH.exists():
        _model = joblib.load(MODEL_PATH)
    return _model


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/backend")
def backend():
    return {"backend": RUNTIME_BACKEND, "backend_connected": True, "cluster_connected": RUNTIME_BACKEND == "kubernetes"}


@app.get("/")
def dashboard():
    return FileResponse("web/index.html")


@app.get("/summary")
def summary():
    return yaml.safe_load(Path("reports/findings.yaml").read_text())


@app.post("/predict")
def predict(request: PredictionRequest):
    model = load_model()
    if model is None:
        raise HTTPException(status_code=503, detail="Model not trained yet; complete Stage 2 first")
    row = pd.DataFrame([request.model_dump()])
    value = float(model.predict(row)[0])
    logger.info("prediction_completed")
    return {"prediction": value, "backend": RUNTIME_BACKEND}
