# Reporte de ejecución HU-02 — Tipos de vehículo

- **Fecha:** 2026-12-01
- **Responsable:** Gestión de Integración y Testing
- **Entorno:** Python 3.12.10 (`venv`), pytest 9.2.0, SQLite (memoria + archivo para smoke)
- **Objetivo:** Validar el catálogo de tipos de vehículo: listado, consulta, alta y reglas de validación/duplicidad.
- **Archivo(s):** `tests/test_hu02_tipos_vehiculo.py`
- **Comando:** `venv\Scripts\python.exe -m pytest tests\test_hu02_tipos_vehiculo.py -v`
- **Log de evidencia:** `docs/testing/evidencias/logs/HU-02.log`

## Resultado general

- Total de casos: **12**
- PASSED: **12** | FAILED: **0** | ERROR: **0** | SKIPPED: **0**

## Casos ejecutados

| # | Caso (test) | Resultado |
|---|-------------|-----------|
| 1 | `tests/test_hu02_tipos_vehiculo.py::test_consultar_requiere_autenticacion` | PASSED |
| 2 | `tests/test_hu02_tipos_vehiculo.py::test_crear_y_listar_tipo_vehiculo` | PASSED |
| 3 | `tests/test_hu02_tipos_vehiculo.py::test_normaliza_codigo_y_categoria` | PASSED |
| 4 | `tests/test_hu02_tipos_vehiculo.py::test_codigo_duplicado_no_distingue_mayusculas` | PASSED |
| 5 | `tests/test_hu02_tipos_vehiculo.py::test_solo_admin_puede_crear_actualizar_y_eliminar` | PASSED |
| 6 | `tests/test_hu02_tipos_vehiculo.py::test_validacion_de_campos_422` | PASSED |
| 7 | `tests/test_hu02_tipos_vehiculo.py::test_json_mal_formado_400` | PASSED |
| 8 | `tests/test_hu02_tipos_vehiculo.py::test_actualizar_tipo_existente_y_404` | PASSED |
| 9 | `tests/test_hu02_tipos_vehiculo.py::test_filtro_por_estado_activo` | PASSED |
| 10 | `tests/test_hu02_tipos_vehiculo.py::test_no_elimina_si_no_puede_verificar_integracion_mod02` | PASSED |
| 11 | `tests/test_hu02_tipos_vehiculo.py::test_elimina_si_mod02_confirma_que_no_esta_en_uso` | PASSED |
| 12 | `tests/test_hu02_tipos_vehiculo.py::test_no_elimina_si_mod02_confirma_que_esta_en_uso` | PASSED |

## Observaciones

- Sin defectos detectados en la ejecución.
