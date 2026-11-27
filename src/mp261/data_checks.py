"""Data-quality checks for MP261. Implement each check from the handbook."""


def inspect_data(train, holdout):
    """Return evidence for all seven data issues; do not guess values.

    TODO: implement leaking column, unit mix-up, sentinel, duplicates,
    stuck sensor, target typos, and spelling variants.
    """
    raise NotImplementedError("Implement the seven data checks using your own CSVs")


def clean_training_data(train):
    """Return cleaned training data and document every transformation.

    TODO: remove leakage from features, correct confirmed data issues, and
    keep the target in litres_per_day.
    """
    raise NotImplementedError("Implement and test your cleaning decisions")
