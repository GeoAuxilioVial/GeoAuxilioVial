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

- En la ejecución inicial, el router `vehiculos.router` no estaba registrado en `main.py`; el test lo incluía manualmente, por lo que los endpoints no se exponían en la aplicación real (DEF-03). Esta situación fue corregida posteriormente en la rama `fix/qa-hu06-hu11`.
- En la ejecución inicial, un `PUT` sin el campo `kilometraje` sobrescribía su valor con 0 debido al valor predeterminado del esquema (DEF-04). Se corrigió para conservar el kilometraje existente cuando el campo se omite.
- En la ejecución inicial, la unicidad de placa activa utilizaba un índice parcial específico de SQLite (`sqlite_where`), cuya validación estaba pendiente (DEF-05). Posteriormente se validó su comportamiento en SQLite, que es el motor utilizado por el proyecto.

## Seguimiento posterior del QA — 2026-12-01

- Se registró el router de vehículos en `main.py`.
- Se corrigió la actualización del vehículo para conservar el kilometraje cuando el campo se omite en el `PUT`.
- Se validó el índice parcial de unicidad de placa activa en SQLite, incluyendo la posibilidad de reutilizar una placa cuando el registro anterior está inactivo.
- Se añadieron pruebas de regresión para las correcciones y para verificar el registro de los routers en OpenAPI.
- La suite actualizada de HU-11 pasó sus 15 pruebas.
- Las correcciones están en la rama `fix/qa-hu06-hu11` y todavía están pendientes de integración en `development`.
