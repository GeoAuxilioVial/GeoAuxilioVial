# Pruebas de regresión — DEF-04 y DEF-05

## Estado

Este documento reemplaza los snippets iniciales de regresión que proponían pruebas `xfail`.

Las pruebas de regresión ya fueron incorporadas en `tests/test_hu11_registro_vehiculos.py`. No se deben agregar nuevamente los snippets antiguos ni utilizar las expectativas `xfail` anteriores.

## DEF-04 — Conservar kilometraje al actualizar un vehículo

Se incorporó la prueba:

- `test_actualizar_vehiculo_sin_kilometraje_conserva_valor`

**Comportamiento validado:** cuando se actualiza un vehículo mediante `PUT` y se omite el campo `kilometraje`, se conserva el valor previamente almacenado.

## DEF-05 — Unicidad de placa activa en SQLite

Se incorporó la prueba:

- `test_indice_placa_activa_sqlite_permite_reutilizar_placa_inactiva`

**Comportamiento validado:** SQLite impide duplicar placas entre vehículos activos y permite reutilizar la placa cuando el registro anterior está inactivo.

La validación corresponde al motor SQLite utilizado por el proyecto. No representa una prueba de compatibilidad con PostgreSQL u otro motor.

## Ejecución

```powershell
py -3.12 -m pytest -v tests\test_hu11_registro_vehiculos.py
```

**Resultado de la validación:** 15 pruebas aprobadas.

## Estado de integración

Las correcciones y pruebas están en la rama `fix/qa-hu06-hu11`. Su integración en `development` sigue pendiente y corresponde a la compañera responsable de esa rama.
