# G243-MP261 | Village Milk Collection Prediction

### SCSE3040 – MLOps Mini Project

An end-to-end MLOps project to predict daily milk collection at village collection centres near Surat, Gujarat.

## Project Information

| Field | Details |
|---|---|
| Institution | Bennett University |
| Course | SCSE3040 – MLOps |
| Group ID | G243 |
| Problem ID | MP261 |
| Batch | 54 |
| Faculty | Upasna Joshi |
| Project | Village Milk Collection (Surat) |

## Team Members

| Name | Enrollment Number |
|---|---|
| Aayush Sharma | S24CSEU1198 |
| Anubhav Sharma | S24CSEU1201 |
| Rakshit Chugh | S24CSEU2485 |
| Khushhi Bakshi | S24CSEU1286 |

## Problem Statement

The Surat District Dairy Cooperative needs a reliable way to estimate daily milk collection at village centres.

Accurate predictions can improve transportation planning, optimize chilling-space allocation, reduce operational costs, and minimize milk spoilage.

- **Machine Learning Task:** Regression
- **Target Variable:** `litres_per_day`
- **Evaluation Metric:** Mean Absolute Error (MAE)

## Dataset Overview

| Dataset | Purpose |
|---|---|
| `train.csv` | Historical training records |
| `later.csv` | Subsequent evaluation and monitoring |
| `holdout_features.csv` | Final prediction dataset |

The dataset includes cattle populations, fodder prices, temperature, veterinary visits, feed consumption, cattle breeds, and village clusters.

**Important:** Do not edit or re-save the original `train.csv` in Excel. Preserve its original bytes so its SHA-256/DVC hash remains consistent.

## Project Stages

### Stage 1 – Data Versioning and Quality Investigation

- Git and GitHub repository setup.
- DVC initialization and dataset tracking.
- Dataset structure and quality investigation.
- Investigation of seven data-quality issues.
- Documentation of findings.

### Stage 2 – Model Development and Experiment Tracking

- Data cleaning and feature preprocessing.
- Reproducible training and validation split.
- Baseline and machine learning model comparison.
- Extra Trees model selection.
- MLflow experiment tracking and model registration.
- Trained model saved as `models/model.joblib`.

**Selected Model: Extra Trees**

| Metric | Result |
|---|---:|
| MAE | 47.3918 |
| RMSE | 59.0284 |
| R² | 0.8355 |

### Stage 3 – Model Deployment and MLOps Infrastructure

- FastAPI-based prediction service.
- Input validation using Pydantic.
- Health-check and prediction endpoints.
- Docker image creation and container testing.
- Kubernetes deployment with three replicas.
- Readiness and liveness probes.
- Kubernetes ClusterIP service.
- GitHub Actions CI workflow for automated testing.

## API Endpoints

| Endpoint | Method | Purpose |
|---|---|---|
| `/health` | GET | Service health check |
| `/predict` | POST | Milk collection prediction |

## Technology Stack

- **Programming:** Python
- **Data Processing:** Pandas
- **Machine Learning:** Scikit-learn
- **Experiment Tracking:** MLflow
- **Model Serialization:** Joblib
- **API:** FastAPI, Pydantic
- **Containerization:** Docker
- **Orchestration:** Kubernetes
- **Version Control:** Git, GitHub
- **Data Versioning:** DVC
- **CI:** GitHub Actions

## Measured Stage 4 results

The July–August data shifts most in `cows` (PSI 5.703448). Version 1's
worst-served group is Cluster B (MAE 447.778277 L). On the last 90 rows of
`later.csv` after sorting by date, v1 has MAE 222.390672 L and v2 has MAE
88.286844 L. The 5% rule promotes v2; MLflow `@champion` is version 2.
The 250 September holdout predictions are in
`predictions/holdout_predictions.csv`.

The original issued CSV bytes are preserved. The recovered holdout file had
different line endings from the issued archive; the issued file was restored
before prediction.

## Run locally

Use Python 3.12 from the repository root:

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
PYTHONPATH=src .venv/bin/python -m pytest -q
PYTHONPATH=src .venv/bin/python -m mp261.monitor
PYTHONPATH=src .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/` for the dashboard and prediction form.
`GET /health` and `POST /predict` are the service endpoints. The form sends
the same eight fields to the API. The dashboard reads generated measurements
from `reports/findings.yaml`.

The monitoring command compares the preserved `models/model_v1.joblib` with
a new v2 trained on all cleaned training records and the first 210 later
records. It checks the last 90, applies the 5% promotion rule, updates the
registry alias and `models/model.joblib`, and writes findings and holdout
predictions. Re-running it with the same data reuses the registered v2.

The Docker image uses `mp261-api:1.0` and serves both the API and dashboard.
The Kubernetes manifests specify three replicas, a ClusterIP service and
readiness/liveness probes.

## Hosted dashboard

[Open the live MilkRoute dashboard](https://vercel-rust-eta-33.vercel.app/).

The dashboard can use the [Render Docker API](https://g243-mp261-milkroute.onrender.com/)
without keeping a local tunnel running. The Render service uses the Free plan,
automatically deploys commits from `main`, and may take about a minute to wake
after 15 minutes of inactivity. The Vercel dashboard uses its bundled champion
model when the Render API is asleep or temporarily unreachable. Kubernetes is
available as a three-replica local demonstration, using the same inference
image; Render does not run the Kubernetes cluster.

`vercel/` is a deployment project with the champion model, static dashboard,
and a small FastAPI runtime. Set `vercel` as the Vercel Root Directory when
importing the GitHub repository, or deploy it with the Vercel CLI. Its
`/predict`, `/health`, and `/summary` endpoints use the same model and
findings as this repository.

## Submission

Each member must review and understand the work, commit their own
contribution, and complete the course form themselves. Check the GitHub
Actions run after every push.

---

**Bennett University | SCSE3040 – MLOps | Group G243 | Problem MP261**
