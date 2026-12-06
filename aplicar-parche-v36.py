#!/usr/bin/env python3
"""Parche v36 del clon Dexter (reproducible; backups .v35).

P1 — spec: sin cambios (0 endpoints nuevos; B270/C08 siguen libres).
P2 — docs nuevos `silencio-189-v36.md` (silencio >=189 s establecido
     en ambas pasadas con DUR=195, duodecima vez consecutiva; gap
     18,953/18,755 s — en rango, sin aviso —; el device_id /
     install_id se MANTIENE en 27af5841... (3a/4a pasada consecutiva
     con el nuevo valor; causa del cambio de v35 NO VERIFICADA);
     leccion v31/v32/v33/v34/v35 aplicada sin incidencia; observacion
     de latencia: OPTIONS de (b) 27,0 ms, nuevo maximo de la serie
     para OPTIONS, sin efecto) y `k07-efimero-v36.md` (K07 /v1/client
     solo cambia el id de cliente anonimo efimero + timestamps;
     normalizado byte-identico a v35; JWKS 21a ventana sin rotacion;
     LM K01 11:48:28 GMT (ATL, nueva generacion), K02 nueva LM
     20:53:57 GMT (DFW, EXPIRED); NOVEDAD: cabecera nueva
     `X-Clerk-Cell: cell_01` en 5 respuestas Clerk; redaccion
     Authorization: aplicada por 3a vez). Sin doc de release: el
     release /health sigue `fc04fdd` (verificado en vivo 2026-12-06
     20:44:57 UTC, uptime 24555 s).
P3 — server.py: VERSION v35 -> v36; comentario del gate actualizado.
     Sin cambio de comportamiento. Router sigue 305/305.
P4 — tests: literales de cabecera v35 -> v36 en test_49..63
     (count=15); el literal "28 tests" de realtime/README-realtime.md
     ya se corrigio en v35, no se toca; nuevo test_64 (silencio
     DUR=195 v36 + device_id se mantiene en 27af5841 + gaps
     18,953/18,755 + K07 efimero + JWKS 21a + LM K01/K02 +
     X-Clerk-Cell + redaccion Authorization: + release fc04fdd).
P5 — README: titulo v36 + parrafo v36 (incluye el device_id que se
     mantiene en 27af5841..., la cabecera nueva X-Clerk-Cell y el
     .mitm Pro que sigue sin llegar).
"""
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))


def backup(path):
    dst = path + ".v35"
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
doc_silencio = r"""# Silencio >=189 s con DUR=195 — clon Dexter backend v36

**RECONSTRUIDO, no el backend real.** Bloque 1 de v36: sesión del
cliente packed 3.5.4 contra el clon v35 (feed `.../prod`, dos
pasadas, DUR=195). Informe en
`cliente-local/sesion-v36/informe-sesion-v36.md`.

## Veredicto

**Silencio ≥189 s ESTABLECIDO EN AMBAS PASADAS con DUR=195,
duodécima vez consecutiva** (v25, v26, v27, v28, v29, v30, v31, v32,
v33, v34, v35, v36): (a) [203,288, 204,288] s y (b) [205,711, 206,711] s
por fin.txt − último POST. Gaps 18,953/18,755 s — en rango, sin
aviso (mínimo de la serie sigue 17,539 s de v24a; clasificación v19
confirmada, NO reabierta). **El `device_id` / `install_id` se
MANTIENE en `27af5841…`** (3ª/4ª pasada consecutiva con el nuevo
valor, establecido en v35; verificado también en el leveldb del
userData final de (a): contiene `27af5841`, NO `6ef83b0d`).
Causa del cambio de v35 sigue NO VERIFICADA (ver § Datos).

## Datos

- Pasada (a) 20:47:01–20:50:34 UTC (clon v35 PID 6805, sin clave):
  1ª consulta manifiesto +8,912 s, 2ª +27,865 s, **gap 18,953 s**;
  último POST (clon) 20:47:10.712, fin 20:50:34 → silencio
  **[203,288, 204,288] s**; última línea Chromium +200,039 s tras el
  último POST. Electron vivo en los 14 muestreos.
- Pasada (b) 20:52:46–20:56:20 UTC (clon v35 PID 7812, CON clave
  real, sha `933ad702`): 1ª consulta manifiesto +7,014 s, 2ª
  +25,769 s, **gap 18,755 s**; último POST (clon) 20:52:54.289, fin
  20:56:20 → silencio **[205,711, 206,711] s**; última línea Chromium
  +202,932 s tras el último POST. Electron vivo en los 14 muestreos.
- Ambas: manifiesto OTA ×2 (65.621 B, md5 `236079a2…`), `ui-updates`
  200 con `app_version` 3.5.4 y `reason: 'main_mismatch'`,
  `access/status` 200, 48 B exactos, `electron.log` 94 líneas,
  `proxy.ndjson` 7 eventos, log del clon 1 línea por petición real
  ((a) 18 líneas, (b) 27 líneas), 0 401s en sesión, AutoBlur en frío
  0 intentos. Sondas (a) 12/12 y (b) 13/13 byte-idénticas a v18–v35.
  AutoBlur/B269/C07 post-sesión 6/6 con los shas de v20–v35.
- Latencias sin outlier nuevo salvo una observación: ui-updates
  209,5/355,6 ms, access/status 202,5/186,3 ms, OPTIONS 1,8/**27,0 ms**
  (el OPTIONS de (b), 27,0 ms, es el máximo de la serie para OPTIONS
  — v35 la situaba en 1,6–10,5 ms —; es solo latencia de preflight,
  sin efecto en el comportamiento; el máximo de la serie
  access/status sigue 318,9 ms de v32b).
- Lección v31/v32/v33/v34/v35 aplicada sin incidencia:
  `app-update.yml` cambiado a `.../prod` ANTES de la primera pasada
  y restaurado después (diff limpio contra
  `app-update.yml.v36-backup`); primer `ui-updates` con `channel:
  "prod"` y la línea `[ota]` fue `reason: 'main_mismatch'` desde el
  primer intento. Textos "clon v35" corregidos en los scripts ANTES
  de las sesiones.
- Manifiesto fuera del proxy (comportamiento establecido, no un
  cambio): `proxy.ndjson` tiene 7 eventos sin ninguna línea de
  manifiesto en v36 **y en v35/v34** (grep 0 en ambos); las 2
  consultas al manifiesto van directas al clon, no por el proxy
  18084; los tiempos se toman del log del clon, como en v35.
- Sin parche propuesto desde este bloque. DUR=195 se mantiene como
  valor de trabajo para v37.

## El `device_id` se mantiene en `27af5841…` (seguimiento de v35)

- `sesion_acceso` de cada pasada: `device_id` **`27af5841…`**
  (truncado en este informe); `install_id` del `ui-updates` de la
  misma sesión es el mismo valor. Verificado también en el leveldb
  del userData final de (a) (`Partitions/moderai/Local
  Storage/leveldb/000003.log` contiene `27af5841`, NO `6ef83b0d`).
- Es la **3ª/4ª pasada consecutiva con el nuevo valor**: v35a, v35b,
  v36a, v36b. El cambio de v35 (primer cambio desde v30, tras 11
  pasadas consecutivas con `6ef83b0d…`) no revierte. **No es
  regresión del clon**: el clon v35 es el mismo que en v35 (md5
  `de1293ee…` verificado al arrancar cada pasada) y el cliente no
  recibió ningún cambio. **Causa del cambio sigue NO VERIFICADA.**
  Vigilar en v37 si se mantiene `27af5841…` o cambia de nuevo.
"""
with open(os.path.join(BASE, "silencio-189-v36.md"), "w", encoding="utf-8") as f:
    f.write(doc_silencio)

doc_k07 = r"""# K07 efímero + LM K01/K02 + redacción `Authorization:` + cabecera nueva `X-Clerk-Cell` — clon Dexter backend v36

**RECONSTRUIDO, no el backend real.** Bloque 2 de v36: vigésima
ventana feed + Clerk (2026-12-06 20:53:47–20:54:03 UTC). Informe en
`feed-clerk-v36/informe-feed-clerk-v36.md`.

## 1. K07 `/v1/client`: solo id efímero + timestamps

El cuerpo crudo de K07 cambia de sha (`db3425bf…` en v35 →
`c71c397a…` en v36) con el mismo tamaño (300 B). El diff muestra
solo dos campos:

- `response.id`: `client_3N7DJ…` (v35) → `client_3N7FwvxLInL0n…`
  (v36) — id de cliente anónimo nuevo por petición (sin cookie de
  sesión, Clerk crea un cliente efímero en cada `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796589141790` →
  `1796590440342` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v35** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que
v25/v26/v27/v28/v29/v30/v31/v32/v33/v34/v35 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## 2. LM de K01/K02

- K01 JWKS 450 B sha `5d8dd15b…` — **21ª ventana sin rotación**.
  LM `Sun, 06 Dec 2026 11:48:28 GMT`, PoP ATL, `CF-Cache-Status:
  HIT` — **nueva generación** (v35: 18:39:38 GMT, LAX, HIT).
  Cuerpo byte-idéntico.
- K02 environment 9.510 B crudo sha `17a4a508…`: LM `Sun, 06 Dec
  2026 20:53:57 GMT`, PoP DFW, `CF-Cache-Status: EXPIRED` —
  **nueva generación** (v35: 20:32:18 GMT, EWR, EXPIRED). Cuerpo
  byte-idéntico.

La lección de v25 sigue vigente: el LM NO es un observable estable
(varias generaciones en caché a la vez, una por PoP); un LM nuevo,
antiguo o que retrocede no es señal de nada mientras el cuerpo sea
byte-idéntico. En ventanas futuras basta anotar LM + PoP.

## 3. NOVEDAD: cabecera nueva `X-Clerk-Cell: cell_01` en 5 respuestas Clerk

En v36, las cabeceras de K01, K02, K07, K08 y K09 llevan una línea
nueva que en v35 no existía:

- `X-Clerk-Cell: cell_01` (mismo valor en las 5 respuestas).

K03 (bundle clerk-js) no la lleva (23 líneas en v35 y en v36).
Los cuerpos no cambian; es solo una cabecera de respuesta nueva de
Clerk (probable marcador de celda/región del backend de Clerk).
**Sin parche**: el clon no reproduce las cabeceras reales de Clerk
en esas rutas (las sirve como 401 sin clave / 404 NestJS con clave,
divergencia de host documentada desde v17); añadir una cabecera de
Clerk a una respuesta NestJS del clon no acercaría al original.
Queda documentada como observación para v37 (¿se mantiene el valor
`cell_01`?).

## 4. Redacción `Authorization:` — lección v33 aplicada (3ª vez)

El script `redact-headers-v36.py` sigue incluyendo la regla
`^Authorization:\s*\S+` → `Authorization: <redacted>` y se aplicó
automáticamente: K07 quedó con `Authorization: <redacted>` (1
línea); **0 `Authorization:` con valor en ningún fichero**
(verificado por `grep -c` + grep de `Bearer`/`eyJ`: 0). En
K01/K02/K03/K08/K09 la única aparición es el nombre en
`access-control-expose-headers`, que no es un valor. Conteo de líneas preservado
en los 6 ficheros (35/35/23/36/27/26 — la +1 respecto a v35
(34/34/23/35/26/25) es la cabecera nueva `X-Clerk-Cell` del §3).
El JWT era del cliente anónimo efímero creado por la propia sonda
(no de javier) y no se reproduce en ningún informe.

## 5. Comparación con el clon v35: 16/16 byte-idénticas

Las 16 rutas de `compara-clon-v36.py` (clon v35, puerto 18097) son
byte-idénticas a la comparación v35 (mismos status, bytes y sha256).
El feed sigue en 3.5.4 (no hay 3.5.5). `/prod/latest-linux.yml`:
clon 404 NestJS 93 B vs R2 404 propia 27.150 B, misma situación
conocida, sin parche. C02/C04 siguen bloqueados (aprobación expirada
desde v17/v18), no reintentados.
"""
with open(os.path.join(BASE, "k07-efimero-v36.md"), "w", encoding="utf-8") as f:
    f.write(doc_k07)

# --- P3: server.py ------------------------------------------------------
srv = os.path.join(BASE, "server.py")
backup(srv)
replace(srv, 'VERSION = "dexter-clon-backend-v35"',
        'VERSION = "dexter-clon-backend-v36"')
replace(srv, '# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio) + v28 (silencio >=189 s 4a vez consecutiva + K07 efimero + LM K01 11:48:28 ATL, sin cambio) + v29 (silencio >=189 s 5a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones, sin cambio) + v30 (silencio >=189 s 6a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones + device_id cambia a 6ef83b0d tras reinicio del servicio, sin cambio) + v31 (silencio >=189 s 7a vez consecutiva + K07 efimero + LM K01 quinta generacion distinta en cinco ventanas + device_id se mantiene en 6ef83b0d 5a pasada consecutiva + primer intento (a) con feed .../updater repetido, sin cambio) + v32 (silencio >=189 s 8a vez consecutiva + K07 efimero + LM K01 retrocede a sexta generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 6a/7a pasada consecutiva + leccion v31 aplicada sin incidencia, sin cambio) + v33 (silencio >=189 s 9a vez consecutiva + K07 efimero + LM K01 retrocede a septima generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 8a/9a pasada consecutiva + release /health fc04fdd + puerta y 404 NestJS en /widgets/health, con cambio) + v34 (silencio >=189 s 10a vez consecutiva + K07 efimero + LM K01 vuelve a la generacion de v31 + K02 nueva generacion + device_id se mantiene en 6ef83b0d 10a/11a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + redaccion Authorization: en el script de feed, sin cambio) + v35 (silencio >=189 s 11a vez consecutiva + K07 efimero + LM K01 misma generacion que v31 + K02 nueva generacion + device_id CAMBIA a 27af5841 en ambas pasadas + release /health sigue fc04fdd verificado en vivo + captura mitmproxy grabando en su PC, sin cambio):',
        '# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio) + v28 (silencio >=189 s 4a vez consecutiva + K07 efimero + LM K01 11:48:28 ATL, sin cambio) + v29 (silencio >=189 s 5a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones, sin cambio) + v30 (silencio >=189 s 6a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones + device_id cambia a 6ef83b0d tras reinicio del servicio, sin cambio) + v31 (silencio >=189 s 7a vez consecutiva + K07 efimero + LM K01 quinta generacion distinta en cinco ventanas + device_id se mantiene en 6ef83b0d 5a pasada consecutiva + primer intento (a) con feed .../updater repetido, sin cambio) + v32 (silencio >=189 s 8a vez consecutiva + K07 efimero + LM K01 retrocede a sexta generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 6a/7a pasada consecutiva + leccion v31 aplicada sin incidencia, sin cambio) + v33 (silencio >=189 s 9a vez consecutiva + K07 efimero + LM K01 retrocede a septima generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 8a/9a pasada consecutiva + release /health fc04fdd + puerta y 404 NestJS en /widgets/health, con cambio) + v34 (silencio >=189 s 10a vez consecutiva + K07 efimero + LM K01 vuelve a la generacion de v31 + K02 nueva generacion + device_id se mantiene en 6ef83b0d 10a/11a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + redaccion Authorization: en el script de feed, sin cambio) + v35 (silencio >=189 s 11a vez consecutiva + K07 efimero + LM K01 misma generacion que v31 + K02 nueva generacion + device_id CAMBIA a 27af5841 en ambas pasadas + release /health sigue fc04fdd verificado en vivo + captura mitmproxy grabando en su PC, sin cambio) + v36 (silencio >=189 s 12a vez consecutiva + K07 efimero + LM K01 nueva generacion ATL 11:48:28 + K02 nueva generacion DFW + cabecera nueva X-Clerk-Cell cell_01 en 5 respuestas Clerk + device_id se mantiene en 27af5841 3a/4a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + .mitm Pro sigue sin llegar, sin cambio):')

# --- P4: tests ----------------------------------------------------------
tst = os.path.join(BASE, "tests", "test_server.py")
backup(tst)
replace(tst, 'self.assertIn("dexter-clon-backend-v35", hdrs["X-Dexter-Clon"])',
        'self.assertIn("dexter-clon-backend-v36", hdrs["X-Dexter-Clon"])', count=15)
replace(tst, '# La cabecera del clon ya dice v35.',
        '# La cabecera del clon ya dice v36.', count=15)
# El literal "28 tests" de realtime/README-realtime.md ya se
# corrigio en v35 (y el de run_tests.py en v34); no se toca.

test_64 = '''
    def test_64_silencio_189_dur195_v36_y_device_id_se_mantiene_y_k07_y_x_clerk_cell(self):
        # v36 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por duodecima vez consecutiva (v25, v26, v27, v28,
        # v29, v30, v31, v32, v33, v34, v35, v36): (a) [203,288, 204,288] s
        # y (b) [205,711, 206,711] s por fin.txt - ultimo POST; gap
        # 18,953/18,755 s (en rango, sin aviso; el minimo sigue
        # 17,539 s de v24a); el device_id / install_id se MANTIENE en
        # 27af5841... (3a/4a pasada consecutiva con el nuevo valor
        # establecido en v35; causa del cambio sigue NO VERIFICADA).
        # Y K07 /v1/client solo cambia el id de cliente anonimo
        # efimero + timestamps (normalizado byte-identico a v35);
        # JWKS sin rotacion 21a ventana; LM de K01 11:48:28 GMT (ATL,
        # nueva generacion), K02 nueva LM 20:53:57 GMT (DFW, EXPIRED).
        # NOVEDAD: cabecera nueva X-Clerk-Cell: cell_01 en 5
        # respuestas Clerk (K01/K02/K07/K08/K09; cuerpos sin cambio).
        # Y la redaccion Authorization: sigue en el script de feed
        # (3a vez aplicada). Y el release de /health sigue fc04fdd
        # (verificado en vivo v36, sin redespliegue).
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v36.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "203,288", "205,711", "18,953", "18,755", "27af5841"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v36.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("c71c397a", "byte-id", "21", "11:48:28", "20:53:57", "Authorization", "X-Clerk-Cell"):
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
        # La cabecera del clon ya dice v36.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v36", hdrs["X-Dexter-Clon"])


if __name__ == "__main__":

'''
replace(tst, '\n\nif __name__ == "__main__":', test_64, count=1)

# --- P5: README ---------------------------------------------------------
rdm = os.path.join(BASE, "README.md")
backup(rdm)
replace(rdm, "# Clon del backend de Dexter Copilot — v35",
        "# Clon del backend de Dexter Copilot — v36")
replace(rdm, "Tests 115/115, router 305/305.",
        "Tests 115/115, router 305/305. **v36 establece el silencio ≥189 s en ambas pasadas con DUR=195 por duodécima vez consecutiva; release `/health` sigue `fc04fdd` (verificado en vivo 2026-12-06 20:44:57 UTC: uptime 24555 s, 71 B; sin redespliegue desde v35) y `/widgets/health` sigue en puerta + 404 NestJS 86 B (sin cambio)** — sin tocar ningún handler: (a) [203,288, 204,288] s y (b) [205,711, 206,711] s desde el último POST; gap 18,953/18,755 s (en rango, sin aviso; mínimo sigue 17,539 s de v24a); el `device_id`/`install_id` se MANTIENE en `27af5841…` (3ª/4ª pasada consecutiva con el nuevo valor; causa del cambio de v35 NO VERIFICADA); lección v31/v32/v33/v34/v35 aplicada: el cambio de `app-update.yml` a `.../prod` se hizo ANTES de la primera pasada, sin incidencia ni repetición; observación de latencia: OPTIONS de (b) 27,0 ms (nuevo máximo de la serie para OPTIONS, sin efecto); propuesta: mantener DUR=195 en v37. Feed + Clerk 20ª ventana sin cambios reales de cuerpo (3.5.4 sigue, JWKS sin rotación, 21ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v35); LM de K01 11:48:28 GMT (ATL, nueva generación), K02 nueva LM 20:53:57 GMT (DFW, EXPIRED); NOVEDAD: cabecera nueva `X-Clerk-Cell: cell_01` en 5 respuestas Clerk (K01/K02/K07/K08/K09; cuerpos sin cambio, sin parche); redacción `Authorization:` aplicada por 3ª vez (K07, 1 línea; 0 `Authorization:` con valor en ningún fichero). Captura mitmproxy GRABANDO en su PC desde 21:32 CET (mitmdump pid 4732, `C:/Users/jhons/dexter-captura-pro.mitm`): el `.mitm` con tráfico Pro SIGUE SIN LLEGAR (comprobado al arrancar v36 y antes de empaquetar); el bloque 4 queda para v37. Tests 116/116, router 305/305.")

print("Parche v36 aplicado: P2 docs nuevos (2), P3 server.py (VERSION + gate), P4 tests (test_64 nuevo), P5 README.")
