"""Genera los reportes por HU y la matriz de trazabilidad desde los logs de pytest."""
from __future__ import annotations

import csv
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
LOGS = BASE / "evidencias" / "logs"

INFO: dict[str, dict] = {
    "HU-01": {
        "titulo": "Gestión de roles y permisos",
        "objetivo": "Validar el CRUD de roles, la autorización exclusiva de administrador, las validaciones de entrada, el contrato JSON estándar y la regla RN-09 (impedir eliminar un rol en uso).",
        "archivos": ["tests/test_hu01_roles.py", "tests/test_smoke_sqlite_archivo.py"],
        "comando": r"venv\Scripts\python.exe -m pytest tests\test_hu01_roles.py tests\test_smoke_sqlite_archivo.py -v",
        "observaciones": [
            "`test_no_elimina_rol_en_uso_por_usuario_activo_rn09` FALLA: el endpoint devuelve 200 en lugar de 409 porque `contar_usuarios_activos` es un stub que retorna 0 (ver defecto **DEF-02**).",
            "`test_smoke_sqlite_archivo_roles` ejecuta la app real contra la BD SQLite en archivo (sin override de `get_db`): PASSED.",
        ],
    },
    "HU-02": {
        "titulo": "Tipos de vehículo",
        "objetivo": "Validar el catálogo de tipos de vehículo: listado, consulta, alta y reglas de validación/duplicidad.",
        "archivos": ["tests/test_hu02_tipos_vehiculo.py"],
        "comando": r"venv\Scripts\python.exe -m pytest tests\test_hu02_tipos_vehiculo.py -v",
        "observaciones": ["Sin defectos detectados en la ejecución."],
    },
    "HU-03": {
        "titulo": "Zonas de cobertura y documentos requeridos",
        "objetivo": "Validar el CRUD de zonas de cobertura (centro, radio, estado), restricciones de autorización y la configuración de documentos requeridos por tipo de servicio.",
        "archivos": ["tests/test_zonas_cobertura.py", "tests/test_documentos_requeridos.py"],
        "comando": r"venv\Scripts\python.exe -m pytest tests\test_zonas_cobertura.py tests\test_documentos_requeridos.py -v",
        "observaciones": ["Sin defectos detectados en la ejecución."],
    },
    "HU-04": {
        "titulo": "Parámetros de auxilio",
        "objetivo": "Validar la consulta y actualización de parámetros configurables del servicio de auxilio, incluyendo validaciones de rango y contrato de respuesta.",
        "archivos": ["tests/test_hu04_parametros_auxilio.py"],
        "comando": r"venv\Scripts\python.exe -m pytest tests\test_hu04_parametros_auxilio.py -v",
        "observaciones": ["Sin defectos detectados en la ejecución."],
    },
    "HU-06": {
        "titulo": "Tarifario y métodos de pago",
        "objetivo": "Validar el versionado del tarifario (tarifa base, valor por km y recargos) y la consulta/actualización de métodos de pago.",
        "archivos": ["tests/test_hu06_tarifario_metodos_pago.py"],
        "comando": r"venv\Scripts\python.exe -m pytest tests\test_hu06_tarifario_metodos_pago.py -v",
        "observaciones": [
            "11/11 casos PASSED.",
            "El router `tarifario_router` está registrado en `main.py` y su exposición se valida en OpenAPI (DEF-03 corregido, integrado y revalidado).",
            "La implementación no expone eliminación de tarifario ni de métodos de pago; la regla de no-eliminación en uso no aplica al contrato actual.",
        ],
    },
    "HU-08": {
        "titulo": "Registro e inicio de sesión con JWT",
        "objetivo": "Validar registro e inicio de sesión: validaciones, unicidad normalizada de correo, rol CLIENTE por defecto, hash adaptativo, emisión y firma de JWT con expiración, contrato JSON y errores 400/401/409/422/429 con límite de intentos.",
        "archivos": ["tests/test_usuario.py", "tests/test_hu08_auth_contract.py"],
        "comando": r"venv\Scripts\python.exe -m pytest tests\test_usuario.py tests\test_hu08_auth_contract.py -v",
        "observaciones": [
            "25/25 casos PASSED (18 existentes en `test_usuario.py` + 7 de contrato en `test_hu08_auth_contract.py`).",
            "El bloqueo por intentos fallidos se activa en el 5.º intento (`MAX_INTENTOS_FALLIDOS=5`); confirmar si la política espera 429 en el 6.º (posible off-by-one, no bloqueante).",
            "Las respuestas 409 y 429 incluyen `datos.codigo` (`CORREO_DUPLICADO` / `LIMITE_INTENTOS_EXCEDIDO`); el ejemplo de referencia mostraba `datos: null`. Diferencia menor, no bloqueante.",
            "No se incluye el encabezado `Retry-After` en 429 (recomendado, no obligatorio en la HU).",
            "El límite de intentos es en memoria por proceso; no persiste entre reinicios ni se comparte entre instancias.",
        ],
    },
    "HU-09": {
        "titulo": "Gestión de perfiles de usuario",
        "objetivo": "Validar consulta y actualización del perfil autenticado: identidad desde el JWT, campos permitidos y editables, persistencia, rechazo de campos no editables o desconocidos, validaciones, errores 400/401/422 y sobre JSON con `fechaHora`.",
        "archivos": ["tests/test_perfil.py", "tests/test_hu09_perfil_contract.py"],
        "comando": r"venv\Scripts\python.exe -m pytest tests\test_perfil.py tests\test_hu09_perfil_contract.py -v",
        "observaciones": [
            "30/30 casos PASSED (22 en `test_perfil.py` + 8 de contrato en `test_hu09_perfil_contract.py`).",
            "Se verifican el sobre JSON y `fechaHora` con zona -05:00 en GET/PUT exitosos y en 400/401/422.",
            "Se valida aislamiento por identidad: GET y PUT solo operan sobre el usuario del token; el PUT de otra identidad no modifica el perfil ajeno.",
            "El caso 500 no se automatizó porque `APP_DEBUG=true` hace que Starlette devuelva la traza en lugar del sobre; el manejador controlado existe en `app/core/errors.py` (confirmar `debug=false` en despliegue).",
            "Un token firmado con `sub` de usuario inexistente devuelve 404 controlado (sin datos); la historia no define un código específico para ese caso.",
        ],
    },
    "HU-11": {
        "titulo": "Registro de vehículos",
        "objetivo": "Validar el registro, consulta y actualización de vehículos (placa, tipo, propietario), unicidad de placa activa y validaciones de datos.",
        "archivos": ["tests/test_hu11_registro_vehiculos.py"],
        "comando": r"venv\Scripts\python.exe -m pytest tests\test_hu11_registro_vehiculos.py -v",
        "observaciones": [
            "15/15 casos PASSED.",
            "El router `vehiculos.router` está registrado en `main.py` y su exposición se valida en OpenAPI (DEF-03 corregido, integrado y revalidado).",
            "`PUT` sin `kilometraje` conserva el valor anterior (DEF-04 corregido, integrado y revalidado); hay prueba de regresión.",
            "La unicidad de placa activa usa un índice parcial SQLite (`sqlite_where`) y fue validada para el motor del proyecto (DEF-05).",
        ],
    },
    "HU-14": {
        "titulo": "Gestión de proveedores",
        "objetivo": "Validar el alta, consulta y actualización de proveedores, su relación con tipos de servicio/zonas y las validaciones de datos.",
        "archivos": ["tests/test_proveedores.py"],
        "comando": r"venv\Scripts\python.exe -m pytest tests\test_proveedores.py -v",
        "observaciones": [
            "El archivo `test_proveedores.py` también contiene pruebas de migración de ubicación de la HU-17; se contabilizan aquí por archivo.",
        ],
    },
    "HU-15": {
        "titulo": "Disponibilidad del proveedor",
        "objetivo": "Validar el cambio de disponibilidad del proveedor y su efecto en la elegibilidad para asignaciones.",
        "archivos": ["tests/test_disponibilidad_proveedor.py"],
        "comando": r"venv\Scripts\python.exe -m pytest tests\test_disponibilidad_proveedor.py -v",
        "observaciones": ["Sin defectos detectados en la ejecución."],
    },
    "HU-16": {
        "titulo": "Vigencia de documentos",
        "objetivo": "Validar el control de vigencia de documentos del proveedor, el bloqueo/suspensión por vencimiento y la consulta de estado.",
        "archivos": ["tests/test_vigencia_documentos.py"],
        "comando": r"venv\Scripts\python.exe -m pytest tests\test_vigencia_documentos.py -v",
        "observaciones": ["Sin defectos detectados en la ejecución."],
    },
    "HU-17": {
        "titulo": "Ubicación del proveedor",
        "objetivo": "Validar la actualización de la ubicación geográfica del proveedor y la marca de tiempo/frescura usada por búsquedas cercanas.",
        "archivos": ["tests/test_ubicacion.py"],
        "comando": r"venv\Scripts\python.exe -m pytest tests\test_ubicacion.py -v",
        "observaciones": ["Sin defectos detectados en la ejecución."],
    },
    "HU-18": {
        "titulo": "Proveedores cercanos",
        "objetivo": "Validar la búsqueda de proveedores candidatos por ubicación, radio, tipo de servicio, cobertura, disponibilidad y vigencia documental.",
        "archivos": ["tests/test_proveedores_cercanos.py"],
        "comando": r"venv\Scripts\python.exe -m pytest tests\test_proveedores_cercanos.py -v",
        "observaciones": [
            "Incluye dependencias cruzadas con HU-03 (cobertura), HU-15 (disponibilidad) y HU-16 (documentos vencidos).",
        ],
    },
    "HU-20": {
        "titulo": "Asignaciones de servicio",
        "objetivo": "Validar la creación y consulta de asignaciones de servicio, reglas de expiración automática y control de estados.",
        "archivos": ["tests/test_asignaciones.py"],
        "comando": r"venv\Scripts\python.exe -m pytest tests\test_asignaciones.py -v",
        "observaciones": ["22/22 casos PASSED (regresión de HU-20 sobre la rama con HU-22)."],
    },
    "HU-22": {
        "titulo": "Cierre formal del servicio de auxilio",
        "objetivo": "Validar la finalización por el proveedor y la confirmación de cierre por el cliente: autorización por rol e identidad, transiciones de estado, idempotencia/duplicados, contrato JSON, auditoría y coordinación con pagos (MOD-07).",
        "archivos": ["tests/test_hu22_cierre_auxilio.py"],
        "comando": r"venv\Scripts\python.exe -m pytest tests\test_hu22_cierre_auxilio.py -v",
        "observaciones": [
            "21 casos: 19 PASSED y 2 FAILED. Los fallos evidencian **DEF-06** (la respuesta no incluye `estadoPago` ni se integra con MOD-07) y **DEF-08** (la HU exige 422 para estado no cerrable; la implementación responde 409).",
            "Se validan la finalización del proveedor, el cierre por el cliente, el rol requerido, la identidad del token, la finalización previa, el estado `ACEPTADA`, la transición a `COMPLETADO`, el registro de cierre y la auditoría.",
            "No se implementó el cierre automático por vencimiento del plazo (**DEF-07**): no existe configuración de plazo ni tarea de expiración.",
            "El cierre duplicado responde 409 `TRANSICION_INVALIDA` y los 409 incluyen `datos.codigo`; la HU no define un código específico para el duplicado (observación no bloqueante).",
            "No existían pruebas de HU-22 en ninguna rama/ref, pese a la afirmación del programador de 14 pruebas aprobadas; este archivo fue creado por QA.",
        ],
    },
}

PATRON = re.compile(r"^(tests[\\/].+?)\s+(PASSED|FAILED|ERROR|SKIPPED)\b")
ESTADOS = ["PASSED", "FAILED", "ERROR", "SKIPPED"]


def leer_texto(ruta: Path) -> str:
    datos = ruta.read_bytes()
    if datos[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return datos.decode("utf-16")
    return datos.decode("utf-8-sig", errors="replace")


def parsear_log(ruta: Path) -> list[tuple[str, str]]:
    casos: list[tuple[str, str]] = []
    for linea in leer_texto(ruta).splitlines():
        coincidencia = PATRON.match(linea.strip())
        if coincidencia:
            casos.append((coincidencia.group(1).replace("\\", "/"), coincidencia.group(2)))
    return casos


def escribir_reporte(hu: str, info: dict, casos: list[tuple[str, str]]) -> None:
    conteo = {estado: sum(1 for _, r in casos if r == estado) for estado in ESTADOS}
    lineas = [
        f"# Reporte de ejecución {hu} — {info['titulo']}",
        "",
        "- **Fecha:** 2026-12-02",
        "- **Responsable:** Gestión de Integración y Testing",
        "- **Entorno:** Python 3.12.10 (`venv`), pytest 9.2.0, SQLite (memoria + archivo para smoke)",
        f"- **Objetivo:** {info['objetivo']}",
        "- **Archivo(s):** " + ", ".join(f"`{a}`" for a in info["archivos"]),
        f"- **Comando:** `{info['comando']}`",
        f"- **Log de evidencia:** `docs/testing/evidencias/logs/{hu}.log`",
        "",
        "## Resultado general",
        "",
        f"- Total de casos: **{len(casos)}**",
        f"- PASSED: **{conteo['PASSED']}** | FAILED: **{conteo['FAILED']}** | ERROR: **{conteo['ERROR']}** | SKIPPED: **{conteo['SKIPPED']}**",
        "",
        "## Casos ejecutados",
        "",
        "| # | Caso (test) | Resultado |",
        "|---|-------------|-----------|",
    ]
    for indice, (nodeid, resultado) in enumerate(casos, start=1):
        lineas.append(f"| {indice} | `{nodeid}` | {resultado} |")
    lineas += ["", "## Observaciones", ""]
    lineas += [f"- {observacion}" for observacion in info["observaciones"]]
    lineas.append("")
    destino = BASE / hu
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "reporte_ejecucion.md").write_text("\n".join(lineas), encoding="utf-8")


def main() -> None:
    filas: list[tuple[str, str, str, str]] = []
    for ruta in sorted(LOGS.glob("HU-*.log")):
        hu = ruta.stem
        info = INFO.get(hu)
        if info is None:
            continue
        casos = parsear_log(ruta)
        escribir_reporte(hu, info, casos)
        for nodeid, resultado in casos:
            archivo = nodeid.split("::", 1)[0]
            hu_fila = "INTEGRACION" if "test_smoke" in nodeid else hu
            filas.append((hu_fila, archivo, nodeid, resultado))

    destino = BASE / "matriz_trazabilidad.csv"
    with destino.open("w", newline="", encoding="utf-8-sig") as manejador:
        escritor = csv.writer(manejador)
        escritor.writerow(["HU", "Archivo", "Test", "Resultado"])
        escritor.writerows(filas)
    print(f"Reportes generados: {len(list(LOGS.glob('HU-*.log')))}")
    print(f"Filas en matriz: {len(filas)}")


if __name__ == "__main__":
    main()
