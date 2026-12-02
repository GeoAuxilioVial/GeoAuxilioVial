# Resumen general de pruebas — GeoAuxilioVial

- **Fecha de ejecución:** 2026-12-02
- **Responsable:** Gestión de Integración y Testing
- **Alcance:** HU-01, HU-02, HU-03, HU-04, HU-06, HU-08, HU-09, HU-11, HU-14, HU-15, HU-16, HU-17, HU-18, HU-20 y HU-22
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
| HU-06 | Tarifario y métodos de pago | 11 | 11 | 0 | OK; DEF-03 corregido e integrado |
| HU-08 | Registro e inicio de sesión con JWT | 25 | 25 | 0 | OK con observaciones no bloqueantes |
| HU-09 | Gestión de perfiles de usuario | 30 | 30 | 0 | OK con observaciones no bloqueantes |
| HU-11 | Registro de vehículos | 15 | 15 | 0 | OK; DEF-03/04/05 corregidos e integrados |
| HU-14 | Gestión de proveedores | 28 | 28 | 0 | OK |
| HU-15 | Disponibilidad del proveedor | 12 | 12 | 0 | OK |
| HU-16 | Vigencia de documentos | 16 | 16 | 0 | OK |
| HU-17 | Ubicación del proveedor | 13 | 13 | 0 | OK |
| HU-18 | Proveedores cercanos | 20 | 20 | 0 | OK |
| HU-20 | Asignaciones de servicio | 22 | 22 | 0 | OK |
| HU-22 | Cierre formal del servicio de auxilio | 21 | 19 | 2 | Con defectos (DEF-06 y DEF-08) y brecha DEF-07 |
| **Integración** | Smoke SQLite en archivo | 1 | 1 | 0 | OK |
| **Total alcance** | | **285** | **282** | **3** | |

> El reporte `docs/testing/HU-01/reporte_ejecucion.md` incluye las 16 filas del log (15 funcionales + 1 smoke); en esta tabla el smoke se presenta por separado como Integración.

### Suite completa del repositorio

| Casos | PASSED | FAILED | Tiempo |
|------:|-------:|-------:|-------:|
| 285 | 282 | 3 | ~27 s |

Los tres fallos son intencionales y evidencian defectos reales:

1. `test_hu01_roles.py::test_no_elimina_rol_en_uso_por_usuario_activo_rn09` → **DEF-02**.
2. `test_hu22_cierre_auxilio.py::test_cierre_confirmado_incluye_estado_pago_pendiente_de_liberacion` → **DEF-06**.
3. `test_hu22_cierre_auxilio.py::test_cierre_con_estado_no_cerrable_devuelve_422_segun_hu` → **DEF-08**.

## Defectos detectados

| ID | Severidad | HU | Título | Estado |
|----|-----------|----|--------|--------|
| DEF-01 | Alta | Transversal | Entorno `.venv` (Python 3.14) incompatible con SQLAlchemy 2.0.30 | Pendiente |
| DEF-02 | Alta | HU-01 | `contar_usuarios_activos` es stub; permite eliminar roles en uso (RN-09) | Pendiente |
| DEF-03 | Alta | HU-06 / HU-11 | Routers no registrados en `main.py` (endpoints no expuestos) | Corregido e integrado en `development` |
| DEF-04 | Media | HU-11 | `PUT` sin `kilometraje` lo sobrescribe a 0 | Corregido e integrado en `development` |
| DEF-05 | Media | HU-11 | Unicidad de placa activa con índice específico de SQLite | Validado e integrado en `development` |
| DEF-06 | Alta | HU-22 | El cierre no expone `estadoPago` ni solicita a MOD-07 la liberación/captura; no se puede validar el fallo de pago ni el estado `PENDIENTE_LIBERACION` | Pendiente |
| DEF-07 | Alta | HU-22 | No se implementa el cierre automático por vencimiento del plazo de confirmación | Pendiente |
| DEF-08 | Media | HU-22 | Estado no cerrable: la HU espera 422 y la implementación responde 409 `TRANSICION_INVALIDA` | Pendiente de confirmar contrato |

Detalle, evidencia y recomendaciones en `docs/testing/defectos.md`.

## Limitaciones de la ejecución

- No se dispone de un motor productivo (PostgreSQL); toda la ejecución y el smoke se hicieron sobre SQLite.
- El entorno `.venv` original (Python 3.14.3) no colecta la suite; se usó `venv` con Python 3.12.10.
- HU-06 y HU-11 ya tienen sus routers registrados en `main.py`; la corrección se integró en `development` y se valida en OpenAPI.
- No se probaron concurrencia, carga ni renovación de tokens; el smoke valida solo el camino feliz de roles.
- HU-08: el límite de intentos es en memoria por proceso, no incluye `Retry-After` y el bloqueo se activa en el 5.º intento; confirmar la política esperada (observaciones no bloqueantes).
- HU-09: el caso 500 no se automatizó porque `APP_DEBUG=true` hace que Starlette devuelva la traza en lugar del sobre; confirmar `debug=false` en despliegue. Un token firmado con identidad inexistente devuelve 404 controlado (sin datos).
- HU-22: no existen la integración con MOD-07 ni el cierre por plazo, por lo que no se pudieron ejecutar esos escenarios. El caso de fallo del proveedor de pagos queda bloqueado por DEF-06.

## Conclusión

13 de las 15 HU del alcance pasan completamente. HU-01 mantiene el fallo funcional de RN-09 (DEF-02). HU-22 pasa 19/21: los dos fallos evidencian la ausencia de `estadoPago`/integración con MOD-07 (DEF-06) y la diferencia 422/409 para estado no cerrable (DEF-08); además falta el cierre automático por plazo (DEF-07). DEF-03, DEF-04 y DEF-05 ya están corregidos e integrados en `development`. Se recomienda atender DEF-01, DEF-02, DEF-06, DEF-07 y DEF-08 antes de declarar la entrega completa.

## Seguimiento posterior del QA — 2026-12-02

- Se integraron en `development` las correcciones de DEF-03, DEF-04 y DEF-05 (PR de corrección de HU-06/HU-11).
- HU-09 amplió su cobertura a **30/30** casos (22 en `test_perfil.py` + 8 de contrato).
- HU-11 amplió su cobertura a **15/15** casos con las pruebas de regresión.
- Se agregó HU-22 con **21 casos** (19 PASSED, 2 FAILED) y se documentaron DEF-06, DEF-07 y DEF-08.
- La suite completa quedó en **285 casos → 282 PASSED, 3 FAILED**.
- DEF-01 y DEF-02 continúan pendientes.
