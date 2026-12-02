# Reporte de ejecución HU-04 — Parámetros de auxilio

- **Fecha:** 2026-12-01
- **Responsable:** Gestión de Integración y Testing
- **Entorno:** Python 3.12.10 (`venv`), pytest 9.2.0, SQLite (memoria + archivo para smoke)
- **Objetivo:** Validar la consulta y actualización de parámetros configurables del servicio de auxilio, incluyendo validaciones de rango y contrato de respuesta.
- **Archivo(s):** `tests/test_hu04_parametros_auxilio.py`
- **Comando:** `venv\Scripts\python.exe -m pytest tests\test_hu04_parametros_auxilio.py -v`
- **Log de evidencia:** `docs/testing/evidencias/logs/HU-04.log`

## Resultado general

- Total de casos: **15**
- PASSED: **15** | FAILED: **0** | ERROR: **0** | SKIPPED: **0**

## Casos ejecutados

| # | Caso (test) | Resultado |
|---|-------------|-----------|
| 1 | `tests/test_hu04_parametros_auxilio.py::test_consultar_catalogos_requiere_autenticacion` | PASSED |
| 2 | `tests/test_hu04_parametros_auxilio.py::test_inicializa_los_cinco_tipos_de_averia_del_alcance` | PASSED |
| 3 | `tests/test_hu04_parametros_auxilio.py::test_crear_tipo_averia_y_normalizar_codigo` | PASSED |
| 4 | `tests/test_hu04_parametros_auxilio.py::test_no_permite_codigo_duplicado` | PASSED |
| 5 | `tests/test_hu04_parametros_auxilio.py::test_solo_admin_puede_crear_actualizar_y_eliminar_tipo` | PASSED |
| 6 | `tests/test_hu04_parametros_auxilio.py::test_actualizar_tipo_existente_y_404` | PASSED |
| 7 | `tests/test_hu04_parametros_auxilio.py::test_validacion_de_campos_y_json_mal_formado` | PASSED |
| 8 | `tests/test_hu04_parametros_auxilio.py::test_delete_falla_cerrado_si_mod05_no_puede_verificar_dependencias` | PASSED |
| 9 | `tests/test_hu04_parametros_auxilio.py::test_delete_devuelve_409_si_tipo_esta_en_uso` | PASSED |
| 10 | `tests/test_hu04_parametros_auxilio.py::test_delete_permite_tipo_si_mod05_confirma_que_no_esta_en_uso` | PASSED |
| 11 | `tests/test_hu04_parametros_auxilio.py::test_reglas_fijas_se_consultan_como_no_editables` | PASSED |
| 12 | `tests/test_hu04_parametros_auxilio.py::test_no_se_puede_modificar_invariante_del_dominio` | PASSED |
| 13 | `tests/test_hu04_parametros_auxilio.py::test_regla_configurable_se_actualiza_y_se_expone` | PASSED |
| 14 | `tests/test_hu04_parametros_auxilio.py::test_usuario_no_admin_no_actualiza_reglas` | PASSED |
| 15 | `tests/test_hu04_parametros_auxilio.py::test_regla_inexistente_devuelve_404` | PASSED |

## Observaciones

- Sin defectos detectados en la ejecución.
