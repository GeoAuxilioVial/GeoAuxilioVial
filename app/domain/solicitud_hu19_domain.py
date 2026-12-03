"""Persistencia de los datos de cotización de HU-19."""
from datetime import datetime

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class DetalleSolicitudHU19(Base):
    __tablename__ = "hu19_detalles_solicitud"
    __table_args__ = (
        UniqueConstraint(
            "solicitud_id",
            name="uq_hu19_detalle_solicitud",
        ),
        UniqueConstraint(
            "cliente_id",
            "idempotency_key",
            name="uq_hu19_cliente_idempotencia",
        ),
        Index("ix_hu19_cliente", "cliente_id"),
    )

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    solicitud_id: Mapped[int] = mapped_column(
        ForeignKey("solicitudes_auxilio.id"),
        nullable=False,
    )
    cliente_id: Mapped[str] = mapped_column(
        String(64), nullable=False
    )
    vehiculo_id: Mapped[str] = mapped_column(
        ForeignKey("vehiculos.id"),
        nullable=False,
    )
    tipo_averia_id: Mapped[str] = mapped_column(
        ForeignKey("tipos_averia.id"),
        nullable=False,
    )
    descripcion: Mapped[str] = mapped_column(
        String(500), nullable=False
    )
    distancia_km: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    cotizacion: Mapped[object] = mapped_column(
        Numeric(14, 2), nullable=False
    )
    moneda: Mapped[str] = mapped_column(
        String(3), nullable=False
    )
    tarifario_version: Mapped[str] = mapped_column(
        String(30), nullable=False
    )
    idempotency_key: Mapped[str] = mapped_column(
        String(128), nullable=False
    )
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
