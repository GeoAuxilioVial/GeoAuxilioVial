# PR: testing → development

- **Base:** `development`
- **Head:** `testing`
- **Enlace para crear el PR:** https://github.com/GeoAuxilioVial/GeoAuxilioVial/compare/development...testing?expand=1

> Copia el título y el cuerpo de abajo en el formulario del PR.

## Título

```
QA: pruebas de integración de 13 HU y reporte de defectos
```

## Cuerpo

```markdown
## Resumen

Ejecución del plan de pruebas de integración para las HU-01, 02, 03, 04, 06, 08, 11, 14, 15, 16, 17, 18 y 20, con documentación de resultados, evidencias y defectos detectados.

- Suite completa: **245 casos → 244 PASSED, 1 FAILED** (~21 s).
- Alcance de las 13 HU: **231 casos → 230 PASSED, 1 FAILED**.
- El único fallo es intencional y evidencia el defecto **DEF-02** (RN-09 en HU-01).

## Incluye

- Pruebas nuevas de HU-01 (`tests/test_hu01_roles.py`): CRUD de roles, permisos de administrador, validaciones, contrato JSON y caso RN-09.
- Pruebas de HU-08 (`tests/test_usuario.py` + `tests/test_hu08_auth_contract.py`): registro/login, JWT, contrato JSON, validaciones y límite de intentos.
- Smoke de integración sobre SQLite en archivo (`tests/test_smoke_sqlite_archivo.py`).
- Documentación en `docs/testing/`: resumen general, reporte de defectos, matriz de trazabilidad (231 filas), reportes por HU y logs de evidencia.
- Script `docs/testing/generar_reportes.py` para regenerar reportes y matriz desde los logs.

## Resultados por HU

| HU | Casos | PASSED | FAILED | Estado |
|----|------:|-------:|-------:|--------|
| HU-01 | 15 | 14 | 1 | Con defecto (DEF-02) |
| HU-02 | 12 | 12 | 0 | OK |
| HU-03 | 29 | 29 | 0 | OK |
| HU-04 | 15 | 15 | 0 | OK |
| HU-06 | 11 | 11 | 0 | No expuesto (DEF-03) |
| HU-08 | 25 | 25 | 0 | OK con observaciones no bloqueantes |
| HU-11 | 12 | 12 | 0 | No expuesto (DEF-03) + DEF-04/05 |
| HU-14 | 28 | 28 | 0 | OK |
| HU-15 | 12 | 12 | 0 | OK |
| HU-16 | 16 | 16 | 0 | OK |
| HU-17 | 13 | 13 | 0 | OK |
| HU-18 | 20 | 20 | 0 | OK |
| HU-20 | 22 | 22 | 0 | OK |
| Integración (smoke) | 1 | 1 | 0 | OK |

## Defectos detectados

| ID | Severidad | Título |
|----|-----------|--------|
| DEF-01 | Alta | `.venv` Python 3.14 incompatible con SQLAlchemy 2.0.30 (bloquea la suite) |
| DEF-02 | Alta | `contar_usuarios_activos` es stub; permite eliminar roles en uso (RN-09) |
| DEF-03 | Alta | Routers de tarifario (HU-06) y vehículos (HU-11) no registrados en `main.py` |
| DEF-04 | Media | `PUT` de vehículo sin `kilometraje` lo sobrescribe a 0 |
| DEF-05 | Media | Unicidad de placa activa con índice específico de SQLite |

Detalle, evidencia y recomendaciones: `docs/testing/defectos.md`.

## Observaciones HU-08 (no bloqueantes)

- El límite de intentos es en memoria por proceso, sin encabezado `Retry-After`; el bloqueo se activa en el 5.º intento (confirmar la política esperada).
- Las respuestas 409 y 429 incluyen `datos.codigo`; el ejemplo de referencia mostraba `datos: null` (diferencia menor).

## Nota sobre el fallo intencional

`tests/test_hu01_roles.py::test_no_elimina_rol_en_uso_por_usuario_activo_rn09` falla porque el endpoint responde `200` en lugar de `409` (DEF-02). Es evidencia del defecto; debe pasar cuando se implemente `contar_usuarios_activos`. No hay workflows de CI en el repositorio, por lo que no bloquea checks automáticos.

## Nota sobre la base del PR

`development` está 6 merges atrás de `testing`: además de los commits de QA, el PR incluye los merges #48, #50, #54, #57, #61–#69 que ya están en `main`/`staging`. Confirmar si se desea esa base o rebasar antes de fusionar.

## Cómo ejecutar

```powershell
venv\Scripts\python.exe -m pytest tests -q --junitxml=docs\testing\evidencias\logs\junit.xml
```

## Checklist

- [x] Pruebas ejecutadas y evidencias adjuntas
- [x] Matriz de trazabilidad generada
- [x] Defectos documentados con severidad y recomendación
- [x] HU-08 cubierta con 25 casos (sin defectos bloqueantes)
- [ ] Revisar los 5 defectos con el equipo de desarrollo
- [ ] Confirmar base del PR (`development` vs `staging`)
- [ ] Decidir si DEF-04 y DEF-05 se cubren con tests de regresión (snippets en `docs/testing/tests_regresion_def04_def05.md`)
```
