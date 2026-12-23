"""How artifacts/ was made: copy the production model out of the registry into this repo.

    ../apache-workflow/.venv/bin/python tools/export_model.py --workflow-repo ../apache-workflow
    python tools/baseline.py

Takes models:/qcare-readmission@champion from the Session 7 MLflow registry and the 600 test
patients from the same split src/train.py used. In production the pipeline would fetch the
model from the registry by version; here, for simplicity, the files live in Git.
Needs MLflow, so it runs with the apache-workflow virtual environment.
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workflow-repo", default=str(ROOT.parent / "apache-workflow"))
    wf = Path(ap.parse_args().workflow_repo).resolve()
    sys.path.insert(0, str(wf))

    import joblib
    import mlflow
    import mlflow.sklearn
    import pandas as pd
    from sklearn.model_selection import train_test_split

    from pipeline.config import DATA_PATH, TRACKING_URI

    mlflow.set_tracking_uri(TRACKING_URI)
    model = mlflow.sklearn.load_model("models:/qcare-readmission@champion")
    df = pd.read_csv(DATA_PATH)
    _, test = train_test_split(df, test_size=0.2, stratify=df["readmitted_30d"], random_state=42)

    out = ROOT / "artifacts"
    out.mkdir(exist_ok=True)
    joblib.dump(model, out / "model.joblib")
    test.to_csv(out / "holdout.csv", index=False)
    print(f"exported champion to {out / 'model.joblib'} and {len(test)} holdout patients")


if __name__ == "__main__":
    main()
