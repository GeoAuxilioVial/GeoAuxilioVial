"""Acceso a datos para finalizacion y cierre de auxilio (HU-22)."""
from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.domain.auxilio_domain import AsignacionAuxilio, SolicitudAuxilio
from app.domain.cierre_auxilio_domain import (
    AuditoriaCierreAuxilio,
    EventoPagoOutbox,
    RegistroCierreAuxilio,
)
from app.domain.proveedor_domain import Proveedor


def obtener_solicitud(db: Session, solicitud_id: int) -> SolicitudAuxilio | None:
    return db.get(SolicitudAuxilio, solicitud_id)


def obtener_proveedor_por_usuario(
    db: Session,
    usuario_id: int,
) -> Proveedor | None:
    return db.scalar(
        select(Proveedor).where(Proveedor.usuario_id == usuario_id)
    )


def obtener_asignacion_aceptada(
    db: Session,
    solicitud_id: int,
) -> AsignacionAuxilio | None:
    return db.scalar(
        select(AsignacionAuxilio)
        .where(
            AsignacionAuxilio.solicitud_id == solicitud_id,
            AsignacionAuxilio.estado == "ACEPTADA",
        )
        .order_by(AsignacionAuxilio.id.desc())
        .limit(1)
    )


def obtener_registro(
    db: Session,
    solicitud_id: int,
) -> RegistroCierreAuxilio | None:
    return db.scalar(
        select(RegistroCierreAuxilio).where(
            RegistroCierreAuxilio.solicitud_id == solicitud_id
        )
    )


def guardar_finalizacion(
    db: Session,
    solicitud_id: int,
    proveedor_id: int,
    fecha: datetime,
    observacion: str | None,
) -> RegistroCierreAuxilio:
    registro = RegistroCierreAuxilio(
        solicitud_id=solicitud_id,
        proveedor_id=proveedor_id,
        proveedor_finalizo_en=fecha,
        observacion_proveedor=observacion,
        version=1,
    )
    db.add(registro)
    db.flush()
    return registro


def confirmar_cierre(
    db: Session,
    registro_id: int,
    version: int,
    cliente_id: str,
    fecha: datetime,
    observacion: str | None,
) -> bool:
    resultado = db.execute(
        update(RegistroCierreAuxilio)
        .where(
            RegistroCierreAuxilio.id == registro_id,
            RegistroCierreAuxilio.version == version,
            RegistroCierreAuxilio.cliente_confirmo_en.is_(None),
        )
        .values(
            cliente_confirmo_id=cliente_id,
            cliente_confirmo_en=fecha,
            observacion_cliente=observacion,
            version=version + 1,
        )
        .execution_options(synchronize_session=False)
    )
    return resultado.rowcount == 1


def actualizar_estado_solicitud(
    db: Session,
    solicitud_id: int,
    version: int,
) -> bool:
    resultado = db.execute(
        update(SolicitudAuxilio)
        .where(
            SolicitudAuxilio.id == solicitud_id,
            SolicitudAuxilio.version == version,
            SolicitudAuxilio.estado == "ACEPTADA",
        )
        .values(
            estado="COMPLETADO",
            version=version + 1,
        )
        .execution_options(synchronize_session=False)
    )
    return resultado.rowcount == 1


def guardar_auditoria(
    db: Session,
    solicitud_id: int,
    actor_id: str,
    rol_actor: str,
    evento: str,
    fecha: datetime,
    observacion: str | None = None,
) -> AuditoriaCierreAuxilio:
    auditoria = AuditoriaCierreAuxilio(
        solicitud_id=solicitud_id,
        actor_id=actor_id,
        rol_actor=rol_actor,
        evento=evento,
        fecha=fecha,
        observacion=observacion,
    )
    db.add(auditoria)
    db.flush()
    return auditoria


def guardar_evento_pago(
    db: Session,
    solicitud_id: int,
    fecha: datetime,
) -> EventoPagoOutbox:
    """Registra la solicitud de liberación de pago para procesamiento posterior."""
    evento = EventoPagoOutbox(
        solicitud_id=solicitud_id,
        tipo_evento="SOLICITAR_LIBERACION_PAGO",
        estado="PENDIENTE",
        intentos=0,
        creado_en=fecha,
    )
    db.add(evento)
    db.flush()
    return evento
