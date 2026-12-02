# Reporte de defectos — GeoAuxilioVial

- **Fecha:** 2026-12-01
- **Responsable:** Gestión de Integración y Testing
- **Alcance:** HU-01, HU-02, HU-03, HU-04, HU-06, HU-08, HU-09, HU-11, HU-14, HU-15, HU-16, HU-17, HU-18, HU-20
- **Nota:** conforme a lo acordado, los defectos se documentan y reportan a los programadores; **no se modificó código de producción**.

## Resumen

| ID | Severidad | Tipo | HU | Título | Evidencia |
|----|-----------|------|----|--------|-----------|
| DEF-01 | Alta | Entorno / CI | Transversal | `.venv` con Python 3.14 no puede colectar la suite | `evidencias/logs/entorno_python314.log` |
| DEF-02 | Alta | Funcional / Regla de negocio | HU-01 | Se elimina un rol en uso porque `contar_usuarios_activos` retorna 0 (RN-09) | `evidencias/logs/HU-01.log` |
| DEF-03 | Alta | Integración | HU-06 / HU-11 | Routers de tarifario y vehículos no registrados en `main.py` | `evidencias/logs/router_registro.log` |
| DEF-04 | Media | Integridad de datos | HU-11 | `PUT` sin `kilometraje` sobrescribe el valor a 0 | Inspección de código |
| DEF-05 | Media | Portabilidad / Persistencia | HU-11 | Unicidad de placa activa con índice específico de SQLite | Inspección de código |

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

## DEF-03 — HU-06 / HU-11: routers no registrados en `main.py`

- **Severidad:** Alta (funcionalidad no expuesta en la aplicación real)
- **HU:** HU-06 (tarifario y métodos de pago) y HU-11 (vehículos)
- **Componente:** `main.py` (registro de routers)
- **Evidencia:** `docs/testing/evidencias/logs/router_registro.log` (`tarifario: []`, `vehiculos: []`)

**Descripción:** `main.py` registra los routers de health, asignaciones, roles, parámetros, documentos, tipos de vehículo, usuarios, proveedores y zonas, pero **no** incluye `tarifario_router` ni `vehiculos.router`. Los tests de HU-06 (`tests/test_hu06_tarifario_metodos_pago.py:75`) y HU-11 (`tests/test_hu11_registro_vehiculos.py:22`) los incluyen manualmente, por lo que la suite pasa aunque los endpoints no existan en la app real.

**Esperado:** los endpoints de tarifario (`/api/v1/tarifario`, `/api/v1/metodos-pago` o los prefijos definidos) y de vehículos (`/api/v1/vehiculos`) están disponibles en la aplicación desplegada.

**Obtenido:** ninguna ruta de tarifario ni de vehículos aparece en `app.routes`.

**Recomendación:**
1. Agregar `app.include_router(tarifario_router)` y `app.include_router(vehiculos.router)` en `main.py`.
2. Quitar la inclusión manual de routers en los tests para que la suite detecte regresiones de registro.
3. Añadir un test de humo que consulte `/openapi.json` y verifique la presencia de las rutas esperadas.

**Impacto:** consumidores de MOD-05/MOD-07 y el registro de vehículos fallarían con `404` en el despliegue.

---

## DEF-04 — HU-11: `PUT` sin `kilometraje` sobrescribe el valor a 0

- **Severidad:** Media (pérdida de dato)
- **HU:** HU-11
- **Componente:** `app/api/schemas/vehiculo.py:17`, `app/services/vehiculo_service.py:120`, `app/repositories/vehiculo_repository.py:71`
- **Evidencia:** inspección de código (pendiente de reproducción automatizada)

**Descripción:** `VehiculoEntrada.kilometraje` tiene `default=0`. En la actualización, `VehiculoService.actualizar` y `VehiculoRepository.actualizar` asignan siempre `datos.kilometraje`. Si el cliente hace `PUT` sin enviar `kilometraje`, el valor previo se reemplaza por `0`.

**Esperado:** conservar el kilometraje existente cuando el campo no se envía, o exigirlo explícitamente en la actualización.

**Obtenido:** el kilometraje se guarda como `0`.

**Recomendación:**
1. Usar un esquema de actualización con `kilometraje: int | None = None` y asignar solo si no es `None`.
2. O definir `PUT` como reemplazo completo y documentarlo, exigiendo el campo.
3. Valorar `PATCH` para actualizaciones parciales y agregar test de regresión.

---

## DEF-05 — HU-11: unicidad de placa activa con índice específico de SQLite

- **Severidad:** Media (portabilidad y consistencia en el motor objetivo)
- **HU:** HU-11
- **Componente:** `app/domain/vehiculo.py:13-18`, `app/repositories/vehiculo_repository.py:83`
- **Evidencia:** inspección de código

**Descripción:** la unicidad de placa se implementa con un índice parcial `unique` que usa `sqlite_where=text("activo = 1")`, y el repositorio traduce el error buscando el texto `UNIQUE constraint failed: vehiculos.placa` en `IntegrityError`. Ambos comportamientos son específicos de SQLite y no se garantizan en PostgreSQL/MySQL.

**Esperado:** la unicidad de placa activa y la respuesta `409` se garantizan en el motor de base de datos objetivo.

**Obtenido:** solo validado en SQLite (memoria y archivo); no hay motor productivo disponible en el entorno.

**Recomendación:**
1. Definir el índice parcial con el dialecto objetivo (p. ej. `postgresql_where`) o una restricción funcional equivalente.
2. Mapear `IntegrityError` por nombre de constraint en lugar de por texto del mensaje.
3. Ejecutar la prueba de concurrencia/duplicado sobre el motor real antes de producción.

---

## Observaciones no bloqueantes — HU-08 (no son defectos)

- **O-01:** el bloqueo por intentos fallidos se activa en el 5.º intento (`MAX_INTENTOS_FALLIDOS=5`); confirmar si la política espera `429` en el 6.º (posible off-by-one).
- **O-02:** la respuesta `429` no incluye el encabezado `Retry-After`; se recomienda para clientes.
- **O-03:** las respuestas `409` y `429` incluyen `datos.codigo`; el ejemplo de referencia mostraba `datos: null` (diferencia menor).
- **O-04:** el límite de intentos es en memoria por proceso; no persiste entre reinicios ni se comparte entre instancias.

## Observaciones no bloqueantes — HU-09 (no son defectos)

- **O-05:** con `APP_DEBUG=true` (valor actual) Starlette devuelve la traza en errores `500` en lugar del sobre controlado; confirmar `debug=false` en despliegue.
- **O-06:** un token firmado con `sub` de usuario inexistente devuelve `404` controlado (sin datos); la historia no exige un código específico para ese caso.

## Riesgos y limitaciones (no defectos)

- **R-01:** el entorno solo dispone de SQLite; no se validó PostgreSQL ni concurrencia real.
- **R-02:** los tests de HU-06/HU-11 enmascaran DEF-03 al registrar routers manualmente.
- **R-03:** el smoke de integración cubre únicamente el camino feliz de roles sobre SQLite en archivo.
- **R-04:** no se probaron carga, concurrencia, expiración de tokens ni cambio de zona horaria del servidor.
- **R-05:** la verificación de `fechaHora` con zona `America/Bogota` se hizo en el contrato de respuesta, no con el reloj del servidor en otra zona.

## Cómo reproducir

```powershell
# Suite completa (intérprete compatible)
venv\Scripts\python.exe -m pytest tests -q --junitxml=docs\testing\evidencias\logs\junit.xml

# Evidencia DEF-01 (falla con el .venv original)
.venv\Scripts\python.exe -m pytest tests -q

# Evidencia DEF-03 (rutas expuestas)
venv\Scripts\python.exe -c "from main import app; r=[x.path for x in app.routes]; print('tarifario', [p for p in r if 'tarifario' in p]); print('vehiculos', [p for p in r if 'vehiculos' in p])"
```
