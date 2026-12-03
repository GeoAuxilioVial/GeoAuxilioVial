"""Servicio exclusivo para la creación y cotización de solicitudes HU-19."""
import math
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.errors import ErrorNegocio
from app.domain.auxilio_domain import SolicitudAuxilio
from app.domain.solicitud_hu19_domain import DetalleSolicitudHU19
from app.repositories.vehiculo_repository import VehiculoRepository
from app.repositories.parametros_auxilio_repository import ParametrosAuxilioRepository
from app.repositories.solicitud_hu19_repository import SolicitudHU19Repository
from app.services.proveedor_cercano_service import buscar_cercanos
from app.services.tarifario_service import obtener_tarifario_vigente
from app.api.schemas.solicitud_auxilio_hu19 import cotizacion_hu19_a_dict


def _identificador_propietario(cliente_id: str) -> int:
    """Convierte el sub del JWT, por ejemplo usr_001, a su identificador."""
    if not isinstance(cliente_id, str) or not cliente_id.startswith("usr_"):
        raise ErrorNegocio(401, "El identificador del cliente no es válido")

    try:
        return int(cliente_id[4:])
    except ValueError as exc:
        raise ErrorNegocio(401, "El identificador del cliente no es válido") from exc


def _roles(payload: dict) -> list[str]:
    roles = payload.get("roles")
    if isinstance(roles, list):
        return [rol for rol in roles if isinstance(rol, str)]

    rol = payload.get("rol")
    return [rol] if isinstance(rol, str) else []


def _validar_idempotencia(clave: str) -> str:
    if not isinstance(clave, str):
        raise ErrorNegocio(400, "El encabezado Idempotency-Key es obligatorio")

    clave = clave.strip()
    if not clave or len(clave) > 128:
        raise ErrorNegocio(
            422,
            "El encabezado Idempotency-Key debe contener entre 1 y 128 caracteres",
        )
    return clave


def _respuesta_existente(
    existente,
    vehiculo_id: str,
    tipo_averia_id: str,
    descripcion: str,
    latitud: float,
    longitud: float,
) -> dict:
    detalle, solicitud = existente

    mismo_contenido = (
        detalle.vehiculo_id == vehiculo_id
        and detalle.tipo_averia_id == tipo_averia_id
        and detalle.descripcion == descripcion
        and math.isclose(solicitud.latitud, latitud, abs_tol=1e-9)
        and math.isclose(solicitud.longitud, longitud, abs_tol=1e-9)
    )

    if not mismo_contenido:
        raise ErrorNegocio(
            409,
            "La clave Idempotency-Key ya fue utilizada con datos diferentes",
        )

    return cotizacion_hu19_a_dict(
        solicitud.solicitud_id,
        solicitud.estado,
        detalle.distancia_km,
        Decimal(str(detalle.cotizacion)),
        detalle.moneda,
        detalle.tarifario_version,
    )


def crear_solicitud_hu19(
    db: Session,
    entrada,
    payload: dict,
    idempotency_key: str,
) -> dict:
    cliente_id = payload.get("sub")
    propietario_id = _identificador_propietario(cliente_id)

    if not set(_roles(payload)).intersection({"CLIENTE", "ADMINISTRADOR"}):
        raise ErrorNegocio(403, "No tiene permisos para solicitar un auxilio")

    clave = _validar_idempotencia(idempotency_key)

    latitud = entrada.ubicacion.latitud
    longitud = entrada.ubicacion.longitud
    vehiculo_id = entrada.vehiculoId.strip()
    codigo_averia = entrada.tipoAveria.strip().upper()
    descripcion = entrada.descripcion.strip()

    repositorio = SolicitudHU19Repository(db)

    # Comprobar si esta petición ya fue procesada.
    tipo_existente = ParametrosAuxilioRepository(db).obtener_tipo_por_codigo(
        codigo_averia
    )

    if tipo_existente is None:
        raise ErrorNegocio(422, "El tipo de avería no existe")

    existente = repositorio.obtener_por_idempotencia(cliente_id, clave)
    if existente is not None:
        return _respuesta_existente(
            existente,
            vehiculo_id,
            tipo_existente.id,
            descripcion,
            latitud,
            longitud,
        )

    if not tipo_existente.activo:
        raise ErrorNegocio(422, "El tipo de avería está inactivo")

    # Verificar propiedad y estado del vehículo.
    vehiculo = VehiculoRepository(db).obtener_del_propietario(
        vehiculo_id,
        propietario_id,
    )

    if vehiculo is None:
        raise ErrorNegocio(
            404,
            "El vehículo no existe o no pertenece al cliente autenticado",
        )

    if not vehiculo.activo:
        raise ErrorNegocio(409, "El vehículo se encuentra inactivo")

    # Consultar el tarifario vigente.
    tarifario = obtener_tarifario_vigente(db)

    # Consultar las dos categorías existentes, sin asignar proveedores.
    candidatos = []

    for tipo_servicio in ("GRUA", "MECANICO"):
        resultado = buscar_cercanos(
            db,
            payload,
            latitud,
            longitud,
            tipo_servicio,
            settings.radio_busqueda_max_km,
        )

        proveedores = resultado.get("proveedores", [])
        if proveedores:
            proveedor = proveedores[0]
            candidatos.append(
                (float(proveedor["distanciaKm"]), tipo_servicio)
            )

    if not candidatos:
        raise ErrorNegocio(
            404,
            "No hay proveedores elegibles en la zona para cotizar el auxilio",
        )

    # Se elige la categoría del proveedor más cercano.
    distancia_km, tipo_servicio = min(
        candidatos,
        key=lambda candidato: candidato[0],
    )

    # Cotización: tarifa base + distancia * valor por kilómetro.
    tarifa_base = Decimal(str(tarifario.tarifa_base))
    valor_por_km = Decimal(str(tarifario.valor_por_km))

    importe = (
        tarifa_base + Decimal(str(distancia_km)) * valor_por_km
    ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    # Crear la solicitud principal reutilizando el modelo existente.
    solicitud = SolicitudAuxilio(
        cliente_id=cliente_id,
        tipo_servicio=tipo_servicio,
        latitud=latitud,
        longitud=longitud,
        estado="BUSCANDO_PROVEEDOR",
        version=1,
    )

    # Guardar los datos propios de HU-19 en su tabla independiente.
    detalle = DetalleSolicitudHU19(
        cliente_id=cliente_id,
        vehiculo_id=vehiculo_id,
        tipo_averia_id=tipo_existente.id,
        descripcion=descripcion,
        distancia_km=distancia_km,
        cotizacion=importe,
        moneda=tarifario.moneda,
        tarifario_version=str(tarifario.version),
        idempotency_key=clave,
    )

    try:
        solicitud, detalle = repositorio.crear(solicitud, detalle)
    except IntegrityError:
        # Puede ocurrir si dos peticiones usan simultáneamente la misma clave.
        existente = repositorio.obtener_por_idempotencia(cliente_id, clave)
        if existente is not None:
            return _respuesta_existente(
                existente,
                vehiculo_id,
                tipo_existente.id,
                descripcion,
                latitud,
                longitud,
            )
        raise ErrorNegocio(409, "No fue posible registrar la solicitud")

    return cotizacion_hu19_a_dict(
        solicitud.solicitud_id,
        solicitud.estado,
        detalle.distancia_km,
        importe,
        detalle.moneda,
        detalle.tarifario_version,
    )
