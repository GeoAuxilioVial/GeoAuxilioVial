# Snippets de regresión — DEF-04 y DEF-05 (aplicación manual)

Estos tests **no se agregaron** al repositorio; quedan aquí para que los incorpores manualmente cuando lo decidas.

## Dónde pegarlos

Al final de `tests/test_hu11_registro_vehiculos.py`. Ese archivo ya importa `pytest`, `Vehiculo`, y define `URL`, `body()`, `autorizacion()` y el fixture `contexto`, así que no necesitas imports nuevos.

## Código

```python
@pytest.mark.xfail(
    reason="DEF-04: PUT sin kilometraje lo sobrescribe a 0 (pendiente correccion)",
    strict=True,
)
def test_put_sin_kilometraje_conserva_valor_existente(contexto):
    cliente = contexto["client"]
    headers = autorizacion(contexto["token"])

    creado = cliente.post(
        URL,
        json=body(contexto["tipo_id"], kilometraje=15000),
        headers=headers,
    )
    assert creado.status_code == 201
    vehiculo_id = creado.json()["datos"]["vehiculoId"]

    payload_sin_km = body(contexto["tipo_id"])
    payload_sin_km.pop("kilometraje")

    actualizado = cliente.put(
        f"{URL}/{vehiculo_id}",
        json=payload_sin_km,
        headers=headers,
    )

    assert actualizado.status_code == 200
    assert actualizado.json()["datos"]["kilometraje"] == 15000


@pytest.mark.xfail(
    reason="DEF-05: indice de placa usa sqlite_where; no garantiza unicidad en motor objetivo",
    strict=True,
)
def test_indice_placa_activa_no_depende_de_sqlite():
    indices = {indice.name: indice for indice in Vehiculo.__table__.indexes}
    indice = indices["uq_vehiculos_placa_activa"]

    assert indice.dialect_options["sqlite"].get("where") is None
```

## Comportamiento esperado

- **Hoy:** ambos tests fallan por el defecto y se reportan como `xfailed` (la suite sigue en verde salvo el fallo intencional de HU-01).
- **Después de la corrección:** pasan y se reportan como `XPASS`. Con `strict=True`, `pytest` los marca como fallo para recordarte quitar el `xfail`.
- **DEF-04:** el test espera que un `PUT` sin `kilometraje` conserve el valor previo. Si el equipo decide que `PUT` exige el campo, cambia el test para esperar `422` y documenta la decisión.
- **DEF-05:** el test verifica que el índice de placa no dependa de la opción exclusiva de SQLite. Si el equipo migra a `postgresql_where`, el test pasa; además conviene ejecutar la suite de HU-11 contra el motor real cuando esté disponible.

## Ejecutar solo estos casos

```powershell
venv\Scripts\python.exe -m pytest tests\test_hu11_registro_vehiculos.py -k "put_sin_kilometraje or indice_placa" -v
```
