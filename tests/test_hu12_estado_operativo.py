import pytest
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.schemas.vehiculo import VehiculoEntrada, vehiculo_a_dict
from app.core.database import Base
from app.domain.usuario_domain import Usuario
from app.domain.vehiculo import Vehiculo
from app.repositories import tipo_vehiculo_repository  # noqa: F401
from app.repositories.tipo_vehiculo_repository import TipoVehiculoRepository
from app.repositories.vehiculo_repository import VehiculoRepository


@pytest.fixture()
def contexto():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    SesionPruebas = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    db = SesionPruebas()

    usuario = Usuario(
        nombre="Cliente HU12",
        correo="cliente.hu12@example.com",
        password_hash="hash-prueba",
        roles="CLIENTE",
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)

    tipo = TipoVehiculoRepository(db).crear(
        codigo="AUTOMOVIL",
        nombre="Automóvil",
        categoria="LIVIANO",
        activo=True,
    )

    vehiculo = Vehiculo(
        placa="ABC123",
        marca="Renault",
        modelo="Logan",
        anio=2021,
        kilometraje=45000,
        tipo_vehiculo_id=tipo.id,
        propietario_id=usuario.id,
        activo=True,
    )

    db.add(vehiculo)
    db.commit()
    db.refresh(vehiculo)

    try:
        yield {"db": db, "vehiculo": vehiculo}
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_vehiculo_nuevo_inicia_como_operativo(contexto):
    vehiculo = contexto["vehiculo"]

    assert vehiculo.estado_operativo == "OPERATIVO"
    assert vehiculo.activo is True


def test_marcar_varado_actualiza_estado(contexto):
    db = contexto["db"]
    vehiculo = contexto["vehiculo"]

    resultado = VehiculoRepository(db).marcar_varado(vehiculo)

    assert resultado.estado_operativo == "VARADO"
    assert resultado.activo is True


def test_marcar_varado_no_confirma_la_transaccion(contexto):
    db = contexto["db"]
    vehiculo = contexto["vehiculo"]
    vehiculo_id = vehiculo.id

    VehiculoRepository(db).marcar_varado(vehiculo)

    assert vehiculo.estado_operativo == "VARADO"

    db.rollback()
    db.expire_all()

    vehiculo_recargado = db.get(Vehiculo, vehiculo_id)

    assert vehiculo_recargado.estado_operativo == "OPERATIVO"
    assert vehiculo_recargado.activo is True


def test_actualizar_vehiculo_conserva_estado_varado(contexto):
    db = contexto["db"]
    vehiculo = contexto["vehiculo"]
    repositorio = VehiculoRepository(db)

    repositorio.marcar_varado(vehiculo)
    db.commit()

    actualizado = repositorio.actualizar(
        vehiculo=vehiculo,
        placa="ABC123",
        marca="Renault",
        modelo="Logan",
        anio=2021,
        kilometraje=50000,
        tipo_vehiculo_id=vehiculo.tipo_vehiculo_id,
    )

    assert actualizado.estado_operativo == "VARADO"
    assert actualizado.kilometraje == 50000
    assert actualizado.activo is True


def test_serializador_incluye_estado_operativo(contexto):
    datos = vehiculo_a_dict(contexto["vehiculo"])

    assert datos["estadoOperativo"] == "OPERATIVO"


def test_cliente_no_puede_enviar_estado_operativo():
    datos = {
        "placa": "ABC123",
        "marca": "Renault",
        "modelo": "Logan",
        "anio": 2021,
        "tipoVehiculoId": "tv_123",
        "kilometraje": 45000,
        "estadoOperativo": "VARADO",
    }

    with pytest.raises(ValidationError):
        VehiculoEntrada.model_validate(datos)

def test_migracion_agrega_estado_sin_perder_vehiculos_existentes(monkeypatch):
    from sqlalchemy import inspect, text

    import app.core.migrations as migrations

    engine = create_engine("sqlite://")

    try:
        # Simula una base de datos anterior a HU-12.
        with engine.begin() as conexion:
            conexion.execute(
                text(
                    """
                    CREATE TABLE vehiculos (
                        id VARCHAR(20) PRIMARY KEY,
                        placa VARCHAR(6) NOT NULL
                    )
                    """
                )
            )
            conexion.execute(
                text(
                    """
                    INSERT INTO vehiculos (id, placa)
                    VALUES ('veh_antiguo', 'ABC123')
                    """
                )
            )

        # Ejecuta la migración sobre la base de datos de prueba.
        monkeypatch.setattr(migrations, "engine", engine)

        migrations.migrar_estado_operativo_vehiculos()

        with engine.connect() as conexion:
            vehiculo = conexion.execute(
                text(
                    """
                    SELECT id, placa, estado_operativo
                    FROM vehiculos
                    WHERE id = 'veh_antiguo'
                    """
                )
            ).mappings().one()

        assert vehiculo["placa"] == "ABC123"
        assert vehiculo["estado_operativo"] == "OPERATIVO"

        # La segunda ejecución no debe producir errores.
        migrations.migrar_estado_operativo_vehiculos()

        columnas = {
            columna["name"]
            for columna in inspect(engine).get_columns("vehiculos")
        }
        assert "estado_operativo" in columnas

    finally:
        engine.dispose()
