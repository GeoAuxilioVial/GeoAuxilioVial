# Reporte de ejecución HU-17 — Ubicación del proveedor

- **Fecha:** 2026-12-02
- **Responsable:** Gestión de Integración y Testing
- **Entorno:** Python 3.12.10 (`venv`), pytest 9.2.0, SQLite (memoria + archivo para smoke)
- **Objetivo:** Validar la actualización de la ubicación geográfica del proveedor y la marca de tiempo/frescura usada por búsquedas cercanas.
- **Archivo(s):** `tests/test_ubicacion.py`
- **Comando:** `venv\Scripts\python.exe -m pytest tests\test_ubicacion.py -v`
- **Log de evidencia:** `docs/testing/evidencias/logs/HU-17.log`

## Resultado general

- Total de casos: **13**
- PASSED: **13** | FAILED: **0** | ERROR: **0** | SKIPPED: **0**

## Casos ejecutados

| # | Caso (test) | Resultado |
|---|-------------|-----------|
| 1 | `tests/test_ubicacion.py::test_coordenadas_validas` | PASSED |
| 2 | `tests/test_ubicacion.py::test_latitud_fuera_de_rango_conserva_ubicacion_previa` | PASSED |
| 3 | `tests/test_ubicacion.py::test_longitud_fuera_de_rango_conserva_ubicacion_previa` | PASSED |
| 4 | `tests/test_ubicacion.py::test_coordenada_ausente` | PASSED |
| 5 | `tests/test_ubicacion.py::test_precision_negativa_conserva_ubicacion_previa` | PASSED |
| 6 | `tests/test_ubicacion.py::test_json_mal_formado` | PASSED |
| 7 | `tests/test_ubicacion.py::test_usuario_cliente_sin_rol_proveedor` | PASSED |
| 8 | `tests/test_ubicacion.py::test_proveedor_no_habilitado[PENDIENTE]` | PASSED |
| 9 | `tests/test_ubicacion.py::test_proveedor_no_habilitado[SUSPENDIDO]` | PASSED |
| 10 | `tests/test_ubicacion.py::test_token_ausente` | PASSED |
| 11 | `tests/test_ubicacion.py::test_timestamp_del_cliente_se_ignora` | PASSED |
| 12 | `tests/test_ubicacion.py::test_ubicacion_persistida_para_busqueda_posterior` | PASSED |
| 13 | `tests/test_ubicacion.py::test_error_de_persistencia_no_confirma_cambio` | PASSED |

## Observaciones

- Sin defectos detectados en la ejecución.
