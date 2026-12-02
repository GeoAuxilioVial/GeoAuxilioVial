# Reporte de ejecución HU-01 — Gestión de roles y permisos

- **Fecha:** 2026-12-02
- **Responsable:** Gestión de Integración y Testing
- **Entorno:** Python 3.12.10 (`venv`), pytest 9.2.0, SQLite (memoria + archivo para smoke)
- **Objetivo:** Validar el CRUD de roles, la autorización exclusiva de administrador, las validaciones de entrada, el contrato JSON estándar y la regla RN-09 (impedir eliminar un rol en uso).
- **Archivo(s):** `tests/test_hu01_roles.py`, `tests/test_smoke_sqlite_archivo.py`
- **Comando:** `venv\Scripts\python.exe -m pytest tests\test_hu01_roles.py tests\test_smoke_sqlite_archivo.py -v`
- **Log de evidencia:** `docs/testing/evidencias/logs/HU-01.log`

## Resultado general

- Total de casos: **16**
- PASSED: **15** | FAILED: **1** | ERROR: **0** | SKIPPED: **0**

## Casos ejecutados

| # | Caso (test) | Resultado |
|---|-------------|-----------|
| 1 | `tests/test_hu01_roles.py::test_listar_roles_requiere_autenticacion` | PASSED |
| 2 | `tests/test_hu01_roles.py::test_listar_roles_con_autenticacion` | PASSED |
| 3 | `tests/test_hu01_roles.py::test_admin_crea_rol_valido_y_persiste` | PASSED |
| 4 | `tests/test_hu01_roles.py::test_codigo_duplicado_devuelve_409` | PASSED |
| 5 | `tests/test_hu01_roles.py::test_campos_invalidos_devuelve_422` | PASSED |
| 6 | `tests/test_hu01_roles.py::test_json_mal_formado_devuelve_400` | PASSED |
| 7 | `tests/test_hu01_roles.py::test_no_admin_no_puede_crear_rol` | PASSED |
| 8 | `tests/test_hu01_roles.py::test_admin_actualiza_rol_valido` | PASSED |
| 9 | `tests/test_hu01_roles.py::test_actualizar_rol_inexistente_devuelve_404` | PASSED |
| 10 | `tests/test_hu01_roles.py::test_actualizar_a_codigo_duplicado_devuelve_409` | PASSED |
| 11 | `tests/test_hu01_roles.py::test_no_admin_no_actualiza_ni_elimina` | PASSED |
| 12 | `tests/test_hu01_roles.py::test_eliminar_rol_sin_uso` | PASSED |
| 13 | `tests/test_hu01_roles.py::test_eliminar_rol_inexistente_devuelve_404` | PASSED |
| 14 | `tests/test_hu01_roles.py::test_sobre_json_contrato` | PASSED |
| 15 | `tests/test_hu01_roles.py::test_no_elimina_rol_en_uso_por_usuario_activo_rn09` | FAILED |
| 16 | `tests/test_smoke_sqlite_archivo.py::test_smoke_sqlite_archivo_roles` | PASSED |

## Observaciones

- `test_no_elimina_rol_en_uso_por_usuario_activo_rn09` FALLA: el endpoint devuelve 200 en lugar de 409 porque `contar_usuarios_activos` es un stub que retorna 0 (ver defecto **DEF-02**).
- `test_smoke_sqlite_archivo_roles` ejecuta la app real contra la BD SQLite en archivo (sin override de `get_db`): PASSED.
