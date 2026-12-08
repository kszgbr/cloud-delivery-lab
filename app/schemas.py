import uuid
from datetime import date, datetime
from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field


class PatientIn(BaseModel):
    full_name: str = Field(min_length=1, max_length=200)
    date_of_birth: date


class PatientOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    full_name: str
    date_of_birth: date


class AppointmentIn(BaseModel):
    patient_id: uuid.UUID
    clinic_id: str = Field(pattern=r"^[a-z0-9-]{1,64}$")
    # Naive datetimes are ambiguous across clinics and DST changes, so they're rejected.
    starts_at: AwareDatetime


class AppointmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    patient_id: uuid.UUID
    clinic_id: str
    starts_at: datetime
    status: Literal["booked", "cancelled"]
