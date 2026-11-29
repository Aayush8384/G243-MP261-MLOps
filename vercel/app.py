"""Vercel runtime for the MP261 dashboard and champion prediction model."""

import json
import logging
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "models" / "model.joblib"
_model = None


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
    stream = logging.StreamHandler()
    stream.setFormatter(JsonFormatter())
    logger.addHandler(stream)


def load_model():
    global _model
    if _model is None:
        _model = joblib.load(MODEL_PATH)
    return _model


app = FastAPI(title="MP261 Village Milk Collection API", version="2.0")
app.mount("/static", StaticFiles(directory=ROOT / "public" / "static"), name="static")


@app.get("/")
def dashboard():
    return FileResponse(ROOT / "public" / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/summary")
def summary():
    return json.loads((ROOT / "summary.json").read_text())


@app.post("/predict")
def predict(request: PredictionRequest):
    row = pd.DataFrame([request.model_dump()])
    value = float(load_model().predict(row)[0])
    logger.info("prediction_completed")
    return {"prediction": value}
