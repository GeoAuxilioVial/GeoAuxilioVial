# Reporte de ejecución HU-16 — Vigencia de documentos

- **Fecha:** 2026-12-02
- **Responsable:** Gestión de Integración y Testing
- **Entorno:** Python 3.12.10 (`venv`), pytest 9.2.0, SQLite (memoria + archivo para smoke)
- **Objetivo:** Validar el control de vigencia de documentos del proveedor, el bloqueo/suspensión por vencimiento y la consulta de estado.
- **Archivo(s):** `tests/test_vigencia_documentos.py`
- **Comando:** `venv\Scripts\python.exe -m pytest tests\test_vigencia_documentos.py -v`
- **Log de evidencia:** `docs/testing/evidencias/logs/HU-16.log`

## Resultado general

- Total de casos: **16**
- PASSED: **16** | FAILED: **0** | ERROR: **0** | SKIPPED: **0**

## Casos ejecutados

| # | Caso (test) | Resultado |
|---|-------------|-----------|
| 1 | `tests/test_vigencia_documentos.py::test_consulta_documentos_devuelve_todos_los_documentos_del_proveedor` | PASSED |
| 2 | `tests/test_vigencia_documentos.py::test_renovacion_valida_conserva_documento_anterior` | PASSED |
| 3 | `tests/test_vigencia_documentos.py::test_fecha_vencida_rechaza_renovacion_sin_registro` | PASSED |
| 4 | `tests/test_vigencia_documentos.py::test_renovacion_de_documento_ajeno_devuelve_404_sin_cambios` | PASSED |
| 5 | `tests/test_vigencia_documentos.py::test_consulta_documentos_sin_autenticacion` | PASSED |
| 6 | `tests/test_vigencia_documentos.py::test_consulta_documentos_sin_rol_proveedor` | PASSED |
| 7 | `tests/test_vigencia_documentos.py::test_proveedor_con_documento_vencido_consulta_estado_y_motivo` | PASSED |
| 8 | `tests/test_vigencia_documentos.py::test_proceso_vencimiento_suspende_y_marca_no_disponible` | PASSED |
| 9 | `tests/test_vigencia_documentos.py::test_proceso_vencimiento_es_idempotente_y_no_duplica_auditoria` | PASSED |
| 10 | `tests/test_vigencia_documentos.py::test_renovacion_aprobada_reemplaza_anterior_y_no_reactiva_proveedor` | PASSED |
| 11 | `tests/test_vigencia_documentos.py::test_historial_incluye_documentos_reemplazados` | PASSED |
| 12 | `tests/test_vigencia_documentos.py::test_backoffice_consulta_documentos_para_roles_autorizados[REVISOR]` | PASSED |
| 13 | `tests/test_vigencia_documentos.py::test_backoffice_consulta_documentos_para_roles_autorizados[ADMINISTRADOR]` | PASSED |
| 14 | `tests/test_vigencia_documentos.py::test_backoffice_rechaza_rol_sin_permiso` | PASSED |
| 15 | `tests/test_vigencia_documentos.py::test_migracion_hu16_agrega_columnas_aditivamente_e_idempotente` | PASSED |
| 16 | `tests/test_vigencia_documentos.py::test_migracion_hu16_falla_si_no_existe_tabla_proveedores` | PASSED |

## Observaciones

- Sin defectos detectados en la ejecución.
