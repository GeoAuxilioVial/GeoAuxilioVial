# Resumen general de pruebas — GeoAuxilioVial

- **Fecha de ejecución:** 2026-12-01
- **Responsable:** Gestión de Integración y Testing
- **Alcance:** HU-01, HU-02, HU-03, HU-04, HU-06, HU-08, HU-09, HU-11, HU-14, HU-15, HU-16, HU-17, HU-18 y HU-20
- **Entorno:** Python 3.12.10 (`venv`), pytest 9.2.0, SQLite en memoria; smoke de integración sobre SQLite en archivo
- **Evidencias:** `docs/testing/evidencias/logs/` (logs por HU, `junit.xml`, `pytest_full.log`)
- **Trazabilidad:** `docs/testing/matriz_trazabilidad.csv`

## Comando de ejecución

```powershell
py -3.12 -m pytest tests -q --junitxml=docs\testing\evidencias\logs\junit.xml
```

## Resultado por HU

| HU | Título | Casos | PASSED | FAILED | Estado |
|----|--------|------:|-------:|-------:|--------|
| HU-01 | Gestión de roles y permisos | 15 | 14 | 1 | Con defecto (DEF-02) |
| HU-02 | Tipos de vehículo | 12 | 12 | 0 | OK |
| HU-03 | Zonas de cobertura y documentos requeridos | 29 | 29 | 0 | OK |
| HU-04 | Parámetros de auxilio | 15 | 15 | 0 | OK |
| HU-06 | Tarifario y métodos de pago | 11 | 11 | 0 | OK en ejecución inicial; integración corregida posteriormente |
| HU-08 | Registro e inicio de sesión con JWT | 25 | 25 | 0 | OK con observaciones no bloqueantes |
| HU-09 | Gestión de perfiles de usuario | 22 | 22 | 0 | OK con observaciones no bloqueantes |
| HU-11 | Registro de vehículos | 12 | 12 | 0 | OK en ejecución inicial; correcciones posteriores validadas |
| HU-14 | Gestión de proveedores | 28 | 28 | 0 | OK |
| HU-15 | Disponibilidad del proveedor | 12 | 12 | 0 | OK |
| HU-16 | Vigencia de documentos | 16 | 16 | 0 | OK |
| HU-17 | Ubicación del proveedor | 13 | 13 | 0 | OK |
| HU-18 | Proveedores cercanos | 20 | 20 | 0 | OK |
| HU-20 | Asignaciones de servicio | 22 | 22 | 0 | OK |
| **Integración** | Smoke SQLite en archivo | 1 | 1 | 0 | OK |
| **Total alcance** | | **253** | **252** | **1** | |

> El reporte `docs/testing/HU-01/reporte_ejecucion.md` incluye las 16 filas del log (15 funcionales + 1 smoke); en esta tabla el smoke se presenta por separado como Integración.

### Suite completa del repositorio

| Casos | PASSED | FAILED | Tiempo |
|------:|-------:|-------:|-------:|
| 253 | 252 | 1 | ~25 s |

El único fallo de la suite es el caso intencional de RN-09 en HU-01, que evidencia el defecto **DEF-02**. La suite completa coincide con el alcance definido: las 14 pruebas de `tests/test_perfil.py` ahora forman parte de HU-09, por lo que no quedan pruebas fuera del alcance.

## Defectos detectados

| ID | Severidad | HU | Título | Estado |
|----|-----------|----|--------|--------|
| DEF-01 | Alta | Transversal | Entorno `.venv` (Python 3.14) incompatible con SQLAlchemy 2.0.30 | Pendiente |
| DEF-02 | Alta | HU-01 | `contar_usuarios_activos` es stub; permite eliminar roles en uso (RN-09) | Pendiente |
| DEF-03 | Alta | HU-06 / HU-11 | Routers no registrados en `main.py` (endpoints no expuestos) | Corregido y validado; pendiente de integración |
| DEF-04 | Media | HU-11 | `PUT` sin `kilometraje` lo sobrescribe a 0 | Corregido y validado; pendiente de integración |
| DEF-05 | Media | HU-11 | Unicidad de placa activa con índice específico de SQLite | Validado en SQLite; pendiente de integración |

Detalle, evidencia y recomendaciones en `docs/testing/defectos.md`.

## Limitaciones de la ejecución

- No se dispone de un motor productivo (PostgreSQL); toda la ejecución y el smoke se hicieron sobre SQLite.
- El entorno `.venv` original (Python 3.14.3) no colecta la suite; se usó `venv` con Python 3.12.10.
- En la ejecución inicial, los tests de HU-06 y HU-11 registraban sus routers manualmente. Posteriormente se corrigió el registro en `main.py` y se validó mediante una prueba de integración con OpenAPI en la rama `fix/qa-hu06-hu11`.
- No se probaron concurrencia, carga ni renovación de tokens; el smoke valida solo el camino feliz de roles.
- HU-08: el límite de intentos es en memoria por proceso, no incluye `Retry-After` y el bloqueo se activa en el 5.º intento; confirmar la política esperada (observaciones no bloqueantes).
- HU-09: el caso 500 no se automatizó porque `APP_DEBUG=true` hace que Starlette devuelva la traza en lugar del sobre; confirmar `debug=false` en despliegue. Un token firmado con identidad inexistente devuelve 404 controlado (sin datos).

## Conclusión

13 de las 14 HU del alcance pasan completamente. HU-01 presenta un fallo funcional real de RN-09; HU-08 pasa 25/25 y HU-09 pasa 22/22, ambos con observaciones no bloqueantes. Además se identificaron dos defectos de integración de severidad alta (routers no expuestos y regla RN-09 sin implementar) y un bloqueo de entorno que impide ejecutar la suite con el `.venv` actual. Se recomienda atender DEF-01 y DEF-02, y completar la integración de las correcciones de DEF-03, DEF-04 y DEF-05 en development antes de la entrega.

## Seguimiento posterior del QA — 2026-12-01

Se realizaron correcciones posteriores a la ejecución inicial:

- DEF-03: se registraron los routers de HU-06 y HU-11 en `main.py`; se validó su exposición mediante OpenAPI.
- DEF-04: se corrigió la actualización de vehículos para conservar el kilometraje cuando se omite en el `PUT`.
- DEF-05: se validó en SQLite el índice parcial de placa activa, incluyendo la reutilización de placas de vehículos inactivos.
- HU-06 y HU-11: las pruebas posteriores de regresión finalizaron con 25/25 pruebas aprobadas; HU-11 cuenta con 15/15 pruebas aprobadas.

Las correcciones están integradas en `development` y fueron revalidadas por QA. DEF-01 y DEF-02 continúan pendientes.

## Reverificación de correcciones HU-06/HU-11 — 2026-12-02

- **Base:** `origin/development` en `ceb3256` (incluye el squash `#71`).
- **Rama:** `qa/HU-06-HU-11`.
- **HU-06:** **11/11 PASSED**.
- **HU-11:** **15/15 PASSED**.
- **Ejecución conjunta:** **26/26 PASSED**.
- **Suite completa sobre esta base:** **264 casos → 263 PASSED, 1 FAILED** (solo DEF-02).
- **DEF-03:** rutas de tarifario y vehículos expuestas en OpenAPI.
- **DEF-04:** kilometraje 45000 conservado cuando se omite en el `PUT`.
- **DEF-05:** placa inactiva reutilizable y placa activa duplicada rechazada con 409.

**Evidencias:** `reverificacion_HU-06_HU-11.log`, `reverificacion_defectos_HU-06_HU-11.log`, `router_registro_verificacion.log`, `reverificacion_full_HU-06_HU-11.log`, `HU-06.log` y `HU-11.log`.

> Esta rama se basa en `development` antes de integrar el PR de HU-22. Después de esa integración se debe rebasar y regenerar la matriz para reflejar los 285 casos del alcance acumulado.
