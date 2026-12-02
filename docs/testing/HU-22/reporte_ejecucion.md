# Reporte de ejecución HU-22 — Cierre formal del servicio de auxilio

- **Fecha:** 2026-12-02
- **Responsable:** Gestión de Integración y Testing
- **Entorno:** Python 3.12.10 (`venv`), pytest 9.2.0, SQLite (memoria + archivo para smoke)
- **Objetivo:** Validar la finalización por el proveedor y la confirmación de cierre por el cliente: autorización por rol e identidad, transiciones de estado, idempotencia/duplicados, contrato JSON, auditoría y coordinación con pagos (MOD-07).
- **Archivo(s):** `tests/test_hu22_cierre_auxilio.py`
- **Comando:** `venv\Scripts\python.exe -m pytest tests\test_hu22_cierre_auxilio.py -v`
- **Log de evidencia:** `docs/testing/evidencias/logs/HU-22.log`

## Resultado general

- Total de casos: **21**
- PASSED: **19** | FAILED: **2** | ERROR: **0** | SKIPPED: **0**

## Casos ejecutados

| # | Caso (test) | Resultado |
|---|-------------|-----------|
| 1 | `tests/test_hu22_cierre_auxilio.py::test_finalizacion_valida_registra_evento_sin_completar_solicitud` | PASSED |
| 2 | `tests/test_hu22_cierre_auxilio.py::test_finalizacion_duplicada_devuelve_409_sin_duplicar_auditoria` | PASSED |
| 3 | `tests/test_hu22_cierre_auxilio.py::test_finalizacion_requiere_rol_proveedor` | PASSED |
| 4 | `tests/test_hu22_cierre_auxilio.py::test_finalizacion_de_proveedor_ajeno_devuelve_404` | PASSED |
| 5 | `tests/test_hu22_cierre_auxilio.py::test_finalizacion_con_estado_no_aceptado_devuelve_409` | PASSED |
| 6 | `tests/test_hu22_cierre_auxilio.py::test_finalizacion_de_solicitud_inexistente_devuelve_404` | PASSED |
| 7 | `tests/test_hu22_cierre_auxilio.py::test_finalizacion_sin_token_devuelve_401` | PASSED |
| 8 | `tests/test_hu22_cierre_auxilio.py::test_cierre_confirmado_actualiza_estado_y_auditoria` | PASSED |
| 9 | `tests/test_hu22_cierre_auxilio.py::test_cierre_confirmado_incluye_estado_pago_pendiente_de_liberacion` | FAILED |
| 10 | `tests/test_hu22_cierre_auxilio.py::test_cierre_duplicado_devuelve_409_sin_segunda_auditoria` | PASSED |
| 11 | `tests/test_hu22_cierre_auxilio.py::test_cierre_antes_de_finalizacion_devuelve_409` | PASSED |
| 12 | `tests/test_hu22_cierre_auxilio.py::test_cierre_con_estado_no_cerrable_devuelve_422_segun_hu` | FAILED |
| 13 | `tests/test_hu22_cierre_auxilio.py::test_cierre_de_usuario_ajeno_devuelve_404` | PASSED |
| 14 | `tests/test_hu22_cierre_auxilio.py::test_cierre_requiere_rol_cliente` | PASSED |
| 15 | `tests/test_hu22_cierre_auxilio.py::test_cierre_con_body_invalido_devuelve_422_sin_cambios` | PASSED |
| 16 | `tests/test_hu22_cierre_auxilio.py::test_cierre_con_confirmacion_falsa_devuelve_422_sin_cambios` | PASSED |
| 17 | `tests/test_hu22_cierre_auxilio.py::test_cierre_sin_confirmacion_devuelve_422_sin_cambios` | PASSED |
| 18 | `tests/test_hu22_cierre_auxilio.py::test_cierre_de_solicitud_inexistente_devuelve_404` | PASSED |
| 19 | `tests/test_hu22_cierre_auxilio.py::test_cierre_sin_token_devuelve_401` | PASSED |
| 20 | `tests/test_hu22_cierre_auxilio.py::test_cierre_con_token_no_valido_devuelve_401[invalido]` | PASSED |
| 21 | `tests/test_hu22_cierre_auxilio.py::test_cierre_con_token_no_valido_devuelve_401[firma_incorrecta]` | PASSED |

## Observaciones

- 21 casos: 19 PASSED y 2 FAILED. Los fallos evidencian **DEF-06** (la respuesta no incluye `estadoPago` ni se integra con MOD-07) y **DEF-08** (la HU exige 422 para estado no cerrable; la implementación responde 409).
- Se validan la finalización del proveedor, el cierre por el cliente, el rol requerido, la identidad del token, la finalización previa, el estado `ACEPTADA`, la transición a `COMPLETADO`, el registro de cierre y la auditoría.
- No se implementó el cierre automático por vencimiento del plazo (**DEF-07**): no existe configuración de plazo ni tarea de expiración.
- El cierre duplicado responde 409 `TRANSICION_INVALIDA` y los 409 incluyen `datos.codigo`; la HU no define un código específico para el duplicado (observación no bloqueante).
- No existían pruebas de HU-22 en ninguna rama/ref, pese a la afirmación del programador de 14 pruebas aprobadas; este archivo fue creado por QA.
