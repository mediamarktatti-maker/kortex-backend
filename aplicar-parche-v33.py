#!/usr/bin/env python3
"""Parche v33 del clon Dexter (reproducible; backups .v32).

P1 — spec: sin cambios (0 endpoints nuevos; B270/C08 siguen libres).
P2 — docs nuevos `silencio-189-v33.md` (silencio >=189 s establecido
     en ambas pasadas con DUR=195, novena vez consecutiva; gap
     18,891/18,860 s — margen recuperado tras el aviso de v32 —;
     device_id SE MANTIENE en 6ef83b0d... 8a/9a pasada consecutiva;
     leccion v31/v32 aplicada sin incidencia; sin outlier nuevo de
     latencia), `k07-efimero-v33.md` (K07 /v1/client solo cambia el id
     de cliente anonimo efimero + timestamps; normalizado byte-identico
     a v32; JWKS 18a ventana sin rotacion; LM K01 13:47:07 GMT (SJC)
     — septima generacion distinta en siete ventanas, RETROCEDE respecto
     a v32, mismo instante y PoP que v30 —, K02 nueva LM 19:32:05 GMT
     (IAD, EXPIRED); hallazgo de redaccion: Authorization JWT de K07
     no cubierto por el script) y `release-fc04fdd-widgets-v33.md`
     (release /health 8effdc3 -> fc04fdd verificado en vivo; puerta +
     404 NestJS en /widgets/health; captura por navegador AGOTADA).
P3 — server.py: VERSION v32 -> v33; release /health fc04fdd;
     /widgets/health fuera de la puerta exenta y sin rama 200 (sin
     clave 401 38 B; con clave 404 NestJS 86 B); comentario del gate
     actualizado. Router sigue 305/305; H05/H06 pasan de CLASE a
     DIVERGENTE en el replay (referencia del host widgets, hoy muerto).
P4 — tests: literales de cabecera v32 -> v33 en test_49..60
     (count=12); test_01 y test_36 release fc04fdd; test_31 reescrito
     (puerta + 404 NestJS 86 B, sha f7f72b21); test_39 seccion
     /widgets/health (404 CON x-*); nuevo test_61 (silencio DUR=195
     v33 + device_id se mantiene + gaps 18,891/18,860 + K07 efimero +
     JWKS 18a + LM K01 + release fc04fdd + widgets puerta/404).
P5 — README: titulo v33 + parrafo v33 + 4 menciones de
     release/widgets actualizadas.
"""
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))


def backup(path):
    dst = path + ".v32"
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
doc_silencio = r"""# Silencio >=189 s con DUR=195 — clon Dexter backend v33

**RECONSTRUIDO, no el backend real.** Sesión del cliente real 3.5.4
packed contra el clon v32 (DUR=195), informe en
`cliente-local/sesion-v33/informe-sesion-v33.md`.

## Silencio >=189 s — ESTABLECIDO EN AMBAS PASADAS (novena vez consecutiva)

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo):

- (a) **[203,595, 204,595] s — ESTABLECIDO.**
- (b) **[203,646, 204,646] s — ESTABLECIDO.**
- Ancla proxy: [203,443, 204,443] / [203,520, 204,520] s; mismo
  veredicto. Última línea Chromium: +200,173 s (a) / +200,345 s (b)
  tras el último POST.

Novena versión consecutiva (v25, v26, v27, v28, v29, v30, v31, v32, v33) en que el literal se establece
en las dos pasadas: v25 midió [204,192, 205,192] / [203,307, 204,307] s;
v26 midió [202,979, 203,979] / [204,684, 205,684] s;
v27 midió [202,983, 203,983] / [203,420, 204,420] s;
v28 midió [203,728, 204,728] / [203,665, 204,665] s;
v29 midió [203,587, 204,587] / [204,717, 205,717] s;
v30 midió [201,436, 202,436] / [205,137, 206,137] s;
v31 midió [205,445, 206,445] / [204,565, 205,565] s;
v32 midió [203,034, 204,034] / [202,843, 203,843] s.
DUR=195 cubre el peor jitter de arranque observado con ~10 s de
margen (silencio ≈ DUR + 17,7 − t_últimoPOST; fin − proxy_start
[212,772, 213,772] s (a) / [212,673, 213,673] s (b)). Con DUR=195 el bucle llega a t+205
(14 muestreos, no 13).

Invariante que SÍ se mantiene en ambas pasadas: **cero peticiones
tras el último POST en toda la ventana de 195 s**, Electron vivo en
los 14 muestreos. **Propuesta (harness, no `server.py`): mantener
DUR=195 en v34.**

## Gap 1ª→2ª manifiesto: clasificación v19 CONFIRMADA, no se reabre; margen recuperado

- Gap (a) **18,891 s** (1ª +8,550 s / 2ª +27,441 s).
- Gap (b) **18,860 s** (1ª +8,464 s / 2ª +27,324 s).
- Ambos > 17,5 s. Tras el aviso de v32 (gap (b) 17,627 s, segundo
  más bajo de la serie de 43 sesiones a 0,127 s del umbral), los gaps
  de v33 vuelven al centro de la serie (18,86–18,89 s). El mínimo
  sigue siendo 17,539 s de v24a, a 0,039 s. Las dos absolutas caen
  dentro de la banda observada 25,34–30,00 s. Ninguna es el criterio
  de reapertura (solo el gap lo es).

El mínimo de la serie (45 sesiones) sigue siendo 17,539 s (v24a).
Criterio (fijado en `criterios-sesion-v24.md`): reapertura solo si gap <
17,5 s. Vigilar en v34.

## `device_id` / `install_id`: SE MANTIENE en `6ef83b0d…` (8ª y 9ª pasada consecutiva)

El `81763e0a…` se mantuvo 12 pasadas consecutivas (v24a–v29b) y cambió
en v30 a `6ef83b0d…`. En v33 el cliente usa `6ef83b0d…` en ambas
pasadas (completo `6ef83b0d14c824014cd131b6396702e3`) — octava y novena
pasada consecutiva con ese id (v30a, v30b, intento v31-updater, v31a,
v31b, v32a, v32b, v33a, v33b), verificado también en el leveldb del userData
final de (b). Causa del cambio de v30 sigue NO VERIFICADA
(la pista del reinicio del servicio de v30 no tiene confirmación
nueva: en v33 no hubo reinicio y el id se mantuvo). `install_id` ==
`device_id` en cada sesión. No es regresión del clon (no asigna ni
valida el id).

Dónde vive el id (nuevo en v30): Local Storage del renderer, clave
`dexter.access.unlocked`, origen `http://127.0.0.1:17872`.

## Sin incidencia de harness en v33 (lección v31/v32 aplicada)

Como en v32, en v33 el cambio de `app-update.yml` a
`.../prod` se hizo **inmediatamente después de copiar `packed/`**,
antes de arrancar el clon y antes de la primera sonda: la pasada (a)
fue válida al primer intento (canal `prod`, `reason: 'main_mismatch'`).
No hubo intento con `/updater` que preservar ni repetición.
Matiz cosmético: los scripts copiados de v32 por `sed` conservaban
el texto `clon v31` en las líneas `say` de los `run-sesion-v33*.sh` y
`Clon v30 propio` en `start-clon-v33*.sh` / `arranca-clon-v33b.py` /
`probes-v33*.sh`; corregido a `clon v32` / `Clon v32 propio` ANTES de
las sesiones para que la copia a v34 herede el texto correcto (en
v32 la corrección se hizo tras las sesiones).

## Latencia: sin outlier nuevo en v33

`access/status` 155,8 ms (a) / 129,3 ms (b) y `ui-updates` 171,5 ms
(a) / 191,9 ms (b) — todos en rango de la serie (el máximo de
`access/status` sigue siendo 318,9 ms de v32b; el de `ui-updates`
sigue siendo 659,2 ms de v25a). OPTIONS 2,2/3,5 ms, en rango
(1,6–7,3 ms). Sin outlier nuevo.
"""
with open(os.path.join(BASE, "silencio-189-v33.md"), "w", encoding="utf-8") as f:
    f.write(doc_silencio)

doc_k07 = r"""# K07 /v1/client: solo el cliente anónimo efímero cambia (v33)

**RECONSTRUIDO, no el backend real.** Decimoseptima ventana feed + Clerk
(2026-12-06, 19:31:56–19:32:12 UTC), informe en
`feed-clerk-v33/informe-feed-clerk-v33.md` +
`feed-clerk-v33/resultados-v33.json`.

## Hallazgo: el cambio aparente de K07 no es un cambio del backend

El cuerpo crudo de `GET /v1/client` cambia de sha (`d1fada21…` en
v32 → `afd7cb29…` en v33) con el mismo tamaño (300 B). El diff
muestra solo dos campos:

- `response.id`: `client_3N72Lq8RZf7Ni…` (v32) →
  `client_3N75zgFzNKadK…` (v33) — id de cliente anónimo nuevo por petición
  (sin cookie de sesión, Clerk crea un cliente efímero en cada
  `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796583731528` →
  `1796585528284` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v32** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que v25/v26/v27/v28/v29/v30/v31/v32 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## LM de K01/K02 en v33: K01 retrocede a una séptima generación distinta

En v33 se hizo una sola pasada de sondeo:

- K01: LM `Sun, 06 Dec 2026 13:47:07 GMT`, PoP SJC,
  `CF-Cache-Status: HIT` — **nueva generación, la séptima LM distinta
  en siete ventanas, y RETROCEDE respecto a v32** (16:25:11 GMT DEN →
  13:47:07 GMT SJC): ni la de v32 ni la de v31 (18:39:38 GMT LAX) ni
  la de v29 (14:31:04 GMT ORD) ni la de v27 (16:05:06 GMT DFW) ni la
  antigua de v25/v28 (11:48:28 GMT ATL). Matiz: el instante y el PoP
  coinciden con los de v30 (13:47:07 GMT SJC) — es la misma
  generación servida por el mismo PoP, no un cambio. Cuerpo
  byte-idéntico. Es la oscilación de generaciones documentada en
  v25: el LM NO es un observable estable — un LM que retrocede no es
  señal de nada.
- K02: LM `Sun, 06 Dec 2026 19:32:05 GMT`, PoP IAD,
  `CF-Cache-Status: EXPIRED` — **nueva generación** (v32: 19:02:08 GMT,
  ATL, HIT). Cuerpo byte-idéntico.

Cuerpos byte-idénticos a v32. La lección de v25 sigue vigente: el
LM NO es un observable estable (varias generaciones en caché a la
vez, una por PoP); un LM nuevo, antiguo o que retrocede no es señal
de nada mientras el cuerpo sea byte-idéntico. En ventanas futuras
basta anotar LM + PoP.

## Resto de la ventana: sin cambios

11/11 sondas sin cambios reales (feed 3.5.4 byte-idéntico,
manifiesto 3.3.7, JWKS sin rotación **18ª ventana**, K03/K08/K09
estables; HEAD instalador 3.5.4 con mismo ETag/LM/
`Content-Length: 115048880`). El clon v32 sirve el feed
byte-idéntico al real de hoy (16/16 rutas de comparación
byte-idénticas a v32). C02/C04 bloqueados, no reintentados.

## Redacción (lección v25 aplicada + hallazgo v33)

Cabeceras redactadas **solo con regex anclada a `report/v4?s=`**:
6/6 ficheros Clerk con `s=<REDACTED>`, `set-cookie` a `<redacted>`,
**conteo de líneas preservado en los 6 ficheros**
(assert por fichero; 0 truncados: 34/34/23/35/26/25 líneas).

**Hallazgo v33:** el script de redacción NO cubre la cabecera
`Authorization:` — y en v33 Clerk devolvió en K07 un JWT de cliente
efímero en esa cabecera. El fichero `K07-client.curl-headers` se
redactó a mano tras el script (`Authorization: <redacted>`, 1 línea,
conteo 35 preservado; 0 `Authorization:` con valor en ningún
fichero). **Lección v33:** en v34, añadir al script de redacción la
regla `^Authorization:\s*\S+` → `Authorization: <redacted>` (en v32
el fichero ya venía redactado, así que el hueco no se vio hasta
v33). El JWT era del cliente anónimo efímero creado por la propia
sonda (no de javier) y no se reproduce en ningún informe.

## Comparación con el clon: sin incidencia en v33

El arranque del clon de comparación (18097) se hizo con `&` en
`muse.exec` (python PID 16948, parado por PID exacto; puerto 18097
libre al terminar), como pedía la lección de v27 — sin `clon.pid` de
shell envoltorio, y sin `head` en el pipe (lección v29). La
comparación dio los valores correctos a la primera (16/16
byte-idénticos a v32); el primer curl de comprobación dio 000 porque
el servidor aún arrancaba (200 a los ~5 s).
"""
with open(os.path.join(BASE, "k07-efimero-v33.md"), "w", encoding="utf-8") as f:
    f.write(doc_k07)

doc_release = r"""# Release fc04fdd + puerta en /widgets/health — clon Dexter backend v33

**RECONSTRUIDO, no el backend real.** Bloque 1b de v33: datos
rescatados por navegación directa (20:13 CET, 2026-12-06) y
**verificados en vivo por el coordinador v33 con curl**
(2026-12-06 19:16:32 UTC). Evidencia en `captura-navegador-v33/`
(headers + bodies reales) y `captura-navegador-v33.md`.

## 1. El backend real cambió desde la captura total: release `fc04fdd`

`GET https://dexter-backend-prod.up.railway.app/health` (sin clave,
exento de la puerta):

- 2026-12-06 19:16:32 UTC → **200, 71 B**,
  `{"status":"ok","api_version":"v1","uptime_s":19249,"release":"fc04fdd"}`.
- En la captura total (2026-12-06) era 200, 72 B, uptime 226945,
  release `8effdc3`. El release cambió y el uptime se reinició: el
  backend se redesplegó ~13:55 UTC (uptime 19049 s a las 19:13 UTC,
  19249 s a las 19:16:32 UTC — coherente).
- El cuerpo real mide ahora **71 B** (uptime de 5 dígitos) frente a
  los 72 B de la captura total (uptime de 6 dígitos). El clon sigue
  generando uptime de 6 dígitos desde su propio arranque (72 B):
  el uptime exacto del real no es reproducible (documentado desde
  v4) y volverá a 6 dígitos en ~22 h; la forma es la misma.
- **Parche v33:** release del clon `8effdc3` → **`fc04fdd`** (el
  literal de 7 caracteres no cambia la longitud del cuerpo del
  clon: sigue 72 B). Tests actualizados (`test_01`, `test_41`).

## 2. `/widgets/health` en el host backend: puerta + 404 NestJS

El clon eximía `/widgets/health` de la puerta global y servía 200,
81 B (cuerpo H05/H06 observado en la captura total en el servicio
widgets, otro host). Verificación en vivo 2026-12-06 19:16:32 UTC:

- `GET /widgets/health` en el host backend **SIN clave → 401,
  38 B**, `{"ok":false,"error":"MISSING_API_KEY"}` — la puerta
  global cubre esta ruta en el host backend.
- `GET /widgets/health` en el host backend **CON clave fallback
  (sonda de solo lectura, clave solo en memoria) → 404 NestJS,
  86 B**, `{"message":"Route GET:/widgets/health not found","error":"Not Found","statusCode":404}`,
  sha256[:8] `f7f72b21` — la ruta NO existe en el host backend.
- Host widgets `dexter-widgets.up.railway.app/widgets/health` →
  **404 `{"status":"error","code":404,"message":"Application not found"}`**
  (`x-railway-fallback: true`): el servicio widgets separado parece
  dado de baja; su cuerpo 81 B ya no es observable en vivo.

**Parche v33:** el clon modela el host backend, así que
`/widgets/health` deja de estar exenta de la puerta y deja de servir
el cuerpo 81 B: sin clave → 401 `MISSING_API_KEY` 38 B; con clave →
404 NestJS 86 B (sha `f7f72b21`). El cuerpo 81 B queda documentado
como observado en la captura total H05/H06 (servicio hoy
inalcanzable) en `salud-exacta-v4.md` y en este documento; la
función `widgets_health_body()` se elimina del clon.

**Efecto en el replay:** H05/H06 pasan de CLASE a DIVERGENTE en
strict (el sondeo de referencia es del host widgets, hoy muerto;
el clon ahora coincide con el host backend en vivo). El conteo
strict pasa de 272/3/3/18 a 272/1/5/18 — cambio deliberado con
evidencia, no regresión. H01 sigue CLASE (uptime no reproducible).

## 3. Captura autenticada por navegador: ruta AGOTADA

- Navegador cloud **FRACASÓ 20:13 CET**: no puede ejecutar
  JavaScript en la página (sin DevTools, sin consola); token Clerk
  inalcanzable; ninguna llamada autenticada pudo hacerse.
- Chrome (device) **TAMPOCO puede (20:16 CET)**: mismo bloqueo (sin
  DevTools, sin consola, sin barra de direcciones). El login de
  javier sí quedó activo en su Chrome (verificado por redirección
  del sign-in). La consola manual tampoco serviría: el backend exige
  X-API-Key global además del token Clerk y esa clave no se puede
  poner en un snippet.
- **Única ruta que queda para las respuestas autenticadas Pro
  (AutoBlur, billing, entitlements, templates, /v1/me, C07,
  screen-watch): Tailscale+SSH en su PC con la app de escritorio
  logueada** (plan dado 19:52, sin confirmar). No es parte de v33
  salvo que javier lo pida. B265–B269 + C07 + B178 siguen
  `sin_implementar` con evidencia.
- Perfil Clerk de javier (dato del navegador, 20:13 CET): solo
  Google conectada, sin teléfono, sin contraseña.
"""
with open(os.path.join(BASE, "release-fc04fdd-widgets-v33.md"), "w", encoding="utf-8") as f:
    f.write(doc_release)

# --- P3: server.py ------------------------------------------------------
srv = os.path.join(BASE, "server.py")
backup(srv)
replace(srv, 'VERSION = "dexter-clon-backend-v32"',
        'VERSION = "dexter-clon-backend-v33"')
replace(srv, '# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio) + v28 (silencio >=189 s 4a vez consecutiva + K07 efimero + LM K01 11:48:28 ATL, sin cambio) + v29 (silencio >=189 s 5a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones, sin cambio) + v30 (silencio >=189 s 6a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones + device_id cambia a 6ef83b0d tras reinicio del servicio, sin cambio) + v31 (silencio >=189 s 7a vez consecutiva + K07 efimero + LM K01 quinta generacion distinta en cinco ventanas + device_id se mantiene en 6ef83b0d 5a pasada consecutiva + primer intento (a) con feed .../updater repetido, sin cambio) + v32 (silencio >=189 s 8a vez consecutiva + K07 efimero + LM K01 retrocede a sexta generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 6a/7a pasada consecutiva + leccion v31 aplicada sin incidencia, sin cambio):',
        '# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio) + v28 (silencio >=189 s 4a vez consecutiva + K07 efimero + LM K01 11:48:28 ATL, sin cambio) + v29 (silencio >=189 s 5a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones, sin cambio) + v30 (silencio >=189 s 6a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones + device_id cambia a 6ef83b0d tras reinicio del servicio, sin cambio) + v31 (silencio >=189 s 7a vez consecutiva + K07 efimero + LM K01 quinta generacion distinta en cinco ventanas + device_id se mantiene en 6ef83b0d 5a pasada consecutiva + primer intento (a) con feed .../updater repetido, sin cambio) + v32 (silencio >=189 s 8a vez consecutiva + K07 efimero + LM K01 retrocede a sexta generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 6a/7a pasada consecutiva + leccion v31 aplicada sin incidencia, sin cambio) + v33 (silencio >=189 s 9a vez consecutiva + K07 efimero + LM K01 retrocede a septima generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 8a/9a pasada consecutiva + release /health fc04fdd + puerta y 404 NestJS en /widgets/health, con cambio):')
replace(srv, 'release "8effdc3"} (H01, uptime 226945; el uptime del clon crece desde\n    su propio arranque, 6 digitos)',
        'release "fc04fdd"} (H01, actualizado en vivo v33: redespliegue ~13:55 UTC 2026-12-06, uptime 19249 a las 19:16:32 UTC, 71 B en el real por uptime de 5 digitos; el uptime del clon crece desde\n    su propio arranque, 6 digitos)')
replace(srv, '  - Widgets /health -> 200 {"status":"ok","service":"dexter-widgets",\n    "timestamp": ...} (81 B, H05/H06); el clon lo sirve en /widgets/health.\n',
        '  - Widgets /health -> en el host backend NO EXISTE: sin clave 401 MISSING_API_KEY 38 B, con clave 404 NestJS 86 B (verificado en vivo v33; el cuerpo 81 B de H05/H06 era de OTRO host, hoy dado de baja).\n')
replace(srv, '# El release "8effdc3" es el valor REAL del backend. El uptime_s del clon\n# crece desde SU propio arranque (6 digitos, como el real); el valor exacto\n# del servidor real en cada instante no es reproducible.',
        '# ACTUALIZADO en vivo v33 (release-fc04fdd-widgets-v33.md): el backend se\n# redesplego ~13:55 UTC 2026-12-06; a las 19:16:32 UTC era 200, 71 B,\n# {"status":"ok","api_version":"v1","uptime_s":19249,"release":"fc04fdd"}\n# (71 B porque el uptime reiniciado tiene 5 digitos). El release "fc04fdd"\n# es el valor REAL actual del backend. El uptime_s del clon crece desde SU\n# propio arranque (6 digitos, como el real antes del redespliegue); el valor\n# exacto del servidor real en cada instante no es reproducible.')
replace(srv, '\'"release":"8effdc3"}\'',
        '\'"release":"fc04fdd"}\'')
replace(srv, '# ------------------------------------------------- widgets /health 81 B\n# OBSERVADO (captura total, H05/H06): 200, 81 B,\n# {"status":"ok","service":"dexter-widgets","timestamp":"2026-12-05T23:32:37.075Z"}.\n# El clon lo sirve en /widgets/health (prefijo documentado; el host real\n# es otro, dexter/widgets.up.railway.app).\ndef widgets_health_body() -> bytes:\n    ts = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime())\n    ms = int((time.time() % 1) * 1000)\n    body = (\'{"status":"ok","service":"dexter-widgets","timestamp":"%s.%03dZ"}\'\n            % (ts, ms)).encode("utf-8")\n    assert len(body) == 81, f"/widgets/health debe medir 81 B, mide {len(body)}"\n    return body\n',
        '# ------------------------------------------- widgets /health (v33: ya no se sirve)\n# OBSERVADO (captura total, H05/H06) en OTRO host (dexter-widgets.up.railway.app):\n# 200, 81 B, {"status":"ok","service":"dexter-widgets","timestamp":"2026-12-05T23:32:37.075Z"}.\n# En el host backend (el que modela el clon), verificado en vivo v33:\n# sin clave 401 MISSING_API_KEY 38 B; con clave 404 NestJS 86 B\n# (release-fc04fdd-widgets-v33.md). El host widgets hoy devuelve 404\n# "Application not found", asi que el cuerpo 81 B ya no se sirve: la ruta\n# cae en la puerta global y luego en el 404 NestJS del router.\n')
replace(srv, '        # superficies que en el real son OTRO servicio/host sin x-*:\n        # /widgets/health (servicio widgets, H05/H06), el feed OTA R2\n        # (/updater/*, /prod/*) y T04 (traza Cloudflare).',
        '        # superficies que en el real son OTRO servicio/host sin x-*:\n        # el feed OTA R2 (/updater/*, /prod/*) y T04 (traza Cloudflare).\n        # (v33: /widgets/health ya NO esta aqui: en el host backend lleva\n        # puerta + 404 NestJS con x-*, ver release-fc04fdd-widgets-v33.md.)')
replace(srv, '        # Exenta: /health (200 sin clave, observado B-health) y las\n        # superficies que en el real son OTRO servicio/host: /widgets/health\n        # y el feed R2 (/updater/*, /prod/*); tambien las superficies\n        # locales del clon (/__clon/*, /v1/local/*). do_OPTIONS no pasa',
        '        # Exenta: /health (200 sin clave, observado B-health) y las\n        # superficies que en el real son OTRO servicio/host: el feed R2\n        # (/updater/*, /prod/*); tambien las superficies locales del clon\n        # (/__clon/*, /v1/local/*). do_OPTIONS no pasa\n        # (v33: /widgets/health YA NO es exenta: en el host backend la\n        # puerta la cubre y con clave da 404 NestJS; ver\n        # release-fc04fdd-widgets-v33.md).')
replace(srv, 'if not (_p == "/health" or _p == "/widgets/health"',
        'if not (_p == "/health"')
replace(srv, '            elif path == "/widgets/health":\n                # OBSERVADO (H05/H06, 81 B); prefijo documentado del clon.\n                # Sin x-* (v6): el health real de widgets es OTRO servicio\n                # sin x-api-version/x-request-id (cabeceras-v6.md §1.2).\n                self._send_bytes(200, widgets_health_body(),\n                                 "application/json; charset=utf-8",\n                                 api_headers=False)\n',
        '')
replace(srv, 'if eid == "B263":  # GET /health (OBSERVADO: 72 B, release 8effdc3)',
        'if eid == "B263":  # GET /health (OBSERVADO: 72 B, release fc04fdd desde v33)')
replace(srv, '    assert len(widgets_health_body()) == 81, "la forma /widgets/health debe medir 81 B"\n',
        '')

# --- P4: tests ----------------------------------------------------------
tst = os.path.join(BASE, "tests", "test_server.py")
backup(tst)
replace(tst, 'self.assertIn("dexter-clon-backend-v32", hdrs["X-Dexter-Clon"])',
        'self.assertIn("dexter-clon-backend-v33", hdrs["X-Dexter-Clon"])', count=12)
replace(tst, '# La cabecera del clon ya dice v32.',
        '# La cabecera del clon ya dice v33.', count=12)
replace(tst, 'endpoints, verifica /health byte a byte (72 B, release 8effdc3),',
        'endpoints, verifica /health byte a byte (72 B, release fc04fdd),')
replace(tst, 'self.assertEqual(obj["release"], "8effdc3")  # release REAL (H01)',
        'self.assertEqual(obj["release"], "fc04fdd")  # release REAL actual (H01, v33)')
replace(tst, '        # "release":"8effdc3"} (72 B, sha256 0593e81c...). El clon sirve la\n',
        '        # "release":"fc04fdd"} (72 B; el observado en v4 era "release":"8effdc3",\n        # sha256 0593e81c...). El clon sirve la misma plantilla con el release actual.\n')
replace(tst, '            r\'"release":"8effdc3"\\}$\')\n',
        '            r\'"release":"fc04fdd"\\}$\')\n')
replace(tst, '        self.assertEqual(raw[51:], b\',"release":"8effdc3"}\')\n',
        '        self.assertEqual(raw[51:], b\',"release":"fc04fdd"}\')\n')
replace(tst, '    def test_31_widgets_health_81b(self):\n        status, hdrs, obj, raw = self.jreq("GET", "/widgets/health")\n        self.assertEqual(status, 200)\n        self.assertEqual(len(raw), 81, f"/widgets/health debe medir 81 B, mide {len(raw)}")\n        self.assertEqual(obj["status"], "ok")\n        self.assertEqual(obj["service"], "dexter-widgets")\n        self.assertIn("timestamp", obj)\n',
        '    def test_31_widgets_health_puerta_404_v33(self):\n        # v33 (release-fc04fdd-widgets-v33.md): en el host backend\n        # /widgets/health NO EXISTE: sin clave la puerta da 401\n        # MISSING_API_KEY 38 B; con clave da 404 NestJS 86 B\n        # (sha f7f72b21, verificado en vivo 2026-12-06 19:16:32 UTC).\n        # El cuerpo 81 B de H05/H06 era de OTRO host (widgets), hoy\n        # dado de baja (404 "Application not found").\n        import hashlib\n        status, _, obj, raw = self.jreq("GET", "/widgets/health", con_clave=False)\n        self.assertEqual(status, 401)\n        self.assertEqual(len(raw), 38)\n        self.assertEqual(obj, {"ok": False, "error": "MISSING_API_KEY"})\n        status, hdrs, obj, raw = self.jreq("GET", "/widgets/health")\n        self.assertEqual(status, 404)\n        self.assertEqual(len(raw), 86, f"/widgets/health debe medir 86 B, mide {len(raw)}")\n        self.assertEqual(hashlib.sha256(raw).hexdigest()[:8], "f7f72b21")\n        self.assertEqual(obj, {"message": "Route GET:/widgets/health not found",\n                               "error": "Not Found", "statusCode": 404})\n        low = {k.lower(): v for k, v in hdrs.items()}\n        self.assertEqual(low.get("x-api-version"), "v1")\n')
replace(tst, '        # (264/264 ficheros del sondeo). El clon las emite en _send_bytes\n        # (y OPTIONS + SSE 200), salvo las superficies de OTRO servicio:\n        # /widgets/health (H05/H06) y el feed OTA R2 (sin x-*).\n',
        '        # (264/264 ficheros del sondeo). El clon las emite en _send_bytes\n        # (y OPTIONS + SSE 200), salvo las superficies de OTRO servicio:\n        # el feed OTA R2 (sin x-*). (v33: /widgets/health ya no es de otro\n        # servicio: puerta + 404 NestJS con x-* en el host backend.)\n')
replace(tst, '        # Superficies de otro servicio: SIN x-* (fiel al real).\n        status, h = hdrs("/widgets/health", "GET")\n        self.assertEqual(status, 200)\n        self.assertNotIn("x-api-version", h)\n        self.assertNotIn("x-request-id", h)\n',
        '        # Superficies de otro servicio: SIN x-* (fiel al real).\n        # (v33: /widgets/health YA NO es superficie de otro servicio:\n        # en el host backend lleva puerta + 404 NestJS CON x-*.)\n        status, h = hdrs("/widgets/health", "GET")\n        self.assertEqual(status, 404)\n        self.assertEqual(h.get("x-api-version"), "v1")\n        self.assertRegex(h.get("x-request-id", ""), uuid4)\n')

test_61 = '''
    def test_61_silencio_189_dur195_v33_y_release_fc04fdd_y_widgets(self):
        # v33 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por novena vez consecutiva (v25, v26, v27, v28,
        # v29, v30, v31, v32, v33): (a) [203,595, 204,595] s y (b)
        # [203,646, 204,646] s por fin.txt - ultimo POST; gap
        # 18,891/18,860 s (margen recuperado tras el aviso de v32: el
        # (b) de v32 quedo a 0,127 s del umbral; el minimo sigue
        # 17,539 s de v24a); device_id SE MANTIENE en 6ef83b0d...
        # (8a/9a pasada consecutiva: v30a, v30b, intento v31-updater,
        # v31a, v31b, v32a, v32b, v33a, v33b; causa del cambio de v30
        # sigue NO VERIFICADA). Y K07 /v1/client solo cambia el id de
        # cliente anonimo efimero + timestamps (normalizado
        # byte-identico a v32); JWKS sin rotacion 18a ventana; LM de
        # K01 13:47:07 GMT (SJC, septima generacion distinta en siete
        # ventanas, RETROCEDE respecto a v32), K02 nueva LM 19:32:05
        # GMT (IAD, EXPIRED). Y el release de /health es fc04fdd
        # (verificado en vivo) y /widgets/health lleva puerta + 404
        # NestJS 86 B (sha f7f72b21).
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v33.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "203,595", "203,646", "18,891", "18,860", "6ef83b0d"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v33.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("afd7cb29", "byte-id", "18", "13:47:07", "19:32:05"):
            self.assertIn(frag, doc_k07, frag)
        with open(os.path.join(base, "release-fc04fdd-widgets-v33.md"), encoding="utf-8") as f:
            doc_rel = f.read()
        for frag in ("fc04fdd", "f7f72b21", "MISSING_API_KEY", "AGOTADA"):
            self.assertIn(frag, doc_rel, frag)
        # Y el router sigue en 305: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 305)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v33.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v33", hdrs["X-Dexter-Clon"])


if __name__ == "__main__":

'''
replace(tst, '\n\nif __name__ == "__main__":', test_61, count=1)

# --- P5: README ---------------------------------------------------------
rdm = os.path.join(BASE, "README.md")
backup(rdm)
replace(rdm, "# Clon del backend de Dexter Copilot — v32",
        "# Clon del backend de Dexter Copilot — v33")
replace(rdm, "Tests 112/112, router 305/305.",
        "Tests 112/112, router 305/305. **v33 establece el silencio ≥189 s en ambas pasadas con DUR=195 por novena vez consecutiva; release `/health` `8effdc3` → `fc04fdd` (verificado en vivo 2026-12-06 19:16:32 UTC: redespliegue del backend ~13:55 UTC, uptime 19249 s) y `/widgets/health` pasa a puerta + 404 NestJS 86 B (sin clave 401 `MISSING_API_KEY`; el cuerpo 81 B de H05/H06 era de otro host, hoy dado de baja)** — sin tocar ningún otro handler: (a) [203,595, 204,595] s y (b) [203,646, 204,646] s desde el último POST; gap 18,891/18,860 s (margen recuperado tras el aviso de v32: el (b) de v32 quedó a 0,127 s del umbral de 17,5 s; mínimo sigue 17,539 s de v24a); el `device_id`/`install_id` SE MANTIENE en `6ef83b0d…` (8ª/9ª pasada consecutiva; causa del cambio de v30 sigue NO VERIFICADA); lección v31/v32 aplicada: el cambio de `app-update.yml` a `.../prod` se hizo ANTES de la primera pasada, sin incidencia ni repetición; sin outlier nuevo de latencia; propuesta: mantener DUR=195 en v34. Feed + Clerk 17ª ventana sin cambios reales (3.5.4 sigue, JWKS sin rotación, 18ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v32); LM de K01 13:47:07 GMT (SJC, séptima generación distinta en siete ventanas, RETROCEDE respecto a v32 — mismo instante y PoP que v30), K02 nueva LM 19:32:05 GMT (IAD, EXPIRED); hallazgo de redacción: la cabecera `Authorization:` JWT de K07 no la cubría el script (redactada a mano; lección v33). Captura autenticada por navegador AGOTADA (cloud 20:13 CET y Chrome 20:16 CET no pueden ejecutar JavaScript); única vía que queda para las respuestas Pro: Tailscale+SSH en su PC con la app logueada. Tests 113/113, router 305/305.")

print("Parche v33 aplicado: P2 docs nuevos (3), P3 server.py (release fc04fdd + widgets puerta/404), P4 tests (test_61 nuevo), P5 README.")
replace(rdm, '`/health` 72 B con release `8effdc3`), matriz 200/400/404/500 del sondeo\n',
        '`/health` 72 B con release `fc04fdd` (actualizado en vivo v33; en la captura total era `8effdc3`)), matriz 200/400/404/500 del sondeo\n')
replace(rdm, '| widgets | 7 | `GET /v1/designer/a/{id}` local (MOCK documentado); `GET /widgets/health` → 200 `{"status":"ok","service":"dexter-widgets","timestamp":…}` (81 B, observado H05/H06); YouTube/Deezer/Spotify/Apple Music: hosts externos, sin equivalente local |\n',
        '| widgets | 7 | `GET /v1/designer/a/{id}` local (MOCK documentado); `GET /widgets/health` → en el host backend NO EXISTE: sin clave 401 `MISSING_API_KEY` 38 B, con clave 404 NestJS 86 B (v33, verificado en vivo; el cuerpo 81 B de H05/H06 era de otro host, hoy dado de baja); YouTube/Deezer/Spotify/Apple Music: hosts externos, sin equivalente local |\n')
replace(rdm, '  `{"status":"ok","api_version":"v1","uptime_s":<creciente>,"release":"8effdc3"}`\n',
        '  `{"status":"ok","api_version":"v1","uptime_s":<creciente>,"release":"fc04fdd"}`\n')
replace(rdm, '| `GET /health` 72 B, release `8effdc3` | Sondeo captura total (H01) | OBSERVADO (uptime exacto del real no reproducible) |\n',
        '| `GET /health` 72 B, release `fc04fdd` | Verificado en vivo v33 (antes H01, captura total, con `8effdc3`) | OBSERVADO (uptime exacto del real no reproducible) |\n')
replace(rdm, '`/health` 72 B byte a byte (release `8effdc3`), `access/status`\n',
        '`/health` 72 B byte a byte (release `fc04fdd`), `access/status`\n')
