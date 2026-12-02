# Reporte de ejecución HU-06 — Tarifario y métodos de pago

- **Fecha:** 2026-12-01
- **Responsable:** Gestión de Integración y Testing
- **Entorno:** Python 3.12.10 (`venv`), pytest 9.2.0, SQLite (memoria + archivo para smoke)
- **Objetivo:** Validar el versionado del tarifario (tarifa base, valor por km y recargos) y la consulta/actualización de métodos de pago.
- **Archivo(s):** `tests/test_hu06_tarifario_metodos_pago.py`
- **Comando:** `venv\Scripts\python.exe -m pytest tests\test_hu06_tarifario_metodos_pago.py -v`
- **Log de evidencia:** `docs/testing/evidencias/logs/HU-06.log`

## Resultado general

- Total de casos: **11**
- PASSED: **11** | FAILED: **0** | ERROR: **0** | SKIPPED: **0**

## Casos ejecutados

| # | Caso (test) | Resultado |
|---|-------------|-----------|
| 1 | `tests/test_hu06_tarifario_metodos_pago.py::test_consultar_tarifario_con_autenticacion` | PASSED |
| 2 | `tests/test_hu06_tarifario_metodos_pago.py::test_consultar_tarifario_sin_token` | PASSED |
| 3 | `tests/test_hu06_tarifario_metodos_pago.py::test_actualizar_tarifario_como_administrador` | PASSED |
| 4 | `tests/test_hu06_tarifario_metodos_pago.py::test_actualizar_tarifario_sin_permiso_admin` | PASSED |
| 5 | `tests/test_hu06_tarifario_metodos_pago.py::test_tarifario_rechaza_importes_negativos` | PASSED |
| 6 | `tests/test_hu06_tarifario_metodos_pago.py::test_tarifario_rechaza_recargos_duplicados` | PASSED |
| 7 | `tests/test_hu06_tarifario_metodos_pago.py::test_tarifario_no_acepta_datos_de_tarjeta` | PASSED |
| 8 | `tests/test_hu06_tarifario_metodos_pago.py::test_listar_metodos_pago` | PASSED |
| 9 | `tests/test_hu06_tarifario_metodos_pago.py::test_actualizar_metodo_pago` | PASSED |
| 10 | `tests/test_hu06_tarifario_metodos_pago.py::test_actualizar_metodo_pago_inexistente` | PASSED |
| 11 | `tests/test_hu06_tarifario_metodos_pago.py::test_actualizar_metodo_pago_sin_permiso_admin` | PASSED |

## Observaciones

- En la ejecución inicial, el router `tarifario_router` no estaba registrado en `main.py`; el test lo incluía manualmente, por lo que los endpoints no se exponían en la aplicación real (DEF-03). Esta situación fue corregida posteriormente en la rama `fix/qa-hu06-hu11`.
- La implementación no expone eliminación de tarifario ni de métodos de pago; la regla de no-eliminación en uso no aplica al contrato actual.

## Seguimiento posterior del QA — 2026-12-01

- Se registró `tarifario_router` en `main.py` para que los endpoints de HU-06 queden expuestos en la aplicación.
- Se incorporó una prueba de integración para verificar el registro de los routers de HU-06 y HU-11 en OpenAPI.
- La prueba de integración fue ejecutada satisfactoriamente dentro de la validación conjunta de HU-06 y HU-11.
- Las correcciones están en la rama `fix/qa-hu06-hu11` y todavía están pendientes de integración en `development`.
