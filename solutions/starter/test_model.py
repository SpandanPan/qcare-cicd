"""Tests on the model itself: rules that hold for any good model, not exact scores."""

from app.model import score  # noqa: F401  (used in TODO 1)
from app.schema import FEATURES  # noqa: F401  (used in TODO 1)


def test_model_loads(model):
    assert hasattr(model, "predict_proba")


def test_one_score_per_patient_in_range(model, holdout):
    # TODO 1: score every holdout patient; one score each, every score between 0 and 1.
    #   probs = score(model, holdout[FEATURES].to_dict("records"))
    #   assert len(probs) == len(holdout)
    #   assert all(0.0 <= p <= 1.0 for p in probs)
    assert False, "TODO 1 in tests/test_model.py is not written yet"
