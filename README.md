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

## Current Progress

- Stage 1 – Completed
- Stage 2 – Completed
- Stage 3 – Locally implemented and tested
- GitHub Actions CI – Pending verification on GitHub

---

**Bennett University | SCSE3040 – MLOps | Group G243 | Problem MP261**