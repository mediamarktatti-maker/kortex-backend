#!/usr/bin/env python3
"""Parche v34 del clon Dexter (reproducible; backups .v33).

P1 — spec: sin cambios (0 endpoints nuevos; B270/C08 siguen libres).
P2 — docs nuevos `silencio-189-v34.md` (silencio >=189 s establecido
     en ambas pasadas con DUR=195, decima vez consecutiva; gap
     18,691/18,716 s — en rango, sin aviso —; device_id SE MANTIENE en
     6ef83b0d... 10a/11a pasada consecutiva; leccion v31/v32/v33
     aplicada sin incidencia; sin outlier nuevo de latencia) y
     `k07-efimero-v34.md` (K07 /v1/client solo cambia el id de cliente
     anonimo efimero + timestamps; normalizado byte-identico a v33;
     JWKS 19a ventana sin rotacion; LM K01 18:39:38 GMT (LAX, misma
     generacion que v31), K02 nueva LM 19:53:57 GMT (ATL, HIT); leccion
     v33 APLICADA: la cabecera `Authorization:` ya la redacta el script
     de feed). Sin doc de release: el release /health sigue `fc04fdd`
     (verificado en vivo 2026-12-06 19:53:32 UTC, uptime 21470 s).
P3 — server.py: VERSION v33 -> v34; comentario del gate actualizado.
     Sin cambio de comportamiento. Router sigue 305/305.
P4 — tests: literales de cabecera v33 -> v34 en test_49..61
     (count=13); literal "realtime 26 tests" -> "realtime 28 tests"
     en tests/run_tests.py (la suite realtime tiene 28 metodos; no se
     toca la suite); nuevo test_62 (silencio DUR=195 v34 + device_id
     se mantiene + gaps 18,691/18,716 + K07 efimero + JWKS 19a + LM
     K01/K02 + redaccion Authorization: + release fc04fdd + literal 28).
P5 — README: titulo v34 + parrafo v34 (incluye la verificacion SSH
     por Tailscale 21:04 CET). Las 4 menciones de release/widgets de
     v33 ya estan aplicadas; sus replace() se eliminan.
"""
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))


def backup(path):
    dst = path + ".v33"
    if not os.path.exists(dst):
        shutil.copy2(path, dst)
    return dst


def replace(path, old, new, count=1):
    with open(path, encoding="utf-8") as f:
        txt = f.read()
    assert txt.count(old) == count, f"{path}: {old!r} aparece {txt.count(old)} veces (esperadas {count})"
    txt = txt.replace(old, new)
    with open(path, "w", encoding="utf-8") as f:
        f.write(txt)


# --- P2: docs nuevos ----------------------------------------------------
doc_silencio = r"""# Silencio >=189 s con DUR=195 — clon Dexter backend v34

**RECONSTRUIDO, no el backend real.** Bloque 1 de v34: sesión del
cliente packed 3.5.4 contra el clon v33 (feed `.../prod`, dos
pasadas, DUR=195). Informe en
`cliente-local/sesion-v34/informe-sesion-v34.md`.

## Veredicto

**Silencio ≥189 s ESTABLECIDO EN AMBAS PASADAS con DUR=195, décima
vez consecutiva** (v25, v26, v27, v28, v29, v30, v31, v32, v33, v34):
(a) [204,055, 205,055] s y (b) [204,222, 205,222] s por fin.txt −
último POST. Gaps 18,691/18,716 s — en rango, sin aviso (mínimo de
la serie sigue 17,539 s de v24a; clasificación v19 confirmada, NO
reabierta). **`device_id` SE MANTIENE en `6ef83b0d…`** (10ª/11ª
pasada consecutiva: v30a, v30b, intento v31-updater, v31a, v31b,
v32a, v32b, v33a, v33b, v34a, v34b); causa del cambio de v30 sigue
NO VERIFICADA.

## Datos

- Pasada (a) 19:57:18–20:00:51 UTC (clon v33 PID 20161, sin clave):
  1ª consulta manifiesto +7,702 s, 2ª +26,393 s, **gap 18,691 s**;
  último POST (clon) 19:57:26.945, fin 20:00:51 → silencio
  **[204,055, 205,055] s**; última línea Chromium +201,250 s tras el
  último POST. Electron vivo en los 14 muestreos.
- Pasada (b) 20:03:35–20:07:09 UTC (clon v33 PID 21096, CON clave
  real, sha `933ad702`): 1ª consulta manifiesto +8,218 s, 2ª
  +26,934 s, **gap 18,716 s**; último POST (clon) 20:03:44.778, fin
  20:07:09 → silencio **[204,222, 205,222] s**; última línea Chromium
  +200,946 s tras el último POST. Electron vivo en los 14 muestreos.
- Ambas: manifiesto OTA ×2 (65.621 B, md5 `236079a2…`), `ui-updates`
  200 con `app_version` 3.5.4 y `reason: 'main_mismatch'`,
  `access/status` 200, 48 B exactos, `electron.log` 94 líneas,
  `proxy.ndjson` 7 eventos, log del clon 1 línea por petición real
  ((a) 19 líneas, (b) 28 líneas), 0 401s en sesión, AutoBlur en frío
  0 intentos. Sondas (a) 12/12 y (b) 13/13 byte-idénticas a v18–v33;
  AutoBlur/B269/C07 post-sesión 6/6 con los shas de v20–v33.
- Latencias sin outlier nuevo: ui-updates 247,7/215,6 ms,
  access/status 229,6/116,8 ms, OPTIONS 10,5/6,1 ms (máximo de la
  serie access/status sigue 318,9 ms de v32b).
- Lección v31/v32/v33 aplicada sin incidencia: `app-update.yml`
  cambiado a `.../prod` ANTES de la primera pasada y restaurado
  después (diff limpio contra `app-update.yml.v34-backup`); primer
  `ui-updates` con `channel: "prod"` y `reason: 'main_mismatch'`.
  Textos "clon v33" corregidos en los scripts ANTES de las sesiones.
- Sin parche propuesto desde este bloque. DUR=195 se mantiene como
  valor de trabajo para v35.
"""
with open(os.path.join(BASE, "silencio-189-v34.md"), "w", encoding="utf-8") as f:
    f.write(doc_silencio)

doc_k07 = r"""# K07 efímero + LM K01/K02 + redacción `Authorization:` — clon Dexter backend v34

**RECONSTRUIDO, no el backend real.** Bloque 2 de v34: decimoctava
ventana feed + Clerk (2026-12-06 19:53:55–19:54:08 UTC). Informe en
`feed-clerk-v34/informe-feed-clerk-v34.md`.

## 1. K07 `/v1/client`: solo id efímero + timestamps

El cuerpo crudo de K07 cambia de sha (`afd7cb29…` en v33 →
`029054c2443e…` en v34) con el mismo tamaño (300 B). El diff muestra
solo dos campos:

- `response.id`: `client_3N75zgFz…` (v33) → `client_3N78eZUy…`
  (v34) — id de cliente anónimo nuevo por petición (sin cookie de
  sesión, Clerk crea un cliente efímero en cada `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796585528284` →
  `1796586840377` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v33** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que
v25/v26/v27/v28/v29/v30/v31/v32/v33 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## 2. LM de K01/K02

- K01 JWKS 450 B sha `5d8dd15b…` — **19ª ventana sin rotación**.
  LM `Sun, 06 Dec 2026 18:39:38 GMT`, PoP LAX, `CF-Cache-Status:
  HIT` — **misma generación que v31** (mismo instante y mismo PoP
  que la LM de v31, 18:39:38 GMT LAX): la generación cacheada en
  LAX vuelve a servirse; no es un cambio. Cuerpo byte-idéntico.
- K02 environment 9.510 B crudo sha `17a4a508…`: LM `Sun, 06 Dec
  2026 19:53:57 GMT`, PoP ATL, `CF-Cache-Status: HIT` — **nueva
  generación** (v33: 19:32:05 GMT, IAD, EXPIRED). Cuerpo
  byte-idéntico.

La lección de v25 sigue vigente: el LM NO es un observable estable
(varias generaciones en caché a la vez, una por PoP); un LM nuevo,
antiguo o que retrocede no es señal de nada mientras el cuerpo sea
byte-idéntico. En ventanas futuras basta anotar LM + PoP.

## 3. Redacción `Authorization:` — lección v33 APLICADA en v34

En v33 el script de redacción NO cubría la cabecera `Authorization:`
y Clerk devolvió en K07 un JWT del cliente efímero que hubo que
redactar a mano. **En v34 la regla `^Authorization:\s*\S+` →
`Authorization: <redacted>` ya está en `redact-headers-v34.py`**
y se aplicó automáticamente: K07 quedó con
`Authorization: <redacted>` (1 línea); **0 `Authorization:` con
valor en ningún fichero** (verificado por `grep -c` + grep de
`Bearer`/`eyJ`: 0). En K01/K02/K03/K08/K09 la única aparición es el
nombre en `access-control-expose-headers`, que no es un valor.
Conteo de líneas preservado en los 6 ficheros (34/34/23/35/26/25).
El JWT era del cliente anónimo efímero creado por la propia sonda
(no de javier) y no se reproduce en ningún informe.

## 4. Comparación con el clon v33: 16/16 byte-idénticas

Las 16 rutas de `compara-clon-v34.py` (clon v33, puerto 18097) son
byte-idénticas a la comparación v33 (mismos status, bytes y sha256).
El feed sigue en 3.5.4 (no hay 3.5.5). `/prod/latest-linux.yml`:
clon 404 NestJS 93 B vs R2 404 propia 27.150 B, misma situación
conocida, sin parche. C02/C04 siguen bloqueados (aprobación expirada
desde v17/v18), no reintentados.
"""
with open(os.path.join(BASE, "k07-efimero-v34.md"), "w", encoding="utf-8") as f:
    f.write(doc_k07)

# --- P3: server.py ------------------------------------------------------
srv = os.path.join(BASE, "server.py")
backup(srv)
replace(srv, 'VERSION = "dexter-clon-backend-v33"',
        'VERSION = "dexter-clon-backend-v34"')
replace(srv, '# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio) + v28 (silencio >=189 s 4a vez consecutiva + K07 efimero + LM K01 11:48:28 ATL, sin cambio) + v29 (silencio >=189 s 5a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones, sin cambio) + v30 (silencio >=189 s 6a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones + device_id cambia a 6ef83b0d tras reinicio del servicio, sin cambio) + v31 (silencio >=189 s 7a vez consecutiva + K07 efimero + LM K01 quinta generacion distinta en cinco ventanas + device_id se mantiene en 6ef83b0d 5a pasada consecutiva + primer intento (a) con feed .../updater repetido, sin cambio) + v32 (silencio >=189 s 8a vez consecutiva + K07 efimero + LM K01 retrocede a sexta generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 6a/7a pasada consecutiva + leccion v31 aplicada sin incidencia, sin cambio) + v33 (silencio >=189 s 9a vez consecutiva + K07 efimero + LM K01 retrocede a septima generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 8a/9a pasada consecutiva + release /health fc04fdd + puerta y 404 NestJS en /widgets/health, con cambio):',
        '# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio) + v28 (silencio >=189 s 4a vez consecutiva + K07 efimero + LM K01 11:48:28 ATL, sin cambio) + v29 (silencio >=189 s 5a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones, sin cambio) + v30 (silencio >=189 s 6a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones + device_id cambia a 6ef83b0d tras reinicio del servicio, sin cambio) + v31 (silencio >=189 s 7a vez consecutiva + K07 efimero + LM K01 quinta generacion distinta en cinco ventanas + device_id se mantiene en 6ef83b0d 5a pasada consecutiva + primer intento (a) con feed .../updater repetido, sin cambio) + v32 (silencio >=189 s 8a vez consecutiva + K07 efimero + LM K01 retrocede a sexta generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 6a/7a pasada consecutiva + leccion v31 aplicada sin incidencia, sin cambio) + v33 (silencio >=189 s 9a vez consecutiva + K07 efimero + LM K01 retrocede a septima generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 8a/9a pasada consecutiva + release /health fc04fdd + puerta y 404 NestJS en /widgets/health, con cambio) + v34 (silencio >=189 s 10a vez consecutiva + K07 efimero + LM K01 vuelve a la generacion de v31 + K02 nueva generacion + device_id se mantiene en 6ef83b0d 10a/11a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + redaccion Authorization: en el script de feed, sin cambio):')

# --- P4: tests ----------------------------------------------------------
tst = os.path.join(BASE, "tests", "test_server.py")
backup(tst)
replace(tst, 'self.assertIn("dexter-clon-backend-v33", hdrs["X-Dexter-Clon"])',
        'self.assertIn("dexter-clon-backend-v34", hdrs["X-Dexter-Clon"])', count=13)
replace(tst, '# La cabecera del clon ya dice v33.',
        '# La cabecera del clon ya dice v34.', count=13)
# Literal de run_tests.py (matiz informe-v33 §7): la suite realtime
# tiene 28 metodos; el texto fijo decia 26. No se toca la suite.
runt = os.path.join(BASE, "tests", "run_tests.py")
backup(runt)
replace(runt, "realtime 26 tests", "realtime 28 tests")

test_62 = '''
    def test_62_silencio_189_dur195_v34_y_k07_y_authorization(self):
        # v34 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por decima vez consecutiva (v25, v26, v27, v28,
        # v29, v30, v31, v32, v33, v34): (a) [204,055, 205,055] s y (b)
        # [204,222, 205,222] s por fin.txt - ultimo POST; gap
        # 18,691/18,716 s (en rango, sin aviso; el minimo sigue
        # 17,539 s de v24a); device_id SE MANTIENE en 6ef83b0d...
        # (10a/11a pasada consecutiva: v30a, v30b, intento v31-updater,
        # v31a, v31b, v32a, v32b, v33a, v33b, v34a, v34b; causa del cambio de v30
        # sigue NO VERIFICADA). Y K07 /v1/client solo cambia el id de
        # cliente anonimo efimero + timestamps (normalizado
        # byte-identico a v33); JWKS sin rotacion 19a ventana; LM de
        # K01 18:39:38 GMT (LAX, misma generacion que v31), K02 nueva LM
        # 19:53:57 GMT (ATL, HIT). Y la redaccion Authorization: ya esta
        # en el script de feed (leccion v33 aplicada). Y el release de
        # /health sigue fc04fdd (verificado en vivo v34, sin redespliegue).
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v34.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "204,055", "204,222", "18,691", "18,716", "6ef83b0d"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v34.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("029054c2", "byte-id", "19", "18:39:38", "19:53:57", "Authorization"):
            self.assertIn(frag, doc_k07, frag)
        # El literal de run_tests.py ya dice 28 tests realtime.
        with open(os.path.join(base, "tests", "run_tests.py"), encoding="utf-8") as f:
            self.assertIn("realtime 28 tests", f.read())
        # Y el router sigue en 305: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 305)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v34.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v34", hdrs["X-Dexter-Clon"])


if __name__ == "__main__":

'''
replace(tst, '\n\nif __name__ == "__main__":', test_62, count=1)

# --- P5: README ---------------------------------------------------------
rdm = os.path.join(BASE, "README.md")
backup(rdm)
replace(rdm, "# Clon del backend de Dexter Copilot — v33",
        "# Clon del backend de Dexter Copilot — v34")
replace(rdm, "Tests 113/113, router 305/305.",
        "Tests 113/113, router 305/305. **v34 establece el silencio ≥189 s en ambas pasadas con DUR=195 por décima vez consecutiva; release `/health` sigue `fc04fdd` (verificado en vivo 2026-12-06 19:53:32 UTC: uptime 21470 s, 71 B; sin redespliegue desde v33) y `/widgets/health` sigue en puerta + 404 NestJS 86 B (sin cambio)** — sin tocar ningún handler: (a) [204,055, 205,055] s y (b) [204,222, 205,222] s desde el último POST; gap 18,691/18,716 s (en rango, sin aviso; mínimo sigue 17,539 s de v24a); el `device_id`/`install_id` SE MANTIENE en `6ef83b0d…` (10ª/11ª pasada consecutiva; causa del cambio de v30 sigue NO VERIFICADA); lección v31/v32/v33 aplicada: el cambio de `app-update.yml` a `.../prod` se hizo ANTES de la primera pasada, sin incidencia ni repetición; sin outlier nuevo de latencia; propuesta: mantener DUR=195 en v35. Feed + Clerk 18ª ventana sin cambios reales (3.5.4 sigue, JWKS sin rotación, 19ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v33); LM de K01 18:39:38 GMT (LAX, misma generación que v31), K02 nueva LM 19:53:57 GMT (ATL, HIT); lección v33 APLICADA: la cabecera `Authorization:` ya la redacta el script de feed (K07, 1 línea; 0 `Authorization:` con valor en ningún fichero). SSH a su PC por Tailscale VERIFICADO 21:04 CET (jhons@100.119.235.93, EA666EALN): la captura autenticada Pro queda pendiente de que él se loguee en la app de su PC sin proxy. Tests 114/114, router 305/305.")

print("Parche v34 aplicado: P2 docs nuevos (2), P3 server.py (VERSION + gate), P4 tests (test_62 nuevo + literal realtime 28), P5 README.")
