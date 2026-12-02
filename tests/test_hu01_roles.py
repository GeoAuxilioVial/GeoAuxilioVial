import datetime as dt

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.core.database import Base, get_db
from app.domain.rol import Rol
from app.domain.usuario_domain import Usuario
from main import app

ROLES = "/api/v1/parametros/roles"


def _token(roles: list[str]) -> str:
    return jwt.encode(
        {
            "sub": "usr_900",
            "roles": roles,
            "rol": roles[0] if roles else None,
            "exp": dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=1),
        },
        settings.secret_key,
        algorithm="HS256",
    )


def _headers(*roles: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {_token(list(roles))}"}


@pytest.fixture()
def contexto():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    Sesion = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    overrides_anteriores = app.dependency_overrides.copy()

    def override_db():
        db = Sesion()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_db

    with Sesion() as db:
        for codigo, nombre in (
            ("ADMINISTRADOR", "Administrador"),
            ("CLIENTE", "Cliente"),
            ("PROVEEDOR", "Proveedor"),
        ):
            db.add(Rol(codigo=codigo, nombre=nombre, descripcion="Rol base", activo=True))
        db.commit()

    try:
        yield TestClient(app), Sesion
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(overrides_anteriores)


def _crear_rol(client, codigo="AUTORIDAD_TEST", nombre="Autoridad de prueba"):
    return client.post(
        ROLES,
        json={"codigo": codigo, "nombre": nombre, "descripcion": "Prueba HU-01", "activo": True},
        headers=_headers("ADMINISTRADOR"),
    )


def test_listar_roles_requiere_autenticacion(contexto):
    client, _ = contexto
    r = client.get(ROLES)
    assert r.status_code == 401
    cuerpo = r.json()
    assert cuerpo["exito"] is False
    assert set(cuerpo) == {"exito", "mensaje", "datos", "fechaHora"}


def test_listar_roles_con_autenticacion(contexto):
    client, _ = contexto
    r = client.get(ROLES, headers=_headers("CLIENTE"))
    assert r.status_code == 200
    cuerpo = r.json()
    assert cuerpo["exito"] is True
    codigos = {rol["codigo"] for rol in cuerpo["datos"]}
    assert {"ADMINISTRADOR", "CLIENTE", "PROVEEDOR"} <= codigos


def test_admin_crea_rol_valido_y_persiste(contexto):
    client, Sesion = contexto
    r = _crear_rol(client)
    assert r.status_code == 201
    cuerpo = r.json()
    assert cuerpo["exito"] is True
    assert cuerpo["datos"]["codigo"] == "AUTORIDAD_TEST"
    assert cuerpo["datos"]["rolId"].startswith("rol_")
    with Sesion() as db:
        assert db.query(Rol).filter(Rol.codigo == "AUTORIDAD_TEST").count() == 1


def test_codigo_duplicado_devuelve_409(contexto):
    client, Sesion = contexto
    assert _crear_rol(client, codigo="AUTORIDAD_TEST").status_code == 201
    r = _crear_rol(client, codigo="AUTORIDAD_TEST")
    assert r.status_code == 409
    assert r.json()["exito"] is False
    with Sesion() as db:
        assert db.query(Rol).filter(Rol.codigo == "AUTORIDAD_TEST").count() == 1


def test_campos_invalidos_devuelve_422(contexto):
    client, _ = contexto
    r = client.post(ROLES, json={"nombre": "Sin código"}, headers=_headers("ADMINISTRADOR"))
    assert r.status_code == 422
    cuerpo = r.json()
    assert cuerpo["exito"] is False
    campos = {e["campo"] for e in cuerpo["datos"]["errores"]}
    assert "codigo" in campos

    r = client.post(
        ROLES,
        json={"codigo": "minusculas", "nombre": "Formato inválido"},
        headers=_headers("ADMINISTRADOR"),
    )
    assert r.status_code == 422


def test_json_mal_formado_devuelve_400(contexto):
    client, _ = contexto
    r = client.post(
        ROLES,
        content="{no-es-json",
        headers={**_headers("ADMINISTRADOR"), "Content-Type": "application/json"},
    )
    assert r.status_code == 400
    assert r.json()["exito"] is False


def test_no_admin_no_puede_crear_rol(contexto):
    client, Sesion = contexto
    r = client.post(
        ROLES,
        json={"codigo": "AUTORIDAD_TEST", "nombre": "Autoridad"},
        headers=_headers("CLIENTE"),
    )
    assert r.status_code == 403
    with Sesion() as db:
        assert db.query(Rol).filter(Rol.codigo == "AUTORIDAD_TEST").count() == 0


def test_admin_actualiza_rol_valido(contexto):
    client, Sesion = contexto
    creado = _crear_rol(client).json()["datos"]
    r = client.put(
        f"{ROLES}/{creado['rolId']}",
        json={"codigo": "AUTORIDAD_TEST", "nombre": "Nombre actualizado", "activo": False},
        headers=_headers("ADMINISTRADOR"),
    )
    assert r.status_code == 200
    assert r.json()["datos"]["nombre"] == "Nombre actualizado"
    with Sesion() as db:
        rol = db.query(Rol).filter(Rol.codigo == "AUTORIDAD_TEST").one()
        assert rol.nombre == "Nombre actualizado"
        assert rol.activo is False


def test_actualizar_rol_inexistente_devuelve_404(contexto):
    client, _ = contexto
    r = client.put(
        f"{ROLES}/rol_999",
        json={"codigo": "AUTORIDAD_TEST", "nombre": "Nombre válido"},
        headers=_headers("ADMINISTRADOR"),
    )
    assert r.status_code == 404


def test_actualizar_a_codigo_duplicado_devuelve_409(contexto):
    client, _ = contexto
    primero = _crear_rol(client, codigo="AUTORIDAD_UNO").json()["datos"]
    _crear_rol(client, codigo="AUTORIDAD_DOS")
    r = client.put(
        f"{ROLES}/{primero['rolId']}",
        json={"codigo": "AUTORIDAD_DOS", "nombre": "Duplicado"},
        headers=_headers("ADMINISTRADOR"),
    )
    assert r.status_code == 409


def test_no_admin_no_actualiza_ni_elimina(contexto):
    client, Sesion = contexto
    rol = client.get(ROLES, headers=_headers("ADMINISTRADOR")).json()["datos"][0]
    assert client.put(
        f"{ROLES}/{rol['rolId']}",
        json={"codigo": rol["codigo"], "nombre": "Hack"},
        headers=_headers("CLIENTE"),
    ).status_code == 403
    assert client.delete(f"{ROLES}/{rol['rolId']}", headers=_headers("CLIENTE")).status_code == 403
    with Sesion() as db:
        assert db.get(Rol, int(rol["rolId"].replace("rol_", ""))).nombre != "Hack"


def test_eliminar_rol_sin_uso(contexto):
    client, Sesion = contexto
    creado = _crear_rol(client, codigo="AUTORIDAD_BORRABLE").json()["datos"]
    r = client.delete(f"{ROLES}/{creado['rolId']}", headers=_headers("ADMINISTRADOR"))
    assert r.status_code == 200
    with Sesion() as db:
        assert db.query(Rol).filter(Rol.codigo == "AUTORIDAD_BORRABLE").count() == 0


def test_eliminar_rol_inexistente_devuelve_404(contexto):
    client, _ = contexto
    r = client.delete(f"{ROLES}/rol_999", headers=_headers("ADMINISTRADOR"))
    assert r.status_code == 404


def test_sobre_json_contrato(contexto):
    client, _ = contexto
    cuerpo = client.get(ROLES, headers=_headers("ADMINISTRADOR")).json()
    assert isinstance(cuerpo["exito"], bool)
    assert isinstance(cuerpo["mensaje"], str)
    assert isinstance(cuerpo["datos"], (list, dict))
    fecha = dt.datetime.fromisoformat(cuerpo["fechaHora"])
    assert fecha.tzinfo is not None


def test_no_elimina_rol_en_uso_por_usuario_activo_rn09(contexto):
    client, Sesion = contexto
    with Sesion() as db:
        rol = db.query(Rol).filter(Rol.codigo == "CLIENTE").one()
        rol_id = rol.rol_id
        db.add(
            Usuario(
                nombre="Cliente activo",
                correo="cliente.activo.hu01@example.com",
                password_hash="hash-prueba",
                roles="CLIENTE",
            )
        )
        db.commit()

    r = client.delete(f"{ROLES}/{rol_id}", headers=_headers("ADMINISTRADOR"))
    assert r.status_code == 409, (
        "RN-09: un rol en uso por usuarios activos no debe eliminarse. "
        f"Se obtuvo {r.status_code}. Revisar contar_usuarios_activos (stub devuelve 0)."
    )
    with Sesion() as db:
        assert db.query(Rol).filter(Rol.codigo == "CLIENTE").count() == 1
