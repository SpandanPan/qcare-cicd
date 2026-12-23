"""QCare readmission API: the service the tests check and the pipeline ships.

    GET  /health          is the model loaded, and which one
    POST /predict         one patient   -> probability, label, model version
    POST /predict/batch   up to MAX_ROWS patients; more is refused with 413

Run locally:  make run   (http://localhost:8100/docs)
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from pydantic import TypeAdapter, ValidationError

from app.model import fingerprint, load_model, load_threshold, score
from app.schema import Patient, Prediction

MAX_ROWS = 1000
STATE: dict = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load once at start-up, not once per request.
    STATE["model"] = load_model()
    STATE["threshold"] = load_threshold()
    STATE["version"] = fingerprint()
    yield
    STATE.clear()


app = FastAPI(title="QCare readmission API", lifespan=lifespan)


def _predict(rows: list[dict]) -> list[Prediction]:
    probs = score(STATE["model"], rows)
    t = STATE["threshold"]
    return [
        Prediction(probability=round(p, 4), label=int(p >= t), model_version=STATE["version"])
        for p in probs
    ]


@app.get("/health")
def health():
    loaded = "model" in STATE
    return {
        "status": "ok" if loaded else "loading",
        "model_loaded": loaded,
        "model_version": STATE.get("version"),
    }


@app.post("/predict", response_model=Prediction)
def predict(patient: Patient):
    return _predict([patient.model_dump()])[0]


@app.post("/predict/batch", response_model=list[Prediction])
async def predict_batch(request: Request):
    body = await request.json()
    if not isinstance(body, list):
        raise HTTPException(status_code=422, detail="expected a JSON list of patients")
    if len(body) > MAX_ROWS:  # refuse before any validation or scoring work
        raise HTTPException(status_code=413, detail=f"batch of {len(body)} exceeds {MAX_ROWS} rows")
    try:
        patients = TypeAdapter(list[Patient]).validate_python(body)
    except ValidationError as e:
        raise RequestValidationError(e.errors())
    return _predict([p.model_dump() for p in patients])
