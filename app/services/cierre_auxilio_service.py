"""Reglas de negocio para finalizacion y cierre de auxilio (HU-22)."""
import re
from datetime import datetime

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.schemas.cierre_auxilio_schemas import (
    ConfirmacionCierreEntrada,
    FinalizacionProveedorEntrada,
)
from app.core.errors import ErrorNegocio, ZONA
from app.repositories import cierre_auxilio_repository as repo


def _ahora() -> datetime:
    return datetime.now(ZONA)


def _id_numerico(valor: str) -> int:
    if not isinstance(valor, str) or not re.fullmatch(r"aux_[0-9]+", valor):
        raise ErrorNegocio(404, "Recurso no encontrado")
    return int(valor.removeprefix("aux_"))


def _roles(payload: dict) -> list[str]:
    roles = payload.get("roles")
    if not isinstance(roles, list):
        rol = payload.get("rol")
        roles = [rol] if isinstance(rol, str) else []
    return roles


def _usuario_id(payload: dict) -> str:
    sub = payload.get("sub")
    if not isinstance(sub, str) or not re.fullmatch(r"usr_[0-9]+", sub):
        raise ErrorNegocio(404, "Recurso no encontrado")
    return sub


def registrar_finalizacion(
    db: Session,
    payload: dict,
    solicitud_id: str,
    datos: FinalizacionProveedorEntrada,
) -> dict:
    """Registra que el proveedor asignado terminó el trabajo."""
    if "PROVEEDOR" not in _roles(payload):
        raise ErrorNegocio(403, "No tiene permisos para realizar esta operación")

    usuario_id = _usuario_id(payload)
    solicitud_pk = _id_numerico(solicitud_id)
    solicitud = repo.obtener_solicitud(db, solicitud_pk)

    if solicitud is None:
        raise ErrorNegocio(404, "Recurso no encontrado")

    proveedor = repo.obtener_proveedor_por_usuario(
        db, int(usuario_id.removeprefix("usr_"))
    )
    if proveedor is None:
        raise ErrorNegocio(404, "Recurso no encontrado")

    asignacion = repo.obtener_asignacion_aceptada(db, solicitud_pk)
    if asignacion is None or asignacion.proveedor_id != proveedor.id:
        raise ErrorNegocio(404, "Recurso no encontrado")

    if solicitud.estado != "ACEPTADA":
        raise ErrorNegocio(
            409,
            "La solicitud no se encuentra en un estado que permita finalizar el servicio",
            {"codigo": "TRANSICION_INVALIDA"},
        )

    if repo.obtener_registro(db, solicitud_pk) is not None:
        raise ErrorNegocio(
            409,
            "La finalización del servicio ya fue registrada",
            {"codigo": "FINALIZACION_DUPLICADA"},
        )

    ahora = _ahora()
    try:
        repo.guardar_finalizacion(
            db,
            solicitud_pk,
            proveedor.id,
            ahora,
            datos.observacion,
        )
        repo.guardar_auditoria(
            db,
            solicitud_pk,
            usuario_id,
            "PROVEEDOR",
            "SERVICIO_FINALIZADO",
            ahora,
            datos.observacion,
        )
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ErrorNegocio(
            409,
            "La finalización del servicio ya fue registrada",
            {"codigo": "FINALIZACION_DUPLICADA"},
        )
    except Exception:
        db.rollback()
        raise

    return {
        "solicitudId": solicitud.solicitud_id,
        "estadoServicio": "PENDIENTE_CONFIRMACION_CLIENTE",
        "proveedorFinalizoEn": ahora.isoformat(timespec="seconds"),
    }


def confirmar_cierre(
    db: Session,
    payload: dict,
    solicitud_id: str,
    datos: ConfirmacionCierreEntrada,
) -> dict:
    """Registra la confirmación del cliente y cierra el servicio."""
    if "CLIENTE" not in _roles(payload):
        raise ErrorNegocio(403, "No tiene permisos para realizar esta operación")

    usuario_id = _usuario_id(payload)
    solicitud_pk = _id_numerico(solicitud_id)
    solicitud = repo.obtener_solicitud(db, solicitud_pk)

    if solicitud is None or solicitud.cliente_id != usuario_id:
        raise ErrorNegocio(404, "Recurso no encontrado")

    registro = repo.obtener_registro(db, solicitud_pk)

    if registro is not None and registro.cliente_confirmo_en is not None:
        raise ErrorNegocio(
            409,
            "El cierre del servicio ya fue confirmado",
            {"codigo": "CIERRE_DUPLICADO"},
        )

    if solicitud.estado != "ACEPTADA":
        raise ErrorNegocio(
            422,
            "La solicitud no se encuentra en un estado que permita el cierre",
            {"codigo": "TRANSICION_INVALIDA"},
        )

    if registro is None:
        raise ErrorNegocio(
            409,
            "El proveedor todavía no ha registrado la finalización del servicio",
            {"codigo": "FINALIZACION_PENDIENTE"},
        )
    ahora = _ahora()
    try:
        if not repo.confirmar_cierre(
            db,
            registro.id,
            registro.version,
            usuario_id,
            ahora,
            datos.observacion,
        ):
            db.rollback()
            raise ErrorNegocio(
                409,
                "El cierre del servicio ya fue confirmado",
                {"codigo": "CIERRE_DUPLICADO"},
            )

        if not repo.actualizar_estado_solicitud(
            db,
            solicitud_pk,
            solicitud.version,
        ):
            db.rollback()
            raise ErrorNegocio(
                409,
                "La solicitud cambió durante el cierre",
                {"codigo": "TRANSICION_INVALIDA"},
            )

        repo.guardar_evento_pago(
            db,
            solicitud_pk,
            ahora,
        )

        repo.guardar_auditoria(
            db,
            solicitud_pk,
            usuario_id,
            "CLIENTE",
            "SERVICIO_CONFIRMADO_Y_CERRADO",
            ahora,
            datos.observacion,
        )
        db.commit()
    except ErrorNegocio:
        raise
    except Exception:
        db.rollback()
        raise

    return {
        "solicitudId": solicitud.solicitud_id,
        "estadoServicio": "COMPLETADO",
        "estadoPago": "PENDIENTE_LIBERACION",
        "clienteConfirmoEn": ahora.isoformat(timespec="seconds"),
    }
