# Reporte de ejecución HU-14 — Gestión de proveedores

- **Fecha:** 2026-12-01
- **Responsable:** Gestión de Integración y Testing
- **Entorno:** Python 3.12.10 (`venv`), pytest 9.2.0, SQLite (memoria + archivo para smoke)
- **Objetivo:** Validar el alta, consulta y actualización de proveedores, su relación con tipos de servicio/zonas y las validaciones de datos.
- **Archivo(s):** `tests/test_proveedores.py`
- **Comando:** `venv\Scripts\python.exe -m pytest tests\test_proveedores.py -v`
- **Log de evidencia:** `docs/testing/evidencias/logs/HU-14.log`

## Resultado general

- Total de casos: **28**
- PASSED: **28** | FAILED: **0** | ERROR: **0** | SKIPPED: **0**

## Casos ejecutados

| # | Caso (test) | Resultado |
|---|-------------|-----------|
| 1 | `tests/test_proveedores.py::test_registro_proveedor_valido_y_agrega_rol` | PASSED |
| 2 | `tests/test_proveedores.py::test_proveedor_ya_registrado_no_crea_segundo_perfil` | PASSED |
| 3 | `tests/test_proveedores.py::test_tipo_proveedor_inexistente` | PASSED |
| 4 | `tests/test_proveedores.py::test_zona_inexistente_o_inactiva_no_registra_proveedor[inexistente]` | PASSED |
| 5 | `tests/test_proveedores.py::test_zona_inexistente_o_inactiva_no_registra_proveedor[inactiva]` | PASSED |
| 6 | `tests/test_proveedores.py::test_registro_proveedor_sin_token` | PASSED |
| 7 | `tests/test_proveedores.py::test_carga_valida_pendiente_revision` | PASSED |
| 8 | `tests/test_proveedores.py::test_documento_vencido_no_se_registra` | PASSED |
| 9 | `tests/test_proveedores.py::test_fecha_vencimiento_obligatoria_si_documento_la_exige` | PASSED |
| 10 | `tests/test_proveedores.py::test_tipo_documento_no_requerido` | PASSED |
| 11 | `tests/test_proveedores.py::test_carga_sin_rol_proveedor_no_registra_documento` | PASSED |
| 12 | `tests/test_proveedores.py::test_archivo_inexistente_ajeno_o_invalido_se_rechaza[inexistente]` | PASSED |
| 13 | `tests/test_proveedores.py::test_archivo_inexistente_ajeno_o_invalido_se_rechaza[ajeno]` | PASSED |
| 14 | `tests/test_proveedores.py::test_archivo_inexistente_ajeno_o_invalido_se_rechaza[invalido]` | PASSED |
| 15 | `tests/test_proveedores.py::test_archivo_inexistente_ajeno_o_invalido_se_rechaza[formato-invalido]` | PASSED |
| 16 | `tests/test_proveedores.py::test_revision_por_revisor_persiste_auditoria` | PASSED |
| 17 | `tests/test_proveedores.py::test_rechazo_sin_motivo_no_cambia_estado` | PASSED |
| 18 | `tests/test_proveedores.py::test_decision_fuera_de_catalogo_no_cambia_estado` | PASSED |
| 19 | `tests/test_proveedores.py::test_documento_ya_revisado_no_admite_otra_decision` | PASSED |
| 20 | `tests/test_proveedores.py::test_sin_rol_revisor_no_modifica_documento` | PASSED |
| 21 | `tests/test_proveedores.py::test_habilitacion_incompleta_permanece_pendiente` | PASSED |
| 22 | `tests/test_proveedores.py::test_habilitacion_completa_al_aprobar_ultimo_documento` | PASSED |
| 23 | `tests/test_proveedores.py::test_aprobar_renovacion_reemplaza_documento_anterior` | PASSED |
| 24 | `tests/test_proveedores.py::test_documento_inexistente_devuelve_404` | PASSED |
| 25 | `tests/test_proveedores.py::test_documento_de_otro_proveedor_devuelve_404_sin_modificarlo` | PASSED |
| 26 | `tests/test_proveedores.py::test_zona_con_proveedor_no_se_puede_eliminar` | PASSED |
| 27 | `tests/test_proveedores.py::test_migracion_hu17_agrega_solo_columnas_faltantes_y_es_idempotente` | PASSED |
| 28 | `tests/test_proveedores.py::test_migracion_hu17_falla_explicita_si_no_existe_tabla` | PASSED |

## Observaciones

- El archivo `test_proveedores.py` también contiene pruebas de migración de ubicación de la HU-17; se contabilizan aquí por archivo.
