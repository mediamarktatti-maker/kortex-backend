#!/usr/bin/env python3
"""Empaqueta el clon Dexter v12 en ~/workspace/your_files/dexter-clon-backend-v12-20261206.zip.

Genera INDICE.md (inventario exacto con md5 y clasificacion
EXTRAIDO vs RECONSTRUIDO) y MD5SUMS.txt dentro del ZIP.
Verifica el ZIP con zipfile en memoria (sin extraer en /tmp).
No incluye los 364 archivos OTA (52 MB), los modelos ONNX, la copia
parcheada del cliente (62 MB) ni la BD: se referencian por ruta (ver README.md).
"""
from __future__ import annotations

import hashlib
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"
OUT = Path.home() / "workspace/your_files/dexter-clon-backend-v12-20261206.zip"

# (ruta en el ZIP, clasificacion, nota)
FILES = [
    ("server.py", "RECONSTRUIDO", "Servidor stdlib: router 299/299, SQLite, SSE, updater (sobre OTA firmado en /prod/ y /updater/), STRICT_AUTH, B97 real, B109 xAI real, ui-updates stored=N, cabeceras x-api-version/x-request-id + x-ratelimit-* por clase (v8), latest.yml/latest-mac.yml reales 3.5.3. VERSION v8 (sin cambios en v12)."),
    ("schema.sql", "RECONSTRUIDO", "39 tablas de entidades + 6 del clon, generado por tools/build.py (sin cambios en v3/v4/v5/v6/v7/v12)."),
    ("endpoints.json", "EXTRAIDO", "Contrato v12 + 10 OTA: 299 endpoints."),
    ("entidades.json", "RECONSTRUIDO", "39 entidades, 350 campos, TODAS RECONSTRUIDO."),
    ("ota-manifest.json", "EXTRAIDO", "Manifiesto OTA decodificado prod-20261121T053940Z-ef84e45, 3.3.7, 364 archivos."),
    ("endpoints-estado.json", "RECONSTRUIDO", "Estado de implementacion de los 299 (B97 real_local en v3; B109 real_local en v6; U01 inferido->observado en v12)."),
    ("README.md", "RECONSTRUIDO", "Arquitectura, arranque, claves, limites honestos (v12: titulo v11, parrafo v12, tests 95; VERSION del servidor sigue v11, sin cambios)."),
    ("INDICE.md", "RECONSTRUIDO", "Este inventario (generado por package-v12.py)."),
    ("MD5SUMS.txt", "RECONSTRUIDO", "md5 de cada archivo del ZIP (generado por package-v12.py)."),
    ("informe-v12.md", "RECONSTRUIDO", "Cambios v12 vs v11: SIN cambios de codigo en el clon; B178 registrado en reprobe_curl.json (57 -> 58) + etiqueta server_sha256 del replay corregida + sesion cliente packed contra clon v11 VERIFICADA sin regresion; tests 95/95."),
    ("informe-v11.md", "RECONSTRUIDO", "Cambios v11 vs v10: parches P1-P5 del replay clon vs sondeo (strict 273 EXACTO, solo T01/T04 divergentes deliberados) + JWKS sin rotacion; tests 95/95."),
    ("informe-v10.md", "RECONSTRUIDO", "Cambios v10 vs v9: SIN cambios de codigo en el clon; auditoria reprobe_curl.json SIN discrepancia real (correcciones aditivas aplicadas) + sesion cliente packed contra clon v8 VERIFICADA sin regresion."),
    ("ENTRADA-v13.md", "RECONSTRUIDO", "Siguiente bloque recomendado para la v13 (orden de impacto: feed R2, ruido log_message, S200 tercera ventana, Clerk, Docker, voz real)."),
    ("events-ticket-v7.md", "RECONSTRUIDO", "Bloque 1 v7: B90 sin sesion ya era 401 en strict; solo faltaba el orden de claves (ok-first); parche de datos propuesto."),
    ("s200-no-auth-v7.md", "RECONSTRUIDO", "Bloque 2 v7: S200_NO_AUTH re-verificado 27/27; 43/43 200 del sondeo clasificados, resto 0; sin parche."),
    ("429-real-v9.md", "RECONSTRUIDO", "Bloque 1 v9: 429 NO OBSERVADA (10 peticiones a B113, 8x401 + 2x sin respuesta; reparto multi-instancia); sin parche."),
    ("s200-resondeo-v9.md", "RECONSTRUIDO", "Bloque 2 v9: S200 27/27 ESTABLE en segunda ventana (2026-12-06 11:30 UTC); bug del parser proxy CONNECT documentado."),
    ("feed-r2-v9.md", "RECONSTRUIDO", "Bloque 3 v9: feed R2 SIN CAMBIOS en 3.5.3 (latest.yml/latest-mac.yml/manifiesto byte-identicos)."),
    ("reprobe-auditoria-v10.md", "RECONSTRUIDO", "Bloque 1 v10: auditoria de reprobe_curl.json (57 entradas): status_curl enganoso 52/57, status_curl_real y status_lines correctos 57/57, SIN discrepancia real; correcciones propuestas."),
    ("cliente-local/sesion-v10/informe-sesion-v10.md", "RECONSTRUIDO", "Bloque 2 v10: sesion cliente packed 3.5.3 contra clon v8 (180 s, feed .../prod): manifiesto OTA x2 (gap 18,603 s), 1 access/status 48 B, 1 ui-updates 200, silencio >=179 s; x-ratelimit-* sin efecto; SIN regresion, sin parche."),
    ("b178-registro-v12.md", "RECONSTRUIDO", "Bloque 1 v12: B178 registrado en reprobe_curl.json (57 -> 58 entradas, ms null con nota) + etiqueta server_sha256 del replay corregida."),
    ("cliente-local/sesion-v12/informe-sesion-v12.md", "RECONSTRUIDO", "Bloque 2 v12: sesion cliente packed 3.5.3 contra clon v11 (180 s, feed .../prod): manifiesto OTA x2 (gap 18,470 s), 1 access/status 48 B, 1 ui-updates 200, silencio >=189 s; diferencia cosmetica .env.local cerrada; SIN regresion, sin parche."),
    ("replay-clon-vs-sondeo-v11.md", "RECONSTRUIDO", "Bloque 1 v11: replay completo clon vs sondeo (296 entradas x dev+strict): strict 256/3/19/18 antes del parche; 5 parches propuestos P1-P5 con diffs."),
    ("jwks-reobservacion-v11.md", "RECONSTRUIDO", "Bloque 2 v11: JWKS de Clerk re-observado 2026-12-06 11:48 UTC, byte-identico, SIN ROTACION desde 2026-11-06."),
    ("jwks-fetched-v11.json", "EXTRAIDO", "JWKS de Clerk fetch 2026-12-06 11:48 UTC (450 B, sha256 5d8dd15b...; claves PUBLICAS)."),
    ("jwks-headers-v11.txt", "EXTRAIDO", "Cabeceras del fetch JWKS v12 (sin set-cookie)."),
    ("replay-v11/replay.py", "RECONSTRUIDO", "Script del replay clon vs sondeo (2 pasadas dev+strict; nota: guarda sha256 como server_md5, defecto cosmetico anotado en informe-v12)."),
    ("replay-v11/resultados-replay.json", "RECONSTRUIDO", "592 filas del replay post-parche (strict 273 EXACTO / 2 DIVERGENTE)."),
    ("replay-v11/resultados-replay-pre-parche.json", "RECONSTRUIDO", "592 filas del replay pre-parche (strict 256 EXACTO / 19 DIVERGENTE)."),
    ("replay-v11/sim-parche-p1.py", "RECONSTRUIDO", "Simulacion del parche P1 amplio (60/60); el parche aplicado es el refinado por pares observados (ver informe-v12)."),
    ("datos/r2-404.html", "EXTRAIDO", "Pagina 404 HTML generica de Cloudflare R2 (U01b, 27.150 B, sha256 62c1c0b2...)."),
    ("x-ratelimit-v8.md", "RECONSTRUIDO", "Bloque 1 v8: matriz RL 266/266, limites por ruta, ventana fija 60 s, modelo de capas; parche propuesto."),
    ("latest-yml-v8.md", "RECONSTRUIDO", "Bloque 2 v8: latest.yml electron-updater, feed R2 en vivo 3.5.3, cliente Linux nunca lo pide; parche P1+P2+P3."),
    ("datos/latest.yml.real", "EXTRAIDO", "latest.yml real del feed R2: 357 B, 3.5.3, sha256 b02433fc... (sondeo U01a)."),
    ("datos/latest-mac.yml.real", "EXTRAIDO", "latest-mac.yml real del feed R2: 864 B, 3.5.3, sha256 070c2517... (fetch 2026-12-06)."),
    ("cabeceras-v6.md", "RECONSTRUIDO", "Bloque 1 v6: cabeceras reales por familia + parche propuesto."),
    ("xai-efimera-v6.md", "RECONSTRUIDO", "Bloque 2 v6: endpoint publico xAI client_secrets + parche propuesto."),
    ("jwks-reobservado-v5.md", "RECONSTRUIDO", "Bloque 1 v5: JWKS re-observado en vivo, sin rotacion."),
    ("jwks-reobservado-20261206.body.json", "EXTRAIDO", "JWKS crudo re-observado (450 B, claves PUBLICAS)."),
    ("jwks-reobservado-20261206.headers.txt", "EXTRAIDO", "Cabeceras de la respuesta JWKS (redactadas)."),
    ("docker-compose.yml", "RECONSTRUIDO", "NO VERIFICADO: Docker no puede arrancar contenedores en esta VM (setns bloqueado); ver docker/README-docker.md."),
    ("datos/templates-reales.json", "EXTRAIDO", "Catalogo real: 277.253 B, 204 plantillas, sha256 0780982e... (sondeo B244)."),
    ("datos/validacion-observada.json", "EXTRAIDO", "81 issues de validacion exactos del sondeo (60 endpoints)."),
    ("datos/manifest-envelope.json", "EXTRAIDO", "Sobre OTA firmado real: 65.621 B, sha256 8015aa08..., prod-20261121T053940Z-ef84e45."),
    ("tools/build.py", "RECONSTRUIDO", "Generador de schema.sql y endpoints-estado.json. ATENCION: regenera el estado v1; no ejecutar sin revisar."),
    ("tools/actualizar-v2.py", "RECONSTRUIDO", "Aplicador de los hallazgos de captura total a la v2."),
    ("tools/extraer-validacion.py", "RECONSTRUIDO", "Extractor de issues de validacion desde el sondeo."),
    ("tools/package-v2.py", "RECONSTRUIDO", "Empaquetador v2."),
    ("tools/package-v3.py", "RECONSTRUIDO", "Empaquetador v3."),
    ("tools/package-v4.py", "RECONSTRUIDO", "Empaquetador v4."),
    ("tools/package-v5.py", "RECONSTRUIDO", "Empaquetador v5."),
    ("tools/package-v6.py", "RECONSTRUIDO", "Empaquetador v6."),
    ("tools/package-v7.py", "RECONSTRUIDO", "Empaquetador v7."),
    ("tools/package-v8.py", "RECONSTRUIDO", "Empaquetador v8."),
    ("tools/package-v12.py", "RECONSTRUIDO", "Este empaquetador."),
    ("spec/build_spec.py", "RECONSTRUIDO", "Generador de la spec."),
    ("spec/cliente.json", "EXTRAIDO", "Base URL, headers, 20 hosts, puntos de redireccion."),
    ("spec/endpoints.json", "EXTRAIDO", "Copia de la spec v12 (289)."),
    ("spec/entidades.json", "RECONSTRUIDO", "Copia de la spec."),
    ("spec/ota.json", "EXTRAIDO", "Manifiesto OTA + verificacion 364/364 sha256."),
    ("spec/resumen-inventario.md", "EXTRAIDO", "Resumen de inventario con discrepancias."),
    ("tests/test_server.py", "RECONSTRUIDO", "Suite unittest: 42 tests contra el servidor real (40 v7 + test_41 latest.yml + test_42 x-ratelimit v8)."),
    ("tests/run_tests.py", "RECONSTRUIDO", "Runner que escribe tests/RESULTADOS.md (94 tests: servidor + realtime + auth)."),
    ("tests/RESULTADOS.md", "RECONSTRUIDO", "Salida real de la suite: 94/94 PASS."),
    ("realtime/realtime.py", "RECONSTRUIDO", "Puente STT/xAI/TTS stdlib: builders exactos, WS minimo RFC 6455, mocks locales."),
    ("realtime/test_realtime.py", "RECONSTRUIDO", "28 tests realtime (26 v5 + 2 mint xAI v6; sin claves, sin red externa)."),
    ("realtime/README-realtime.md", "RECONSTRUIDO", "Uso del puente realtime y de los mocks."),
    ("realtime/INTEGRACION.md", "RECONSTRUIDO", "Parche exacto aplicado a server.py para el puente realtime."),
    ("auth/auth_strict.py", "RECONSTRUIDO", "Verificacion JWT Clerk RS256 stdlib (STRICT_AUTH=1)."),
    ("auth/401-observados.json", "EXTRAIDO", "158 ids con el cuerpo 401 exacto del sondeo (B91 SSE aparte). En v12 las 4 variantes pasan a ok-first (orden exacto del real)."),
    ("auth/jwks-observado.json", "EXTRAIDO", "JWKS de Clerk observado (claves PUBLICAS; procedencia sin registro, ver ENTRADA-v5)."),
    ("auth/test_auth_strict.py", "RECONSTRUIDO", "24 tests STRICT_AUTH."),
    ("auth/INTEGRACION.md", "RECONSTRUIDO", "Parche exacto aplicado a server.py para STRICT_AUTH."),
    ("auth/README-auth.md", "RECONSTRUIDO", "Uso del modo STRICT_AUTH."),
    ("docker/README-docker.md", "RECONSTRUIDO", "Evidencia del bloqueo setns + procedimiento para verificar en otra maquina."),
    ("docker/fetch_image.py", "RECONSTRUIDO", "Obtiene python:3.12-slim por API de registro + docker load."),
    ("cliente-local/parche-cliente.py", "RECONSTRUIDO", "Parche reproducible: redirige la copia del cliente al clon local."),
    ("cliente-local/informe-integracion-cliente.md", "RECONSTRUIDO", "Sesion v1: cliente arranca, 1 sondeo + silencio."),
    ("cliente-local/sesion-v2/informe-sesion-v2.md", "RECONSTRUIDO", "Sesion v2 estable: 1 sondeo + silencio, replays 5/5."),
    ("cliente-local/sesion-v3/informe-sesion-v3.md", "RECONSTRUIDO", "Sesiones v3 packed: P1/P2/P2b/R1-R4, updater + reintentos al milisegundo."),
    ("cliente-local/sesion-v3/informe-sesion-v3-adenda.md", "RECONSTRUIDO", "Adenda v3: P1-repeat, R3b, R3c, R5 (ciclo externo [5,10,20,30] s)."),
    ("cliente-local/sesion-v3/informe-trigger-manifiesto-v4.md", "RECONSTRUIDO", "Bloque 1 v4: disparador 2a consulta OTA (foco + startup 20 s), sesion V4-trigger."),
    ("cliente-local/ui-updates/informe-otros-eventos-v5.md", "RECONSTRUIDO", "Bloque 2 v5: inventario 6 eventos/12 call sites + 5 sesiones en vivo + veredicto Ed25519."),
    ("cliente-local/ui-updates/otros-eventos-v5/body-dropped-unreadable.json", "EXTRAIDO", "Body real ui-updates: dropped/unreadable (install_id redactado)."),
    ("cliente-local/ui-updates/otros-eventos-v5/body-dropped-main-mismatch.json", "EXTRAIDO", "Body real ui-updates: dropped/main_mismatch (install_id redactado)."),
    ("cliente-local/ui-updates/otros-eventos-v5/body-failed-never-started.json", "EXTRAIDO", "Body real ui-updates: failed/never_started (install_id redactado)."),
    ("cliente-local/ui-updates/informe-ui-updates.md", "RECONSTRUIDO", "Body real de ui-updates: trigger OTA, cadena de llamadas, sha256 3664e9f9..."),
    ("cliente-local/ui-updates/body-real.json", "EXTRAIDO", "Body real de ui-updates (install_id redactado)."),
]


def md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    for rel, _, _ in FILES:
        if rel in ("INDICE.md", "MD5SUMS.txt"):
            continue
        assert (ROOT / rel).exists(), f"falta {rel}"
    fecha = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    estado = json.loads((ROOT / "endpoints-estado.json").read_text())
    res = estado["resumen"]

    rows = []
    for rel, clas, nota in FILES:
        if rel in ("INDICE.md", "MD5SUMS.txt"):
            rows.append((rel, "-", "-", clas, nota))
            continue
        p = ROOT / rel
        rows.append((rel, str(p.stat().st_size), md5(p), clas, nota))

    indice = [
        "# INDICE.md — clon Dexter v12",
        "",
        f"Fecha de empaquetado: {fecha}",
        f"Router: 299/299 endpoints ({res['local_http']} con ruta HTTP local, "
        f"{res['total'] - res['local_http']} sin equivalente local).",
        f"Por implementacion: {json.dumps(res['por_implementacion'], ensure_ascii=False)}.",
        "Tests: 94/94 PASS (`python3 tests/run_tests.py`, ver tests/RESULTADOS.md).",
        "Integracion cliente: VERIFICADA contra v3 (packed, 180 s): manifiesto OTA x2 desde el clon, "
        "`main_mismatch` identico al real, ui-updates real, 1 sondeo access/status + silencio. "
        "v4: sesion V4-trigger (gap 2a consulta 19,147 s = 20 s - foco) y /health byte a byte. "
        "v5: JWKS re-observado sin rotacion; 3 bodies nuevos ui-updates (dropped/failed) contra el clon. "
        "v6: B109 xAI desbloqueado (endpoint publico verificado en docs.x.ai); cabeceras x-* alineadas. "
        "v7: B90 strict 401 byte-exacto (4 variantes 401 a ok-first, 158 endpoints strict byte-exactos); S200_NO_AUTH re-verificado 27/27 sin parche. "
        "v8: x-ratelimit-* aplicado (regla por clase 266/266, limites por ruta, ventana fija 60 s); latest.yml/latest-mac.yml reales 3.5.3 en las 4 rutas. "
        "v12: sin cambios de codigo; 429 NO OBSERVADA (B113, 10 peticiones), S200 27/27 ESTABLE en 2a ventana, feed R2 SIN CAMBIOS en 3.5.3.",
        "",
        "## Archivos",
        "",
        "| Archivo | Bytes | md5 | Origen | Nota |",
        "|---|---:|---|---|---|",
    ]
    for rel, size, h, clas, nota in rows:
        indice.append(f"| `{rel}` | {size} | `{h}` | {clas} | {nota} |")
    indice += [
        "",
        "## NO incluido en este ZIP (referenciado por ruta)",
        "",
        "- Los 364 archivos OTA del renderer (52.408.703 B, manifiesto "
        "`prod-20261121T053940Z-ef84e45`, app 3.3.7): ya estan en "
        "`dexter-backend-hallazgos-20261205.zip` y en disco en "
        "`~/workspace/dexter-forense/backend-hunt/ota-renderer/`. El clon los sirve "
        "desde `DEXTER_CLON_OTA_DIR` con verificacion sha256. El SOBRE firmado "
        "(65.621 B) SI esta en este ZIP (`datos/manifest-envelope.json`).",
        "- Los modelos ONNX (`dexter_wakeword.onnx`, `silero_vad.onnx`): ya estan en "
        "`dexter-onnx-ejecucion` y en el directorio OTA (`wakeword/`, `vad/`).",
        "- La copia parcheada del cliente (`cliente-local/app/`, 62 MB) y el cliente "
        "packed de pruebas (`cliente-local/sesion-v3/packed/`): el cliente "
        "extraido ya esta en los ZIPs forenses (v2 parte1, fuente-100, "
        "source-desempaquetado); aqui solo van el parche reproducible y los "
        "informes de sesion.",
        "- La base de datos `dexter-clon.db`: se crea al arrancar (`schema.sql`).",
        "- Los logs brutos de sesion (`cliente-local/sesion-v3/logs/`, "
        "`cliente-local/ui-updates/logs/`): en disco, no en el ZIP.",
        "",
        "## Verificacion",
        "",
        "- `python3 -m zipfile -t <zip>` limpio (sin extraer).",
        "- `MD5SUMS.txt` dentro del ZIP: `md5sum -c MD5SUMS.txt` tras extraer.",
        "",
    ]
    (ROOT / "INDICE.md").write_text("\n".join(indice), encoding="utf-8")

    sums = []
    for rel, _, _ in FILES:
        if rel == "MD5SUMS.txt":
            continue
        sums.append(f"{md5(ROOT / rel)}  {rel}")
    (ROOT / "MD5SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    if OUT.exists():
        OUT.unlink()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for rel, _, _ in FILES:
            z.write(ROOT / rel, rel)
    # Verificacion en memoria (sin extraer).
    with zipfile.ZipFile(OUT) as z:
        bad = z.testzip()
        names = z.namelist()
        assert bad is None, f"ZIP corrupto en {bad}"
        assert sorted(names) == sorted(r for r, _, _ in FILES), "inventario del ZIP incompleto"
    print(f"ZIP: {OUT}  {OUT.stat().st_size} B  md5={md5(OUT)}  archivos={len(names)}")
    print("testzip: OK")


if __name__ == "__main__":
    main()
