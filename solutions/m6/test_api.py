"""Tests on the service: the contract and health, through the real FastAPI app."""

import pytest

# TODO 2: four (field, value) pairs the contract in app/schema.py must refuse with 422.
BAD_INPUTS = [
    ("age", 120),  # above the range 18-100
    ("length_of_stay", 0),  # below the range 1-30
    ("gender", "X"),  # not one of F, M
    ("admission_type", "walk_in"),  # not an allowed value
]


def test_valid_patient_is_scored(client, patient, threshold):
    r = client.post("/predict", json=patient)
    assert r.status_code == 200
    body = r.json()
    assert 0.0 <= body["probability"] <= 1.0
    assert body["label"] == int(body["probability"] >= threshold)


@pytest.mark.parametrize("field,value", BAD_INPUTS)
def test_bad_input_is_refused(client, patient, field, value):
    r = client.post("/predict", json={**patient, field: value})  # copy, break one field
    assert r.status_code == 422


def test_health(client):
    # TODO 3: /health answers 200 and says the model is loaded.
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["model_loaded"] is True


# Milestone 6: two security properties, now checked on every push.
def test_unknown_field_is_refused(client, patient):
    # TODO 4: a field the model does not know (e.g. is_admin) is refused with 422.
    r = client.post("/predict", json={**patient, "is_admin": True})
    assert r.status_code == 422


def test_oversized_batch_is_refused(client, patient):
    # TODO 5: 1,001 patients in one batch are refused with 413, before any scoring.
    r = client.post("/predict/batch", json=[patient] * 1001)
    assert r.status_code == 413
