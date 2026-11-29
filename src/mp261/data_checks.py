
"""Data-quality checks for MP261."""

import pandas as pd


def inspect_data(train, holdout):
    """Return evidence for data-quality issues."""

    findings = {}

    # 1. Leaking column detection
    leaking_column = "litres_paid_in_passbook"

    leakage_found = (
        leaking_column in train.columns
        and leaking_column not in holdout.columns
    )

    findings["leaking_column"] = {
        "present": leakage_found,
        "column": leaking_column if leakage_found else None
    }

    # 2. Unit mix-up detection
    numeric_columns = train.select_dtypes(include="number").columns

    unit_mixup_details = {
        "present": False,
        "column": None,
        "group_value": None,
        "factor": None
    }

    for column in numeric_columns:
        if column in [
            "record_id",
            "litres_paid_in_passbook",
            "litres_per_day",
            "vet_visits"
        ]:
            continue

        stats = train.groupby("village_cluster")[column].agg(
            ["min", "mean", "max"]
        )

        means = stats["mean"].replace(0, float("nan")).dropna()

        if len(means) >= 2:
            ratio = means.max() / means.min()

            if ratio >= 10:
                unit_mixup_details = {
                    "present": True,
                    "column": column,
                    "group_value": means.idxmax(),
                    "factor": round(float(ratio), 2)
                }
                break

    findings["unit_mixup"] = unit_mixup_details

    # 3. Sentinel value detection
    sentinel_column = "vet_visits"
    sentinel_value = 9999

    sentinel_count = int(
        (train[sentinel_column] == sentinel_value).sum()
    )

    findings["sentinel_value"] = {
        "present": sentinel_count > 0,
        "column": sentinel_column if sentinel_count > 0 else None,
        "value": sentinel_value if sentinel_count > 0 else None,
        "count": sentinel_count if sentinel_count > 0 else None
    }

    # 4. Duplicate row detection
    duplicate_count = int(train.duplicated().sum())

    findings["duplicate_rows"] = {
        "present": duplicate_count > 0,
        "count": duplicate_count if duplicate_count > 0 else None
    }


        # 5. Stuck sensor detection
    sorted_train = train.sort_values(
        ["date", "record_id"]
    ).drop_duplicates().reset_index(drop=True)

    sensor_column = "buffaloes"

    runs = (
        sorted_train[sensor_column]
        .ne(sorted_train[sensor_column].shift())
        .cumsum()
    )

    run_details = (
        sorted_train.groupby(runs)
        .agg(
            value=(sensor_column, "first"),
            count=(sensor_column, "size"),
            start_date=("date", "first"),
            end_date=("date", "last")
        )
    )

    longest_run = run_details.loc[run_details["count"].idxmax()]

    stuck = int(longest_run["count"]) >= 30
    findings["stuck_sensor"] = {
        "present": stuck,
        "column": sensor_column if stuck else None,
        "start_date": str(longest_run["start_date"]) if stuck else None,
        "end_date": str(longest_run["end_date"]) if stuck else None
    }

        # 6. Target typo detection
    target_column = "litres_per_day"

    target_values = train[target_column].dropna().sort_values()

    target_gaps = target_values.diff()

    largest_gap = (
        float(target_gaps.max())
        if not target_gaps.empty
        else 0
    )

    target_median = target_values.median()

    suspicious_values = target_values[
        target_values > target_median * 5
    ]

    # Flag only if there is a large isolated jump
    typo_count = 0

    if largest_gap > target_median * 2:
        typo_count = len(suspicious_values)

    findings["target_typos"] = {
        "present": typo_count > 0,
        "count": int(typo_count) if typo_count > 0 else None
    }


        # 7. Spelling variants detection
    spelling_column = "breed_mix"

    normalized_values = (
        train[spelling_column]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    # Map spelling variations to their actual categories
    breed_mapping = {
        "desi": "desi",
        "des.": "desi",
        "crossbred": "crossbred",
        "cro.": "crossbred",
        "mixed": "mixed",
        "mix.": "mixed"
    }

    actual_categories = normalized_values.map(breed_mapping)

    true_levels = int(actual_categories.nunique())

    original_levels = int(train[spelling_column].nunique())

    findings["spelling_variants"] = {
        "present": original_levels > true_levels,
        "column": spelling_column if original_levels > true_levels else None,
        "true_levels": true_levels
    }


    return findings



def clean_training_data(train):
    """Return a cleaned copy of the training data."""

    cleaned = train.copy()

    # 1. Remove exact duplicate rows
    cleaned = cleaned.drop_duplicates()

    # 2. Replace the sentinel value with missing data
    cleaned["vet_visits"] = cleaned["vet_visits"].replace(
        9999, float("nan")
    )

    # 3. Normalize breed labels
    breed_mapping = {
        "desi": "desi",
        "des.": "desi",
        "crossbred": "crossbred",
        "cro.": "crossbred",
        "mixed": "mixed",
        "mix.": "mixed",
    }

    cleaned["breed_mix"] = (
        cleaned["breed_mix"]
        .astype(str)
        .str.strip()
        .str.lower()
        .map(breed_mapping)
    )

    return cleaned


def check_unit_mixup(train):
    """Compare numeric feature scales across village clusters."""

    numeric_columns = train.select_dtypes(include="number").columns

    for column in numeric_columns:
        print(f"\n--- {column} ---")

        stats = train.groupby("village_cluster")[column].agg(
            ["min", "mean", "max"]
        )

        print(stats.round(2))
