"""Load the model, its threshold and its fingerprint from artifacts/.

joblib files are pickles: loading one can run code. Only ever load a model you made yourself,
and compare its fingerprint with the one recorded in baseline_metrics.json.
"""

import hashlib
import json
from pathlib import Path

import joblib
import pandas as pd

ARTIFACTS = Path(__file__).resolve().parents[1] / "artifacts"
MODEL_PATH = ARTIFACTS / "model.joblib"
THRESHOLD_PATH = ARTIFACTS / "threshold.json"


def fingerprint(path: Path = MODEL_PATH) -> str:
    """First 12 characters of the file's SHA-256: changes whenever the model file changes."""
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def load_model(path: Path = MODEL_PATH):
    return joblib.load(path)


def load_threshold() -> float:
    return float(json.loads(THRESHOLD_PATH.read_text())["threshold"])


def score(model, rows: list[dict]) -> list[float]:
    """Probability of readmission for each row, in order."""
    return [float(p) for p in model.predict_proba(pd.DataFrame(rows))[:, 1]]
