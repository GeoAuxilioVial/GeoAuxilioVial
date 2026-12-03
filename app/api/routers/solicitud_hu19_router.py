"""Endpoints para la creación de solicitudes de auxilio HU-19."""
from fastapi import APIRouter, Depends, Header, status
from sqlalchemy.orm import Session

from app.api.schemas.solicitud_auxilio_hu19 import (
    SolicitudAuxilioHU19Entrada,
)
from app.core.database import get_db
from app.core.errors import sobre
from app.core.security import requiere_autenticacion
from app.services.solicitud_hu19_service import crear_solicitud_hu19


router = APIRouter(
    prefix="/api/v1/auxilio",
    tags=["Solicitudes de auxilio HU-19"],
)


@router.post(
    "/solicitudes",
    status_code=status.HTTP_201_CREATED,
)
def registrar_solicitud(
    entrada: SolicitudAuxilioHU19Entrada,
    idempotency_key: str = Header(alias="Idempotency-Key"),
    db: Session = Depends(get_db),
    payload: dict = Depends(requiere_autenticacion),
):
    datos = crear_solicitud_hu19(
        db=db,
        entrada=entrada,
        payload=payload,
        idempotency_key=idempotency_key,
    )

    return sobre(
        True,
        "Solicitud de auxilio y cotización creadas correctamente",
        datos,
    )
