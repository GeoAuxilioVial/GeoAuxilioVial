# Reporte de ejecución HU-11 — Registro de vehículos

- **Fecha:** 2026-12-01
- **Responsable:** Gestión de Integración y Testing
- **Entorno:** Python 3.12.10 (`venv`), pytest 9.2.0, SQLite (memoria + archivo para smoke)
- **Objetivo:** Validar el registro, consulta y actualización de vehículos (placa, tipo, propietario), unicidad de placa activa y validaciones de datos.
- **Archivo(s):** `tests/test_hu11_registro_vehiculos.py`
- **Comando:** `venv\Scripts\python.exe -m pytest tests\test_hu11_registro_vehiculos.py -v`
- **Log de evidencia:** `docs/testing/evidencias/logs/HU-11.log`

## Resultado general

- Total de casos: **12**
- PASSED: **12** | FAILED: **0** | ERROR: **0** | SKIPPED: **0**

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
| 9 | `tests/test_hu11_registro_vehiculos.py::test_no_actualiza_vehiculo_de_otro_propietario` | PASSED |
| 10 | `tests/test_hu11_registro_vehiculos.py::test_actualizar_vehiculo_inexistente_devuelve_404` | PASSED |
| 11 | `tests/test_hu11_registro_vehiculos.py::test_rechaza_kilometraje_negativo` | PASSED |
| 12 | `tests/test_hu11_registro_vehiculos.py::test_rechaza_anio_futuro_fuera_del_rango` | PASSED |

## Observaciones

- El router `vehiculos.router` NO está registrado en `main.py`: el test lo incluye manualmente, por lo que la suite pasa pero los endpoints no se exponen en la app real (ver **DEF-03**).
- `PUT` sin el campo `kilometraje` lo sobrescribe a 0 por el default del esquema (**DEF-04**).
- La unicidad de placa activa usa un índice parcial específico de SQLite (`sqlite_where`), no validado en el motor objetivo (**DEF-05**).
