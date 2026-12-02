from sqlalchemy import inspect, text

from app.core.database import engine


def migrar_estado_operativo_vehiculos() -> None:
    """Agrega estado_operativo sin eliminar los vehículos existentes."""

    inspector = inspect(engine)

    if "vehiculos" not in inspector.get_table_names():
        # La tabla se creará posteriormente mediante Base.metadata.create_all().
        return

    columnas = {
        columna["name"]
        for columna in inspector.get_columns("vehiculos")
    }

    if "estado_operativo" in columnas:
        return

    with engine.begin() as conexion:
        conexion.execute(
            text(
                """
                ALTER TABLE vehiculos
                ADD COLUMN estado_operativo VARCHAR(20)
                NOT NULL DEFAULT 'OPERATIVO'
                """
            )
        )
