# Reporte de ejecución HU-03 — Zonas de cobertura y documentos requeridos

- **Fecha:** 2026-12-02
- **Responsable:** Gestión de Integración y Testing
- **Entorno:** Python 3.12.10 (`venv`), pytest 9.2.0, SQLite (memoria + archivo para smoke)
- **Objetivo:** Validar el CRUD de zonas de cobertura (centro, radio, estado), restricciones de autorización y la configuración de documentos requeridos por tipo de servicio.
- **Archivo(s):** `tests/test_zonas_cobertura.py`, `tests/test_documentos_requeridos.py`
- **Comando:** `venv\Scripts\python.exe -m pytest tests\test_zonas_cobertura.py tests\test_documentos_requeridos.py -v`
- **Log de evidencia:** `docs/testing/evidencias/logs/HU-03.log`

## Resultado general

- Total de casos: **29**
- PASSED: **29** | FAILED: **0** | ERROR: **0** | SKIPPED: **0**

## Casos ejecutados

| # | Caso (test) | Resultado |
|---|-------------|-----------|
| 1 | `tests/test_zonas_cobertura.py::test_listar_zonas` | PASSED |
| 2 | `tests/test_zonas_cobertura.py::test_listar_zonas_sin_datos` | PASSED |
| 3 | `tests/test_zonas_cobertura.py::test_filtrar_zonas_por_estado_activa` | PASSED |
| 4 | `tests/test_zonas_cobertura.py::test_consultar_una_zona` | PASSED |
| 5 | `tests/test_zonas_cobertura.py::test_zona_inexistente_404_mensaje_exacto` | PASSED |
| 6 | `tests/test_zonas_cobertura.py::test_configuracion_valida_persiste_centro_y_radio` | PASSED |
| 7 | `tests/test_zonas_cobertura.py::test_radio_negativo_fuera_de_rango_no_crea_zona` | PASSED |
| 8 | `tests/test_zonas_cobertura.py::test_nombre_ausente_es_obligatorio` | PASSED |
| 9 | `tests/test_zonas_cobertura.py::test_latitud_centro_fuera_de_rango` | PASSED |
| 10 | `tests/test_zonas_cobertura.py::test_longitud_centro_fuera_de_rango` | PASSED |
| 11 | `tests/test_zonas_cobertura.py::test_longitud_centro_ausente_es_obligatoria` | PASSED |
| 12 | `tests/test_zonas_cobertura.py::test_nombre_duplicado_409_con_codigo` | PASSED |
| 13 | `tests/test_zonas_cobertura.py::test_actualizar_zona_reemplaza_los_cinco_campos` | PASSED |
| 14 | `tests/test_zonas_cobertura.py::test_actualizar_zona_exige_los_cinco_campos` | PASSED |
| 15 | `tests/test_zonas_cobertura.py::test_actualizar_zona_inexistente_404_mensaje_exacto` | PASSED |
| 16 | `tests/test_zonas_cobertura.py::test_actualizar_con_nombre_duplicado_409_con_codigo` | PASSED |
| 17 | `tests/test_zonas_cobertura.py::test_rol_no_administrador_no_crea_zona` | PASSED |
| 18 | `tests/test_zonas_cobertura.py::test_token_ausente_no_crea_zona` | PASSED |
| 19 | `tests/test_zonas_cobertura.py::test_json_mal_formado_no_crea_zona` | PASSED |
| 20 | `tests/test_zonas_cobertura.py::test_eliminar_zona_sin_dependencias` | PASSED |
| 21 | `tests/test_zonas_cobertura.py::test_eliminar_zona_sin_rol_administrador_la_conserva` | PASSED |
| 22 | `tests/test_documentos_requeridos.py::test_get_grua_ok` | PASSED |
| 23 | `tests/test_documentos_requeridos.py::test_get_tipo_fuera_de_catalogo` | PASSED |
| 24 | `tests/test_documentos_requeridos.py::test_get_sin_tipo` | PASSED |
| 25 | `tests/test_documentos_requeridos.py::test_put_reemplaza_lista` | PASSED |
| 26 | `tests/test_documentos_requeridos.py::test_put_lista_vacia` | PASSED |
| 27 | `tests/test_documentos_requeridos.py::test_put_tipo_inexistente` | PASSED |
| 28 | `tests/test_documentos_requeridos.py::test_put_sin_token` | PASSED |
| 29 | `tests/test_documentos_requeridos.py::test_put_rol_no_admin` | PASSED |

## Observaciones

- Sin defectos detectados en la ejecución.
