# Reporte de ejecución HU-08 — Registro e inicio de sesión con JWT

- **Fecha:** 2026-12-01
- **Responsable:** Gestión de Integración y Testing
- **Entorno:** Python 3.12.10 (`venv`), pytest 9.2.0, SQLite (memoria + archivo para smoke)
- **Objetivo:** Validar registro e inicio de sesión: validaciones, unicidad normalizada de correo, rol CLIENTE por defecto, hash adaptativo, emisión y firma de JWT con expiración, contrato JSON y errores 400/401/409/422/429 con límite de intentos.
- **Archivo(s):** `tests/test_usuario.py`, `tests/test_hu08_auth_contract.py`
- **Comando:** `venv\Scripts\python.exe -m pytest tests\test_usuario.py tests\test_hu08_auth_contract.py -v`
- **Log de evidencia:** `docs/testing/evidencias/logs/HU-08.log`

## Resultado general

- Total de casos: **25**
- PASSED: **25** | FAILED: **0** | ERROR: **0** | SKIPPED: **0**

## Casos ejecutados

| # | Caso (test) | Resultado |
|---|-------------|-----------|
| 1 | `tests/test_usuario.py::test_registro_valido` | PASSED |
| 2 | `tests/test_usuario.py::test_login_valido` | PASSED |
| 3 | `tests/test_usuario.py::test_login_requiere_correo_y_password[body0-password]` | PASSED |
| 4 | `tests/test_usuario.py::test_login_requiere_correo_y_password[body1-correo]` | PASSED |
| 5 | `tests/test_usuario.py::test_token_emitido_tiene_firma_valida_expiracion_y_se_rechaza_altera_o_expirado` | PASSED |
| 6 | `tests/test_usuario.py::test_identificadores_de_usuario_se_generan_y_son_unicos` | PASSED |
| 7 | `tests/test_usuario.py::test_registro_y_catalogo_usan_roles_vigentes` | PASSED |
| 8 | `tests/test_usuario.py::test_token_de_login_funciona_en_modulos_dependientes` | PASSED |
| 9 | `tests/test_usuario.py::test_login_password_incorrecta` | PASSED |
| 10 | `tests/test_usuario.py::test_login_cuenta_inexistente_mismo_mensaje` | PASSED |
| 11 | `tests/test_usuario.py::test_registro_correo_invalido` | PASSED |
| 12 | `tests/test_usuario.py::test_registro_password_ausente` | PASSED |
| 13 | `tests/test_usuario.py::test_registro_json_mal_formado` | PASSED |
| 14 | `tests/test_usuario.py::test_registro_intento_asignar_rol` | PASSED |
| 15 | `tests/test_usuario.py::test_registro_correo_duplicado` | PASSED |
| 16 | `tests/test_usuario.py::test_limite_intentos_login` | PASSED |
| 17 | `tests/test_usuario.py::test_password_debil` | PASSED |
| 18 | `tests/test_usuario.py::test_jwt_roles_lista` | PASSED |
| 19 | `tests/test_hu08_auth_contract.py::test_registro_sobre_json_y_fecha_hora_con_zona` | PASSED |
| 20 | `tests/test_hu08_auth_contract.py::test_login_sobre_json_token_y_expiracion_configurada` | PASSED |
| 21 | `tests/test_hu08_auth_contract.py::test_login_password_incorrecta_y_cuenta_inexistente_mismo_contrato` | PASSED |
| 22 | `tests/test_hu08_auth_contract.py::test_password_se_guarda_con_hash_bcrypt_y_no_en_claro` | PASSED |
| 23 | `tests/test_hu08_auth_contract.py::test_correo_duplicado_normalizado_no_crea_segunda_cuenta` | PASSED |
| 24 | `tests/test_hu08_auth_contract.py::test_validacion_422_sobre_json_con_errores` | PASSED |
| 25 | `tests/test_hu08_auth_contract.py::test_limite_intentos_respuesta_429_sin_token` | PASSED |

## Observaciones

- 25/25 casos PASSED (18 existentes en `test_usuario.py` + 7 de contrato en `test_hu08_auth_contract.py`).
- El bloqueo por intentos fallidos se activa en el 5.º intento (`MAX_INTENTOS_FALLIDOS=5`); confirmar si la política espera 429 en el 6.º (posible off-by-one, no bloqueante).
- Las respuestas 409 y 429 incluyen `datos.codigo` (`CORREO_DUPLICADO` / `LIMITE_INTENTOS_EXCEDIDO`); el ejemplo de referencia mostraba `datos: null`. Diferencia menor, no bloqueante.
- No se incluye el encabezado `Retry-After` en 429 (recomendado, no obligatorio en la HU).
- El límite de intentos es en memoria por proceso; no persiste entre reinicios ni se comparte entre instancias.
