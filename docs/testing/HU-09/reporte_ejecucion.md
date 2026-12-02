# Reporte de ejecución HU-09 — Gestión de perfiles de usuario

- **Fecha:** 2026-12-02
- **Responsable:** Gestión de Integración y Testing
- **Entorno:** Python 3.12.10 (`venv`), pytest 9.2.0, SQLite (memoria + archivo para smoke)
- **Objetivo:** Validar consulta y actualización del perfil autenticado: identidad desde el JWT, campos permitidos y editables, persistencia, rechazo de campos no editables o desconocidos, validaciones, errores 400/401/422 y sobre JSON con `fechaHora`.
- **Archivo(s):** `tests/test_perfil.py`, `tests/test_hu09_perfil_contract.py`
- **Comando:** `venv\Scripts\python.exe -m pytest tests\test_perfil.py tests\test_hu09_perfil_contract.py -v`
- **Log de evidencia:** `docs/testing/evidencias/logs/HU-09.log`

## Resultado general

- Total de casos: **30**
- PASSED: **30** | FAILED: **0** | ERROR: **0** | SKIPPED: **0**

## Casos ejecutados

| # | Caso (test) | Resultado |
|---|-------------|-----------|
| 1 | `tests/test_perfil.py::test_consulta_autorizada_devuelve_solo_perfil_del_token` | PASSED |
| 2 | `tests/test_perfil.py::test_consulta_perfil_no_devuelve_datos_de_otra_identidad` | PASSED |
| 3 | `tests/test_perfil.py::test_get_perfil_disponible_para_cada_rol[CLIENTE]` | PASSED |
| 4 | `tests/test_perfil.py::test_get_perfil_disponible_para_cada_rol[PROVEEDOR]` | PASSED |
| 5 | `tests/test_perfil.py::test_get_perfil_disponible_para_cada_rol[ADMINISTRADOR]` | PASSED |
| 6 | `tests/test_perfil.py::test_get_perfil_disponible_para_cada_rol[REVISOR]` | PASSED |
| 7 | `tests/test_perfil.py::test_get_perfil_no_expone_identidad_ni_campos_de_terceros` | PASSED |
| 8 | `tests/test_perfil.py::test_solicitud_perfil_rechazada_no_modifica_base_de_datos` | PASSED |
| 9 | `tests/test_perfil.py::test_respuestas_perfil_usan_sobre_json_estandar[get-None-200-True]` | PASSED |
| 10 | `tests/test_perfil.py::test_respuestas_perfil_usan_sobre_json_estandar[put-cuerpo1-422-False]` | PASSED |
| 11 | `tests/test_perfil.py::test_actualizacion_valida_persiste_y_devuelve_perfil_completo` | PASSED |
| 12 | `tests/test_perfil.py::test_token_ausente_no_consulta_perfil` | PASSED |
| 13 | `tests/test_perfil.py::test_token_invalido_o_vencido_no_actualiza_perfil[invalido]` | PASSED |
| 14 | `tests/test_perfil.py::test_token_invalido_o_vencido_no_actualiza_perfil[vencido]` | PASSED |
| 15 | `tests/test_perfil.py::test_campos_no_editables_se_rechazan_sin_cambios[roles-valor0]` | PASSED |
| 16 | `tests/test_perfil.py::test_campos_no_editables_se_rechazan_sin_cambios[correo-otro@example.com]` | PASSED |
| 17 | `tests/test_perfil.py::test_campo_desconocido_se_rechaza_sin_cambios` | PASSED |
| 18 | `tests/test_perfil.py::test_campo_obligatorio_ausente_se_rechaza_sin_cambios[body0-telefono]` | PASSED |
| 19 | `tests/test_perfil.py::test_campo_obligatorio_ausente_se_rechaza_sin_cambios[body1-nombre]` | PASSED |
| 20 | `tests/test_perfil.py::test_telefono_con_formato_invalido_se_rechaza_sin_cambios` | PASSED |
| 21 | `tests/test_perfil.py::test_body_con_campo_no_permitido_no_aplica_cambios_parciales` | PASSED |
| 22 | `tests/test_perfil.py::test_json_mal_formado_no_modifica_perfil` | PASSED |
| 23 | `tests/test_hu09_perfil_contract.py::test_get_perfil_cumple_sobre_y_campos_permitidos` | PASSED |
| 24 | `tests/test_hu09_perfil_contract.py::test_put_perfil_cumple_sobre_y_persiste_solo_campos_editables` | PASSED |
| 25 | `tests/test_hu09_perfil_contract.py::test_put_con_token_de_otra_identidad_no_modifica_perfil_ajeno` | PASSED |
| 26 | `tests/test_hu09_perfil_contract.py::test_get_perfil_sin_identidad_valida_devuelve_401_sin_datos[ausente]` | PASSED |
| 27 | `tests/test_hu09_perfil_contract.py::test_get_perfil_sin_identidad_valida_devuelve_401_sin_datos[invalido]` | PASSED |
| 28 | `tests/test_hu09_perfil_contract.py::test_get_perfil_sin_identidad_valida_devuelve_401_sin_datos[vencido]` | PASSED |
| 29 | `tests/test_hu09_perfil_contract.py::test_put_perfil_con_campos_no_editables_cumple_sobre_422_sin_cambios` | PASSED |
| 30 | `tests/test_hu09_perfil_contract.py::test_put_perfil_con_json_mal_formado_cumple_sobre_400_sin_cambios` | PASSED |

## Observaciones

- 30/30 casos PASSED (22 en `test_perfil.py` + 8 de contrato en `test_hu09_perfil_contract.py`).
- Se verifican el sobre JSON y `fechaHora` con zona -05:00 en GET/PUT exitosos y en 400/401/422.
- Se valida aislamiento por identidad: GET y PUT solo operan sobre el usuario del token; el PUT de otra identidad no modifica el perfil ajeno.
- El caso 500 no se automatizó porque `APP_DEBUG=true` hace que Starlette devuelva la traza en lugar del sobre; el manejador controlado existe en `app/core/errors.py` (confirmar `debug=false` en despliegue).
- Un token firmado con `sub` de usuario inexistente devuelve 404 controlado (sin datos); la historia no define un código específico para ese caso.
