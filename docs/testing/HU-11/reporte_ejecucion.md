# Reporte de ejecución HU-11 — Registro de vehículos

- **Fecha:** 2026-12-02
- **Responsable:** Gestión de Integración y Testing
- **Entorno:** Python 3.12.10 (`venv`), pytest 9.2.0, SQLite (memoria + archivo para smoke)
- **Objetivo:** Validar el registro, consulta y actualización de vehículos (placa, tipo, propietario), unicidad de placa activa y validaciones de datos.
- **Archivo(s):** `tests/test_hu11_registro_vehiculos.py`
- **Comando:** `venv\Scripts\python.exe -m pytest tests\test_hu11_registro_vehiculos.py -v`
- **Log de evidencia:** `docs/testing/evidencias/logs/HU-11.log`

## Resultado general

- Total de casos: **15**
- PASSED: **15** | FAILED: **0** | ERROR: **0** | SKIPPED: **0**

## Casos ejecutados

| # | Caso (test) | Resultado |
|---|-------------|-----------|
| 1 | `tests/test_hu11_registro_vehiculos.py::test_registrar_vehiculo_valido` | PASSED |
| 2 | `tests/test_hu11_registro_vehiculos.py::test_normaliza_placa_antes_de_guardar` | PASSED |
| 3 | `tests/test_hu11_registro_vehiculos.py::test_no_registra_placa_duplicada` | PASSED |
| 4 | `tests/test_hu11_registro_vehiculos.py::test_rechaza_placa_con_formato_invalido` | PASSED |
| 5 | `tests/test_hu11_registro_vehiculos.py::test_rechaza_propietario_enviado_en_body` | PASSED |
| 6 | `tests/test_hu11_registro_vehiculos.py::test_requiere_autenticacion` | PASSED |
| 7 | `tests/test_hu11_registro_vehiculos.py::test_rechaza_tipo_de_vehiculo_inexistente` | PASSED |
| 8 | `tests/test_hu11_registro_vehiculos.py::test_actualiza_vehiculo_del_propietario` | PASSED |
| 9 | `tests/test_hu11_registro_vehiculos.py::test_actualizar_vehiculo_sin_kilometraje_conserva_valor` | PASSED |
| 10 | `tests/test_hu11_registro_vehiculos.py::test_no_actualiza_vehiculo_de_otro_propietario` | PASSED |
| 11 | `tests/test_hu11_registro_vehiculos.py::test_actualizar_vehiculo_inexistente_devuelve_404` | PASSED |
| 12 | `tests/test_hu11_registro_vehiculos.py::test_rechaza_kilometraje_negativo` | PASSED |
| 13 | `tests/test_hu11_registro_vehiculos.py::test_rechaza_anio_futuro_fuera_del_rango` | PASSED |
| 14 | `tests/test_hu11_registro_vehiculos.py::test_main_registra_routers_hu06_y_hu11_en_openapi` | PASSED |
| 15 | `tests/test_hu11_registro_vehiculos.py::test_indice_placa_activa_sqlite_permite_reutilizar_placa_inactiva` | PASSED |

## Observaciones

- 15/15 casos PASSED.
- El router `vehiculos.router` está registrado en `main.py` y su exposición se valida en OpenAPI (DEF-03 corregido, integrado y revalidado).
- `PUT` sin `kilometraje` conserva el valor anterior (DEF-04 corregido, integrado y revalidado); hay prueba de regresión.
- La unicidad de placa activa usa un índice parcial SQLite (`sqlite_where`) y fue validada para el motor del proyecto (DEF-05).
