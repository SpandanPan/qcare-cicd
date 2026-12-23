"""The model validation gate: is this model at least as good as production on the holdout?

Code tests check that the service works. This checks that the model is good enough to ship.
Run on its own:  pytest -q gate
"""

from sklearn.metrics import recall_score  # noqa: F401  (used in TODO 1)

from app.model import score  # noqa: F401  (used in TODO 1)
from app.schema import FEATURES  # noqa: F401  (used in TODO 1)

TOLERANCE = 0.01  # do not block a release over noise-sized differences


def test_recall_not_worse_than_baseline(model, holdout, threshold, baseline):
    # TODO 1: recall of this model on the 600 holdout patients, at the threshold.
    #   probs  = score(model, holdout[FEATURES].to_dict("records"))
    #   labels = [int(p >= threshold) for p in probs]
    #   recall = recall_score(holdout["readmitted_30d"], labels)
    recall = None
    assert recall is not None, "TODO 1 in gate/test_gate.py is not written yet"

    floor = baseline["recall"] - TOLERANCE
    assert recall >= floor, (
        f"recall {recall:.3f} is below the baseline {baseline['recall']:.3f} "
        f"minus tolerance {TOLERANCE} (= {floor:.3f})"
    )
