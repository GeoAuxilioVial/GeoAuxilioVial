# Comentarios por HU y movimiento de tarjetas

- **Fecha:** 2026-12-01
- **Rama:** `testing`
- **Evidencia general:** `docs/testing/resumen_general.md` y `docs/testing/defectos.md`

## Movimiento de tarjetas

| Tarjeta | Destino | Motivo |
|---------|---------|--------|
| HU-02, HU-03, HU-04, HU-14, HU-15, HU-16, HU-17, HU-18, HU-20 | **Done** | Suite completa en verde |
| HU-01 | **To-Do** | Falla RN-09 (DEF-02) |
| HU-06 | **To-Do** | DEF-03: router no registrado en `main.py` |
| HU-08 | **Done** | 25/25 PASSED; solo observaciones no bloqueantes |
| HU-09 | **Done** | 22/22 PASSED; solo observaciones no bloqueantes |
| HU-11 | **To-Do** | DEF-03 + DEF-04 + DEF-05 |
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
Resultado QA: 11/11 PASSED en la suite.

Hallazgo: el router `tarifario_router` NO está registrado en `main.py`; el test lo incluye manualmente (`tests/test_hu06_tarifario_metodos_pago.py:75`). En la app real los endpoints no existen (DEF-03, Alta).

Evidencia: `docs/testing/HU-06/reporte_ejecucion.md`, `docs/testing/evidencias/logs/HU-06.log` y `router_registro.log`.
Acción: registrar el router en `main.py` y quitar la inclusión manual del test. La tarjeta vuelve a To-Do.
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
Resultado QA: 22/22 PASSED (14 funcionales existentes en `test_perfil.py` + 8 de contrato en `test_hu09_perfil_contract.py`).

Cubre: GET/PUT solo sobre el usuario del token, campos permitidos y editables (`nombre`, `telefono`), persistencia y respuesta completa, 401 para token ausente/inválido/vencido, 422 para `roles`/`correo` no editables, campos desconocidos y obligatorios ausentes, 400 para JSON mal formado, rechazo sin cambios parciales y sobre JSON con `fechaHora` -05:00.

Observaciones no bloqueantes: el 500 no se automatizó porque `APP_DEBUG=true` devuelve traza en lugar del sobre (confirmar `debug=false` en despliegue); un token firmado con identidad inexistente devuelve 404 controlado.

Evidencia: `docs/testing/HU-09/reporte_ejecucion.md` y `docs/testing/evidencias/logs/HU-09.log`.
Sin defectos bloqueantes. Pasa a Done.
```

## HU-11 — Registro de vehículos

```markdown
Resultado QA: 12/12 PASSED en la suite.

Hallazgos:
- DEF-03 (Alta): `vehiculos.router` no está registrado en `main.py`; el test lo incluye manualmente (`tests/test_hu11_registro_vehiculos.py:22`).
- DEF-04 (Media): `PUT` sin `kilometraje` lo sobrescribe a 0 (`app/api/schemas/vehiculo.py:17`).
- DEF-05 (Media): unicidad de placa activa con índice `sqlite_where`, no validada en el motor objetivo.

Evidencia: `docs/testing/HU-11/reporte_ejecucion.md` y `docs/testing/evidencias/logs/HU-11.log`.
Acción: registrar el router, corregir la actualización parcial y definir el índice para el motor objetivo. La tarjeta vuelve a To-Do.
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
