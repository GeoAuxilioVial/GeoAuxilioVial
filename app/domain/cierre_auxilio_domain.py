"""Modelos de finalizacion, cierre y auditoria (HU-22)."""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class RegistroCierreAuxilio(Base):
    __tablename__ = "registros_cierre_auxilio"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    solicitud_id: Mapped[int] = mapped_column(
        ForeignKey("solicitudes_auxilio.id"),
        nullable=False,
        unique=True,
        index=True,
    )
    proveedor_id: Mapped[int] = mapped_column(
        ForeignKey("proveedores.id"),
        nullable=False,
        index=True,
    )
    proveedor_finalizo_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    observacion_proveedor: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )
    cliente_confirmo_id: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
    )
    cliente_confirmo_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    observacion_cliente: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )
    version: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
    )


class AuditoriaCierreAuxilio(Base):
    __tablename__ = "auditoria_cierres_auxilio"
    __table_args__ = (
        Index("ix_auditoria_cierre_solicitud_fecha", "solicitud_id", "fecha"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    solicitud_id: Mapped[int] = mapped_column(
        ForeignKey("solicitudes_auxilio.id"),
        nullable=False,
        index=True,
    )
    actor_id: Mapped[str] = mapped_column(String(64), nullable=False)
    rol_actor: Mapped[str] = mapped_column(String(30), nullable=False)
    evento: Mapped[str] = mapped_column(String(40), nullable=False)
    fecha: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    observacion: Mapped[str | None] = mapped_column(String(500), nullable=True)

class EventoPagoOutbox(Base):
    """Evento persistente para solicitar la liberación del pago (HU-22)."""

    __tablename__ = "eventos_pago_outbox"
    __table_args__ = (
        Index(
            "uq_evento_pago_solicitud_tipo",
            "solicitud_id",
            "tipo_evento",
            unique=True,
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )
    solicitud_id: Mapped[int] = mapped_column(
        ForeignKey("solicitudes_auxilio.id"),
        nullable=False,
        index=True,
    )
    tipo_evento: Mapped[str] = mapped_column(
        String(60),
        nullable=False,
    )
    estado: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="PENDIENTE",
    )
    intentos: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    procesado_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    ultimo_error: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )
