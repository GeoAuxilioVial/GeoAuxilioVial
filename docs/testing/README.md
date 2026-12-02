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
venv\Scripts\python.exe -m pytest tests -q --junitxml=docs\testing\evidencias\logs\junit.xml
venv\Scripts\python.exe docs\testing\generar_reportes.py
```

## Nota de entorno

El `.venv` original (Python 3.14.3) no colecta la suite por incompatibilidad con SQLAlchemy 2.0.30 (DEF-01). Usar `venv\Scripts\python.exe` (Python 3.12.10). No se modificó código de producción: los defectos se reportan en `defectos.md`.
