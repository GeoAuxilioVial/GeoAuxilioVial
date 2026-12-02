# Reverificación de correcciones HU-06 y HU-11

- **Fecha:** 2026-12-02
- **Responsable:** Gestión de Integración y Testing
- **Rama de QA:** `qa/HU-06-HU-11`
- **Base:** `origin/development` en `ceb3256`, que incluye el squash `#71` (`fix(qa): corregir defectos HU06 y HU11`)
- **Alcance:** DEF-03, DEF-04 y DEF-05

## Objetivo

Verificar de forma independiente las correcciones de HU-06 (tarifario y métodos de pago) y HU-11 (registro de vehículos) integradas en `development`, y confirmar que no introducen regresiones.

## Cambios revisados del PR del compañero

| Defecto | Cambio revisado | Verificación |
|---------|-----------------|--------------|
| DEF-03 | Registro de `tarifario_router` y `vehiculos.router` en `main.py`; inicialización de HU-06 | Rutas presentes en `app.routes` y en OpenAPI |
| DEF-04 | Separación de `VehiculoActualizacion`; `kilometraje` opcional; repositorio conserva el valor si es `None` | `PUT` sin `kilometraje` conserva 45000 |
| DEF-05 | Índice único parcial de placa activa en SQLite y traducción de la violación a 409 | Placa inactiva reutilizable; placa activa duplicada rechazada |

## Resultados

| Ejecución | Casos | PASSED | FAILED | Evidencia |
|-----------|------:|-------:|-------:|-----------|
| HU-06 | 11 | 11 | 0 | `HU-06.log` |
| HU-11 | 15 | 15 | 0 | `HU-11.log` |
| Conjunta HU-06 + HU-11 | 26 | 26 | 0 | `reverificacion_HU-06_HU-11.log` |
| Focalizadas DEF-03/04/05 | 3 | 3 | 0 | `reverificacion_defectos_HU-06_HU-11.log` |
| Suite completa (base sin HU-22) | 264 | 263 | 1 | `reverificacion_full_HU-06_HU-11.log` |

El único fallo de la suite completa es `test_hu01_roles.py::test_no_elimina_rol_en_uso_por_usuario_activo_rn09`, que corresponde a **DEF-02** y no está relacionado con estas correcciones.

## Verificación de DEF-03

Rutas confirmadas:

```text
/api/v1/parametros/tarifario
/api/v1/vehiculos
/api/v1/vehiculos/{vehiculoId}
```

La prueba `test_main_registra_routers_hu06_y_hu11_en_openapi` pasa y confirma la exposición en OpenAPI. Evidencia adicional: `router_registro_verificacion.log`.

## Verificación de DEF-04

La prueba `test_actualizar_vehiculo_sin_kilometraje_conserva_valor` pasa: el vehículo conserva `kilometraje=45000` después de un `PUT` que omite el campo.

## Verificación de DEF-05

La prueba `test_indice_placa_activa_sqlite_permite_reutilizar_placa_inactiva` pasa:

- Se permite reutilizar una placa cuyo vehículo anterior está inactivo.
- Se rechaza la placa duplicada cuando existe otro vehículo activo.
- La respuesta del rechazo es **409**.

## Observaciones no bloqueantes

- Las pruebas aisladas de HU-06 todavía incluyen manualmente el router de tarifario; la integración real se cubre con la prueba de OpenAPI de HU-11. No invalida la corrección, pero conviene alinear el fixture en una limpieza posterior.
- Los logs generados por `pytest -v` contienen tabulaciones y espacios finales provenientes de la salida de las pruebas; no son errores del código fuente.

## Conclusión

Las correcciones de DEF-03, DEF-04 y DEF-05 están integradas en `development` y fueron revalidadas satisfactoriamente: **26/26 pruebas de HU-06/HU-11 PASSED** y sin regresiones atribuibles a estos cambios. DEF-01 y DEF-02 siguen pendientes.

> Nota de integración: este PR se basa en `development` antes de integrar el PR de HU-22. Después de esa integración se debe rebasar esta rama y regenerar la matriz para reflejar los 285 casos del alcance acumulado.
