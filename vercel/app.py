"""Vercel runtime for the MP261 dashboard and champion prediction model."""

import json
import logging
import os
import sys
from pathlib import Path
from typing import Literal
from urllib.request import Request, urlopen

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field

ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "models" / "model.joblib"
_model = None
BACKEND_API_URL = (os.environ.get("BACKEND_API_URL") or os.environ.get("K8S_API_URL", "")).rstrip("/")
BACKEND_KIND = os.environ.get("BACKEND_KIND", "kubernetes") if BACKEND_API_URL else "vercel"


class PredictionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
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


logger = logging.getLogger("mp261.vercel")
logger.setLevel(logging.INFO)
if not logger.handlers:
    stream = logging.StreamHandler(sys.stdout)
    stream.setFormatter(JsonFormatter())
    logger.addHandler(stream)


def load_model():
    global _model
    if _model is None:
        _model = joblib.load(MODEL_PATH)
    return _model


app = FastAPI(title="MP261 Village Milk Collection API", version="2.0")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/summary")
def summary():
    return json.loads((ROOT / "summary.json").read_text())


@app.get("/backend")
def backend():
    if BACKEND_API_URL:
        try:
            with urlopen(f"{BACKEND_API_URL}/health", timeout=5) as response:
                if json.load(response).get("status") == "ok":
                    return {"backend": BACKEND_KIND, "backend_connected": True, "cluster_connected": BACKEND_KIND == "kubernetes"}
        except Exception as exc:
            logger.warning("backend_health_failed: %s", type(exc).__name__)
    return {"backend": "vercel", "backend_connected": False, "cluster_connected": False}


@app.post("/predict")
def predict(request: PredictionRequest):
    if BACKEND_API_URL:
        try:
            forwarded = Request(
                f"{BACKEND_API_URL}/predict",
                data=request.model_dump_json().encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urlopen(forwarded, timeout=20) as response:
                value = float(json.load(response)["prediction"])
            logger.info("prediction_completed_%s", BACKEND_KIND)
            return {"prediction": value, "backend": BACKEND_KIND}
        except Exception as exc:
            logger.warning("backend_prediction_failed: %s", type(exc).__name__)
    row = pd.DataFrame([request.model_dump()])
    value = float(load_model().predict(row)[0])
    logger.info("prediction_completed_vercel")
    return {"prediction": value, "backend": "vercel"}
