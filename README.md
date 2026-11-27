# MP261 — Village Milk Collection (Surat)
**Group:** G243  
**Problem:** MP261  
**Course:** SCSE3040 MLOps mini project

## Members
- S24CSEU1198 — AayushSharma
- S24CSEU1201 — AnubhavSharma
- S24CSEU2485 — RAKSHITCHUGH
- S24CSEU1286 — KhushhiBakshi

## Project status
This is a learning starter scaffold, not a completed submission. Implement and run the TODOs yourselves using your group's original files. The handbook says AI tools may tutor/explain, but may not do the project for you. Every member must understand and commit their own work.

## Setup
1. Create a public GitHub repository for the group.
2. Create a virtual environment and install `requirements.txt`.
3. Put the original `train.csv`, `later.csv`, and `holdout_features.csv` in `data/raw/`.
4. Initialize DVC and add `train.csv` and `later.csv` using the commands in `docs/WORK_PLAN.md`.
5. Read `PROBLEM.md`, `STUDENT_HANDBOOK.md`, and `docs/WORK_PLAN.md`.

## Run locally
- Tests: `pytest -q`
- API (after implementing model training and creating `models/model.joblib`): `uvicorn app.main:app --host 0.0.0.0 --port 8000`

## Important
Do not edit/re-save `train.csv` in Excel. Keep the original bytes so its SHA-256/DVC hash matches the issued dataset.
