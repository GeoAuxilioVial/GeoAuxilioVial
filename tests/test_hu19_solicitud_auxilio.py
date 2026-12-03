import datetime as dt
import uuid
from decimal import Decimal

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.core.database import Base, get_db
from app.core.errors import ZONA
from app.domain.usuario_domain import Usuario
from app.domain.vehiculo import Vehiculo
from app.domain.zonas_cobertura_domain import ZonaCobertura
from app.domain.proveedor_domain import Proveedor
from app.domain.proveedor_hu14_domain import DatosProveedor, ProveedorZonaCobertura
from app.domain.auxilio_domain import SolicitudAuxilio, AsignacionAuxilio
from app.domain.solicitud_hu19_domain import DetalleSolicitudHU19
from app.repositories.parametros_auxilio_repository import TipoAveriaModel
from app.repositories.tipo_vehiculo_repository import TipoVehiculoModel
from app.repositories.tarifario_repository import TarifarioModel
from main import app


URL = "/api/v1/auxilio/solicitudes"
LATITUD = 7.1193
LONGITUD = -73.1227


def _token(usuario_id: str, rol: str = "CLIENTE") -> str:
    return jwt.encode(
        {
            "sub": usuario_id,
            "roles": [rol],
            "rol": rol,
            "exp": dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=1),
        },
        settings.secret_key,
        algorithm="HS256",
    )


def _headers(usuario_id: str = "usr_001", rol: str = "CLIENTE",
             clave: str = "hu19-prueba-001") -> dict:
    return {
        "Authorization": f"Bearer {_token(usuario_id, rol)}",
        "Idempotency-Key": clave,
    }


def _body(**cambios) -> dict:
    datos = {
        "vehiculoId": "veh_hu19",
        "tipoAveria": "PONCHADURA",
        "descripcion": "Pinchazo en vía urbana",
        "ubicacion": {
            "latitud": LATITUD,
            "longitud": LONGITUD,
        },
    }
    datos.update(cambios)
    return datos


@pytest.fixture
def contexto_hu19():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    overrides_anteriores = app.dependency_overrides.copy()

    def override_get_db():
        db = factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with factory() as db:
            cliente = Usuario(
                nombre="Cliente HU19",
                correo="cliente.hu19@example.com",
                password_hash="hash-prueba",
                roles="CLIENTE",
            )
            otro_cliente = Usuario(
                nombre="Otro cliente HU19",
                correo="otro.hu19@example.com",
                password_hash="hash-prueba",
                roles="CLIENTE",
            )
            db.add_all([cliente, otro_cliente])
            db.flush()

            tipo_vehiculo = TipoVehiculoModel(
                id="tv_hu19",
                codigo="AUTOMOVIL",
                nombre="Automóvil",
                categoria="LIVIANO",
                activo=True,
            )
            averia = TipoAveriaModel(
                id="ave_hu19",
                codigo="PONCHADURA",
                nombre="Ponchadura",
                activo=True,
            )
            tarifario = TarifarioModel(
                id="tar_hu19",
                version_num=1,
                moneda="COP",
                tarifa_base=Decimal("60000.00"),
                valor_por_km=Decimal("2300.00"),
                recargos=[],
                vigente=True,
            )
            db.add_all([tipo_vehiculo, averia, tarifario])
            db.flush()

            vehiculo = Vehiculo(
                id="veh_hu19",
                placa="HUL019",
                marca="Renault",
                modelo="Logan",
                anio=2021,
                kilometraje=45000,
                tipo_vehiculo_id=tipo_vehiculo.id,
                propietario_id=cliente.id,
                activo=True,
            )
            zona = ZonaCobertura(
                nombre="Zona de pruebas HU19",
                latitud_centro=LATITUD,
                longitud_centro=LONGITUD,
                radio_km=20,
                activa=True,
            )
            db.add_all([vehiculo, zona])
            db.commit()

            datos = {
                "cliente_id": cliente.usuario_id,
                "otro_cliente_id": otro_cliente.usuario_id,
                "zona_id": zona.id,
            }

        with TestClient(app, raise_server_exceptions=False) as client:
            yield {"client": client, "db": factory, **datos}

    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(overrides_anteriores)
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def _crear_proveedor(
    contexto,
    tipo: str = "GRUA",
    latitud: float = LATITUD + 0.01,
) -> int:
    with contexto["db"]() as db:
        proveedor = Proveedor(
            usuario_id=uuid.uuid4().int % 2_000_000_000,
            estado_habilitacion="HABILITADO",
            estado_operativo="DISPONIBLE",
            latitud=latitud,
            longitud=LONGITUD,
            actualizada_en=dt.datetime.now(ZONA),
        )
        db.add(proveedor)
        db.flush()

        db.add_all([
            DatosProveedor(
                proveedor_id=proveedor.id,
                nombre_comercial=f"Proveedor HU19 {proveedor.id}",
                tipo_proveedor=tipo,
            ),
            ProveedorZonaCobertura(
                proveedor_id=proveedor.id,
                zona_id=contexto["zona_id"],
            ),
        ])
        db.commit()
        return proveedor.id


def _crear_proveedores_elegibles(contexto):
    grua_id = _crear_proveedor(
        contexto, tipo="GRUA", latitud=LATITUD + 0.01
    )
    mecanico_id = _crear_proveedor(
        contexto, tipo="MECANICO", latitud=LATITUD + 0.02
    )
    return grua_id, mecanico_id


def test_crea_solicitud_y_cotizacion_con_proveedor_elegible(contexto_hu19):
    _crear_proveedores_elegibles(contexto_hu19)

    respuesta = contexto_hu19["client"].post(
        URL,
        json=_body(),
        headers=_headers(contexto_hu19["cliente_id"]),
    )

    assert respuesta.status_code == 201
    cuerpo = respuesta.json()
    assert set(cuerpo) == {"exito", "mensaje", "datos", "fechaHora"}
    assert cuerpo["exito"] is True

    datos = cuerpo["datos"]
    assert datos["solicitudId"].startswith("aux_")
    assert datos["estado"] == "BUSCANDO_PROVEEDOR"
    assert datos["distanciaKm"] > 0
    assert datos["moneda"] == "COP"
    assert datos["tarifarioVersion"] == "v1"

    cotizacion_esperada = (
        Decimal("60000.00")
        + Decimal(str(datos["distanciaKm"])) * Decimal("2300.00")
    ).quantize(Decimal("0.01"))
    assert Decimal(str(datos["cotizacion"])) == cotizacion_esperada

    with contexto_hu19["db"]() as db:
        assert db.scalar(select(func.count()).select_from(SolicitudAuxilio)) == 1
        assert db.scalar(select(func.count()).select_from(DetalleSolicitudHU19)) == 1
        assert db.scalar(select(func.count()).select_from(AsignacionAuxilio)) == 0


def test_repetir_misma_clave_y_mismo_contenido_no_duplica(contexto_hu19):
    _crear_proveedores_elegibles(contexto_hu19)
    headers = _headers(contexto_hu19["cliente_id"], clave="repeticion-001")

    primera = contexto_hu19["client"].post(URL, json=_body(), headers=headers)
    segunda = contexto_hu19["client"].post(URL, json=_body(), headers=headers)

    assert primera.status_code == 201
    assert segunda.status_code == 201
    assert segunda.json()["datos"]["solicitudId"] == primera.json()["datos"]["solicitudId"]

    with contexto_hu19["db"]() as db:
        assert db.scalar(select(func.count()).select_from(SolicitudAuxilio)) == 1
        assert db.scalar(select(func.count()).select_from(DetalleSolicitudHU19)) == 1


def test_misma_clave_con_contenido_diferente_devuelve_409(contexto_hu19):
    _crear_proveedores_elegibles(contexto_hu19)
    headers = _headers(contexto_hu19["cliente_id"], clave="conflicto-001")

    primera = contexto_hu19["client"].post(URL, json=_body(), headers=headers)
    segunda = contexto_hu19["client"].post(
        URL,
        json=_body(descripcion="Otra descripción"),
        headers=headers,
    )

    assert primera.status_code == 201
    assert segunda.status_code == 409


def test_sin_proveedores_elegibles_no_crea_solicitud(contexto_hu19):
    respuesta = contexto_hu19["client"].post(
        URL,
        json=_body(),
        headers=_headers(contexto_hu19["cliente_id"]),
    )

    assert respuesta.status_code == 404

    with contexto_hu19["db"]() as db:
        assert db.scalar(select(func.count()).select_from(SolicitudAuxilio)) == 0
        assert db.scalar(select(func.count()).select_from(DetalleSolicitudHU19)) == 0


def test_no_permite_vehiculo_de_otro_cliente(contexto_hu19):
    _crear_proveedores_elegibles(contexto_hu19)

    respuesta = contexto_hu19["client"].post(
        URL,
        json=_body(),
        headers=_headers(contexto_hu19["otro_cliente_id"]),
    )

    assert respuesta.status_code == 404


def test_no_permite_vehiculo_inactivo(contexto_hu19):
    _crear_proveedores_elegibles(contexto_hu19)

    with contexto_hu19["db"]() as db:
        vehiculo = db.get(Vehiculo, "veh_hu19")
        vehiculo.activo = False
        db.commit()

    respuesta = contexto_hu19["client"].post(
        URL,
        json=_body(),
        headers=_headers(contexto_hu19["cliente_id"]),
    )

    assert respuesta.status_code == 409


def test_rechaza_tipo_de_averia_inexistente(contexto_hu19):
    _crear_proveedores_elegibles(contexto_hu19)

    respuesta = contexto_hu19["client"].post(
        URL,
        json=_body(tipoAveria="AVERIA_INEXISTENTE"),
        headers=_headers(contexto_hu19["cliente_id"]),
    )

    assert respuesta.status_code == 422


def test_solicitud_requiere_autenticacion(contexto_hu19):
    respuesta = contexto_hu19["client"].post(
        URL,
        json=_body(),
        headers={"Idempotency-Key": "sin-token"},
    )

    assert respuesta.status_code == 401


def test_solicitud_requiere_idempotency_key(contexto_hu19):
    _crear_proveedores_elegibles(contexto_hu19)

    respuesta = contexto_hu19["client"].post(
        URL,
        json=_body(),
        headers={"Authorization": f"Bearer {_token(contexto_hu19['cliente_id'])}"},
    )

    assert respuesta.status_code == 422


def test_rechaza_tipo_de_averia_inactivo(contexto_hu19):
    with contexto_hu19["db"]() as db:
        averia = db.get(TipoAveriaModel, "ave_hu19")
        averia.activo = False
        db.commit()

    respuesta = contexto_hu19["client"].post(
        URL,
        json=_body(),
        headers=_headers(contexto_hu19["cliente_id"]),
    )

    assert respuesta.status_code == 422


def test_usuario_sin_rol_autorizado_recibe_403(contexto_hu19):
    _crear_proveedores_elegibles(contexto_hu19)

    respuesta = contexto_hu19["client"].post(
        URL,
        json=_body(),
        headers=_headers(
            contexto_hu19["cliente_id"],
            rol="PROVEEDOR",
        ),
    )

    assert respuesta.status_code == 403


def test_rechaza_idempotency_key_vacia(contexto_hu19):
    respuesta = contexto_hu19["client"].post(
        URL,
        json=_body(),
        headers=_headers(
            contexto_hu19["cliente_id"],
            clave=" ",
        ),
    )

    assert respuesta.status_code == 422


def test_rechaza_ubicacion_fuera_de_rango(contexto_hu19):
    respuesta = contexto_hu19["client"].post(
        URL,
        json=_body(
            ubicacion={
                "latitud": 100,
                "longitud": LONGITUD,
            }
        ),
        headers=_headers(contexto_hu19["cliente_id"]),
    )

    assert respuesta.status_code == 422


def test_repetir_solicitud_si_tipo_averia_fue_deshabilitado(contexto_hu19):
    _crear_proveedores_elegibles(contexto_hu19)
    headers = _headers(contexto_hu19["cliente_id"], clave="repeticion-tipo-inactivo")

    primera = contexto_hu19["client"].post(URL, json=_body(), headers=headers)
    assert primera.status_code == 201

    with contexto_hu19["db"]() as db:
        averia = db.get(TipoAveriaModel, "ave_hu19")
        averia.activo = False
        db.commit()

    segunda = contexto_hu19["client"].post(URL, json=_body(), headers=headers)

    assert segunda.status_code == 201
    assert segunda.json()["datos"]["solicitudId"] == primera.json()["datos"]["solicitudId"]

    with contexto_hu19["db"]() as db:
        assert db.scalar(select(func.count()).select_from(SolicitudAuxilio)) == 1
        assert db.scalar(select(func.count()).select_from(DetalleSolicitudHU19)) == 1
