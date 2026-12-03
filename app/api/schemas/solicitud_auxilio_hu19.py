"""Contratos de entrada y salida de HU-19."""
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class UbicacionHU19(BaseModel):
    model_config = ConfigDict(extra="forbid")

    latitud: float = Field(ge=-90, le=90, allow_inf_nan=False)
    longitud: float = Field(ge=-180, le=180, allow_inf_nan=False)


class SolicitudAuxilioHU19Entrada(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    vehiculoId: str = Field(min_length=1, max_length=20)
    tipoAveria: str = Field(min_length=1, max_length=40)
    descripcion: str = Field(min_length=5, max_length=500)
    ubicacion: UbicacionHU19


def cotizacion_hu19_a_dict(
    solicitud_id: str,
    estado: str,
    distancia_km: float,
    cotizacion: Decimal,
    moneda: str,
    tarifario_version: str,
) -> dict:
    return {
        "solicitudId": solicitud_id,
        "estado": estado,
        "distanciaKm": round(distancia_km, 2),
        "cotizacion": float(cotizacion),
        "moneda": moneda,
        "tarifarioVersion": tarifario_version,
    }
