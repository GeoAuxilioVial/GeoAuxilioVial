import datetime as dt
import uuid

import jwt
import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.database import SessionLocal
from app.domain.usuario_domain import Usuario
from app.services.usuario_service import limpiar_intentos
from main import app

client = TestClient(app)
REGISTRO = "/api/v1/auth/registro"
LOGIN = "/api/v1/auth/login"
PASSWORD = "ClaveSegura123"
CLAVES_SOBRE = {"exito", "mensaje", "datos", "fechaHora"}


def _correo(prefijo: str = "hu08c") -> str:
    return f"{prefijo}.{uuid.uuid4().hex[:10]}@example.com"


def _datos(correo: str, password: str = PASSWORD) -> dict:
    return {
        "nombre": "Usuario HU08",
        "correo": correo,
        "password": password,
        "telefono": "+573001112233",
    }


@pytest.fixture(autouse=True)
def limpiar_datos_hu08_contrato():
    limpiar_intentos()
    yield
    limpiar_intentos()
    with SessionLocal() as db:
        for usuario in db.query(Usuario).filter(Usuario.correo.like("hu08c%")).all():
            db.delete(usuario)
        db.commit()


def test_registro_sobre_json_y_fecha_hora_con_zona():
    respuesta = client.post(REGISTRO, json=_datos(_correo()))

    assert respuesta.status_code == 201
    cuerpo = respuesta.json()
    assert set(cuerpo) == CLAVES_SOBRE
    assert cuerpo["exito"] is True
    assert cuerpo["mensaje"] == "Usuario registrado correctamente"
    assert cuerpo["datos"]["usuario"]["roles"] == ["CLIENTE"]
    assert "token" not in cuerpo["datos"]

    fecha = dt.datetime.fromisoformat(cuerpo["fechaHora"])
    assert fecha.utcoffset() == dt.timedelta(hours=-5)
    assert "password" not in respuesta.text
    assert "password_hash" not in respuesta.text


def test_login_sobre_json_token_y_expiracion_configurada():
    correo = _correo()
    client.post(REGISTRO, json=_datos(correo))

    respuesta = client.post(LOGIN, json={"correo": correo, "password": PASSWORD})

    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert set(cuerpo) == CLAVES_SOBRE
    assert cuerpo["exito"] is True
    assert cuerpo["mensaje"] == "Autenticación correcta"

    datos = cuerpo["datos"]
    assert datos["tipoToken"] == "Bearer"
    assert datos["expiraEn"] == settings.access_token_expire_minutes * 60

    payload = jwt.decode(datos["token"], settings.secret_key, algorithms=["HS256"])
    ahora = dt.datetime.now(dt.timezone.utc).timestamp()
    assert payload["sub"].startswith("usr_")
    assert payload["roles"] == ["CLIENTE"]
    assert abs(payload["exp"] - (ahora + datos["expiraEn"])) < 5
    assert "password" not in respuesta.text
    assert "password_hash" not in respuesta.text


def test_login_password_incorrecta_y_cuenta_inexistente_mismo_contrato():
    correo = _correo()
    client.post(REGISTRO, json=_datos(correo))

    incorrecta = client.post(
        LOGIN,
        json={"correo": correo, "password": "OtraClave123"},
    )
    inexistente = client.post(
        LOGIN,
        json={"correo": _correo("hu08c.inexistente"), "password": PASSWORD},
    )

    assert incorrecta.status_code == inexistente.status_code == 401
    assert incorrecta.json()["mensaje"] == inexistente.json()["mensaje"] == "Credenciales inválidas"
    assert incorrecta.json()["datos"] is None
    assert inexistente.json()["datos"] is None
    assert set(incorrecta.json()) == CLAVES_SOBRE
    assert "token" not in incorrecta.text
    assert "token" not in inexistente.text


def test_password_se_guarda_con_hash_bcrypt_y_no_en_claro():
    correo = _correo()
    respuesta = client.post(REGISTRO, json=_datos(correo))
    assert respuesta.status_code == 201

    with SessionLocal() as db:
        usuario = db.query(Usuario).filter(Usuario.correo == correo).one()
        assert usuario.password_hash != PASSWORD
        assert usuario.password_hash.startswith(("$2a$", "$2b$", "$2y$"))
        assert PASSWORD not in usuario.password_hash


def test_correo_duplicado_normalizado_no_crea_segunda_cuenta():
    correo = _correo()
    client.post(REGISTRO, json=_datos(correo))

    respuesta = client.post(REGISTRO, json=_datos(correo.upper()))

    assert respuesta.status_code == 409
    assert respuesta.json()["exito"] is False
    assert respuesta.json()["mensaje"] == "Ya existe una cuenta con el correo indicado"
    with SessionLocal() as db:
        assert db.query(Usuario).filter(Usuario.correo == correo).count() == 1


def test_validacion_422_sobre_json_con_errores():
    respuesta = client.post(REGISTRO, json=_datos("ana"))

    assert respuesta.status_code == 422
    cuerpo = respuesta.json()
    assert set(cuerpo) == CLAVES_SOBRE
    assert cuerpo["exito"] is False
    assert cuerpo["mensaje"] == "Uno o más campos no cumplen las validaciones"
    assert any(
        error["campo"] == "correo" and error["codigo"] == "FORMATO_INVALIDO"
        for error in cuerpo["datos"]["errores"]
    )


def test_limite_intentos_respuesta_429_sin_token():
    correo = _correo("hu08c.limite")

    respuesta = None
    for _ in range(5):
        respuesta = client.post(
            LOGIN,
            json={"correo": correo, "password": "OtraClave123"},
        )

    assert respuesta is not None
    assert respuesta.status_code == 429
    assert respuesta.json()["exito"] is False
    assert respuesta.json()["mensaje"] == "Demasiados intentos. Intente nuevamente más tarde"
    assert respuesta.json()["datos"]["codigo"] == "LIMITE_INTENTOS_EXCEDIDO"
    assert "token" not in respuesta.text
