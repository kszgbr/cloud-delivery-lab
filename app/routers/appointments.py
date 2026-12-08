import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import ACTIVE_SLOT_CONSTRAINT, Appointment, Patient
from app.schemas import AppointmentIn, AppointmentOut

router = APIRouter(prefix="/appointments", tags=["appointments"])
SessionDep = Annotated[Session, Depends(get_session)]


def _violated_constraint(error: IntegrityError) -> str | None:
    diag = getattr(error.orig, "diag", None)
    return getattr(diag, "constraint_name", None)


@router.post("", status_code=status.HTTP_201_CREATED, response_model=AppointmentOut)
def book_appointment(payload: AppointmentIn, session: SessionDep) -> Appointment:
    if session.get(Patient, payload.patient_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Patient not found")
    appointment = Appointment(**payload.model_dump(), status="booked")
    session.add(appointment)
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        if _violated_constraint(error) == ACTIVE_SLOT_CONSTRAINT:
            raise HTTPException(status.HTTP_409_CONFLICT, "Slot already booked") from error
        raise
    return appointment


@router.post("/{appointment_id}/cancel", response_model=AppointmentOut)
def cancel_appointment(appointment_id: uuid.UUID, session: SessionDep) -> Appointment:
    appointment = session.get(Appointment, appointment_id, with_for_update=True)
    if appointment is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Appointment not found")
    if appointment.status == "cancelled":
        raise HTTPException(status.HTTP_409_CONFLICT, "Appointment already cancelled")
    appointment.status = "cancelled"
    session.commit()
    return appointment


@router.get("", response_model=list[AppointmentOut])
def list_appointments(patient_id: uuid.UUID, session: SessionDep) -> list[Appointment]:
    query = (
        select(Appointment)
        .where(Appointment.patient_id == patient_id)
        .order_by(Appointment.starts_at)
    )
    return list(session.scalars(query))
