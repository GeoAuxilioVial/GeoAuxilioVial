# Reporte de ejecución HU-18 — Proveedores cercanos

- **Fecha:** 2026-12-01
- **Responsable:** Gestión de Integración y Testing
- **Entorno:** Python 3.12.10 (`venv`), pytest 9.2.0, SQLite (memoria + archivo para smoke)
- **Objetivo:** Validar la búsqueda de proveedores candidatos por ubicación, radio, tipo de servicio, cobertura, disponibilidad y vigencia documental.
- **Archivo(s):** `tests/test_proveedores_cercanos.py`
- **Comando:** `venv\Scripts\python.exe -m pytest tests\test_proveedores_cercanos.py -v`
- **Log de evidencia:** `docs/testing/evidencias/logs/HU-18.log`

## Resultado general

- Total de casos: **20**
- PASSED: **20** | FAILED: **0** | ERROR: **0** | SKIPPED: **0**

## Casos ejecutados

| # | Caso (test) | Resultado |
|---|-------------|-----------|
| 1 | `tests/test_proveedores_cercanos.py::test_candidatos_disponibles_ordenados_y_con_datos_minimos[CLIENTE]` | PASSED |
| 2 | `tests/test_proveedores_cercanos.py::test_candidatos_disponibles_ordenados_y_con_datos_minimos[ADMINISTRADOR]` | PASSED |
| 3 | `tests/test_proveedores_cercanos.py::test_busqueda_sin_candidatos_devuelve_lista_vacia` | PASSED |
| 4 | `tests/test_proveedores_cercanos.py::test_coordenadas_fuera_de_rango_no_buscan[params0-latitud]` | PASSED |
| 5 | `tests/test_proveedores_cercanos.py::test_coordenadas_fuera_de_rango_no_buscan[params1-longitud]` | PASSED |
| 6 | `tests/test_proveedores_cercanos.py::test_radio_invalido_no_busca[0]` | PASSED |
| 7 | `tests/test_proveedores_cercanos.py::test_radio_invalido_no_busca[51.0]` | PASSED |
| 8 | `tests/test_proveedores_cercanos.py::test_tipo_servicio_fuera_de_catalogo_no_busca` | PASSED |
| 9 | `tests/test_proveedores_cercanos.py::test_parametro_obligatorio_ausente` | PASSED |
| 10 | `tests/test_proveedores_cercanos.py::test_proveedor_fuera_de_cobertura_no_aparece` | PASSED |
| 11 | `tests/test_proveedores_cercanos.py::test_proveedor_fuera_del_radio_consultado_no_aparece` | PASSED |
| 12 | `tests/test_proveedores_cercanos.py::test_busqueda_usa_centro_radio_y_estado_actual_de_zona_hu03` | PASSED |
| 13 | `tests/test_proveedores_cercanos.py::test_zona_inactiva_no_aporta_cobertura` | PASSED |
| 14 | `tests/test_proveedores_cercanos.py::test_proveedor_de_otro_tipo_no_aparece` | PASSED |
| 15 | `tests/test_proveedores_cercanos.py::test_ubicacion_desactualizada_no_aparece` | PASSED |
| 16 | `tests/test_proveedores_cercanos.py::test_proveedor_no_disponible_no_aparece_hu15` | PASSED |
| 17 | `tests/test_proveedores_cercanos.py::test_proveedor_suspendido_por_documentos_vencidos_no_aparece_hu16` | PASSED |
| 18 | `tests/test_proveedores_cercanos.py::test_proveedor_sin_calificaciones_devuelve_null` | PASSED |
| 19 | `tests/test_proveedores_cercanos.py::test_rol_revisor_no_ejecuta_busqueda` | PASSED |
| 20 | `tests/test_proveedores_cercanos.py::test_token_ausente_no_ejecuta_busqueda` | PASSED |

## Observaciones

- Incluye dependencias cruzadas con HU-03 (cobertura), HU-15 (disponibilidad) y HU-16 (documentos vencidos).
