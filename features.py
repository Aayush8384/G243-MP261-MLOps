"""Shared feature preparation. Keep train and inference preprocessing consistent."""


def get_feature_columns():
    # IMPORTANT: never include record_id, date, or any post-event/leaking field
    # without proving it is available at prediction time.
    return [
        "cows", "buffaloes", "fodder_price_rs", "temp_c",
        "vet_visits", "feed_kg", "breed_mix", "village_cluster"
    ]


def build_preprocessor():
    """TODO: build a ColumnTransformer for numeric and categorical features."""
    raise NotImplementedError
