# Reporte de ejecución HU-20 — Asignaciones de servicio

- **Fecha:** 2026-12-02
- **Responsable:** Gestión de Integración y Testing
- **Entorno:** Python 3.12.10 (`venv`), pytest 9.2.0, SQLite (memoria + archivo para smoke)
- **Objetivo:** Validar la creación y consulta de asignaciones de servicio, reglas de expiración automática y control de estados.
- **Archivo(s):** `tests/test_asignaciones.py`
- **Comando:** `venv\Scripts\python.exe -m pytest tests\test_asignaciones.py -v`
- **Log de evidencia:** `docs/testing/evidencias/logs/HU-20.log`

## Resultado general

- Total de casos: **22**
- PASSED: **22** | FAILED: **0** | ERROR: **0** | SKIPPED: **0**

## Casos ejecutados

| # | Caso (test) | Resultado |
|---|-------------|-----------|
| 1 | `tests/test_asignaciones.py::test_aceptacion_valida_actualiza_asignacion_solicitud_y_auditoria` | PASSED |
| 2 | `tests/test_asignaciones.py::test_rechazo_vuelve_a_busqueda_y_excluye_al_proveedor_rechazado` | PASSED |
| 3 | `tests/test_asignaciones.py::test_proveedor_no_asignado_recibe_404_sin_cambios` | PASSED |
| 4 | `tests/test_asignaciones.py::test_usuario_sin_rol_proveedor_recibe_403_sin_cambios` | PASSED |
| 5 | `tests/test_asignaciones.py::test_asignacion_vencida_responde_409_y_registra_expiracion` | PASSED |
| 6 | `tests/test_asignaciones.py::test_respuesta_duplicada_conserva_la_primera` | PASSED |
| 7 | `tests/test_asignaciones.py::test_dos_respuestas_concurrentes_solo_una_se_aplica` | PASSED |
| 8 | `tests/test_asignaciones.py::test_decision_fuera_de_catalogo_no_registra_respuesta` | PASSED |
| 9 | `tests/test_asignaciones.py::test_decision_ausente_no_registra_respuesta` | PASSED |
| 10 | `tests/test_asignaciones.py::test_asignacion_inexistente_devuelve_404` | PASSED |
| 11 | `tests/test_asignaciones.py::test_token_ausente_devuelve_401_sin_cambios` | PASSED |
| 12 | `tests/test_asignaciones.py::test_json_mal_formado_devuelve_400_sin_cambios` | PASSED |
| 13 | `tests/test_asignaciones.py::test_get_detalle_devuelve_solo_campos_permitidos` | PASSED |
| 14 | `tests/test_asignaciones.py::test_get_de_asignacion_ajena_devuelve_404` | PASSED |
| 15 | `tests/test_asignaciones.py::test_get_y_post_requieren_rol_proveedor[get]` | PASSED |
| 16 | `tests/test_asignaciones.py::test_get_y_post_requieren_rol_proveedor[post]` | PASSED |
| 17 | `tests/test_asignaciones.py::test_get_requiere_token` | PASSED |
| 18 | `tests/test_asignaciones.py::test_get_expira_asignacion_vencida_de_forma_perezosa` | PASSED |
| 19 | `tests/test_asignaciones.py::test_expiracion_es_idempotente_y_audita_proveedor` | PASSED |
| 20 | `tests/test_asignaciones.py::test_asignar_siguiente_candidato_excluye_al_proveedor_expirado` | PASSED |
| 21 | `tests/test_asignaciones.py::test_sin_candidatos_transiciona_a_sin_proveedor` | PASSED |
| 22 | `tests/test_asignaciones.py::test_dos_solicitudes_concurrentes_no_asignan_al_mismo_proveedor` | PASSED |

## Observaciones

- 22/22 casos PASSED (regresión de HU-20 sobre la rama con HU-22).
