# MP261 local verification — 29 November 2026

This report distinguishes the recovered archive's claims from checks performed
against the issued archive, the local project, and the public repository.

| Area | Verified result |
| --- | --- |
| Issued data | Recovered train and later CSVs match the issued bytes. The recovered holdout had CRLF line endings and a different hash; the issued 14,729-byte holdout is now restored. |
| Data checks | 1,037 train rows; 37 exact duplicate rows; 51 `vet_visits=9999` entries; `buffaloes` stuck from 2026-02-03 through 2026-02-23; breed spellings normalize to three levels; passbook litres is leakage. No unit mix-up or target typo detected. |
| DVC | Both original train/later MD5 values match their `.dvc` files. After pinning `pathspec==0.12.1` and populating the local cache, `dvc status` reports up to date. The handbook does not require a DVC remote. |
| v1 model | Existing MLflow database had four finished runs and registered version 1. Extra Trees validation MAE is 47.3918225 L; its model excludes the passbook leakage field and imputes missing vet visits. |
| API | `/health` returns status OK. A real `/predict` call returned a numerical estimate. Invalid cow/feed values and extra request fields return HTTP 422. |
| Container and Kubernetes | Dockerfile and manifests have the required image, three replicas, ports, service selector and probes. The recovery report describes successful Docker Desktop tests, but this Mac environment has no Docker CLI to independently repeat them. |
| GitHub CI | The public Actions page showed a successful run for the prior repository state on 29 November 2026. A new run must be checked after publishing these changes. |
| Stage 4 | Measured PSI, per-cluster MAE, v1/v2 check MAE, promotion rule, two MLflow model versions and 250 holdout predictions. See `reports/findings.yaml`. |
| Dashboard | The local FastAPI website loaded, displayed generated findings and returned a live forecast in a browser. |

## Remaining external actions

The files need review and GitHub commits from the actual contributors, followed
by a new green Actions run. Every member must submit the course form separately.
The holdout MAE cannot be measured locally because its true target values were
not provided.
