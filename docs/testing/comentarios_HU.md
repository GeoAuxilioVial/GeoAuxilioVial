# Comentarios por HU y movimiento de tarjetas

- **Fecha:** 2026-12-02
- **Rama:** `qa/HU-06-HU-11` (actualizada con `development` tras integrar #77)
- **Evidencia general:** `docs/testing/resumen_general.md` y `docs/testing/defectos.md`

## Movimiento de tarjetas

| Tarjeta | Destino | Motivo |
|---------|---------|--------|
| HU-02, HU-03, HU-04, HU-14, HU-15, HU-16, HU-17, HU-18, HU-20 | **Done** | Suite completa en verde |
| HU-01 | **To-Do** | Falla RN-09 (DEF-02) |
| HU-06 | **Done** | DEF-03 corregido, integrado y revalidado; 11/11 pruebas aprobadas |
| HU-08 | **Done** | 25/25 PASSED; solo observaciones no bloqueantes |
| HU-09 | **Done** | 30/30 PASSED; solo observaciones no bloqueantes |
| HU-11 | **Done** | DEF-03, DEF-04 y DEF-05 corregidos, integrados y revalidados; 15/15 pruebas aprobadas |
| HU-22 | **To-Do / En revisión** | 19/21 PASSED; DEF-06 (pago/MOD-07), DEF-07 (cierre por plazo) y DEF-08 (422 vs 409) |
| Entorno / CI (si existe) | **To-Do** | DEF-01: `.venv` Python 3.14 no colecta la suite |

---

## HU-01 — Gestión de roles y permisos

```markdown
Resultado QA: 15 casos funcionales → 14 PASSED, 1 FAILED; smoke de integración en SQLite en archivo → PASSED.

Fallo: `test_no_elimina_rol_en_uso_por_usuario_activo_rn09`. El DELETE de un rol en uso responde 200 en lugar de 409 porque `contar_usuarios_activos` retorna 0 (stub con TODO en `app/repositories/rol_repository.py:31`). Defecto DEF-02 (Alta).

Evidencia: `docs/testing/HU-01/reporte_ejecucion.md` y `docs/testing/evidencias/logs/HU-01.log`.
Acción: implementar el conteo real de usuarios activos y mapear a 409. La tarjeta vuelve a To-Do hasta corregir.
```

## HU-02 — Tipos de vehículo

```markdown
Resultado QA: 12/12 PASSED.

Evidencia: `docs/testing/HU-02/reporte_ejecucion.md` y `docs/testing/evidencias/logs/HU-02.log`.
Sin defectos detectados. Pasa a Done.
```

## HU-03 — Zonas de cobertura y documentos requeridos

```markdown
Resultado QA: 29/29 PASSED (21 de zonas de cobertura + 8 de documentos requeridos).

Evidencia: `docs/testing/HU-03/reporte_ejecucion.md` y `docs/testing/evidencias/logs/HU-03.log`.
Sin defectos detectados. Pasa a Done.
```

## HU-04 — Parámetros de auxilio

```markdown
Resultado QA: 15/15 PASSED.

Evidencia: `docs/testing/HU-04/reporte_ejecucion.md` y `docs/testing/evidencias/logs/HU-04.log`.
Sin defectos detectados. Pasa a Done.
```

## HU-06 — Tarifario y métodos de pago

```markdown
Resultado QA: 11/11 PASSED.

Corrección integrada en `development` y revalidada por QA:
- Se registró `tarifario_router` en `main.py`.
- Se agregó la inicialización de HU-06.
- Se verificó el registro de sus endpoints en OpenAPI mediante una prueba de integración.

Estado: corregida, integrada y revalidada. Pasa a Done.
```

## HU-08 — Registro e inicio de sesión con JWT

```markdown
Resultado QA: 25/25 PASSED (18 casos existentes en `test_usuario.py` + 7 de contrato en `test_hu08_auth_contract.py`).

Cubre: registro/login válidos, 401 con mensaje idéntico para cuenta inexistente y credenciales incorrectas, 422 (correo inválido, campos obligatorios, `roles` no editable), 400 JSON mal formado, 409 por correo duplicado normalizado, 429 por límite de intentos, sobre JSON, `fechaHora` con zona -05:00, rol CLIENTE por defecto, hash bcrypt y JWT firmado con expiración configurada.

Observaciones no bloqueantes: el bloqueo por intentos se activa en el 5.º intento (confirmar política), 429 sin `Retry-After` y el límite es en memoria por proceso.

Evidencia: `docs/testing/HU-08/reporte_ejecucion.md` y `docs/testing/evidencias/logs/HU-08.log`.
Sin defectos bloqueantes. Pasa a Done.
```

## HU-09 — Gestión de perfiles de usuario

```markdown
Resultado QA: 30/30 PASSED (22 en `test_perfil.py` + 8 de contrato en `test_hu09_perfil_contract.py`).

Cubre: GET/PUT solo sobre el usuario del token, campos permitidos y editables (`nombre`, `telefono`), persistencia y respuesta completa, 401 para token ausente/inválido/vencido, 422 para `roles`/`correo` no editables, campos desconocidos y obligatorios ausentes, 400 para JSON mal formado, rechazo sin cambios parciales y sobre JSON con `fechaHora` -05:00.

Observaciones no bloqueantes: el 500 no se automatizó porque `APP_DEBUG=true` devuelve traza en lugar del sobre (confirmar `debug=false` en despliegue); un token firmado con identidad inexistente devuelve 404 controlado.

Evidencia: `docs/testing/HU-09/reporte_ejecucion.md` y `docs/testing/evidencias/logs/HU-09.log`.
Sin defectos bloqueantes. Pasa a Done.
```

## HU-11 — Registro de vehículos

```markdown
Resultado QA: 15/15 PASSED.

Correcciones integradas en `development` y revalidadas por QA:
- DEF-03: se registró `vehiculos.router` en `main.py` y se valida en OpenAPI.
- DEF-04: el PUT conserva el kilometraje cuando el campo no se envía.
- DEF-05: se validó el índice único parcial de placas activas en SQLite.

Evidencia: `docs/testing/HU-11/reporte_ejecucion.md`, `docs/testing/evidencias/logs/HU-11.log` y `reverificacion_HU-06_HU-11.log`.

Estado: corregida, integrada y revalidada. Pasa a Done.
```

## HU-14 — Gestión de proveedores

```markdown
Resultado QA: 28/28 PASSED. El archivo `test_proveedores.py` incluye además pruebas de migración de la HU-17.

Evidencia: `docs/testing/HU-14/reporte_ejecucion.md` y `docs/testing/evidencias/logs/HU-14.log`.
Sin defectos detectados. Pasa a Done.
```

## HU-15 — Disponibilidad del proveedor

```markdown
Resultado QA: 12/12 PASSED.

Evidencia: `docs/testing/HU-15/reporte_ejecucion.md` y `docs/testing/evidencias/logs/HU-15.log`.
Sin defectos detectados. Pasa a Done.
```

## HU-16 — Vigencia de documentos

```markdown
Resultado QA: 16/16 PASSED.

Evidencia: `docs/testing/HU-16/reporte_ejecucion.md` y `docs/testing/evidencias/logs/HU-16.log`.
Sin defectos detectados. Pasa a Done.
```

## HU-17 — Ubicación del proveedor

```markdown
Resultado QA: 13/13 PASSED (incluye pruebas de migración de ubicación).

Evidencia: `docs/testing/HU-17/reporte_ejecucion.md` y `docs/testing/evidencias/logs/HU-17.log`.
Sin defectos detectados. Pasa a Done.
```

## HU-18 — Proveedores cercanos

```markdown
Resultado QA: 20/20 PASSED, incluyendo dependencias con HU-03 (cobertura), HU-15 (disponibilidad) y HU-16 (documentos vencidos).

Evidencia: `docs/testing/HU-18/reporte_ejecucion.md` y `docs/testing/evidencias/logs/HU-18.log`.
Sin defectos detectados. Pasa a Done.
```

## HU-20 — Asignaciones de servicio

```markdown
Resultado QA: 22/22 PASSED.

Evidencia: `docs/testing/HU-20/reporte_ejecucion.md` y `docs/testing/evidencias/logs/HU-20.log`.
Sin defectos detectados. Pasa a Done.
```

## HU-22 — Cierre formal del servicio de auxilio

```markdown
Resultado QA: 19/21 PASSED; 2 FAILED. Suite completa: 285 casos → 282 PASSED, 3 FAILED.

Cubre: finalización por el proveedor, cierre por el cliente, rol CLIENTE, identidad del token, finalización previa, estado ACEPTADA, transición a COMPLETADO, registro de cierre, auditoría, duplicados, 400/401/403/404/409/422 y sobre JSON.

Fallas:
- DEF-06 (Alta): la respuesta no incluye `estadoPago` ni solicita a MOD-07 la liberación/captura; no se puede validar el fallo de pago ni `PENDIENTE_LIBERACION`.
- DEF-08 (Media): la HU espera 422 para estado no cerrable; la implementación responde 409 `TRANSICION_INVALIDA` (sin cambiar estado).

Brecha adicional: DEF-07 (Alta), no existe cierre automático por vencimiento del plazo.

Observaciones: el cierre duplicado responde 409 `TRANSICION_INVALIDA` y los 409 incluyen `datos.codigo`; no existían pruebas HU-22 en ninguna rama/ref pese a la afirmación del programador.

Evidencia: `docs/testing/HU-22/reporte_ejecucion.md` y `docs/testing/evidencias/logs/HU-22.log`.
Acción: implementar la integración con MOD-07, el cierre por plazo y definir el contrato 422/409. La tarjeta vuelve a To-Do.
```

## Entorno / CI (si existe tarjeta)

```markdown
Hallazgo DEF-01 (Alta): el `.venv` del repositorio (Python 3.14.3) no puede colectar la suite por incompatibilidad con SQLAlchemy 2.0.30 (`TypeError: Can't replace canonical symbol for '__firstlineno__'`). Se ejecutó con `venv` (Python 3.12.10).

Evidencia: `docs/testing/evidencias/logs/entorno_python314.log`.
Acción: fijar Python 3.12 y actualizar SQLAlchemy; documentarlo para CI. La tarjeta vuelve a To-Do.
```

## Integración (smoke)

```markdown
Resultado QA: smoke sobre la app real y SQLite en archivo → 1/1 PASSED (health, 401 sin token, 200 con token, alta/consulta/borrado de rol).

Evidencia: `docs/testing/evidencias/logs/HU-01.log` (caso `test_smoke_sqlite_archivo_roles`) y `docs/testing/matriz_trazabilidad.csv`.
```
