import datetime as dt
import uuid

import jwt
import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.database import SessionLocal
from app.domain.usuario_domain import Usuario
from main import app


client = TestClient(app)
PERFIL = "/api/v1/perfil"
CAMPOS_PERFIL = {"id", "nombre", "correo", "telefono", "roles"}
SECRETOS = ("password", "password_hash", "token")


def _token(usuario_id: int, expiracion: dt.datetime | None = None) -> str:
	return jwt.encode(
		{
			"sub": f"usr_{usuario_id:03d}",
			"roles": ["CLIENTE"],
			"exp": expiracion or dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=1),
		},
		settings.secret_key,
		algorithm="HS256",
	)


@pytest.fixture
def perfil_hu09_contrato():
	identificador = uuid.uuid4().hex
	correo = f"hu09.contrato.{identificador}@example.com"
	correo_otro = f"hu09.contrato.otro.{identificador}@example.com"
	with SessionLocal() as db:
		usuario = Usuario(
			nombre="Usuario HU09 contrato",
			correo=correo,
			password_hash="hash-no-utilizado",
			telefono="+573001112233",
			roles="CLIENTE",
		)
		otro_usuario = Usuario(
			nombre="Otro HU09 contrato",
			correo=correo_otro,
			password_hash="hash-no-utilizado",
			telefono="+573004445566",
			roles="PROVEEDOR",
		)
		db.add_all([usuario, otro_usuario])
		db.commit()
		db.refresh(usuario)
		db.refresh(otro_usuario)
		datos = {
			"id": usuario.id,
			"otro_id": otro_usuario.id,
			"token": _token(usuario.id),
			"otro_token": _token(otro_usuario.id),
			"correo": correo,
			"correo_otro": correo_otro,
		}

	yield datos

	with SessionLocal() as db:
		db.query(Usuario).filter(Usuario.id.in_([datos["id"], datos["otro_id"]])).delete(
			synchronize_session=False
		)
		db.commit()


def _autorizacion(token: str) -> dict[str, str]:
	return {"Authorization": f"Bearer {token}"}


def _usuario_hu09(correo: str):
	with SessionLocal() as db:
		return db.query(Usuario).filter_by(correo=correo).one()


def _sobre(respuesta, status: int, exito: bool, mensaje: str):
	assert respuesta.status_code == status
	cuerpo = respuesta.json()
	assert set(cuerpo) == {"exito", "mensaje", "datos", "fechaHora"}
	assert cuerpo["exito"] is exito
	assert cuerpo["mensaje"] == mensaje
	assert dt.datetime.fromisoformat(cuerpo["fechaHora"]).utcoffset() == dt.timedelta(hours=-5)
	return cuerpo


def test_get_perfil_cumple_sobre_y_campos_permitidos(perfil_hu09_contrato):
	respuesta = client.get(
		PERFIL,
		headers=_autorizacion(perfil_hu09_contrato["token"]),
	)

	cuerpo = _sobre(respuesta, 200, True, "Perfil consultado correctamente")
	assert set(cuerpo["datos"]) == CAMPOS_PERFIL
	assert cuerpo["datos"]["id"] == f"usr_{perfil_hu09_contrato['id']:03d}"
	assert cuerpo["datos"]["correo"] == perfil_hu09_contrato["correo"]
	assert cuerpo["datos"]["roles"] == ["CLIENTE"]
	assert not any(secreto in respuesta.text for secreto in SECRETOS)


def test_put_perfil_cumple_sobre_y_persiste_solo_campos_editables(perfil_hu09_contrato):
	respuesta = client.put(
		PERFIL,
		headers=_autorizacion(perfil_hu09_contrato["token"]),
		json={"nombre": "Ana Pérez", "telefono": "+573009998877"},
	)

	cuerpo = _sobre(respuesta, 200, True, "Perfil actualizado correctamente")
	assert set(cuerpo["datos"]) == CAMPOS_PERFIL
	assert cuerpo["datos"]["nombre"] == "Ana Pérez"
	assert cuerpo["datos"]["telefono"] == "+573009998877"
	assert cuerpo["datos"]["correo"] == perfil_hu09_contrato["correo"]
	assert cuerpo["datos"]["roles"] == ["CLIENTE"]
	assert not any(secreto in respuesta.text for secreto in SECRETOS)
	usuario = _usuario_hu09(perfil_hu09_contrato["correo"])
	assert usuario.nombre == "Ana Pérez"
	assert usuario.telefono == "+573009998877"
	assert usuario.correo == perfil_hu09_contrato["correo"]
	assert usuario.roles == "CLIENTE"


def test_put_con_token_de_otra_identidad_no_modifica_perfil_ajeno(perfil_hu09_contrato):
	respuesta = client.put(
		PERFIL,
		headers=_autorizacion(perfil_hu09_contrato["otro_token"]),
		json={"nombre": "Otro Actualizado", "telefono": "+573007778899"},
	)

	cuerpo = _sobre(respuesta, 200, True, "Perfil actualizado correctamente")
	assert cuerpo["datos"]["id"] == f"usr_{perfil_hu09_contrato['otro_id']:03d}"
	assert cuerpo["datos"]["correo"] == perfil_hu09_contrato["correo_otro"]
	usuario = _usuario_hu09(perfil_hu09_contrato["correo"])
	assert usuario.nombre == "Usuario HU09 contrato"
	assert usuario.telefono == "+573001112233"


@pytest.mark.parametrize(
	"token",
	[
		None,
		"no-es-un-jwt",
		_token(1, dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=1)),
	],
	ids=["ausente", "invalido", "vencido"],
)
def test_get_perfil_sin_identidad_valida_devuelve_401_sin_datos(perfil_hu09_contrato, token):
	headers = {} if token is None else _autorizacion(token)
	respuesta = client.get(PERFIL, headers=headers)

	cuerpo = _sobre(respuesta, 401, False, "Autenticación requerida o token inválido")
	assert cuerpo["datos"] is None
	assert perfil_hu09_contrato["correo"] not in respuesta.text


def test_put_perfil_con_campos_no_editables_cumple_sobre_422_sin_cambios(
	perfil_hu09_contrato,
):
	respuesta = client.put(
		PERFIL,
		headers=_autorizacion(perfil_hu09_contrato["token"]),
		json={
			"nombre": "Nombre que no debe guardarse",
			"telefono": "+573009998877",
			"roles": ["ADMINISTRADOR"],
			"correo": "otro@example.com",
		},
	)

	cuerpo = _sobre(
		respuesta,
		422,
		False,
		"Uno o más campos no cumplen las validaciones",
	)
	errores = cuerpo["datos"]["errores"]
	assert errores
	assert all(set(error) == {"campo", "codigo", "mensaje"} for error in errores)
	assert {error["codigo"] for error in errores} == {"CAMPO_NO_EDITABLE"}
	assert {error["campo"] for error in errores} == {"roles", "correo"}
	usuario = _usuario_hu09(perfil_hu09_contrato["correo"])
	assert usuario.nombre == "Usuario HU09 contrato"
	assert usuario.telefono == "+573001112233"
	assert usuario.correo == perfil_hu09_contrato["correo"]
	assert usuario.roles == "CLIENTE"


def test_put_perfil_con_json_mal_formado_cumple_sobre_400_sin_cambios(perfil_hu09_contrato):
	respuesta = client.put(
		PERFIL,
		content=b"{",
		headers={
			**_autorizacion(perfil_hu09_contrato["token"]),
			"Content-Type": "application/json",
		},
	)

	cuerpo = _sobre(respuesta, 400, False, "Solicitud mal formada")
	assert cuerpo["datos"] is None
	usuario = _usuario_hu09(perfil_hu09_contrato["correo"])
	assert usuario.nombre == "Usuario HU09 contrato"
	assert usuario.telefono == "+573001112233"
