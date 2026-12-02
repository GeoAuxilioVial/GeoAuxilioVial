# Resumen general de pruebas — GeoAuxilioVial

- **Fecha de ejecución:** 2026-12-01
- **Responsable:** Gestión de Integración y Testing
- **Alcance:** HU-01, HU-02, HU-03, HU-04, HU-06, HU-08, HU-11, HU-14, HU-15, HU-16, HU-17, HU-18 y HU-20
- **Entorno:** Python 3.12.10 (`venv`), pytest 9.2.0, SQLite en memoria; smoke de integración sobre SQLite en archivo
- **Evidencias:** `docs/testing/evidencias/logs/` (logs por HU, `junit.xml`, `pytest_full.log`)
- **Trazabilidad:** `docs/testing/matriz_trazabilidad.csv`

## Comando de ejecución

```powershell
venv\Scripts\python.exe -m pytest tests -q --junitxml=docs\testing\evidencias\logs\junit.xml
```

## Resultado por HU

| HU | Título | Casos | PASSED | FAILED | Estado |
|----|--------|------:|-------:|-------:|--------|
| HU-01 | Gestión de roles y permisos | 15 | 14 | 1 | Con defecto (DEF-02) |
| HU-02 | Tipos de vehículo | 12 | 12 | 0 | OK |
| HU-03 | Zonas de cobertura y documentos requeridos | 29 | 29 | 0 | OK |
| HU-04 | Parámetros de auxilio | 15 | 15 | 0 | OK |
| HU-06 | Tarifario y métodos de pago | 11 | 11 | 0 | OK en suite, no expuesto (DEF-03) |
| HU-08 | Registro e inicio de sesión con JWT | 25 | 25 | 0 | OK con observaciones no bloqueantes |
| HU-11 | Registro de vehículos | 12 | 12 | 0 | OK en suite, no expuesto (DEF-03) |
| HU-14 | Gestión de proveedores | 28 | 28 | 0 | OK |
| HU-15 | Disponibilidad del proveedor | 12 | 12 | 0 | OK |
| HU-16 | Vigencia de documentos | 16 | 16 | 0 | OK |
| HU-17 | Ubicación del proveedor | 13 | 13 | 0 | OK |
| HU-18 | Proveedores cercanos | 20 | 20 | 0 | OK |
| HU-20 | Asignaciones de servicio | 22 | 22 | 0 | OK |
| **Integración** | Smoke SQLite en archivo | 1 | 1 | 0 | OK |
| **Total alcance** | | **231** | **230** | **1** | |

> El reporte `docs/testing/HU-01/reporte_ejecucion.md` incluye las 16 filas del log (15 funcionales + 1 smoke); en esta tabla el smoke se presenta por separado como Integración.

### Suite completa del repositorio

| Casos | PASSED | FAILED | Tiempo |
|------:|-------:|-------:|-------:|
| 245 | 244 | 1 | ~21 s |

El único fallo de la suite es el caso intencional de RN-09 en HU-01, que evidencia el defecto **DEF-02**. Las 14 pruebas restantes fuera del alcance (`tests/test_perfil.py`) también pasan.

## Defectos detectados

| ID | Severidad | HU | Título | Estado |
|----|-----------|----|--------|--------|
| DEF-01 | Alta | Transversal | Entorno `.venv` (Python 3.14) incompatible con SQLAlchemy 2.0.30 | Reportado |
| DEF-02 | Alta | HU-01 | `contar_usuarios_activos` es stub; permite eliminar roles en uso (RN-09) | Reportado |
| DEF-03 | Alta | HU-06 / HU-11 | Routers no registrados en `main.py` (endpoints no expuestos) | Reportado |
| DEF-04 | Media | HU-11 | `PUT` sin `kilometraje` lo sobrescribe a 0 | Reportado |
| DEF-05 | Media | HU-11 | Unicidad de placa activa con índice específico de SQLite | Reportado |

Detalle, evidencia y recomendaciones en `docs/testing/defectos.md`.

## Limitaciones de la ejecución

- No se dispone de un motor productivo (PostgreSQL); toda la ejecución y el smoke se hicieron sobre SQLite.
- El entorno `.venv` original (Python 3.14.3) no colecta la suite; se usó `venv` con Python 3.12.10.
- Los tests de HU-06 y HU-11 registran sus routers manualmente, por lo que la suite no detecta por sí sola la ausencia de registro en `main.py` (DEF-03).
- No se probaron concurrencia, carga ni renovación de tokens; el smoke valida solo el camino feliz de roles.
- HU-08: el límite de intentos es en memoria por proceso, no incluye `Retry-After` y el bloqueo se activa en el 5.º intento; confirmar la política esperada (observaciones no bloqueantes).

## Conclusión

12 de las 13 HU del alcance pasan completamente. HU-01 presenta un fallo funcional real de RN-09; HU-08 pasa 25/25 con observaciones no bloqueantes sobre el límite de intentos y `Retry-After`. Además se identificaron dos defectos de integración de severidad alta (routers no expuestos y regla RN-09 sin implementar) y un bloqueo de entorno que impide ejecutar la suite con el `.venv` actual. Se recomienda priorizar DEF-01, DEF-02 y DEF-03 antes de la entrega.
