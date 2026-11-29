
"""Stage 2: train, compare, track and register v1 with MLflow."""

import hashlib
import os
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn
import pandas as pd
import yaml

from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from mlflow import MlflowClient

from mp261.data_checks import clean_training_data
from mp261.features import build_preprocessor, get_feature_columns


def train_v1(config_path="params.yaml"):
    """Train candidate models, select the best, and register v1."""

    # 1. Load configuration
    with open(config_path, "r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    random_state = config["data"]["random_state"]
    target = config["data"]["target"]
    train_path = config["data"]["train_path"]

    # 2. Load and clean original training data
    train = pd.read_csv(train_path)
    train = clean_training_data(train)

    # 3. Select prediction-time features and target
    feature_columns = get_feature_columns()

    X = train[feature_columns]
    y = train[target]

    # 4. Calculate SHA-256 of the cleaned training dataset
    data_hash = hashlib.sha256(
        Path(train_path).read_bytes()
    ).hexdigest()

    # 5. Reproducible train-validation split
    X_train, X_valid, y_train, y_valid = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=random_state
    )

    # 6. Define candidate models
    candidates = {
        "baseline": DummyRegressor(strategy="mean"),

        "random_forest": RandomForestRegressor(
            n_estimators=200,
            random_state=random_state,
            n_jobs=-1
        ),

        "extra_trees": ExtraTreesRegressor(
            n_estimators=200,
            random_state=random_state,
            n_jobs=-1
        )
    }

    # 7. Configure MLflow
    tracking_uri = config["mlflow"]["tracking_uri"]
    experiment_name = config["mlflow"]["experiment_name"]

    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(experiment_name)

    results = []

    # 8. Train and evaluate every candidate
    for name, estimator in candidates.items():

        pipeline = Pipeline(
            steps=[
                ("preprocessor", build_preprocessor()),
                ("model", estimator)
            ]
        )

        with mlflow.start_run(run_name=name) as run:

            pipeline.fit(X_train, y_train)

            predictions = pipeline.predict(X_valid)

            mae = mean_absolute_error(y_valid, predictions)
            rmse = mean_squared_error(
                y_valid, predictions
            ) ** 0.5
            r2 = r2_score(y_valid, predictions)

            mlflow.log_param("model_name", name)
            mlflow.log_param("random_state", random_state)
            mlflow.log_param("validation_size", 0.20)

            mlflow.log_metric("mae", float(mae))
            mlflow.log_metric("rmse", float(rmse))
            mlflow.log_metric("r2", float(r2))

            mlflow.log_param("data_sha256", data_hash)

            results.append({
                "name": name,
                "run_id": run.info.run_id,
                "mae": float(mae),
                "rmse": float(rmse),
                "r2": float(r2),
                "pipeline": pipeline
            })

            print(
                f"{name}: MAE={mae:.4f}, "
                f"RMSE={rmse:.4f}, R2={r2:.4f}"
            )

    # 9. Select model with lowest validation MAE
    best = min(results, key=lambda item: item["mae"])

    print("\nSelected model:", best["name"])
    print("Selected MAE:", best["mae"])

    # 10. Retrain selected model on all cleaned training data
    final_model = Pipeline(
        steps=[
            ("preprocessor", build_preprocessor()),
            ("model", candidates[best["name"]])
        ]
    )

    final_model.fit(X, y)

    # 11. Save selected model
    model_directory = Path("models")
    model_directory.mkdir(parents=True, exist_ok=True)

    model_path = model_directory / "model.joblib"
    joblib.dump(final_model, model_path)
    joblib.dump(final_model, model_directory / "model_v1.joblib")

    # 12. Register selected model in MLflow
    mlflow.set_tracking_uri(tracking_uri)

    with mlflow.start_run(run_name="selected_v1_registration") as final_run:

        mlflow.log_param("selected_model", best["name"])
        mlflow.log_metric("validation_mae", best["mae"])
        mlflow.log_param("data_sha256", data_hash)

        model_info = mlflow.sklearn.log_model(
            sk_model=final_model,
            name="model",
            registered_model_name="G243_MP261_v1",
            skops_trusted_types=[
                "numpy.dtype",
                "sklearn.compose._column_transformer._RemainderColsList",
                "sklearn.tree._tree.Tree"
            ]
        )

        final_run_id = final_run.info.run_id

    # 13. Set champion alias
    client = MlflowClient()

    versions = client.search_model_versions(
        "name='G243_MP261_v1'"
    )

    latest_version = max(
        versions,
        key=lambda version: int(version.version)
    )

    client.set_registered_model_alias(
        name="G243_MP261_v1",
        alias="champion",
        version=latest_version.version
    )

    print("\nModel saved:", model_path)
    print("Registered model: G243_MP261_v1")
    print("Champion version:", latest_version.version)

    return best["run_id"], {
        "model": best["name"],
        "mae": best["mae"],
        "rmse": best["rmse"],
        "r2": best["r2"],
        "registration_run_id": final_run_id
    }
