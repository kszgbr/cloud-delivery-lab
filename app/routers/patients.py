import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import Patient
from app.schemas import PatientIn, PatientOut

router = APIRouter(prefix="/patients", tags=["patients"])
SessionDep = Annotated[Session, Depends(get_session)]


@router.post("", status_code=status.HTTP_201_CREATED, response_model=PatientOut)
def create_patient(payload: PatientIn, session: SessionDep) -> Patient:
    patient = Patient(**payload.model_dump())
    session.add(patient)
    session.commit()
    return patient


@router.get("/{patient_id}", response_model=PatientOut)
def get_patient(patient_id: uuid.UUID, session: SessionDep) -> Patient:
    patient = session.get(Patient, patient_id)
    if patient is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Patient not found")
    return patient
