"""The input contract: what a valid patient looks like.

Every field has a type and an allowed range or set of values. Anything else is refused with
HTTP 422 before the model sees it, and so is any field the model does not know
(`extra="forbid"`). The contract is a correctness check and a security control at once.
"""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Patient(BaseModel):
    model_config = ConfigDict(extra="forbid")

    age: int = Field(ge=18, le=100)
    gender: Literal["F", "M"]
    admission_type: Literal["elective", "emergency", "urgent"]
    discharge_disposition: Literal["home", "home_care", "rehab", "snf"]
    length_of_stay: int = Field(ge=1, le=30)
    num_lab_procedures: int = Field(ge=0, le=150)
    num_procedures: int = Field(ge=0, le=10)
    num_medications: int = Field(ge=0, le=80)
    num_outpatient_visits: int = Field(ge=0, le=20)
    num_emergency_visits: int = Field(ge=0, le=20)
    num_inpatient_visits: int = Field(ge=0, le=20)
    num_diagnoses: int = Field(ge=1, le=20)
    hba1c_result: Literal["none", "normal", "high"]
    glucose_serum: Literal["none", "normal", "high"]
    insulin: Literal["no", "steady", "up", "down"]
    diabetes_med: Literal["no", "yes"]
    med_change: Literal["no", "yes"]
    bmi: float = Field(ge=12, le=60)
    systolic_bp: int = Field(ge=70, le=250)
    creatinine: float = Field(ge=0.1, le=15)
    hemoglobin: float = Field(ge=3, le=22)
    charlson_index: int = Field(ge=0, le=30)
    lives_alone: Literal[0, 1]


FEATURES = list(Patient.model_fields)


class Prediction(BaseModel):
    probability: float
    label: int
    model_version: str
