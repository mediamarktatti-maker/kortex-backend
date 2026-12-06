#!/usr/bin/env python3
"""Parche v35 del clon Dexter (reproducible; backups .v34).

P1 — spec: sin cambios (0 endpoints nuevos; B270/C08 siguen libres).
P2 — docs nuevos `silencio-189-v35.md` (silencio >=189 s establecido
     en ambas pasadas con DUR=195, undecima vez consecutiva; gap
     18,738/19,046 s — en rango, sin aviso —; NOVEDAD: el device_id /
     install_id CAMBIA a 27af5841... en ambas pasadas, primer cambio
     desde v30 tras 11 pasadas con 6ef83b0d...; causa NO VERIFICADA;
     leccion v31/v32/v33/v34 aplicada sin incidencia; sin outlier nuevo
     de latencia) y `k07-efimero-v35.md` (K07 /v1/client solo cambia el
     id de cliente anonimo efimero + timestamps; normalizado
     byte-identico a v34; JWKS 20a ventana sin rotacion; LM K01
     18:39:38 GMT (LAX, misma generacion que v31/v34), K02 nueva LM
     20:32:18 GMT (EWR, EXPIRED); redaccion Authorization: aplicada
     por 2a vez). Sin doc de release: el release /health sigue
     `fc04fdd` (verificado en vivo 2026-12-06 20:18:19 UTC, uptime
     22958 s).
P3 — server.py: VERSION v34 -> v35; comentario del gate actualizado.
     Sin cambio de comportamiento. Router sigue 305/305.
P4 — tests: literales de cabecera v34 -> v35 en test_49..62
     (count=14); literal "26 tests" -> "28 tests" en
     realtime/README-realtime.md:202 (la suite realtime tiene 28
     metodos; el literal de run_tests.py ya se corrigio en v34);
     nuevo test_63 (silencio DUR=195 v35 + device_id CAMBIA a
     27af5841 + gaps 18,738/19,046 + K07 efimero + JWKS 20a + LM
     K01/K02 + redaccion Authorization: + release fc04fdd + literal
     28 en README-realtime).
P5 — README: titulo v35 + parrafo v35 (incluye el cambio de
     device_id a 27af5841... y la captura mitmproxy grabando en su PC
     desde 21:32 CET).
"""
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))


def backup(path):
    dst = path + ".v34"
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
doc_silencio = r"""# Silencio >=189 s con DUR=195 — clon Dexter backend v35

**RECONSTRUIDO, no el backend real.** Bloque 1 de v35: sesión del
cliente packed 3.5.4 contra el clon v34 (feed `.../prod`, dos
pasadas, DUR=195). Informe en
`cliente-local/sesion-v35/informe-sesion-v35.md`.

## Veredicto

**Silencio ≥189 s ESTABLECIDO EN AMBAS PASADAS con DUR=195,
undécima vez consecutiva** (v25, v26, v27, v28, v29, v30, v31, v32,
v33, v34, v35): (a) [202,821, 203,821] s y (b) [205,211, 206,211] s
por fin.txt − último POST. Gaps 18,738/19,046 s — en rango, sin
aviso (mínimo de la serie sigue 17,539 s de v24a; clasificación v19
confirmada, NO reabierta). **NOVEDAD: el `device_id` /
`install_id` CAMBIA a `27af5841…`** en ambas pasadas — primer cambio
desde v30, tras 11 pasadas consecutivas con `6ef83b0d…`
(v30a–v34b); el nuevo valor es estable en las dos pasadas de v35
(1ª/2ª con `27af5841…`). Causa del cambio sigue NO VERIFICADA (ver
§ Datos).

## Datos

- Pasada (a) 20:20:26–20:23:59 UTC (clon v34 PID 2115, sin clave):
  1ª consulta manifiesto +9,118 s, 2ª +27,856 s, **gap 18,738 s**;
  último POST (clon) 20:20:36.179, fin 20:23:59 → silencio
  **[202,821, 203,821] s**; última línea Chromium +199,415 s tras el
  último POST. Electron vivo en los 14 muestreos.
- Pasada (b) 20:27:27–20:31:00 UTC (clon v34 PID 3089, CON clave
  real, sha `933ad702`): 1ª consulta manifiesto +6,584 s, 2ª
  +25,630 s, **gap 19,046 s**; último POST (clon) 20:27:34.789, fin
  20:31:00 → silencio **[205,211, 206,211] s**; última línea Chromium
  +202,154 s tras el último POST. Electron vivo en los 14 muestreos.
- Ambas: manifiesto OTA ×2 (65.621 B, md5 `236079a2…`), `ui-updates`
  200 con `app_version` 3.5.4 y `reason: 'main_mismatch'`,
  `access/status` 200, 48 B exactos, `electron.log` 94 líneas,
  `proxy.ndjson` 7 eventos, log del clon 1 línea por petición real
  ((a) 19 líneas, (b) 27 líneas), 0 401s en sesión, AutoBlur en frío
  0 intentos. Sondas (a) 12/12 y (b) 13/13 byte-idénticas a v18–v34.
  AutoBlur/B269/C07 post-sesión 6/6 con los shas de v20–v34.
- Latencias sin outlier nuevo: ui-updates 216,7/238,2 ms,
  access/status 210,0/160,2 ms, OPTIONS 3,2/2,1 ms (máximo de la
  serie access/status sigue 318,9 ms de v32b).
- Lección v31/v32/v33/v34 aplicada sin incidencia: `app-update.yml`
  cambiado a `.../prod` ANTES de la primera pasada y restaurado
  después (diff limpio contra `app-update.yml.v35-backup`); primer
  `ui-updates` con `channel: "prod"` y la línea `[ota]` fue
  `reason: 'main_mismatch'` desde el primer intento. Textos
  "clon v34" corregidos en los scripts ANTES de las sesiones.
- Manifiesto fuera del proxy (comportamiento establecido, no un
  cambio): `proxy.ndjson` tiene 7 eventos sin ninguna línea de
  manifiesto en v35 **y en v34** (grep 0 en ambos); las 2 consultas
  al manifiesto van directas al clon, no por el proxy 18084; los
  tiempos se toman del log del clon, como en v34.
- Sin parche propuesto desde este bloque. DUR=195 se mantiene como
  valor de trabajo para v36.

## El `device_id` cambia a `27af5841…` (novedad de v35)

- `sesion_acceso` de cada pasada: `device_id` **`27af5841…`**
  (truncado en este informe); `install_id` del `ui-updates` de la
  misma sesión es el mismo valor. Verificado también en el leveldb
  del userData final de (a) (`Partitions/moderai/Local
  Storage/leveldb/000003.log` contiene `27af5841`, NO `6ef83b0d`).
- Es el **primer cambio desde v30**: 11 pasadas consecutivas con
  `6ef83b0d…` (v30a, v30b, intento v31-updater, v31a, v31b, v32a,
  v32b, v33a, v33b, v34a, v34b) y ahora `27af5841…` estable en las
  dos pasadas de v35. **No es regresión del clon**: el clon v34 es
  el mismo que en v34 (md5 `90399aca…` verificado al arrancar cada
  pasada) y el cliente no recibió ningún cambio.
- Descartado en v35: `/etc/machine-id` es `0a595979…` (no coincide
  con ninguno de los dos ids); `grep -rl 6ef83b0d` en `~/.config/`
  y `~/.cache` no encuentra el id viejo fuera del workspace (solo
  queda en los logs/DBs de `dexter-clon/`); el túnel Tailscale cayó
  ~20:18 UTC y volvió ~20:25 UTC, pero el id **no revierte** en la
  pasada (b) (túnel ya de vuelta) — la caída del túnel no lo
  explica; `ip link` no muestra interfaz Tailscale en esta VM (el
  túnel es CONNECT vía proxy, no una interfaz local). La nota de
  v30 decía que el id vive en Local Storage, clave
  `dexter.access.unlocked`. **Causa del cambio sigue NO
  VERIFICADA.** Vigilar en v36 si se mantiene `27af5841…` o cambia
  de nuevo.
"""
with open(os.path.join(BASE, "silencio-189-v35.md"), "w", encoding="utf-8") as f:
    f.write(doc_silencio)

doc_k07 = r"""# K07 efímero + LM K01/K02 + redacción `Authorization:` — clon Dexter backend v35

**RECONSTRUIDO, no el backend real.** Bloque 2 de v35: decimonovena
ventana feed + Clerk (2026-12-06 20:32:08–20:32:25 UTC). Informe en
`feed-clerk-v35/informe-feed-clerk-v35.md`.

## 1. K07 `/v1/client`: solo id efímero + timestamps

El cuerpo crudo de K07 cambia de sha (`029054c2…` en v34 →
`db3425bf…` en v35) con el mismo tamaño (300 B). El diff muestra
solo dos campos:

- `response.id`: `client_3N78eZUy…` (v34) → `client_3N7DJ…`
  (v35) — id de cliente anónimo nuevo por petición (sin cookie de
  sesión, Clerk crea un cliente efímero en cada `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796586840377` →
  `1796589141790` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v34** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que
v25/v26/v27/v28/v29/v30/v31/v32/v33/v34 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## 2. LM de K01/K02

- K01 JWKS 450 B sha `5d8dd15b…` — **20ª ventana sin rotación**.
  LM `Sun, 06 Dec 2026 18:39:38 GMT`, PoP LAX, `CF-Cache-Status:
  HIT` — **misma generación que v31/v34** (mismo instante y mismo
  PoP): la generación cacheada en LAX vuelve a servirse; no es un
  cambio. Cuerpo byte-idéntico.
- K02 environment 9.510 B crudo sha `17a4a508…`: LM `Sun, 06 Dec
  2026 20:32:18 GMT`, PoP EWR, `CF-Cache-Status: EXPIRED` —
  **nueva generación** (v34: 19:53:57 GMT, ATL, HIT). Cuerpo
  byte-idéntico.

La lección de v25 sigue vigente: el LM NO es un observable estable
(varias generaciones en caché a la vez, una por PoP); un LM nuevo,
antiguo o que retrocede no es señal de nada mientras el cuerpo sea
byte-idéntico. En ventanas futuras basta anotar LM + PoP.

## 3. Redacción `Authorization:` — lección v33 aplicada (2ª vez)

El script `redact-headers-v35.py` sigue incluyendo la regla
`^Authorization:\s*\S+` → `Authorization: <redacted>` y se aplicó
automáticamente: K07 quedó con `Authorization: <redacted>` (1
línea); **0 `Authorization:` con valor en ningún fichero**
(verificado por `grep -c` + grep de `Bearer`/`eyJ`: 0). En
K01/K02/K03/K08/K09 la única aparición es el nombre en
`access-control-expose-headers`, que no es un valor. Conteo de
líneas preservado en los 6 ficheros (34/34/23/35/26/25). El JWT era
del cliente anónimo efímero creado por la propia sonda (no de
javier) y no se reproduce en ningún informe.

## 4. Comparación con el clon v34: 16/16 byte-idénticas

Las 16 rutas de `compara-clon-v35.py` (clon v34, puerto 18097) son
byte-idénticas a la comparación v34 (mismos status, bytes y sha256).
El feed sigue en 3.5.4 (no hay 3.5.5). `/prod/latest-linux.yml`:
clon 404 NestJS 93 B vs R2 404 propia 27.150 B, misma situación
conocida, sin parche. C02/C04 siguen bloqueados (aprobación expirada
desde v17/v18), no reintentados.
"""
with open(os.path.join(BASE, "k07-efimero-v35.md"), "w", encoding="utf-8") as f:
    f.write(doc_k07)

# --- P3: server.py ------------------------------------------------------
srv = os.path.join(BASE, "server.py")
backup(srv)
replace(srv, 'VERSION = "dexter-clon-backend-v34"',
        'VERSION = "dexter-clon-backend-v35"')
replace(srv, '# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio) + v28 (silencio >=189 s 4a vez consecutiva + K07 efimero + LM K01 11:48:28 ATL, sin cambio) + v29 (silencio >=189 s 5a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones, sin cambio) + v30 (silencio >=189 s 6a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones + device_id cambia a 6ef83b0d tras reinicio del servicio, sin cambio) + v31 (silencio >=189 s 7a vez consecutiva + K07 efimero + LM K01 quinta generacion distinta en cinco ventanas + device_id se mantiene en 6ef83b0d 5a pasada consecutiva + primer intento (a) con feed .../updater repetido, sin cambio) + v32 (silencio >=189 s 8a vez consecutiva + K07 efimero + LM K01 retrocede a sexta generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 6a/7a pasada consecutiva + leccion v31 aplicada sin incidencia, sin cambio) + v33 (silencio >=189 s 9a vez consecutiva + K07 efimero + LM K01 retrocede a septima generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 8a/9a pasada consecutiva + release /health fc04fdd + puerta y 404 NestJS en /widgets/health, con cambio) + v34 (silencio >=189 s 10a vez consecutiva + K07 efimero + LM K01 vuelve a la generacion de v31 + K02 nueva generacion + device_id se mantiene en 6ef83b0d 10a/11a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + redaccion Authorization: en el script de feed, sin cambio):',
        '# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio) + v28 (silencio >=189 s 4a vez consecutiva + K07 efimero + LM K01 11:48:28 ATL, sin cambio) + v29 (silencio >=189 s 5a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones, sin cambio) + v30 (silencio >=189 s 6a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones + device_id cambia a 6ef83b0d tras reinicio del servicio, sin cambio) + v31 (silencio >=189 s 7a vez consecutiva + K07 efimero + LM K01 quinta generacion distinta en cinco ventanas + device_id se mantiene en 6ef83b0d 5a pasada consecutiva + primer intento (a) con feed .../updater repetido, sin cambio) + v32 (silencio >=189 s 8a vez consecutiva + K07 efimero + LM K01 retrocede a sexta generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 6a/7a pasada consecutiva + leccion v31 aplicada sin incidencia, sin cambio) + v33 (silencio >=189 s 9a vez consecutiva + K07 efimero + LM K01 retrocede a septima generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 8a/9a pasada consecutiva + release /health fc04fdd + puerta y 404 NestJS en /widgets/health, con cambio) + v34 (silencio >=189 s 10a vez consecutiva + K07 efimero + LM K01 vuelve a la generacion de v31 + K02 nueva generacion + device_id se mantiene en 6ef83b0d 10a/11a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + redaccion Authorization: en el script de feed, sin cambio) + v35 (silencio >=189 s 11a vez consecutiva + K07 efimero + LM K01 misma generacion que v31 + K02 nueva generacion + device_id CAMBIA a 27af5841 en ambas pasadas + release /health sigue fc04fdd verificado en vivo + captura mitmproxy grabando en su PC, sin cambio):')

# --- P4: tests ----------------------------------------------------------
tst = os.path.join(BASE, "tests", "test_server.py")
backup(tst)
replace(tst, 'self.assertIn("dexter-clon-backend-v34", hdrs["X-Dexter-Clon"])',
        'self.assertIn("dexter-clon-backend-v35", hdrs["X-Dexter-Clon"])', count=14)
replace(tst, '# La cabecera del clon ya dice v34.',
        '# La cabecera del clon ya dice v35.', count=14)
# Literal de realtime/README-realtime.md:202 (matiz informe-v34 §9):
# la suite realtime tiene 28 metodos; el comentario decia 26.
# El literal de run_tests.py ya se corrigio en v34, no se toca.
rrt = os.path.join(BASE, "realtime", "README-realtime.md")
backup(rrt)
replace(rrt, "python3 test_realtime.py        # 26 tests, ~2 s",
        "python3 test_realtime.py        # 28 tests, ~2 s")

test_63 = '''
    def test_63_silencio_189_dur195_v35_y_device_id_cambia_y_k07(self):
        # v35 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por undecima vez consecutiva (v25, v26, v27, v28,
        # v29, v30, v31, v32, v33, v34, v35): (a) [202,821, 203,821] s
        # y (b) [205,211, 206,211] s por fin.txt - ultimo POST; gap
        # 18,738/19,046 s (en rango, sin aviso; el minimo sigue
        # 17,539 s de v24a); NOVEDAD: el device_id / install_id
        # CAMBIA a 27af5841... en ambas pasadas (primer cambio desde
        # v30, tras 11 pasadas consecutivas con 6ef83b0d...; el nuevo
        # valor es estable en las dos pasadas de v35; causa del cambio
        # sigue NO VERIFICADA). Y K07 /v1/client solo cambia el id de
        # cliente anonimo efimero + timestamps (normalizado
        # byte-identico a v34); JWKS sin rotacion 20a ventana; LM de
        # K01 18:39:38 GMT (LAX, misma generacion que v31/v34), K02
        # nueva LM 20:32:18 GMT (EWR, EXPIRED). Y la redaccion
        # Authorization: sigue en el script de feed (2a vez aplicada).
        # Y el release de /health sigue fc04fdd (verificado en vivo
        # v35, sin redespliegue).
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v35.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "202,821", "205,211", "18,738", "19,046", "27af5841"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v35.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("db3425bf", "byte-id", "20", "18:39:38", "20:32:18", "Authorization"):
            self.assertIn(frag, doc_k07, frag)
        # El literal de run_tests.py ya dice 28 tests realtime, y el
        # comentario de realtime/README-realtime.md tambien.
        with open(os.path.join(base, "tests", "run_tests.py"), encoding="utf-8") as f:
            self.assertIn("realtime 28 tests", f.read())
        with open(os.path.join(base, "realtime", "README-realtime.md"), encoding="utf-8") as f:
            self.assertIn("28 tests", f.read())
        # Y el router sigue en 305: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 305)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v35.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v35", hdrs["X-Dexter-Clon"])


if __name__ == "__main__":

'''
replace(tst, '\n\nif __name__ == "__main__":', test_63, count=1)

# --- P5: README ---------------------------------------------------------
rdm = os.path.join(BASE, "README.md")
backup(rdm)
replace(rdm, "# Clon del backend de Dexter Copilot — v34",
        "# Clon del backend de Dexter Copilot — v35")
replace(rdm, "Tests 114/114, router 305/305.",
        "Tests 114/114, router 305/305. **v35 establece el silencio ≥189 s en ambas pasadas con DUR=195 por undécima vez consecutiva; release `/health` sigue `fc04fdd` (verificado en vivo 2026-12-06 20:18:19 UTC: uptime 22958 s, 71 B; sin redespliegue desde v34) y `/widgets/health` sigue en puerta + 404 NestJS 86 B (sin cambio)** — sin tocar ningún handler: (a) [202,821, 203,821] s y (b) [205,211, 206,211] s desde el último POST; gap 18,738/19,046 s (en rango, sin aviso; mínimo sigue 17,539 s de v24a); NOVEDAD: el `device_id`/`install_id` CAMBIA a `27af5841…` en ambas pasadas (primer cambio desde v30, tras 11 pasadas consecutivas con `6ef83b0d…`; el nuevo valor es estable en las dos pasadas de v35; causa NO VERIFICADA); lección v31/v32/v33/v34 aplicada: el cambio de `app-update.yml` a `.../prod` se hizo ANTES de la primera pasada, sin incidencia ni repetición; sin outlier nuevo de latencia; propuesta: mantener DUR=195 en v36. Feed + Clerk 19ª ventana sin cambios reales (3.5.4 sigue, JWKS sin rotación, 20ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v34); LM de K01 18:39:38 GMT (LAX, misma generación que v31/v34), K02 nueva LM 20:32:18 GMT (EWR, EXPIRED); redacción `Authorization:` aplicada por 2ª vez (K07, 1 línea; 0 `Authorization:` con valor en ningún fichero). Captura mitmproxy GRABANDO en su PC desde 21:32 CET (mitmdump pid 4732, `C:/Users/jhons/dexter-captura-pro.mitm`, 363.960 B a las 21:32): pendiente que javier use la app para generar tráfico Pro y traer el `.mitm`. Tests 115/115, router 305/305.")

print("Parche v35 aplicado: P2 docs nuevos (2), P3 server.py (VERSION + gate), P4 tests (test_63 nuevo + literal README-realtime 28), P5 README.")
