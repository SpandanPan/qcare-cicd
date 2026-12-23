"""Record the production model's score on the fixed holdout: the number the gate compares with.

    python tools/baseline.py          # writes artifacts/baseline_metrics.json

Run it once for the model in production. Never rerun it for a candidate: the gate would then
compare the candidate with itself.
"""

import json
import sys
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score, recall_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.model import ARTIFACTS, fingerprint, load_model, load_threshold, score  # noqa: E402
from app.schema import FEATURES  # noqa: E402


def main() -> None:
    holdout = pd.read_csv(ARTIFACTS / "holdout.csv")
    model, threshold = load_model(), load_threshold()
    probs = score(model, holdout[FEATURES].to_dict("records"))
    labels = [int(p >= threshold) for p in probs]
    y = holdout["readmitted_30d"]
    metrics = {
        "model_fingerprint": fingerprint(),
        "holdout_patients": len(holdout),
        "readmitted": int(y.sum()),
        "threshold": threshold,
        "recall": round(recall_score(y, labels), 4),
        "accuracy": round(accuracy_score(y, labels), 4),
        "flagged": sum(labels),
        "caught": int(sum(a and b for a, b in zip(labels, y))),
    }
    (ARTIFACTS / "baseline_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
