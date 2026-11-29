# Vercel dashboard

This directory is the Vercel project root. It contains the public dashboard,
the saved champion model, and a small FastAPI runtime for `/predict`,
`/health`, and `/summary`. Deploy this directory as the Vercel Root
Directory. The training pipeline and its MLflow/DVC dependencies stay at the
repository root.

The static assets and model are copied from `web/`, `models/model.joblib`,
and `reports/findings.yaml` after retraining. The root project remains the
source of truth for training and evaluation.

Set `BACKEND_API_URL` to the hosted Render API URL and `BACKEND_KIND` to
`render` in the Vercel Production environment. The Vercel runtime forwards
predictions when Render is awake and uses its bundled model otherwise.
