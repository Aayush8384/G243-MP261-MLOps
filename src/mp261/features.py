
"""Shared feature preparation. Keep train and inference preprocessing consistent."""

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def get_feature_columns():
    """Return columns available at prediction time."""
    return [
        "cows",
        "buffaloes",
        "fodder_price_rs",
        "temp_c",
        "vet_visits",
        "feed_kg",
        "breed_mix",
        "village_cluster",
    ]


def build_preprocessor():
    """Build preprocessing for numerical and categorical features."""

    numeric_features = [
        "cows",
        "buffaloes",
        "fodder_price_rs",
        "temp_c",
        "vet_visits",
        "feed_kg",
    ]

    categorical_features = [
        "breed_mix",
        "village_cluster",
    ]

    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )

    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", numeric_pipeline, numeric_features),
            ("categorical", categorical_pipeline, categorical_features),
        ]
    )

    return preprocessor
