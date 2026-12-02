import datetime as dt
import uuid

import jwt
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.database import get_db
from main import app

ROLES = "/api/v1/parametros/roles"


def _admin_headers() -> dict[str, str]:
    token = jwt.encode(
        {
            "sub": "usr_900",
            "roles": ["ADMINISTRADOR"],
            "rol": "ADMINISTRADOR",
            "exp": dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=1),
        },
        settings.secret_key,
        algorithm="HS256",
    )
    return {"Authorization": f"Bearer {token}"}


def test_smoke_sqlite_archivo_roles():
    """Verifica la app real contra la BD SQLite en archivo (sin override de get_db)."""
    app.dependency_overrides.pop(get_db, None)
    client = TestClient(app)
    headers = _admin_headers()

    assert client.get("/health").status_code == 200
    assert client.get(ROLES).status_code == 401

    listado = client.get(ROLES, headers=headers)
    assert listado.status_code == 200
    assert listado.json()["exito"] is True

    codigo = f"SMOKE_{uuid.uuid4().hex[:8].upper()}"
    rol_id = None
    try:
        creado = client.post(
            ROLES,
            json={"codigo": codigo, "nombre": "Rol smoke", "activo": True},
            headers=headers,
        )
        assert creado.status_code == 201
        rol_id = creado.json()["datos"]["rolId"]

        consultado = client.get(ROLES, headers=headers).json()["datos"]
        assert any(rol["codigo"] == codigo for rol in consultado)
    finally:
        if rol_id is not None:
            assert client.delete(f"{ROLES}/{rol_id}", headers=headers).status_code == 200
