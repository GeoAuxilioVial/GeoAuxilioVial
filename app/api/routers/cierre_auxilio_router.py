"""Endpoints para finalizacion y cierre de auxilio (HU-22)."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.schemas.cierre_auxilio_schemas import (
    ConfirmacionCierreEntrada,
    FinalizacionProveedorEntrada,
)
from app.core.database import get_db
from app.core.errors import sobre
from app.core.security import requiere_autenticacion
from app.services import cierre_auxilio_service

router = APIRouter(prefix="/api/v1/auxilio", tags=["Cierre de auxilio"])


@router.post("/solicitudes/{solicitud_id}/finalizacion")
def registrar_finalizacion(
    solicitud_id: str,
    datos: FinalizacionProveedorEntrada,
    db: Session = Depends(get_db),
    payload: dict = Depends(requiere_autenticacion),
):
    resultado = cierre_auxilio_service.registrar_finalizacion(
        db, payload, solicitud_id, datos
    )
    return sobre(
        True,
        "Finalizacion del servicio registrada",
        resultado,
    )


@router.post("/solicitudes/{solicitud_id}/cierre")
def confirmar_cierre(
    solicitud_id: str,
    datos: ConfirmacionCierreEntrada,
    db: Session = Depends(get_db),
    payload: dict = Depends(requiere_autenticacion),
):
    resultado = cierre_auxilio_service.confirmar_cierre(
        db, payload, solicitud_id, datos
    )
    return sobre(
        True,
        "Cierre registrado; pago en proceso",
        resultado,
    )
