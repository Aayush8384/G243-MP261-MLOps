# MP261 G243 work plan

## Stage 2 — cleaning, v1, MLflow, tests
The handbook's Stage 2 is complete only when the cleaning code exists in `src/`, at least three model settings have been run and tracked, the best model is registered with the `champion` alias, and tests exist. `mlflow.db` must be committed and contain at least three runs.

Suggested commit sequence (each member commits under their own GitHub account):
1. `feat(data): add reproducible cleaning and data validation` — data checks, cleaning functions, feature list, tests for cleaning.
2. `feat(mlflow): add tracked v1 model experiments` — training script, at least 3 runs, `data_sha256` parameter and MAE metric in every run.
3. `feat(model): register v1 champion and save model artifact` — registered model, alias, `models/model.joblib`, findings tracking fields.
4. `test: add model and preprocessing tests` — tests for preprocessing, prediction shape, and no target/leakage in features.

Commands to learn/use:
```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
dvc init
dvc add data/raw/train.csv data/raw/later.csv
python -m src.mp261.train
pytest -q
```
Implement the training entry point yourself; the starter deliberately leaves the core data analysis and model training unfinished.

## Stage 3 — API, Docker, CI, Kubernetes, logs
The handbook's Stage 3 is complete when the FastAPI app has the exact request fields and both validation rules, Dockerfile follows the specified order, GitHub Actions runs pytest successfully, Kubernetes names/replicas/ports/probes are correct, and predictions are JSON-logged to stdout.

Suggested commit sequence:
1. `feat(api): add validated prediction and health endpoints` — exact eight input fields, `cows <= 350`, `feed_kg >= 50`, `/health`, `/predict`.
2. `test(api): cover valid and invalid requests` — TestClient tests, including both rules and successful prediction using a test model.
3. `build(docker): add production Dockerfile and dockerignore` — image must be `mp261-api:1.0`, port 8000, uvicorn host 0.0.0.0.
4. `ci: run pytest on pushes and pull requests` — workflow must show a green run in GitHub Actions.
5. `ops(k8s): add deployment and service manifests` — Deployment `mp261-api`, Service `mp261-svc`, 3 replicas, container port 8000, service port 80 to 8000, both probes on `/health`, liveness delay longer.
6. `feat(logging): emit structured JSON prediction logs` — one JSON line per prediction to stdout; do not log personal/customer details.

Before pushing:
```bash
pytest -q
docker build -t mp261-api:1.0 .
docker run --rm -p 8000:8000 mp261-api:1.0
```
The Docker build/run requires a real trained `models/model.joblib`. Do not mark the service complete until your model exists and you have tested it.

## What to put in your findings file
Use the issued `findings.yaml` template, preserve every key, and fill the values from code output. Keep the exact group values and column names. Never invent metrics or MLflow IDs.
