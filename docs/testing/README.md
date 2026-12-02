# Paquete de pruebas — GeoAuxilioVial

Documentación y evidencias de la ejecución de pruebas de las HU-01, 02, 03, 04, 06, 08, 09, 11, 14, 15, 16, 17, 18 y 20.

## Contenido

| Ruta | Descripción |
|------|-------------|
| `resumen_general.md` | Consolidado de resultados por HU y suite completa |
| `defectos.md` | Defectos detectados (DEF-01 a DEF-05) con evidencia y recomendaciones |
| `matriz_trazabilidad.csv` | HU, archivo, test y resultado de cada caso (253 filas) |
| `HU-XX/reporte_ejecucion.md` | Reporte por HU: objetivo, comando, tabla de casos y observaciones |
| `evidencias/logs/HU-XX.log` | Salida `pytest -v` por HU |
| `evidencias/logs/junit.xml` | Resultado JUnit de la suite completa |
| `evidencias/logs/pytest_full.log` | Salida de la suite completa |
| `evidencias/logs/entorno_python314.log` | Evidencia del bloqueo de entorno (DEF-01) |
| `evidencias/logs/router_registro.log` | Evidencia de routers no registrados (DEF-03) |
| `generar_reportes.py` | Regenera reportes por HU y la matriz desde los logs |

## Reproducción

```powershell
py -3.12 -m pytest tests -q --junitxml=docs\testing\evidencias\logs\junit.xml
py -3.12 docs\testing\generar_reportes.py
```

## Nota de entorno y estado de las correcciones

El entorno original `.venv` (Python 3.14.3) presentó incompatibilidad con SQLAlchemy 2.0.30 (DEF-01). Para ejecutar las pruebas se utilizó Python 3.12.10.

La ejecución inicial documentó los defectos encontrados en `defectos.md`. Posteriormente se corrigieron DEF-03, DEF-04 y DEF-05 en la rama `fix/qa-hu06-hu11`, con las pruebas de regresión correspondientes.

Estas correcciones todavía están pendientes de integración en `development`. DEF-01 y DEF-02 continúan pendientes.
