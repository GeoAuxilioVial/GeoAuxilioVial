# Reporte de defectos — GeoAuxilioVial

- **Fecha:** 2026-12-02
- **Responsable:** Gestión de Integración y Testing
- **Alcance:** HU-01, HU-02, HU-03, HU-04, HU-06, HU-08, HU-09, HU-11, HU-14, HU-15, HU-16, HU-17, HU-18, HU-20 y HU-22
- **Nota:** este reporte conserva los hallazgos originales del QA e incorpora el seguimiento posterior. Las correcciones de DEF-03, DEF-04 y DEF-05 ya están integradas en `development` y fueron revalidadas por QA el 2026-12-02. DEF-01, DEF-02, DEF-06, DEF-07 y DEF-08 siguen pendientes.

## Resumen

| ID | Severidad | Tipo | HU | Título | Evidencia |
|----|-----------|------|----|--------|-----------|
| DEF-01 | Alta | Entorno / CI | Transversal | `.venv` con Python 3.14 no puede colectar la suite | `evidencias/logs/entorno_python314.log` |
| DEF-02 | Alta | Funcional / Regla de negocio | HU-01 | Se elimina un rol en uso porque `contar_usuarios_activos` retorna 0 (RN-09) | `evidencias/logs/HU-01.log` |
| DEF-03 | Alta | Integración | HU-06 / HU-11 | Routers no registrados en `main.py` | Corregido, integrado y revalidado; `reverificacion_HU-06_HU-11.log` |
| DEF-04 | Media | Integridad de datos | HU-11 | `PUT` sin `kilometraje` sobrescribía el valor a 0 | Corregido, integrado y revalidado; `reverificacion_defectos_HU-06_HU-11.log` |
| DEF-05 | Media | Persistencia | HU-11 | Unicidad de placa activa mediante índice parcial SQLite | Validado, integrado y revalidado; `reverificacion_HU-06_HU-11.log` |
| DEF-06 | Alta | Integración / Contrato | HU-22 | El cierre no expone `estadoPago` ni solicita a MOD-07 la liberación/captura | `evidencias/logs/HU-22.log` |
| DEF-07 | Alta | Funcional / Regla de negocio | HU-22 | No se implementa el cierre automático por vencimiento del plazo | Revisión de código/configuración |
| DEF-08 | Media | Contrato | HU-22 | Estado no cerrable: la HU espera 422 y la implementación responde 409 | `evidencias/logs/HU-22.log` |

---

## DEF-01 — Entorno `.venv` (Python 3.14) incompatible con SQLAlchemy 2.0.30

- **Severidad:** Alta (bloquea la ejecución de la suite y un pipeline de CI)
- **HU:** Transversal
- **Componente:** entorno de pruebas / dependencias
- **Evidencia:** `docs/testing/evidencias/logs/entorno_python314.log`

**Descripción:** al ejecutar `pytest` con el `.venv` provisto (Python 3.14.3) la colección se interrumpe en los 16 módulos de prueba con `TypeError: Can't replace canonical symbol for '__firstlineno__' with new int value 615`, originado en SQLAlchemy 2.0.30.

**Esperado:** la suite colecta y ejecuta con el entorno documentado del proyecto.

**Obtenido:** `16 errors during collection`, 0 pruebas ejecutadas.

**Causa probable:** SQLAlchemy 2.0.30 no es compatible con Python 3.14; requiere una versión de Python soportada (3.11/3.12) o una versión más reciente de SQLAlchemy.

**Workaround aplicado por QA:** se ejecutó con `venv\Scripts\python.exe` (Python 3.12.10) tras instalar `requirements.txt`; con ello la suite colecta y ejecuta.

**Recomendación:**
1. Fijar la versión de Python del proyecto (p. ej. `3.12`) en `runtime.txt`/`pyproject.toml`/imagen de CI.
2. Actualizar SQLAlchemy a una versión compatible con la versión de Python objetivo.
3. Documentar el intérprete válido en el README de desarrollo.

---

## DEF-02 — HU-01 / RN-09: `contar_usuarios_activos` es un stub y permite eliminar roles en uso

- **Severidad:** Alta (integridad referencial y regla de negocio RN-09)
- **HU:** HU-01 (regla transversal aplicable a HU-02, HU-04 y HU-06)
- **Componente:** `app/repositories/rol_repository.py:31`
- **Evidencia:** `docs/testing/evidencias/logs/HU-01.log` → `test_no_elimina_rol_en_uso_por_usuario_activo_rn09` FAILED

**Descripción:** `contar_usuarios_activos()` contiene un `TODO` y retorna siempre `0`. En consecuencia, el endpoint `DELETE /api/v1/parametros/roles/{id}` elimina roles que tienen usuarios activos asociados.

**Esperado:** si el rol está en uso por al menos un usuario activo, responder `409` y conservar el rol.

**Obtenido:** responde `200` y elimina el rol (caso de prueba con usuario activo asociado al rol `CLIENTE`).

**Recomendación:**
1. Implementar el conteo real (join entre usuarios y roles) cuando exista la tabla de usuarios de MOD-01.
2. Mapear el resultado a `409` con mensaje claro en el servicio de roles.
3. Mantener el test de regresión; debe pasar cuando la regla esté implementada.

**Impacto:** pueden eliminarse roles base (`CLIENTE`, `PROVEEDOR`, etc.) dejando usuarios sin rol.

---

## DEF-03 — HU-06 / HU-11: routers no registrados en `main.py` (corregido e integrado)

- **Severidad original:** Alta
- **HU:** HU-06 y HU-11
- **Componente:** `main.py`
- **Estado actual:** Corregido, integrado en `development` y revalidado por QA.
- **Evidencia original:** `docs/testing/evidencias/logs/router_registro.log`
- **Evidencia de corrección:** `tests/test_hu11_registro_vehiculos.py::test_main_registra_routers_hu06_y_hu11_en_openapi`
- **Evidencia de reverificación:** `docs/testing/evidencias/logs/reverificacion_defectos_HU-06_HU-11.log`, `router_registro_verificacion.log`

**Descripción original:** la aplicación no registraba los routers de tarifario ni de vehículos. Los tests iniciales podían pasar porque incluían los routers manualmente.

**Corrección realizada e integrada:**
1. Se registró `tarifario_router.router` en `main.py`.
2. Se registró `vehiculos.router` en `main.py`.
3. Se agregó la inicialización de HU-06 mediante `inicializar_hu06()`.
4. Se eliminó la inclusión manual del router HU-11 en su prueba para verificar la integración real.
5. Se agregó una prueba que comprueba la presencia de las rutas de HU-06 y HU-11 en OpenAPI.

**Validación (2026-12-02):** HU-06 **11/11 PASSED**, HU-11 **15/15 PASSED** y ejecución conjunta **26/26 PASSED**. La prueba de OpenAPI confirma `/api/v1/parametros/tarifario`, `/api/v1/vehiculos` y `/api/v1/vehiculos/{vehiculoId}`.

**Resultado:** los endpoints están registrados y expuestos en la aplicación principal integrada en `development`. DEF-03 cerrado.

---

## DEF-04 — HU-11: PUT sin `kilometraje` sobrescribía el valor a 0 (corregido e integrado)

- **Severidad original:** Media
- **HU:** HU-11
- **Componente:** `app/api/schemas/vehiculo.py`, `app/services/vehiculo_service.py`, `app/repositories/vehiculo_repository.py`
- **Estado actual:** Corregido, integrado en `development` y revalidado por QA.
- **Evidencia:** `tests/test_hu11_registro_vehiculos.py::test_actualizar_vehiculo_sin_kilometraje_conserva_valor`
- **Evidencia de reverificación:** `docs/testing/evidencias/logs/reverificacion_defectos_HU-06_HU-11.log`

**Descripción original:** el esquema de entrada utilizaba `default=0` para el kilometraje. Al actualizar un vehículo sin enviar ese campo, se podía sobrescribir el valor anterior.

**Corrección realizada e integrada:**
1. Se separó el esquema de actualización del esquema de creación.
2. El kilometraje es opcional en la actualización.
3. El servicio y el repositorio conservan el valor anterior cuando no se envía el campo.
4. Se agregó una prueba de regresión que verifica que un kilometraje de 45000 permanece sin cambios.

**Validación (2026-12-02):** la prueba de regresión pasa; un vehículo con kilometraje 45000 conserva ese valor tras un `PUT` sin el campo. HU-11 finaliza con **15/15 PASSED**.

**Resultado:** el valor existente se conserva cuando el cliente omite `kilometraje` en la implementación integrada en `development`. DEF-04 cerrado.

---

## DEF-05 — Unicidad de placa activa validada en SQLite (integrada)

- **Severidad original:** Media
- **HU:** HU-11
- **Componente:** `app/domain/vehiculo.py`, `app/repositories/vehiculo_repository.py`
- **Estado:** Validado, integrado en `development` y revalidado por QA.
- **Evidencia:** `tests/test_hu11_registro_vehiculos.py::test_indice_placa_activa_sqlite_permite_reutilizar_placa_inactiva`
- **Evidencia de reverificación:** `docs/testing/evidencias/logs/reverificacion_defectos_HU-06_HU-11.log`

**Descripción:** la unicidad de placa para vehículos activos se implementa mediante un índice único parcial con `sqlite_where`. El repositorio traduce la violación de unicidad de SQLite a una respuesta HTTP 409.

**Alcance definido:** el proyecto utiliza SQLite como motor de base de datos. No se requiere compatibilidad con PostgreSQL o MySQL para esta entrega.

**Validación realizada:**
1. Se permite registrar una placa cuando el vehículo que la tenía asignada está inactivo.
2. Se rechaza registrar la misma placa cuando ya existe otro vehículo activo.
3. Se conserva la respuesta HTTP 409 ante el intento de registrar una placa activa duplicada.

**Resultado:** comportamiento validado mediante pruebas automatizadas sobre SQLite en la implementación integrada en `development`. No se requiere modificar el índice ni el repositorio. DEF-05 cerrado.

---

## Reverificación de correcciones HU-06/HU-11 — 2026-12-02

- **Base original de la reverificación:** `origin/development` en `ceb3256`, que incluye el squash `#71` con las correcciones de HU-06/HU-11.
- **Base final:** `origin/development` en `a5cb099`, que incluye el PR `#77` de HU-22.
- **Rama de QA:** `qa/HU-06-HU-11`.
- **Resultado HU-06:** **11/11 PASSED**.
- **Resultado HU-11:** **15/15 PASSED**.
- **Ejecución conjunta:** **26/26 PASSED**.
- **Suite completa original:** **264 casos → 263 PASSED, 1 FAILED**; el único fallo fue DEF-02 (HU-01).
- **Suite completa final sobre la rama actualizada:** **285 casos → 282 PASSED, 3 FAILED** (DEF-02, DEF-06 y DEF-08).
- **DEF-03:** rutas de tarifario y vehículos presentes en OpenAPI.
- **DEF-04:** kilometraje 45000 conservado al omitir el campo en el `PUT`.
- **DEF-05:** placa inactiva reutilizable y placa activa duplicada rechazada con 409.

**Evidencias:** `reverificacion_HU-06_HU-11.log`, `reverificacion_defectos_HU-06_HU-11.log`, `router_registro_verificacion.log`, `HU-06.log`, `HU-11.log`, `reverificacion_full_HU-06_HU-11.log` y `pytest_full.log`.

---

## DEF-06 — HU-22: el cierre no expone `estadoPago` ni integra MOD-07

- **Severidad:** Alta (el flujo financiero es el objetivo central de la HU)
- **HU:** HU-22
- **Componente:** `app/services/cierre_auxilio_service.py`, `app/api/schemas/cierre_auxilio_schemas.py`, integración MOD-07
- **Evidencia:** `docs/testing/evidencias/logs/HU-22.log` → `test_cierre_confirmado_incluye_estado_pago_pendiente_de_liberacion` FAILED (`KeyError: 'estadoPago'`)

**Descripción:** la respuesta de cierre devuelve `solicitudId`, `estadoServicio=COMPLETADO` y `clienteConfirmoEn`, pero no incluye `estadoPago`. Tampoco se observa un evento/outbox que solicite a MOD-07 la liberación o captura del pago. El mensaje actual es `Cierre del servicio confirmado`; la HU propone `Cierre registrado; pago en proceso`.

**Esperado (HU-22):**
- `datos.estadoServicio = COMPLETADO` y `datos.estadoPago = PENDIENTE_LIBERACION`.
- El cierre operativo y el estado financiero son estados separados.
- No se informa pago exitoso sin confirmación de MOD-07.
- Si la integración de pagos falla, el cierre queda registrado y `estadoPago` refleja error/pendiente, nunca `CONFIRMADO`.

**Obtenido:** no existe el campo `estadoPago` ni la integración; el escenario "proveedor de pago falla" no se puede ejecutar ni verificar.

**Recomendación:**
1. Agregar `estadoPago` a la respuesta, con valor inicial `PENDIENTE_LIBERACION`.
2. Publicar un evento/outbox hacia MOD-07 y persistir el estado financiero por separado del operativo.
3. Implementar el manejo de fallo/reintento sin marcar `CONFIRMADO` sin confirmación externa.
4. Ajustar el mensaje al contrato aprobado.

---

## DEF-07 — HU-22: no se implementa el cierre automático por vencimiento del plazo

- **Severidad:** Alta (criterio de aceptación explícito)
- **HU:** HU-22
- **Componente:** configuración de plazo / tarea de expiración / servicio de cierre
- **Evidencia:** revisión de código y configuración; no existe parámetro de plazo ni tarea programada de cierre.

**Descripción:** la HU exige que el cliente confirme la finalización **o se cumpla el plazo de confirmación configurado**. La implementación solo permite el cierre por confirmación explícita del cliente; el programador reconoce que el cierre automático está pendiente.

**Esperado:** al vencer el plazo configurado, el sistema cierra la solicitud conforme a la regla y registra la auditoría correspondiente.

**Obtenido:** no hay configuración de plazo ni proceso de expiración/cierre automático; el escenario no se puede probar.

**Recomendación:**
1. Definir el parámetro de plazo (HU-04 o configuración específica).
2. Implementar la tarea de expiración y la transición de cierre automático.
3. Agregar pruebas con reloj controlado (antes/después del plazo).

---

## DEF-08 — HU-22: estado no cerrable devuelve 409 en lugar de 422

- **Severidad:** Media (diferencia de contrato; el estado no cambia)
- **HU:** HU-22
- **Componente:** `app/services/cierre_auxilio_service.py`
- **Evidencia:** `docs/testing/evidencias/logs/HU-22.log` → `test_cierre_con_estado_no_cerrable_devuelve_422_segun_hu` FAILED (obtenido 409)

**Descripción:** el requisito de pruebas de HU-22 define que una solicitud aún no aceptada, al invocar el cierre, debe responder **422 Unprocessable Entity** sin cambiar el estado. La implementación responde **409 Conflict** con código `TRANSICION_INVALIDA`.

**Esperado (HU-22):** `422` y sin cambios.

**Obtenido:** `409` y sin cambios (el estado y la auditoría se conservan; el fallo es solo de contrato).

**Recomendación:**
1. Confirmar con el equipo si el contrato se actualiza a 409 o si el servicio debe mapear este caso a 422.
2. Si se mantiene 422, ajustar el mapeo y mantener la prueba de regresión.

---

## Observaciones no bloqueantes — HU-08 (no son defectos)

- **O-01:** el bloqueo por intentos fallidos se activa en el 5.º intento (`MAX_INTENTOS_FALLIDOS=5`); confirmar si la política espera `429` en el 6.º (posible off-by-one).
- **O-02:** la respuesta `429` no incluye el encabezado `Retry-After`; se recomienda para clientes.
- **O-03:** las respuestas `409` y `429` incluyen `datos.codigo`; el ejemplo de referencia mostraba `datos: null` (diferencia menor).
- **O-04:** el límite de intentos es en memoria por proceso; no persiste entre reinicios ni se comparte entre instancias.

## Observaciones no bloqueantes — HU-09 (no son defectos)

- **O-05:** con `APP_DEBUG=true` (valor actual) Starlette devuelve la traza en errores `500` en lugar del sobre controlado; confirmar `debug=false` en despliegue.
- **O-06:** un token firmado con `sub` de usuario inexistente devuelve `404` controlado (sin datos); la historia no exige un código específico para ese caso.

## Observaciones no bloqueantes — HU-22 (no son defectos)

- **O-07:** el cierre duplicado responde `409 TRANSICION_INVALIDA`; la HU no define un código específico para el duplicado.
- **O-08:** las respuestas `409` incluyen `datos.codigo`; el ejemplo común de error mostraba `datos: null` (diferencia menor).
- **O-09:** no existían pruebas de HU-22 en ninguna rama/ref, pese a la afirmación del programador de 14 pruebas aprobadas. Las pruebas fueron creadas por QA.

## Riesgos y limitaciones (no defectos)

- **R-01:** el entorno solo dispone de SQLite; no se validó PostgreSQL ni concurrencia real.
- **R-02:** HU-06 y HU-11 ya no incluyen sus routers manualmente; la integración con `main.py` se verifica mediante una prueba de OpenAPI.
- **R-03:** el smoke de integración cubre únicamente el camino feliz de roles sobre SQLite en archivo.
- **R-04:** no se probaron carga, concurrencia, expiración de tokens ni cambio de zona horaria del servidor.
- **R-05:** la verificación de `fechaHora` con zona `America/Bogota` se hizo en el contrato de respuesta, no con el reloj del servidor en otra zona.
- **R-06:** HU-22 no se pudo probar contra MOD-07 ni contra el cierre por plazo porque esas piezas no existen en la implementación.

## Cómo reproducir

```powershell
# Suite completa (intérprete compatible)
venv\Scripts\python.exe -m pytest tests -q --junitxml=docs\testing\evidencias\logs\junit.xml

# Evidencia DEF-01 (falla con el .venv original)
.venv\Scripts\python.exe -m pytest tests -q

# Reverificación de correcciones HU-06/HU-11
venv\Scripts\python.exe -m pytest tests\test_hu06_tarifario_metodos_pago.py tests\test_hu11_registro_vehiculos.py -v

# Evidencias HU-22
venv\Scripts\python.exe -m pytest tests\test_hu22_cierre_auxilio.py -v

# Evidencia DEF-03 (rutas expuestas)
venv\Scripts\python.exe -c "from main import app; r=[x.path for x in app.routes]; print('tarifario', [p for p in r if 'tarifario' in p]); print('vehiculos', [p for p in r if 'vehiculos' in p])"
```
