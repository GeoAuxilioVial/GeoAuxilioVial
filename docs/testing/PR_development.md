# PR: testing → development

- **Base:** `development`
- **Head:** `testing`
- **Enlace para crear el PR:** https://github.com/GeoAuxilioVial/GeoAuxilioVial/compare/development...testing?expand=1

> Copia el título y el cuerpo de abajo en el formulario del PR.
>
> **Actualización 2026-12-02:** este PR ya fue integrado como squash (`#70`). Las correcciones de DEF-03, DEF-04 y DEF-05 también están integradas en `development`. El seguimiento de HU-22 se encuentra al final de este documento.

## Título

```
QA: pruebas de integración de 14 HU y reporte de defectos
```

## Cuerpo

```markdown
## Resumen

Ejecución del plan de pruebas de integración para las HU-01, 02, 03, 04, 06, 08, 09, 11, 14, 15, 16, 17, 18 y 20, con documentación de resultados, evidencias y defectos detectados.

- Suite completa: **253 casos → 252 PASSED, 1 FAILED** (~25 s).
- Alcance de las 14 HU: **253 casos → 252 PASSED, 1 FAILED** (coincide con la suite completa).
- El único fallo es intencional y evidencia el defecto **DEF-02** (RN-09 en HU-01).

## Incluye

- Pruebas nuevas de HU-01 (`tests/test_hu01_roles.py`): CRUD de roles, permisos de administrador, validaciones, contrato JSON y caso RN-09.
- Pruebas de HU-08 (`tests/test_usuario.py` + `tests/test_hu08_auth_contract.py`): registro/login, JWT, contrato JSON, validaciones y límite de intentos.
- Pruebas de HU-09 (`tests/test_perfil.py` + `tests/test_hu09_perfil_contract.py`): perfil por identidad, campos editables, validaciones y sobre JSON.
- Smoke de integración sobre SQLite en archivo (`tests/test_smoke_sqlite_archivo.py`).
- Documentación en `docs/testing/`: resumen general, reporte de defectos, matriz de trazabilidad (253 filas), reportes por HU y logs de evidencia.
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
| HU-09 | 22 | 22 | 0 | OK con observaciones no bloqueantes |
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

## Observaciones HU-09 (no bloqueantes)

- El caso 500 no se automatizó porque `APP_DEBUG=true` hace que Starlette devuelva la traza en lugar del sobre; confirmar `debug=false` en despliegue.
- Un token firmado con identidad inexistente devuelve 404 controlado (sin datos); la historia no define un código específico para ese caso.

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
- [x] HU-09 cubierta con 22 casos (sin defectos bloqueantes)
- [ ] Revisar los 5 defectos con el equipo de desarrollo
- [ ] Confirmar base del PR (`development` vs `staging`)
- [ ] Decidir si DEF-04 y DEF-05 se cubren con tests de regresión (snippets en `docs/testing/tests_regresion_def04_def05.md`)
```

## Seguimiento posterior del QA — 2026-12-01

Después de la ejecución inicial documentada en este PR, se creó la rama `fix/qa-hu06-hu11` a partir de `development` para corregir los defectos DEF-03, DEF-04 y DEF-05.

### Correcciones realizadas

| Defecto | Corrección | Validación |
|---------|------------|------------|
| DEF-03 | Registro de los routers HU-06 y HU-11 en `main.py` e inicialización de HU-06. | Verificación de endpoints en OpenAPI y pruebas de HU-06/HU-11. |
| DEF-04 | El PUT conserva el kilometraje existente cuando no se envía ese campo. | Prueba de regresión aprobada. |
| DEF-05 | Se conserva el índice único parcial para SQLite y se valida su comportamiento. | Prueba de reutilización de placa inactiva y rechazo de placa activa duplicada. |

### Pruebas posteriores

- HU-06 y HU-11: **25/25 PASSED**.
- HU-11: **15/15 PASSED**, incluidas las pruebas de regresión.
- Los cambios están en `fix/qa-hu06-hu11`.
- No se han integrado todavía en `development`.

### Estado pendiente

- DEF-01: incompatibilidad del entorno Python 3.14, fuera del alcance de esta corrección.
- DEF-02: incumplimiento de RN-09 en HU-01, pendiente de atención por el equipo responsable.
- DEF-03, DEF-04 y DEF-05: corregidos y validados en la rama de trabajo, pendientes de integración.

**Nota:** los resultados y el checklist del PR original corresponden a la ejecución inicial de QA. Este seguimiento registra las correcciones posteriores sin modificar esa evidencia histórica.

---

## Actualización — QA HU-22 (2026-12-02)

- **Rama de trabajo:** `qa/HU-22` (creada desde `development`).
- **Alcance acumulado:** 15 HU.
- **Suite completa:** **285 casos → 282 PASSED, 3 FAILED** (~25 s).
- **HU-22:** **21 casos → 19 PASSED, 2 FAILED**.

### Brechas y defectos de HU-22

| ID | Severidad | Descripción |
|----|-----------|-------------|
| DEF-06 | Alta | La respuesta de cierre no incluye `estadoPago` y no se solicita a MOD-07 la liberación/captura; no se puede validar el fallo de pago ni el estado `PENDIENTE_LIBERACION`. |
| DEF-07 | Alta | No se implementa el cierre automático por vencimiento del plazo de confirmación. |
| DEF-08 | Media | Estado no cerrable: la HU espera 422 y la implementación responde 409 `TRANSICION_INVALIDA` (sin cambiar el estado). |

### Estado de los defectos anteriores

- DEF-03, DEF-04 y DEF-05: corregidos, integrados en `development` y revalidados por QA; HU-06 11/11 y HU-11 15/15.
- DEF-01 y DEF-02: continúan pendientes.
- HU-09 amplió su cobertura a **30/30** (22 en `test_perfil.py` + 8 de contrato).
- El PR `#77` (HU-22) fue integrado; la rama `qa/HU-06-HU-11` se actualizó con `development` y el PR `#78` contiene la reverificación final.

### Evidencias

- `docs/testing/HU-22/reporte_ejecucion.md`
- `docs/testing/evidencias/logs/HU-22.log`
- `docs/testing/evidencias/logs/junit.xml`
- `docs/testing/evidencias/logs/pytest_full.log`
- `docs/testing/matriz_trazabilidad.csv` (285 filas)

### Checklist HU-22

- [x] Pruebas ejecutadas y evidencias adjuntas
- [x] Matriz de trazabilidad regenerada
- [x] Defectos documentados con severidad y recomendación
- [x] Regresión de HU-20 (22/22 PASSED)
- [ ] Implementar integración con MOD-07 (DEF-06)
- [ ] Implementar cierre por plazo (DEF-07)
- [ ] Confirmar contrato 422/409 para estado no cerrable (DEF-08)
