import datetime as dt

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.core.database import Base, get_db
from app.core.errors import ZONA
from app.domain.auxilio_domain import AsignacionAuxilio, SolicitudAuxilio
from app.domain.cierre_auxilio_domain import (
	AuditoriaCierreAuxilio,
	RegistroCierreAuxilio,
)
from app.domain.proveedor_domain import Proveedor
from main import app

SOLICITUDES = "/api/v1/auxilio/solicitudes"
CLIENTE_ID = "usr_900"
CLIENTE_AJENO_ID = "usr_901"
PROVEEDOR_USUARIO_ID = 501
PROVEEDOR_AJENO_USUARIO_ID = 502


def _token(sub: str, roles: list[str]) -> str:
	return jwt.encode(
		{
			"sub": sub,
			"roles": roles,
			"rol": roles[0],
			"exp": dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=1),
		},
		settings.secret_key,
		algorithm="HS256",
	)


def _token_con_firma_invalida() -> str:
	return jwt.encode(
		{
			"sub": CLIENTE_ID,
			"roles": ["CLIENTE"],
			"rol": "CLIENTE",
			"exp": dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=1),
		},
		"otra-clave",
		algorithm="HS256",
	)


def _auth(token: str) -> dict[str, str]:
	return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def cierre_context():
	engine = create_engine(
		"sqlite://",
		connect_args={"check_same_thread": False},
		poolclass=StaticPool,
	)
	Base.metadata.create_all(bind=engine)
	factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)

	def override_get_db():
		db = factory()
		try:
			yield db
		finally:
			db.close()

	app.dependency_overrides[get_db] = override_get_db
	try:
		with TestClient(app, raise_server_exceptions=False) as client:
			yield {"db": factory, "client": client}
	finally:
		app.dependency_overrides.pop(get_db, None)
		Base.metadata.drop_all(bind=engine)
		engine.dispose()


def _crear_escenario(
	contexto,
	estado: str = "ACEPTADA",
	con_asignacion: bool = True,
	cliente_id: str = CLIENTE_ID,
) -> dict:
	with contexto["db"]() as db:
		proveedor = Proveedor(usuario_id=PROVEEDOR_USUARIO_ID)
		db.add(proveedor)
		db.flush()
		solicitud = SolicitudAuxilio(
			cliente_id=cliente_id,
			tipo_servicio="GRUA",
			latitud=7.1193,
			longitud=-73.1227,
			estado=estado,
			version=1,
		)
		db.add(solicitud)
		db.flush()
		if con_asignacion:
			ahora = dt.datetime.now(ZONA)
			db.add(
				AsignacionAuxilio(
					solicitud_id=solicitud.id,
					proveedor_id=proveedor.id,
					estado="ACEPTADA",
					decision="ACEPTAR",
					creada_en=ahora - dt.timedelta(minutes=1),
					expira_en=ahora + dt.timedelta(minutes=1),
					respondida_en=ahora,
					version=1,
				)
			)
		db.commit()
		db.refresh(solicitud)
		return {
			"solicitud_pk": solicitud.id,
			"solicitud_id": solicitud.solicitud_id,
			"proveedor_id": proveedor.id,
		}


def _crear_proveedor_ajeno(contexto) -> int:
	with contexto["db"]() as db:
		proveedor = Proveedor(usuario_id=PROVEEDOR_AJENO_USUARIO_ID)
		db.add(proveedor)
		db.commit()
		db.refresh(proveedor)
		return proveedor.id


def _token_proveedor() -> str:
	return _token(f"usr_{PROVEEDOR_USUARIO_ID}", ["PROVEEDOR"])


def _token_cliente() -> str:
	return _token(CLIENTE_ID, ["CLIENTE"])


def _finalizar(contexto, escenario, token: str | None = None, body=None):
	return contexto["client"].post(
		f"{SOLICITUDES}/{escenario['solicitud_id']}/finalizacion",
		headers=_auth(token or _token_proveedor()),
		json=body if body is not None else {"observacion": "Trabajo terminado"},
	)


def _cerrar(contexto, escenario, token: str | None = None, body=None):
	return contexto["client"].post(
		f"{SOLICITUDES}/{escenario['solicitud_id']}/cierre",
		headers=_auth(token or _token_cliente()),
		json=body if body is not None else {"confirmacionCliente": True},
	)


def _sobre(respuesta, status: int, exito: bool):
	assert respuesta.status_code == status
	cuerpo = respuesta.json()
	assert set(cuerpo) == {"exito", "mensaje", "datos", "fechaHora"}
	assert cuerpo["exito"] is exito
	assert dt.datetime.fromisoformat(cuerpo["fechaHora"]).utcoffset() == dt.timedelta(hours=-5)
	return cuerpo


def _codigo(respuesta) -> str:
	return respuesta.json()["datos"]["codigo"]


def _solicitud(contexto, escenario) -> SolicitudAuxilio:
	with contexto["db"]() as db:
		return db.get(SolicitudAuxilio, escenario["solicitud_pk"])


def _registro(contexto, escenario) -> RegistroCierreAuxilio | None:
	with contexto["db"]() as db:
		return db.scalar(
			select(RegistroCierreAuxilio).where(
				RegistroCierreAuxilio.solicitud_id == escenario["solicitud_pk"]
			)
		)


def _auditorias(contexto, escenario) -> list[AuditoriaCierreAuxilio]:
	with contexto["db"]() as db:
		return list(
			db.scalars(
				select(AuditoriaCierreAuxilio)
				.where(AuditoriaCierreAuxilio.solicitud_id == escenario["solicitud_pk"])
				.order_by(AuditoriaCierreAuxilio.id)
			)
		)


def _conteo_registros(contexto) -> int:
	with contexto["db"]() as db:
		return db.scalar(select(func.count(RegistroCierreAuxilio.id)))


def _conteo_auditorias(contexto, escenario) -> int:
	with contexto["db"]() as db:
		return db.scalar(
			select(func.count(AuditoriaCierreAuxilio.id)).where(
				AuditoriaCierreAuxilio.solicitud_id == escenario["solicitud_pk"]
			)
		)


def test_finalizacion_valida_registra_evento_sin_completar_solicitud(cierre_context):
	escenario = _crear_escenario(cierre_context)

	respuesta = _finalizar(cierre_context, escenario)
	cuerpo = _sobre(respuesta, 200, True)

	assert cuerpo["mensaje"] == "Finalizacion del servicio registrada"
	assert cuerpo["datos"]["solicitudId"] == escenario["solicitud_id"]
	assert cuerpo["datos"]["estadoServicio"] == "PENDIENTE_CONFIRMACION_CLIENTE"
	assert "proveedorFinalizoEn" in cuerpo["datos"]
	assert _solicitud(cierre_context, escenario).estado == "ACEPTADA"

	registro = _registro(cierre_context, escenario)
	assert registro is not None
	assert registro.proveedor_id == escenario["proveedor_id"]
	assert registro.observacion_proveedor == "Trabajo terminado"
	assert registro.cliente_confirmo_en is None

	auditorias = _auditorias(cierre_context, escenario)
	assert len(auditorias) == 1
	assert auditorias[0].evento == "SERVICIO_FINALIZADO"
	assert auditorias[0].rol_actor == "PROVEEDOR"
	assert auditorias[0].actor_id == f"usr_{PROVEEDOR_USUARIO_ID}"


def test_finalizacion_duplicada_devuelve_409_sin_duplicar_auditoria(cierre_context):
	escenario = _crear_escenario(cierre_context)

	assert _finalizar(cierre_context, escenario).status_code == 200
	respuesta = _finalizar(cierre_context, escenario)

	cuerpo = _sobre(respuesta, 409, False)
	assert _codigo(respuesta) == "FINALIZACION_DUPLICADA"
	assert cuerpo["mensaje"] == "La finalización del servicio ya fue registrada"
	assert _conteo_registros(cierre_context) == 1
	assert _conteo_auditorias(cierre_context, escenario) == 1


def test_finalizacion_requiere_rol_proveedor(cierre_context):
	escenario = _crear_escenario(cierre_context)

	respuesta = _finalizar(cierre_context, escenario, token=_token_cliente())

	_sobre(respuesta, 403, False)
	assert respuesta.json()["mensaje"] == "No tiene permisos para realizar esta operación"
	assert _registro(cierre_context, escenario) is None
	assert _conteo_auditorias(cierre_context, escenario) == 0


def test_finalizacion_de_proveedor_ajeno_devuelve_404(cierre_context):
	escenario = _crear_escenario(cierre_context)
	_crear_proveedor_ajeno(cierre_context)

	respuesta = _finalizar(
		cierre_context,
		escenario,
		token=_token(f"usr_{PROVEEDOR_AJENO_USUARIO_ID}", ["PROVEEDOR"]),
	)

	_sobre(respuesta, 404, False)
	assert respuesta.json()["mensaje"] == "Recurso no encontrado"
	assert _registro(cierre_context, escenario) is None
	assert _solicitud(cierre_context, escenario).estado == "ACEPTADA"


def test_finalizacion_con_estado_no_aceptado_devuelve_409(cierre_context):
	escenario = _crear_escenario(cierre_context, estado="ASIGNADA")

	respuesta = _finalizar(cierre_context, escenario)

	_sobre(respuesta, 409, False)
	assert _codigo(respuesta) == "TRANSICION_INVALIDA"
	assert _registro(cierre_context, escenario) is None
	assert _solicitud(cierre_context, escenario).estado == "ASIGNADA"


def test_finalizacion_de_solicitud_inexistente_devuelve_404(cierre_context):
	respuesta = cierre_context["client"].post(
		f"{SOLICITUDES}/aux_999/finalizacion",
		headers=_auth(_token_proveedor()),
		json={"observacion": "Trabajo terminado"},
	)

	_sobre(respuesta, 404, False)
	assert respuesta.json()["mensaje"] == "Recurso no encontrado"


def test_finalizacion_sin_token_devuelve_401(cierre_context):
	escenario = _crear_escenario(cierre_context)
	respuesta = cierre_context["client"].post(
		f"{SOLICITUDES}/{escenario['solicitud_id']}/finalizacion",
		json={"observacion": "Trabajo terminado"},
	)

	_sobre(respuesta, 401, False)
	assert respuesta.json()["mensaje"] == "Autenticación requerida o token inválido"
	assert _registro(cierre_context, escenario) is None


def test_cierre_confirmado_actualiza_estado_y_auditoria(cierre_context):
	escenario = _crear_escenario(cierre_context)
	assert _finalizar(cierre_context, escenario).status_code == 200

	respuesta = _cerrar(
		cierre_context,
		escenario,
		body={"confirmacionCliente": True, "observacion": "Servicio recibido"},
	)
	cuerpo = _sobre(respuesta, 200, True)

	assert cuerpo["datos"]["solicitudId"] == escenario["solicitud_id"]
	assert cuerpo["datos"]["estadoServicio"] == "COMPLETADO"
	assert "clienteConfirmoEn" in cuerpo["datos"]
	assert _solicitud(cierre_context, escenario).estado == "COMPLETADO"

	registro = _registro(cierre_context, escenario)
	assert registro.cliente_confirmo_id == CLIENTE_ID
	assert registro.cliente_confirmo_en is not None
	assert registro.observacion_cliente == "Servicio recibido"

	auditorias = _auditorias(cierre_context, escenario)
	assert [auditoria.evento for auditoria in auditorias] == [
		"SERVICIO_FINALIZADO",
		"SERVICIO_CONFIRMADO_Y_CERRADO",
	]
	assert auditorias[1].rol_actor == "CLIENTE"
	assert auditorias[1].actor_id == CLIENTE_ID


def test_cierre_confirmado_incluye_estado_pago_pendiente_de_liberacion(cierre_context):
	escenario = _crear_escenario(cierre_context)
	assert _finalizar(cierre_context, escenario).status_code == 200

	respuesta = _cerrar(cierre_context, escenario)
	cuerpo = _sobre(respuesta, 200, True)

	assert cuerpo["datos"]["estadoServicio"] == "COMPLETADO"
	assert cuerpo["datos"]["estadoPago"] == "PENDIENTE_LIBERACION"
	assert cuerpo["mensaje"] == "Cierre registrado; pago en proceso"


def test_cierre_duplicado_devuelve_409_sin_segunda_auditoria(cierre_context):
	escenario = _crear_escenario(cierre_context)
	assert _finalizar(cierre_context, escenario).status_code == 200
	assert _cerrar(cierre_context, escenario).status_code == 200

	respuesta = _cerrar(cierre_context, escenario)

	cuerpo = _sobre(respuesta, 409, False)
	assert "cierre" in cuerpo["mensaje"].lower()
	assert _solicitud(cierre_context, escenario).estado == "COMPLETADO"
	assert _conteo_auditorias(cierre_context, escenario) == 2


def test_cierre_antes_de_finalizacion_devuelve_409(cierre_context):
	escenario = _crear_escenario(cierre_context)

	respuesta = _cerrar(cierre_context, escenario)

	cuerpo = _sobre(respuesta, 409, False)
	assert _codigo(respuesta) == "FINALIZACION_PENDIENTE"
	assert cuerpo["mensaje"] == "El proveedor todavía no ha registrado la finalización del servicio"
	assert _solicitud(cierre_context, escenario).estado == "ACEPTADA"
	assert _conteo_auditorias(cierre_context, escenario) == 0


def test_cierre_con_estado_no_cerrable_devuelve_422_segun_hu(cierre_context):
	escenario = _crear_escenario(cierre_context, estado="BUSCANDO_PROVEEDOR")

	respuesta = _cerrar(cierre_context, escenario)

	_sobre(respuesta, 422, False)
	assert _solicitud(cierre_context, escenario).estado == "BUSCANDO_PROVEEDOR"
	assert _conteo_auditorias(cierre_context, escenario) == 0


def test_cierre_de_usuario_ajeno_devuelve_404(cierre_context):
	escenario = _crear_escenario(cierre_context)
	assert _finalizar(cierre_context, escenario).status_code == 200

	respuesta = _cerrar(
		cierre_context,
		escenario,
		token=_token(CLIENTE_AJENO_ID, ["CLIENTE"]),
	)

	_sobre(respuesta, 404, False)
	assert respuesta.json()["mensaje"] == "Recurso no encontrado"
	assert _solicitud(cierre_context, escenario).estado == "ACEPTADA"
	assert _conteo_auditorias(cierre_context, escenario) == 1


def test_cierre_requiere_rol_cliente(cierre_context):
	escenario = _crear_escenario(cierre_context)
	assert _finalizar(cierre_context, escenario).status_code == 200

	respuesta = _cerrar(cierre_context, escenario, token=_token_proveedor())

	_sobre(respuesta, 403, False)
	assert respuesta.json()["mensaje"] == "No tiene permisos para realizar esta operación"
	assert _solicitud(cierre_context, escenario).estado == "ACEPTADA"
	assert _conteo_auditorias(cierre_context, escenario) == 1


def test_cierre_con_body_invalido_devuelve_422_sin_cambios(cierre_context):
	escenario = _crear_escenario(cierre_context)
	assert _finalizar(cierre_context, escenario).status_code == 200

	respuesta = _cerrar(
		cierre_context,
		escenario,
		body={"confirmacionCliente": "si"},
	)

	cuerpo = _sobre(respuesta, 422, False)
	assert cuerpo["datos"]["errores"][0]["campo"] == "confirmacionCliente"
	assert _solicitud(cierre_context, escenario).estado == "ACEPTADA"
	assert _conteo_auditorias(cierre_context, escenario) == 1


def test_cierre_con_confirmacion_falsa_devuelve_422_sin_cambios(cierre_context):
	escenario = _crear_escenario(cierre_context)
	assert _finalizar(cierre_context, escenario).status_code == 200

	respuesta = _cerrar(
		cierre_context,
		escenario,
		body={"confirmacionCliente": False},
	)

	_sobre(respuesta, 422, False)
	assert _solicitud(cierre_context, escenario).estado == "ACEPTADA"
	assert _conteo_auditorias(cierre_context, escenario) == 1


def test_cierre_sin_confirmacion_devuelve_422_sin_cambios(cierre_context):
	escenario = _crear_escenario(cierre_context)
	assert _finalizar(cierre_context, escenario).status_code == 200

	respuesta = _cerrar(cierre_context, escenario, body={})

	cuerpo = _sobre(respuesta, 422, False)
	assert cuerpo["datos"]["errores"][0]["codigo"] == "CAMPO_OBLIGATORIO"
	assert cuerpo["datos"]["errores"][0]["campo"] == "confirmacionCliente"
	assert _solicitud(cierre_context, escenario).estado == "ACEPTADA"


def test_cierre_de_solicitud_inexistente_devuelve_404(cierre_context):
	respuesta = cierre_context["client"].post(
		f"{SOLICITUDES}/aux_999/cierre",
		headers=_auth(_token_cliente()),
		json={"confirmacionCliente": True},
	)

	_sobre(respuesta, 404, False)
	assert respuesta.json()["mensaje"] == "Recurso no encontrado"


def test_cierre_sin_token_devuelve_401(cierre_context):
	escenario = _crear_escenario(cierre_context)

	respuesta = cierre_context["client"].post(
		f"{SOLICITUDES}/{escenario['solicitud_id']}/cierre",
		json={"confirmacionCliente": True},
	)

	_sobre(respuesta, 401, False)
	assert respuesta.json()["mensaje"] == "Autenticación requerida o token inválido"
	assert _solicitud(cierre_context, escenario).estado == "ACEPTADA"


@pytest.mark.parametrize(
	"token",
	["no-es-un-jwt", _token_con_firma_invalida()],
	ids=["invalido", "firma_incorrecta"],
)
def test_cierre_con_token_no_valido_devuelve_401(cierre_context, token):
	escenario = _crear_escenario(cierre_context)
	respuesta = cierre_context["client"].post(
		f"{SOLICITUDES}/{escenario['solicitud_id']}/cierre",
		headers=_auth(token),
		json={"confirmacionCliente": True},
	)

	_sobre(respuesta, 401, False)
	assert _solicitud(cierre_context, escenario).estado == "ACEPTADA"
