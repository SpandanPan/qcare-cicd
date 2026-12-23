"""Tests on the service: the contract and health, through the real FastAPI app."""

import pytest

# TODO 2: four (field, value) pairs the contract in app/schema.py must refuse with 422.
#   Read the ranges and allowed values in app/schema.py, then e.g. ("age", 120), ...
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
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["model_loaded"] is True


# Milestone 6 adds two security tests here:
#   TODO 4: test_unknown_field_is_refused  - {**patient, "is_admin": True} -> 422
#   TODO 5: test_oversized_batch_is_refused - [patient] * 1001 to /predict/batch -> 413
