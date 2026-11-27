"""Stage 2: train, compare, track and register v1 with MLflow."""


def train_v1(config_path="params.yaml"):
    """TODO:
    - load params.yaml with yaml.safe_load
    - load and clean the original training CSV
    - split data reproducibly
    - train at least 3 configurations
    - log data_sha256 and a metric containing 'mae' in every run
    - register the selected model and set its 'champion' alias
    - save the selected model to models/model.joblib
    Return the selected MLflow run id and metrics.
    """
    raise NotImplementedError("Complete Stage 2 training and MLflow tracking")
