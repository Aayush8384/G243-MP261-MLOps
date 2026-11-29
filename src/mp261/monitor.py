"""Measure drift, retrain on earlier later-data, and apply the promotion rule."""

import hashlib
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
import yaml
from mlflow import MlflowClient
from sklearn.base import clone
from sklearn.metrics import mean_absolute_error

from mp261.data_checks import clean_training_data, inspect_data
from mp261.features import get_feature_columns


def calculate_psi(reference, current, bins=10):
    """Population Stability Index with reference quantile bins."""
    reference = np.asarray(pd.Series(reference).dropna(), dtype=float)
    current = np.asarray(pd.Series(current).dropna(), dtype=float)
    if not len(reference) or not len(current):
        raise ValueError("PSI requires nonempty numeric samples")
    edges = np.unique(np.quantile(reference, np.linspace(0, 1, bins + 1)))
    if len(edges) < 2:
        edges = np.array([-np.inf, reference[0], np.inf])
    else:
        edges[0], edges[-1] = -np.inf, np.inf
    expected = np.histogram(reference, bins=edges)[0].astype(float)
    observed = np.histogram(current, bins=edges)[0].astype(float)
    expected = np.maximum(expected / expected.sum(), 1e-6)
    observed = np.maximum(observed / observed.sum(), 1e-6)
    return float(np.sum((observed - expected) * np.log(observed / expected)))


def evaluate_later_and_retrain_v2(config_path="params.yaml", write_outputs=True):
    """Return measured Stage 4 findings and optionally save all deliverables."""
    config = yaml.safe_load(Path(config_path).read_text())
    paths = config["data"]
    train_path = Path(paths["train_path"])
    raw_train = pd.read_csv(train_path)
    train = clean_training_data(raw_train)
    later = pd.read_csv(paths["later_path"])
    holdout = pd.read_csv(paths["holdout_path"])
    features = get_feature_columns()
    target = paths["target"]
    v1 = joblib.load("models/model_v1.joblib")

    numeric = [name for name in features if pd.api.types.is_numeric_dtype(train[name])]
    psi = {name: round(calculate_psi(train[name], later[name]), 6) for name in numeric}
    group_mae = {
        name: float(mean_absolute_error(group[target], v1.predict(group[features])))
        for name, group in later.groupby("village_cluster", sort=True)
    }
    chronological = later.sort_values(["date", "record_id"], kind="stable").reset_index(drop=True)
    split = int(len(chronological) * 0.7)
    first, check = chronological.iloc[:split], chronological.iloc[split:]
    v2 = clone(v1)
    combined = pd.concat([train, first], ignore_index=True)
    v2.fit(combined[features], combined[target])
    mae_v1 = float(mean_absolute_error(check[target], v1.predict(check[features])))
    mae_v2 = float(mean_absolute_error(check[target], v2.predict(check[features])))
    decision = "promote" if mae_v2 <= 0.95 * mae_v1 else "keep"
    champion = v2 if decision == "promote" else v1

    mlflow.set_tracking_uri(config["mlflow"]["tracking_uri"])
    client = MlflowClient()
    model_name = "G243_MP261_v1"  # Existing registered model name.
    v1_version = client.get_model_version_by_alias(model_name, "champion")
    versions = client.search_model_versions(f"name='{model_name}'")
    original_version = min(versions, key=lambda version: int(version.version))
    champion_version = int(v1_version.version)
    if write_outputs:
        data_hash = hashlib.sha256(train_path.read_bytes()).hexdigest()
        matching_v2 = next(
            (version for version in versions
             if int(version.version) > 1
             and client.get_run(version.run_id).data.params.get("data_sha256") == data_hash),
            None,
        )
        if matching_v2 is None:
            with mlflow.start_run(experiment_id="1", run_name="retrained_v2"):
                mlflow.log_param("data_sha256", data_hash)
                mlflow.log_param("train_rows", len(combined))
                mlflow.log_param("later_train_rows", len(first))
                mlflow.log_param("later_check_rows", len(check))
                mlflow.log_param("decision", decision)
                mlflow.log_metric("mae_v1_on_check", mae_v1)
                mlflow.log_metric("mae_v2_on_check", mae_v2)
                mlflow.log_metric("mae", mae_v2)
                mlflow.sklearn.log_model(
                    sk_model=v2, name="model", registered_model_name=model_name,
                    serialization_format="cloudpickle",
                )
            new_version = max(int(version.version) for version in client.search_model_versions(f"name='{model_name}'"))
        else:
            new_version = int(matching_v2.version)
        if decision == "promote":
            client.set_registered_model_alias(model_name, "champion", new_version)
            champion_version = new_version
            joblib.dump(v2, "models/model.joblib")

        predictions = pd.DataFrame({
            "record_id": holdout["record_id"],
            "prediction": champion.predict(holdout[features]),
        })
        Path("predictions").mkdir(exist_ok=True)
        predictions.to_csv("predictions/holdout_predictions.csv", index=False)

        findings = yaml.safe_load(Path("reports/findings.yaml").read_text())
        findings["data_issues"] = inspect_data(raw_train, holdout)
        findings["tracking"] = {
            "experiment_name": config["mlflow"]["experiment_name"],
            "best_run_id": original_version.run_id,
            "registered_model_name": model_name,
            "champion_version": champion_version,
        }
        findings["monitoring"] = {
            "psi": psi,
            "most_drifted_feature": max(psi, key=psi.get),
            "mae_by_group": {key: round(value, 6) for key, value in group_mae.items()},
            "worst_served_group": max(group_mae, key=group_mae.get),
            "mae_v1_on_check": round(mae_v1, 6),
            "mae_v2_on_check": round(mae_v2, 6),
            "decision": decision,
        }
        rendered = yaml.safe_dump(findings, sort_keys=False)
        Path("reports/findings.yaml").write_text(rendered)
        Path("findings.yaml").write_text(rendered)

    return {
        "psi": psi, "most_drifted_feature": max(psi, key=psi.get),
        "mae_by_group": group_mae, "worst_served_group": max(group_mae, key=group_mae.get),
        "mae_v1_on_check": mae_v1, "mae_v2_on_check": mae_v2,
        "decision": decision, "champion_version": champion_version,
        "later_train_rows": len(first), "later_check_rows": len(check),
    }


if __name__ == "__main__":
    print(evaluate_later_and_retrain_v2())
