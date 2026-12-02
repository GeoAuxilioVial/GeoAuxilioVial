"""Contratos de entrada y salida para HU-22."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class FinalizacionProveedorEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    observacion: str | None = Field(default=None, max_length=500)


class ConfirmacionCierreEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    confirmacionCliente: Literal[True]
    observacion: str | None = Field(default=None, max_length=500)
