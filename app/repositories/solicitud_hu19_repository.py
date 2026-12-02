"""Repositorio exclusivo para las solicitudes de HU-19."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.auxilio_domain import SolicitudAuxilio
from app.domain.solicitud_hu19_domain import DetalleSolicitudHU19


class SolicitudHU19Repository:

    def __init__(self, db: Session):
        self.db = db

    def obtener_por_idempotencia(
        self,
        cliente_id: str,
        idempotency_key: str,
    ):
        consulta = (
            select(DetalleSolicitudHU19, SolicitudAuxilio)
            .join(
                SolicitudAuxilio,
                SolicitudAuxilio.id == DetalleSolicitudHU19.solicitud_id,
            )
            .where(
                DetalleSolicitudHU19.cliente_id == cliente_id,
                DetalleSolicitudHU19.idempotency_key == idempotency_key,
            )
        )
        resultado = self.db.execute(consulta).first()

        if resultado is None:
            return None

        return resultado[0], resultado[1]

    def crear(
        self,
        solicitud: SolicitudAuxilio,
        detalle: DetalleSolicitudHU19,
    ):
        try:
            self.db.add(solicitud)
            self.db.flush()

            detalle.solicitud_id = solicitud.id
            self.db.add(detalle)

            self.db.commit()
            self.db.refresh(solicitud)
            self.db.refresh(detalle)

            return solicitud, detalle

        except Exception:
            self.db.rollback()
            raise
