# Reporte de ejecución HU-15 — Disponibilidad del proveedor

- **Fecha:** 2026-12-01
- **Responsable:** Gestión de Integración y Testing
- **Entorno:** Python 3.12.10 (`venv`), pytest 9.2.0, SQLite (memoria + archivo para smoke)
- **Objetivo:** Validar el cambio de disponibilidad del proveedor y su efecto en la elegibilidad para asignaciones.
- **Archivo(s):** `tests/test_disponibilidad_proveedor.py`
- **Comando:** `venv\Scripts\python.exe -m pytest tests\test_disponibilidad_proveedor.py -v`
- **Log de evidencia:** `docs/testing/evidencias/logs/HU-15.log`

## Resultado general

- Total de casos: **12**
- PASSED: **12** | FAILED: **0** | ERROR: **0** | SKIPPED: **0**

## Casos ejecutados

| # | Caso (test) | Resultado |
|---|-------------|-----------|
| 1 | `tests/test_disponibilidad_proveedor.py::test_activacion_valida_persiste_estado_y_fecha` | PASSED |
| 2 | `tests/test_disponibilidad_proveedor.py::test_desactivacion_valida` | PASSED |
| 3 | `tests/test_disponibilidad_proveedor.py::test_desactivacion_permitida_para_proveedor_suspendido` | PASSED |
| 4 | `tests/test_disponibilidad_proveedor.py::test_no_puede_activarse_sin_habilitacion[SUSPENDIDO]` | PASSED |
| 5 | `tests/test_disponibilidad_proveedor.py::test_no_puede_activarse_sin_habilitacion[PENDIENTE]` | PASSED |
| 6 | `tests/test_disponibilidad_proveedor.py::test_estado_fuera_de_catalogo_se_rechaza_sin_cambios` | PASSED |
| 7 | `tests/test_disponibilidad_proveedor.py::test_campo_estado_ausente_se_rechaza_sin_cambios` | PASSED |
| 8 | `tests/test_disponibilidad_proveedor.py::test_usuario_no_proveedor_no_modifica_disponibilidad` | PASSED |
| 9 | `tests/test_disponibilidad_proveedor.py::test_token_ausente_no_modifica_disponibilidad` | PASSED |
| 10 | `tests/test_disponibilidad_proveedor.py::test_error_de_persistencia_no_confirma_cambio` | PASSED |
| 11 | `tests/test_disponibilidad_proveedor.py::test_migracion_hu15_agrega_columna_idempotente_y_conserva_datos` | PASSED |
| 12 | `tests/test_disponibilidad_proveedor.py::test_migracion_hu15_falla_si_no_existe_tabla_proveedores` | PASSED |

## Observaciones

- Sin defectos detectados en la ejecución.
