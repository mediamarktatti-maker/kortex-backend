#!/usr/bin/env python3
"""Parche v38 del clon Dexter (reproducible; backups .v37).

P1 — spec: directo (1.648 flujos) + mi-uso: B270 NUEVO (POST
     /public/invite/{slug}/click, publico, 2x 200) + 17 estado
     inferido->observado y 20 implementacion persistido->real_local;
     resumenes recomputados (persistido 179->160, real_local 101->121,
     inferido 158->141, observado 147->165 en endpoints-estado.json;
     router 305->306).
P2 — docs nuevos `silencio-189-v38.md` (silencio >=189 s establecido
     en ambas pasadas con DUR=195, decimocuarta vez consecutiva; gap
     18,741/18,054 s — en rango, sin aviso —; el device_id /
     install_id se MANTIENE en 27af5841... (7a/8a pasada consecutiva
     con el nuevo valor; causa del cambio de v35 NO VERIFICADA)),
     `k07-efimero-v38.md` (K07 /v1/client solo cambia el id de
     cliente anonimo efimero + timestamps; normalizado byte-identico
     a v37; JWKS 23a ventana sin rotacion; LM K01 18:39:38 GMT (LAX,
     nueva generacion), K02 21:55:30 GMT (SJC, EXPIRED, nueva
     generacion); NOVEDAD: X-Clerk-Cell: cell_01 DESAPARECE de las 5
     respuestas Clerk; redaccion Authorization: aplicada por 5a vez),
     `mi-uso-implementacion-v38.md` (B198 409 NO_BILLING_ACCOUNT,
     B165 PUT con revision optimista, B48 correccion: objeto
     completo + revision y generation juntas) y
     `directo-implementacion-v38.md` (B270 nuevo, 19 endpoints a
     real_local, B90 ticket 22 chars, B146 puerta por Authorization,
     B91 stream vacio confirmado, AutoBlur 0 en 3 capturas). Sin doc
     de release: el release /health sigue `fc04fdd` (verificado en
     vivo 2026-12-06 21:50:20 UTC, uptime 28477 s, 72 B).
P3 — server.py: VERSION v37 -> v38; comentario del gate actualizado;
     loader DIRECTO_BODIES + helpers `_cp_ahora_iso_off` y
     `_directo_view`/`_directo_body`; ESPECIAL +18 ids;
     CAPTURA_PRO_ESPECIAL +B165; CAPTURA_DIRECTO_ESPECIAL nuevo +
     dispatch + metodo `_captura_directo`; B47/B48 con generation +
     objeto completo; B162/B164 con override de workflow; B165 PUT
     con revision optimista; B198 409 NO_BILLING_ACCOUNT; B90 ticket
     22 chars nanoid; B146 puerta por Authorization; B98/B110 ->
     solo B98; _local_path rama /public/; asserts 305 -> 306.
     Router 306/306.
P4 — tests: literales de cabecera v37 -> v38 en test_49..test_66
     (count=17); test_13 router 306 (total 306, locales 283, impl
     160/121); test_14 acepta 409 y 282 requests; test_17 ticket 22
     chars; test_18 B198 409 41 B; test_41 regex ticket 22 chars;
     test_66 B48 objeto completo + generation + ticket 22; nuevos
     test_67 (silencio v38 + K07 + X-Clerk-Cell + release fc04fdd +
     mi-uso/directo) y test_68 (B198/B165/B48/B146/B90/B110/B59/
     B104/N05/B70/B73/B132/B133/B112/B270/B57); run_tests.py
     281/281 -> 282/282 y 305/305 -> 306/306 en RESULTADOS.md.
P5 — README: titulo v38 + parrafo v38 (incluye el directo que LLEGO
     con B270 y los 19 endpoints a real_local, el ticket de 22
     caracteres, la desaparicion de X-Clerk-Cell y el device_id que
     se mantiene en 27af5841 7a/8a pasada consecutiva).
"""
import json
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))


def backup(path):
    dst = path + ".v37"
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


# --- P1: spec (directo: B270 nuevo + 17 estado inferido->observado, 20 impl persistido->real_local) ---
spec_path = os.path.join(BASE, "endpoints.json")
estado_path = os.path.join(BASE, "endpoints-estado.json")
backup(spec_path)
backup(estado_path)
ESTADO_OBS = ["B04", "B104", "B110", "B112", "B113", "B114", "B116", "B117", "B118", "B119", "B132", "B133", "B193", "B57", "B70", "B73", "B198"]
IMPL_REAL = ["B04", "B104", "B110", "B112", "B113", "B114", "B116", "B117", "B118", "B119", "B132", "B133", "B193", "B57", "B59", "B70", "B73", "N05", "B165", "B270"]
B270_SPEC = {
    "id": "B270", "grupo": "backend", "metodo": "POST",
    "ruta": "/public/invite/{slug}/click",
    "base": "https://dexter-backend-prod.up.railway.app",
    "estado": "observado",
    "call_site": "Sin literal en el codigo del cliente (endpoint publico de invite; observado en la captura del directo 2026-12-06, 2x 200)",
    "headers_requeridos": [],
    "body": {"origen": "observado_directo", "formato": "sin cuerpo", "campos": []},
    "respuesta": {"origen": "observado_directo",
                  "campos_leidos_por_el_cliente": ["ok (boolean)"],
                  "descripcion": "200 {ok:true} (11 B), 2x en la captura del directo 2026-12-06, sin Authorization ni X-API-Key."},
    "errores_tratamiento_cliente": [],
    "timeout_reintentos": None,
    "notas": "Endpoint publico de invite; sin literal en el codigo del cliente (no es una ruta llamada por el cliente, es un enlace publico). Observado en la captura del directo 2026-12-06 (2x 200).",
    "observado_trafico_v3": None,
    "literal_en_cliente_js": {"encontrado": False, "detalle": "Sin literal en el codigo del cliente (endpoint publico de invite; observado en la captura del directo 2026-12-06, 2x 200)"},
}
B270_EST = {"estado": "observado", "grupo": "backend", "id": "B270",
            "implementacion": "real_local", "local": True, "metodo": "POST",
            "ruta": "/public/invite/{slug}/click"}
with open(spec_path, encoding="utf-8") as f:
    spec = json.load(f)
assert not any(e["id"] == "B270" for e in spec["endpoints"]), "B270 ya existe en endpoints.json"
spec["endpoints"].append(B270_SPEC)
spec["discrepancias_sin_literal"].append(
    {"id": "B270", "metodo": "POST", "ruta": "/public/invite/{slug}/click",
     "detalle": "Sin literal en el codigo del cliente (endpoint publico de invite; observado en la captura del directo 2026-12-06, 2x 200)"})
for ep in spec["endpoints"]:
    if ep["id"] in ESTADO_OBS:
        assert ep["estado"] == "inferido", ep["id"]
        ep["estado"] = "observado"
spec["totales"]["endpoints"] = len(spec["endpoints"])
spec["totales"]["por_grupo"] = {
    k: sum(1 for e in spec["endpoints"] if e["grupo"] == k)
    for k in spec["totales"]["por_grupo"]}
spec["totales"]["por_estado"] = {
    "inferido": sum(1 for e in spec["endpoints"] if e["estado"] == "inferido"),
    "observado": sum(1 for e in spec["endpoints"] if e["estado"] == "observado")}
spec["totales"]["por_metodo"] = {
    k: sum(1 for e in spec["endpoints"] if e["metodo"] == k)
    for k in spec["totales"]["por_metodo"]}
spec["totales"]["con_literal_en_cliente_js"] = sum(
    1 for e in spec["endpoints"] if e["literal_en_cliente_js"]["encontrado"])
spec["totales"]["sin_literal_en_cliente_js"] = sum(
    1 for e in spec["endpoints"] if not e["literal_en_cliente_js"]["encontrado"])
with open(estado_path, encoding="utf-8") as f:
    est = json.load(f)
assert not any(e["id"] == "B270" for e in est["endpoints"]), "B270 ya existe en endpoints-estado.json"
for ep in est["endpoints"]:
    if ep["id"] in ESTADO_OBS:
        assert ep["estado"] == "inferido", ep["id"]
        ep["estado"] = "observado"
    if ep["id"] in IMPL_REAL:
        assert ep["implementacion"] == "persistido", ep["id"]
        ep["implementacion"] = "real_local"
est["endpoints"].append(B270_EST)
est["resumen"]["total"] = len(est["endpoints"])
est["resumen"]["por_grupo"] = {
    k: sum(1 for e in est["endpoints"] if e["grupo"] == k)
    for k in est["resumen"]["por_grupo"]}
est["resumen"]["por_estado"] = {
    "inferido": sum(1 for e in est["endpoints"] if e["estado"] == "inferido"),
    "observado": sum(1 for e in est["endpoints"] if e["estado"] == "observado")}
impl_orden = ["501_sin_clave", "externo_501", "no_http", "persistido", "real_local", "sin_implementar"]
est["resumen"]["por_implementacion"] = {
    k: sum(1 for e in est["endpoints"] if e["implementacion"] == k) for k in impl_orden}
est["resumen"]["local_http"] = sum(1 for e in est["endpoints"] if e["local"])
with open(spec_path, "w", encoding="utf-8") as f:
    json.dump(spec, f, ensure_ascii=False, indent=1)
    f.write("\n")
with open(estado_path, "w", encoding="utf-8") as f:
    json.dump(est, f, ensure_ascii=False, indent=1)
    f.write("\n")

# --- P2: docs nuevos ----------------------------------------------------
doc_silencio = r"""# Silencio >=189 s con DUR=195 — clon Dexter backend v38

**RECONSTRUIDO, no el backend real.** Bloque 1 de v38: sesión del
cliente packed 3.5.4 contra el clon v37 (feed `.../prod`, dos
pasadas, DUR=195). Informe en
`cliente-local/sesion-v38/informe-sesion-v38.md`.

**VERIFICADO — sin regresión de comportamiento en ninguna de las dos
pasadas, sin parche a `server.py` desde este bloque.** El cliente
packed **3.5.4** (asar md5 `a33e5397…`, 56.256.975 B) contra el clon
v37 reproduce el patrón conocido al completo en ambas pasadas:
manifiesto OTA ×2, 1 POST `/v1/desktop/ui-updates` → 200 con el body
real (`app_version` **3.5.4**, `channel: "prod"`, `reason:
'main_mismatch'`), 1 POST `/v1/access/status` → 200, 48 B exactos,
silencio en toda la ventana de observación.

- Pasada (a) SIN clave, 21:53:06–21:56:39 UTC: 1ª consulta manifiesto
  +8,253 s, 2ª +26,994 s, **gap 18,741 s**; último POST (clon)
  21:53:15.078, fin 21:56:39 → silencio **[203,922, 204,922] s**;
  última línea Chromium +200,346 s tras el último POST. Electron
  vivo en los 14 muestreos.
- Pasada (b) CON clave real (sha `933ad702`), 21:57:44–22:01:17 UTC:
  1ª consulta manifiesto +7,879 s, 2ª +25,933 s, **gap 18,054 s**;
  último POST (clon) 21:57:52.690, fin 22:01:17 → silencio
  **[204,310, 205,310] s**; última línea Chromium +201,067 s tras el
  último POST. Electron vivo en los 14 muestreos.

**Decimocuarta vez consecutiva** (v25, v26, v27, v28, v29, v30, v31,
v32, v33, v34, v35, v36, v37, v38) en que el silencio >=189 s se
establece en las dos pasadas con DUR=195.

**Gap: clasificación v19 CONFIRMADA, no se reabre.** Gaps 18,741 /
18,054 s — ambos > 17,5 s; el mínimo de la serie sigue siendo
17,539 s (v24a). Las 2ª consultas absolutas caen en +26,994 s (a) /
+25,933 s (b) (banda 25,34–30,00 s).

**El `device_id` / `install_id` se MANTIENE en `27af5841…`** en ambas
pasadas — 7ª/8ª pasada consecutiva con el nuevo valor establecido en
v35 (primer cambio desde v30). Causa del cambio de v35 sigue NO
VERIFICADA.

Sondas (a) 12/12 y (b) 13/13 byte-idénticas a v37/v37b (salvo la
cabecera de versión v36→v37). `electron.log` **94 líneas** y
`proxy.ndjson` **7 eventos** en ambas (referencia 3.5.4). Log del
clon 1 línea por petición real ((a) 19 líneas, (b) 27 líneas
incluidas las 6 sondas AutoBlur post-sesión), 0 401s en sesión,
AutoBlur en frío 0 intentos. `state.json` final ambas pasadas:
`{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`.
Multiset electron.log (a) vs (b) 0 líneas; vs V37/V37b idéntico salvo
las 4 líneas de ruta (con `LC_ALL=C sort`).

Latencias: ui-updates 154,0/551,8 ms, access/status 167,7/105,7 ms,
OPTIONS 2,5/1,8 ms. El máximo de la serie para ui-updates pasa a
551,8 ms (b) (antes 222,4 ms de v37a) — solo latencia, sin efecto;
el máximo de la serie access/status sigue 318,9 ms de v32b. 26 ERROR
lines ambas, `music warmup skipped` 1 línea ambas, 0 sentry lines.

**Incidencia de harness (lección v38):** el primer intento de la
pasada (a) falló porque `cp -a sesion-v37 sesion-v38` copió solo
`packed/resources/` (56 MB de 318 MB) y se detuvo sin error visible
— faltaban el binario `Dexter` y el resto de `packed/` (y
`packed/resources/app-update.yml`). Electron murió antes de 10 s
(`packed/Dexter: No such file or directory`). Los logs del intento
fallido se preservan en `logs/V38-passthrough-FALLIDO-cp-incompleto/`.
Se completó `packed/` con `rsync -a --no-owner --no-group` (diff de
`find` idéntico, 318 MB, asar md5 `a33e5397…`, binario Dexter md5
`272f33ab…` igual que en v37) y se re-lanzó la pasada (a) limpia.
**Lección v38: tras copiar `packed/`, verificar la lista de
ficheros con `diff` de `find` (o usar `rsync -a`) antes de lanzar
la sesión; un `cp -a` puede detenerse a mitad sin avisar.**
"""
with open(os.path.join(BASE, "silencio-189-v38.md"), "w", encoding="utf-8") as f:
    f.write(doc_silencio)

doc_k07 = r"""# K07 efímero + feed — vigesimosegunda ventana (v38)

**RECONSTRUIDO, no el backend real.** Bloque 2 de v38: feed R2 +
Clerk, vigesimosegunda ventana, 2026-12-06 21:55:29–21:55:36 UTC.
Informe en `feed-clerk-v38/informe-feed-clerk-v38.md`.

## Veredicto

**SIN CAMBIOS reales de cuerpo. 11/11 sondas sin cambios de cuerpo.**
El feed R2 sigue en **3.5.4** (no hay 3.5.5): `latest.yml` 357 B sha
`dcee3111…`, `latest-mac.yml` 864 B sha `a7fb4f23…`, manifiesto OTA
65.621 B sha `8015aa08…`, `latest-linux.yml` 404 27.150 B sha
`62c1c0b2…`, HEAD instalador 3.5.4 `Content-Length: 115048880`,
mismo ETag/LM. Clerk públicos byte-idénticos a v37: K01 JWKS 450 B
sha `5d8dd15b…` (**23ª ventana sin rotación**), K02 environment
9.510 B crudo sha `17a4a508…`, K03 bundle 5.125.12 320.433 B sha
`905c8681…`, K08 `/sign-in` 404 19 B sha `b16e1576…`, K09
`/oauth/authorize` 302 74 B sha `15591e66…`. **K07 `/v1/client`
solo cambia el id de cliente anónimo efímero + timestamps** (300 B,
sha `a12b4481…`, normalizado byte-idéntico a v37 — ver §1). El clon
v37 sirve el feed byte-idéntico al real y las 16 rutas de
comparación son byte-idénticas a v37.

## 1. K07: solo id efímero + timestamps

El cuerpo crudo de K07 cambia de sha (`cf71b1a6beb1…` en v37 →
`a12b4481e17a…` en v38) con el mismo tamaño (300 B). El diff muestra
solo dos campos:

- `response.id`: `client_3N7J7ZQ3DbmfrO7PY3SkRnhuhnC` (v37) →
  `client_3N7NQxQGeeBDGgnFD1pCbErUMIm` (v38) — id de cliente anónimo
  nuevo por petición (sin cookie de sesión, Clerk crea un cliente
  efímero en cada `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796592005181` →
  `1796594133490` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v37** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que
v25/v26/v27/v28/v29/v30/v31/v32/v33/v34/v35/v36/v37 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## 2. LM de K01/K02 (nuevas generaciones, mismo cuerpo) + `X-Clerk-Cell` DESAPARECE

- K01: LM `Sun, 06 Dec 2026 18:39:38 GMT`, PoP LAX,
  `CF-Cache-Status: HIT` — **nueva generación** (v37: 14:31:04 GMT,
  ORD). Cuerpo byte-idéntico.
- K02: LM `Sun, 06 Dec 2026 21:55:30 GMT`, PoP SJC,
  `CF-Cache-Status: EXPIRED` — **nueva generación** (v37: 20:53:57
  GMT, LAX, HIT). Cuerpo byte-idéntico.

**`X-Clerk-Cell: cell_01` DESAPARECE en v38: 0 ocurrencias en las 6
respuestas Clerk** (v37: presente en K01/K02/K07/K08/K09; K03 nunca
la tuvo). Es un cambio de cabecera aguas arriba (Clerk/Cloudflare):
los cuerpos no cambian y el clon nunca sirvió esa cabecera, así que
**sin parche**. Vigilar en v39 si vuelve o se confirma la retirada.

Redacción: NEL + set-cookie redactados en 6/6 ficheros Clerk;
líneas preservadas 34/34/23/35/26/25 (K01/K02/K07/K08/K09 pierden
1 línea cada uno por la desaparición de `X-Clerk-Cell`; K02 pierde
además la cabecera `Age:` al pasar a EXPIRED). Verificado
por `grep -c` por fichero (lección v36): solo K07 tiene una
`Authorization:` redactada real (1 línea, el JWT efímero del
cliente anónimo); K02 tiene 1 mención del nombre en
`access-control-expose-headers`; K01/K03/K08/K09 tienen 0
menciones; **0 `Authorization:` con valor en ningún fichero**
(`grep Bearer`/`eyJ`: 0). `pk_live` en K03 = 1 (el prefijo literal,
sin valor). La bajada de líneas respecto a v37 (35/36/23/36/27/26)
es justo la cabecera `X-Clerk-Cell` perdida (1 línea en K01/K02/
K07/K08/K09) más, en K02, la cabecera `Age:` (EXPIRED en v38, HIT
en v37).

Comparación con el clon v37 (puerto 18097): **16/16 rutas
byte-idénticas a la comparación v37**. `/prod/latest-linux.yml`:
clon 404 NestJS 93 B vs R2 404 propia 27.150 B (situación conocida,
sin parche). C02/C04 siguen bloqueados (aprobación expirada desde
v17/v18), no reintentados.
"""

doc_mi_uso = r"""# Segunda captura (mi-uso) — implementación en el clon v38

**RECONSTRUIDO, no el backend real.** Bloque 4 de v38 (mi-uso):
los cuerpos reales de la segunda captura mitmproxy (uso propio de
javier, cerrada y analizada 2026-12-06 22:24 CET) pasan de
`inferido` a `observado` en el clon. La captura está en
`captura-pro/mi-uso-trafico.mitm` (13.886.835 B, md5
`a51ee93f81fa4525b56a6c71f2f2bd17`). **El .mitm en bruto contiene
sesiones en vivo y navegación sin filtro: NUNCA compartir, nunca
subir, análisis solo local.** Los cuerpos servidos por el clon
proceden de las muestras redactadas
(`captura-pro/muestras-mi-uso-v38.json`, extraídas con
`captura-pro/extrae-mi-uso-v38.py`).

## 1. Qué trajo la captura (recordatorio)

- ~22:14–22:20 CET (~336 s), **1.132 flujos HTTP, 0 websockets**:
  backend 1.003 + muse.ai 46 + Brave updater 25 + Clerk 22.
  Métodos GET 646, POST 138, OPTIONS 329, PATCH 17, PUT 2. Status
  200×670, 204×327, **409×6**. Sin tráfico a widgets/OpenAI/Inworld/
  xAI (no hubo voz en esa sesión).
- Trial Pro (status `trial`, plan `pro`, 2026-12-06 → 09,
  subscription null, `free_plan` true, `can_buy_credits` false).

## 2. B198 — `POST /v1/billing/portal` → 409 `NO_BILLING_ACCOUNT`

5× idéntico, 41 B: `{"ok": false, "error": "NO_BILLING_ACCOUNT"}`.
Petición `{}` (2 B). Es el trial sin suscripción que gestionar: no
hay cuenta de facturación (Stripe) que abrir. El clon sirve el 409
siempre (nunca tiene cuenta de facturación real; un Pro de pago con
portal Stripe devolvería una URL, no implementado — sin Stripe).
Estado inferido → observado; implementación real_local (antes el
mock 200 con `portal_url: null`).

## 3. B165 — `PUT /v1/workflows/{id}` (ya en el router, persistido → real_local)

Dos muestras sobre el workflow de onboarding ("prep my stream",
`trigger_phrase` idéntico):

- **200** (1×, 1.036 B): `{"ok": true, "workflow": {...}}` con la
  revisión subida 1 → 2. Petición: objeto completo del workflow +
  `expected_revision: 1`. Respuesta: mismos campos de la petición
  (`name`, `description`, `enabled`, `steps`, `cooldown_seconds`,
  `privileged_actions_acknowledged`, `trigger_type`,
  `trigger_phrase`) + campos de servidor (`trigger_phrase_normalized`
  = frase en minúsculas, `schema_version: 1`, `revision: 2`,
  `risk_level: "medium"`, `created_at` preservado,
  `updated_at` = ahora en `+00:00`, `trigger_event: null`,
  `trigger_event_config: {}`, `trigger_last_fired_at: null`,
  `execution_device_id: null`).
- **409** (1×, 40 B): `{"ok": false, "error": "REVISION_CONFLICT"}`.
  Petición con `expected_revision: 1` cuando la revisión actual ya
  era 2 (el PUT anterior la había subido). **El backend comprueba la
  revisión optimista**: `expected_revision` distinto de la actual →
  409, sin aplicar el cambio.

Implementación: el PUT opera sobre el workflow del store (el de
B162/B164, id placeholder `51054761…`); id distinto → 404
`recurso_no_encontrado` (como B164); `expected_revision` presente
y distinto de la actual → 409 `REVISION_CONFLICT` (40 B); si no,
aplica los campos, sube `revision` +1, pone `updated_at` a ahora y
devuelve `{"ok": true, "workflow": {...}}`. B162/B164 reflejan el
override persistido (como B47 hace con las features). Sin
`expected_revision` en la petición → se aplica sin comprobar
(comportamiento no verificado, documentado).

## 4. B48 — corrección con las 2 muestras de `PATCH /v1/chat-assist/reading`

La v37 devolvía solo el objeto de la feature parcheada; **el real
devuelve el objeto COMPLETO de B47** (`{ok, available, personality,
session_id, features: [reading, replies]}`), 1.436/1.430 B. Las dos
muestras fijan además la semántica exacta:

- Muestra 1: `expected_revision: 0`, patch `{enabled: true,
  paused: false}` → reading `revision` 0 → **1** y `generation` 0
  → **1**, `status` `"unavailable"` (twitch desconectado),
  `config`/`effective` con el patch aplicado; replies intacto
  (`revision` 0, `generation` 1, `status` `"off"`).
- Muestra 2: `expected_revision: 1`, patch `{enabled: false}` →
  reading `revision` 1 → **2** y `generation` 1 → **2**, `status`
  `"off"`.

**`revision` y `generation` suben juntas en cada PATCH.** La v37 no
tocaba `generation` ni `effective`: corregido en v38 (se persiste
`generation`, B47 la aplica, `effective` = `config` tras el patch,
y B48 devuelve el objeto completo). El `updated_at` real usa
`+00:00` con microsegundos (`2026-12-06T21:17:00.574971+00:00`); el
clon emite ahora el mismo formato (antes `Z`).

**Sigue NO VERIFICADO:** `expected_revision` distinto de la actual
en B48 (¿409 `REVISION_CONFLICT` como en B165?). Las dos muestras
llevan la revisión correcta; el clon sigue ignorando el campo
(como en v37) y aplica el patch. No se inventa el 409 para B48.

## 5. Clerk (documentar, no en el router)

- `POST /v1/client/sessions/{id}/tokens` (11× 200) y `/touch`
  (9× 200): mantenimiento de sesión Clerk, dos sesiones distintas.
  Solo conteos y status; ningún cuerpo se guarda (contienen tokens).

## 6. Qué NO se copia (contenido personal de javier)

- B165: el `name` del workflow en la petición/respuesta es "prep
  my stream" (el de onboarding, público por diseño); los UUID de
  `steps[].id` son los del template (`onboarding-steam-1`,
  `onboarding-music-2`). Sin contenido personal.
- B48: `session_id`/`user_id` → UUIDs placeholder fijos (como en
  v37); `request_id` no se devuelve.
"""

doc_directo = r"""# Captura del DIRECTO — implementación en el clon v38

**RECONSTRUIDO, no el backend real.** Bloque 4 de v38 (directo):
los cuerpos reales de la captura del directo con OBS (cerrada y
analizada 2026-12-06 23:00 CET) pasan de `inferido` a `observado`
en el clon, y el router crece 305 → **306** con un endpoint nuevo.
La captura está en `captura-pro/dexter-directo.mitm` (14.592.912 B,
md5 `5e31803045f875eb0abe706846e1f71f`). **El .mitm en bruto
contiene sesiones en vivo: NUNCA compartir, nunca subir, análisis
solo local.** Los cuerpos servidos por el clon proceden de las
muestras redactadas (`captura-pro/muestras-directo.json` de la otra
vía + `captura-pro/muestras-directo-v38.json`, extraídas con
`captura-pro/extrae-directo-v38.py`).

## 1. Qué trajo la captura

- ~22:27–22:55 CET (1.765,9 s, ~29 min), **1.648 flujos HTTP, 0 sin
  respuesta, 0 websockets**: backend 1.567 + Clerk 79 + accounts 2.
  Métodos OPTIONS 743, GET 635, POST 270. **112 endpoints Dexter
  distintos (59 no-OPTIONS)**. Plataforma del directo: **Kick**
  (`kick_not_connected`, twitch desconectado).
- **Voz: 0 flujos directos a OpenAI/Inworld/xAI, 0 websockets** —
  el audio/WSS no pasa por el proxy WinINET y no es capturable por
  este método. Pero el lado backend de la voz SÍ quedó:
  `transcript-turn` 36×, `realtime/usage` 22×, `realtime-context`
  9×, `dexter-chat/lines` 3×, `client-secret` xAI 1×.

## 2. Endpoint NUEVO — B270 `POST /public/invite/{slug}/click`

2× 200, `{"ok": true}` (11 B), sin cuerpo de petición y **sin
`Authorization` ni `X-API-Key`** (endpoint público de verdad: el
clic en un enlace de invitación). La ruta NO lleva prefijo `/v1`
(`_local_path` gana la rama `/public/`). Router 305 → **306**.
Estado observado, implementación real_local, local true. El slug
observado es `DEXMEDIA` (el código de invitación público); el clon
acepta cualquier slug.

## 3. Qué se implementa en v38 (directo)

De inferido a observado + persistido a real_local (16 ids):

| ID | Endpoint | Evidencia | Respuesta del clon |
|---|---|---|---|
| B04 | GET `/v1/user/onboarding-progress` | 1× 200, 1.896 B | estados observados + respuestas neutralizadas (ver §5) |
| B104 | POST `/v1/dexter-chat/lines` | 3× 200 | `{"ok": true, "written": true}` |
| B110 | POST `/v1/realtime/usage` | 22× 200 | `{"ok": true}` (antes `{"ok": true, "registrado": true}`) |
| B112 | GET `/v1/stream-manager/prep` | 1× 200, 321 B | prep observado (`title`/`category` a null, ver §5) |
| B113 | POST `/v1/stream-manager/scan` | 1× 200 | `view` observada + `missing: []` |
| B114 | GET `/v1/stream-manager/state` | 6× 200, 1.973 B | `view` observada |
| B116 | POST `/v1/stream-manager/moment` | 1× 200 | `{"ok": true, "speak": true, "reason": null, "key": "go_live:<8 digitos>"}` |
| B117 | POST `/v1/stream-manager/moment/heard` | 1× 200 | `{"ok": true}` |
| B118 | POST `/v1/stream-manager/went-live` | 2× 200 | `{"ok": true}` |
| B119 | POST `/v1/stream-manager/setup-snapshot` | 2× 200 | `{"ok": true, "stored": true, "reason": null}` |
| B132 | GET `/v1/stream-panel/chat-stats` | 51× 200, 145 B | forma observada, `updated_at` = ahora |
| B133 | GET `/v1/stream-panel/stream-stats` | 1× 200, 169 B | forma observada, `updated_at` = ahora |
| B193 | POST `/v1/rewards/chat` | 4× 200 | objeto `chat` completo (`command_on` del request) |
| B57 | POST `/v1/stream-health/snapshot` | 68× 200 | eco del snapshot + diagnóstico (ver §4) |
| B70 | GET `/v1/orchestrator/realtime-context/dexter-context` | 2× 200, 429 B | texto verbatim (estado "nada conectado") |
| B73 | GET `/v1/orchestrator/realtime-context/stream-manager` | 7× 200, ~6,9 KB | `{"ok": true, "stream_manager": ""}` (ver §5) |

Solo cambio de implementación (ya observados): **B59**
`transcript-turn` → `{"ok": true}` (11 B; antes el eco
`reconstruido` de `_generico`) y **N05** `dexter-chat/thread` →
hilo vacío `{"ok": true, "thread": {"id": <placeholder>, "status":
"idle", "last_seq": 0}, "items": [], "run": null}` (el real
acumula los mensajes de javier; el clon sirve el hilo vacío de un
estado fresco).

B113/B114 comparten la misma `view`: clasificación
`kick_not_connected` (plataforma Kick, `twitchConnected: false`,
`platformConnected: false`, `streamPlatforms: []`, `software:
"obs_connected"`, `size: "unknown"`), `intro_open: true`, `intro`
`not_started` con 1 oferta, 6 preguntas (copia de Dexter; `guess`
a null), 1 play (`priority: 100`), `findings: []`, `plan` diario
("Connect Kick so titles, chat and thanks become possible on the
next stream."). `scanned_at` = ahora (formato `Z` en scan,
`+00:00` en state, como en las muestras).

## 4. B57 — `stream-health/snapshot` (68×, cadencia ~26 s)

Petición: `{snapshot: {captured_at, obs_connected, obs_streaming,
obs_recording, target_fps, actual_fps, target_bitrate_kbps,
actual_bitrate_kbps, output_bytes, output_skipped_frames,
output_total_frames, dropped_frames_percent, output_congestion,
bitrate_stability, current_resolution, encoder, overall_status,
issue_flags}}`. Ejemplo real: `obs_streaming: true, target_fps: 60,
actual_fps: 60, dropped_frames_percent: 0`, `overall_status:
"healthy"`, `current_resolution: "1920x1080"`, `encoder:
"obs_x264"`.

Respuesta: `{"ok": true, "stored": true, "snapshot": {...}}` con el
snapshot ecoado + diagnóstico derivado: `fps_ratio` =
actual/target, `fps_health: "good"` si ratio ≥ 0,9 (muestra 1,0),
`bitrate_health: "unknown"` (bitrates null en la muestra),
`dropped_frames_health: "good"` si 0, `overall_status: "unknown"`,
`likely_issue: "insufficient_data"`, `diagnosis_score: 0`,
`diagnosis_confidence: "low"`, `recommendation:
{action: "wait_for_more_data", summary: "I need a few more seconds
of live stream data before judging health."}`, `raw_snapshot` = eco
exacto de la petición, `created_at` = ahora, `id` uuid4,
`user_id` placeholder, `stream_id: null`. Los umbrales exactos del
diagnóstico real son NO VERIFICADOS (una sola muestra con valores
sanos); el clon replica la forma y los derivados observables.

## 5. Qué NO se copia (contenido personal de javier)

- **B04**: los `state.answers` reales llevan su nombre, plataforma
  (Kick), juego (valorant), origen (tiktok) y `name_saved: "Media"`
  → neutralizados (`name: ""`, `platforms: []`, `categories: []`,
  `found_via: ""`, `name_saved: ""`, `workflow_prep` al placeholder).
  Los estados de pasos y sus timestamps se mantienen como
  observados (misma clase que `onboarding_completed_at` de B01).
- **B112**: `title`/`category` reales (su título/categoría del
  directo) → `null`.
- **B73**: el `stream_manager` real es un contexto generado por el
  backend a partir de SUS datos (nombre, setup OBS, noticias de
  Valorant, hora de París, "mostly valorant") — no reproducible.
  El clon sirve `""` (forma preservada, contenido vacío) y lo
  documenta. **B70**, en cambio, es copia genérica de Dexter para el
  estado "nada conectado" y se sirve verbatim.
- **B113/B114**: `questions[].guess: "mostly valorant"` → `null`;
  los ids de preguntas/plays son UUIDs placeholder fijos.
- **N05**: los `items` reales son sus mensajes (voz/chat) → hilo
  vacío.
- **B116**: la `key` real (`go_live:29943210`) es efímera de su
  directo → el clon genera `go_live:<8 dígitos>` por llamada.
- **B57**: `user_id` → placeholder fijo; `id` generado por llamada.
- **B59/B104**: los `text` reales son su voz/chat → no se guardan;
  solo se devuelve el `ok`.

## 6. B90 — el ticket real tiene 22 caracteres, no 32 hex

5 muestras en total (3 en la captura Pro + 2 en el directo), todas
22 caracteres `[A-Za-z0-9_-]` (estilo nanoid), `expires_in: 60`,
respuesta 61 B. **El clon emitía 32 hex (`secrets.token_hex(16)`)
desde v7 por invención propia** — el sondeo nunca capturó un valor
de ticket real. Corregido en v38: el clon genera 22 caracteres del
alfabeto `[A-Za-z0-9_-]`. Tests actualizados (test_17, test_41,
test_66: 32 → 22).

## 7. B146 — dualidad por `Authorization` (como los 8 de v37)

El sondeo (sin sesión) veía 500 `INTERNAL_ERROR` (37 B) sistemático
4/4; el directo (con sesión Clerk, id real) devuelve 200
`{"ok": true}` (11 B). El clon aplica la puerta por presencia de
`Authorization`: sin ella → 500 preservado; con ella → 200
`{"ok": true}`. B147/B148/B149 siguen en 500 (sin evidencia nueva).
Hipótesis alternativa NO VERIFICADA: el discriminador podría ser
que el id de notificación exista (el sondeo usaba un id fabricado);
se documenta y no se implementa.

## 8. B91 stream 200 — el real tampoco envía eventos en la ventana

El único 200 SSE del directo (ticket fresco) midió **0 bytes**:
el stream real no envía eventos en una ventana en reposo, tampoco
en directo. La decisión de v37 se mantiene y queda CONFIRMADA por
evidencia: el clon conserva los eventos demo (`connected` /
`heartbeat` / `ejemplo` / `fin`) para que el SSE sea comprobable
(test_17); es una divergencia conocida y documentada, no un error.
El 401 sigue con el cuerpo real `INVALID_TICKET` (37 B).

## 9. Confirmaciones sin cambio de cuerpo

- **B196** (25×): idéntico al cuerpo trial de la captura Pro salvo
  `chat.used` 0 → 6 (uso acumulado, dinámico) — el clon sigue
  sirviendo `used: 0` (valor de trial fresco). `voice.allowed:
  true` ya estaba en el cuerpo de v37.
- **B244** templates byte-idéntico por 3ª vez (sha256 `0780982e…`).
- **B109** client-secret xAI 1×, misma forma (provider `xai`).
- **B01** `/v1/me` 108×, misma forma. **B90** `expires_in: 60`.
- **B75/B76** (`obs-status`/`obs-summary`): 21×/32× 200 con las
  mismas formas de v37 (`{"ok": true, "changed": false}` /
  `{"ok": true, "scene_changed": false}`).

## 10. Cierres negativos (3 capturas, 0 llamadas)

**AutoBlur B265–B269, screen-watch B178, ui-updates B77, C07,
access/status B89: 0 en las 3 capturas, también con OBS en
directo.** El directo NO desbloqueó AutoBlur: la vía ya no es
"falta directo", es cuenta/backend (trial sin créditos comprables,
vista del backend nula). Próxima prueba posible: Pro de pago +
horas de blur compradas (B269), decisión y gasto de javier.
`device_id`/`install_id` **sigue sin verificar** (0 cuerpos con
`device_id` en las 3 capturas). La `screen_watch_*` aparece solo
como dimensión en `realtime/usage`, nunca como llamada.
"""
with open(os.path.join(BASE, "k07-efimero-v38.md"), "w", encoding="utf-8") as f:
    f.write(doc_k07)
with open(os.path.join(BASE, "mi-uso-implementacion-v38.md"), "w", encoding="utf-8") as f:
    f.write(doc_mi_uso)
with open(os.path.join(BASE, "directo-implementacion-v38.md"), "w", encoding="utf-8") as f:
    f.write(doc_directo)

DIRECTO_BODIES_JSON = r"""{
 "B04": {
  "ok": true,
  "progress": {
   "user_id": "{{UUID_USER}}",
   "current_step": "complete",
   "begin_status": "completed",
   "welcome_status": "completed",
   "twitch_status": "skipped",
   "obs_status": "skipped",
   "behavior_status": "completed",
   "socials_status": "skipped",
   "notifications_status": "skipped",
   "ready_status": "completed",
   "discord_status": "skipped",
   "telegram_status": "skipped",
   "started_at": "2026-12-06T18:54:52.439+00:00",
   "completed_at": "2026-12-06T18:58:55.409+00:00",
   "begin_completed_at": "2026-12-06T18:55:30.391+00:00",
   "begin_skipped_at": null,
   "welcome_completed_at": "2026-12-06T18:55:30.762+00:00",
   "welcome_skipped_at": null,
   "twitch_completed_at": null,
   "twitch_skipped_at": "2026-12-06T18:55:33.729+00:00",
   "obs_completed_at": null,
   "obs_skipped_at": "2026-12-06T18:55:33.733+00:00",
   "behavior_completed_at": "2026-12-06T18:56:04.113+00:00",
   "behavior_skipped_at": null,
   "socials_completed_at": null,
   "socials_skipped_at": "2026-12-06T18:55:33.734+00:00",
   "discord_completed_at": null,
   "discord_skipped_at": "2026-12-06T18:55:33.733+00:00",
   "telegram_completed_at": null,
   "telegram_skipped_at": "2026-12-06T18:55:33.735+00:00",
   "notifications_completed_at": null,
   "notifications_skipped_at": "2026-12-06T18:58:54.749+00:00",
   "ready_completed_at": "2026-12-06T18:58:55.409+00:00",
   "ready_skipped_at": null,
   "updated_at": "2026-12-06T18:58:55.409+00:00",
   "interaction_completed_at": null,
   "interaction_skipped_at": null,
   "interaction_status": "pending",
   "state": {
    "moment": "plan",
    "answers": {
     "lang": "en",
     "name": "",
     "promote": [],
     "streams": "yes",
     "uses_obs": "no",
     "found_via": "",
     "platforms": [],
     "categories": []
    },
    "created": {
     "skipped": [
      "connect",
      "design",
      "routine"
     ],
     "voice_try": {
      "v": 1,
      "ab": "tests",
      "can": true,
      "why": null
     },
     "name_saved": "",
     "workflow_prep": "{{UUID_WORKFLOW}}",
     "routine_scene_bound": false,
     "routine_scene_fallback": false
    },
    "moment_at": "2026-12-06T18:56:28.401Z"
   }
  },
  "resume_step": "ready"
 },
 "B112": {
  "ok": true,
  "prep": {
   "twitch": "not_connected",
   "kick": "not_connected",
   "title": null,
   "category": null,
   "tags": null,
   "sameTitleStreak": 0,
   "discord": false,
   "telegram": false,
   "goingLivePost": false,
   "timers": 0,
   "dexterMod": {
    "on": false,
    "rules": 0
   },
   "recipe": [],
   "suggestion": null,
   "usual": null,
   "rules": {},
   "announcedLately": false,
   "soon": false
  }
 },
 "VIEW": {
  "classification": {
   "flow": "kick_not_connected",
   "streams": "yes",
   "platform": "kick",
   "twitchConnected": false,
   "platformConnected": false,
   "streamPlatforms": [],
   "software": "obs_connected",
   "size": "unknown",
   "flags": [
    "kick_not_connected"
   ]
  },
  "intro_open": true,
  "intro": {
   "status": "not_started",
   "offers": 1,
   "last_offer_at": "2026-12-06T19:16:40.939Z",
   "finished_at": null,
   "touched_at": "2026-12-06T19:16:40.939Z"
  },
  "answers": {},
  "goal": null,
  "questions": [
   {
    "id": "33333333-3333-4333-8333-333333333331",
    "field": "kick_why",
    "topic": "Why Kick isn't connected yet. No blame. Then say what connecting unlocks and offer to open it.",
    "guess": null
   },
   {
    "id": "33333333-3333-4333-8333-333333333332",
    "field": "goal",
    "topic": "What they want from streaming: growth, more chat engagement, consistency, money, a community, clips, getting better at the game, or just having fun.",
    "guess": null
   },
   {
    "id": "33333333-3333-4333-8333-333333333333",
    "field": "schedule",
    "topic": "When they usually stream: which days and what time.",
    "guess": null
   },
   {
    "id": "33333333-3333-4333-8333-333333333334",
    "field": "format",
    "topic": "What their streams are like: the game or content, and the style (competitive, chill, just chatting, creative, IRL).",
    "guess": null
   },
   {
    "id": "33333333-3333-4333-8333-333333333335",
    "field": "help_wanted",
    "topic": "What they'd most like Dexter to help with: setup, design, chat, growing, the tech, or running the stream.",
    "guess": null
   },
   {
    "id": "33333333-3333-4333-8333-333333333336",
    "field": "vibe",
    "topic": "What happens on their streams: lots of chat, giveaways, collabs, music, or heads-down gameplay.",
    "guess": null
   }
  ],
  "plays": [
   {
    "id": "44444444-4444-4444-8444-444444444444",
    "priority": 100,
    "noticed": "Kick isn't connected to Dexter.",
    "offer": "Say what connecting unlocks (seeing chat, thanking followers, setting the title and category) and offer to open the connection page with open_app_page."
   }
  ],
  "findings": [],
  "plan": {
   "at": "2026-12-06T20:16:57.410Z",
   "mode": "daily",
   "focus": null,
   "today": "Connect Kick so titles, chat and thanks become possible on the next stream.",
   "prep": []
  },
  "preparing": false,
  "launch_moment": null,
  "slots": [],
  "schedule": null,
  "followers": null,
  "scanned_at": null
 },
 "B70": "- Reading chat aloud: off.\n- Chat replies: off.\n- No Twitch or Kick account connected. A Twitch or Kick connection only covers that platform's own features: on both, chat, title and category, polls, giveaways, moderation, analytics. OBS (scenes, sources, audio, going live, recording) runs on this PC with its own stream settings and never needs it, even when the request mentions Twitch or Kick."
}"""

# --- P3: server.py ------------------------------------------------------
directo_path = os.path.join(BASE, "datos", "directo-bodies.json")
with open(directo_path, "w", encoding="utf-8") as f:
    f.write(DIRECTO_BODIES_JSON)
srv = os.path.join(BASE, "server.py")
backup(srv)
replace(srv, 'VERSION = "dexter-clon-backend-v37"',
        'VERSION = "dexter-clon-backend-v38"')
replace(srv, '# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio) + v28 (silencio >=189 s 4a vez consecutiva + K07 efimero + LM K01 11:48:28 ATL, sin cambio) + v29 (silencio >=189 s 5a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones, sin cambio) + v30 (silencio >=189 s 6a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones + device_id cambia a 6ef83b0d tras reinicio del servicio, sin cambio) + v31 (silencio >=189 s 7a vez consecutiva + K07 efimero + LM K01 quinta generacion distinta en cinco ventanas + device_id se mantiene en 6ef83b0d 5a pasada consecutiva + primer intento (a) con feed .../updater repetido, sin cambio) + v32 (silencio >=189 s 8a vez consecutiva + K07 efimero + LM K01 retrocede a sexta generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 6a/7a pasada consecutiva + leccion v31 aplicada sin incidencia, sin cambio) + v33 (silencio >=189 s 9a vez consecutiva + K07 efimero + LM K01 retrocede a septima generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 8a/9a pasada consecutiva + release /health fc04fdd + puerta y 404 NestJS en /widgets/health, con cambio) + v34 (silencio >=189 s 10a vez consecutiva + K07 efimero + LM K01 vuelve a la generacion de v31 + K02 nueva generacion + device_id se mantiene en 6ef83b0d 10a/11a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + redaccion Authorization: en el script de feed, sin cambio) + v35 (silencio >=189 s 11a vez consecutiva + K07 efimero + LM K01 misma generacion que v31 + K02 nueva generacion + device_id CAMBIA a 27af5841 en ambas pasadas + release /health sigue fc04fdd verificado en vivo + captura mitmproxy grabando en su PC, sin cambio) + v36 (silencio >=189 s 12a vez consecutiva + K07 efimero + LM K01 nueva generacion ATL 11:48:28 + K02 nueva generacion DFW + cabecera nueva X-Clerk-Cell cell_01 en 5 respuestas Clerk + device_id se mantiene en 27af5841 3a/4a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + .mitm Pro sigue sin llegar, sin cambio) + v37 (silencio >=189 s 13a vez consecutiva + K07 efimero + LM K01 nueva generacion ORD 14:31:04 + K02 misma LM LAX HIT + X-Clerk-Cell cell_01 se mantiene en 5 respuestas Clerk + device_id se mantiene en 27af5841 5a/6a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + .mitm Pro LLEGO (captura autenticada, ~30 endpoints a real_local con cuerpos reales), con cambio):',
        '# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio) + v28 (silencio >=189 s 4a vez consecutiva + K07 efimero + LM K01 11:48:28 ATL, sin cambio) + v29 (silencio >=189 s 5a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones, sin cambio) + v30 (silencio >=189 s 6a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones + device_id cambia a 6ef83b0d tras reinicio del servicio, sin cambio) + v31 (silencio >=189 s 7a vez consecutiva + K07 efimero + LM K01 quinta generacion distinta en cinco ventanas + device_id se mantiene en 6ef83b0d 5a pasada consecutiva + primer intento (a) con feed .../updater repetido, sin cambio) + v32 (silencio >=189 s 8a vez consecutiva + K07 efimero + LM K01 retrocede a sexta generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 6a/7a pasada consecutiva + leccion v31 aplicada sin incidencia, sin cambio) + v33 (silencio >=189 s 9a vez consecutiva + K07 efimero + LM K01 retrocede a septima generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 8a/9a pasada consecutiva + release /health fc04fdd + puerta y 404 NestJS en /widgets/health, con cambio) + v34 (silencio >=189 s 10a vez consecutiva + K07 efimero + LM K01 vuelve a la generacion de v31 + K02 nueva generacion + device_id se mantiene en 6ef83b0d 10a/11a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + redaccion Authorization: en el script de feed, sin cambio) + v35 (silencio >=189 s 11a vez consecutiva + K07 efimero + LM K01 misma generacion que v31 + K02 nueva generacion + device_id CAMBIA a 27af5841 en ambas pasadas + release /health sigue fc04fdd verificado en vivo + captura mitmproxy grabando en su PC, sin cambio) + v36 (silencio >=189 s 12a vez consecutiva + K07 efimero + LM K01 nueva generacion ATL 11:48:28 + K02 nueva generacion DFW + cabecera nueva X-Clerk-Cell cell_01 en 5 respuestas Clerk + device_id se mantiene en 27af5841 3a/4a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + .mitm Pro sigue sin llegar, sin cambio) + v37 (silencio >=189 s 13a vez consecutiva + K07 efimero + LM K01 nueva generacion ORD 14:31:04 + K02 misma LM LAX HIT + X-Clerk-Cell cell_01 se mantiene en 5 respuestas Clerk + device_id se mantiene en 27af5841 5a/6a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + .mitm Pro LLEGO (captura autenticada, ~30 endpoints a real_local con cuerpos reales), con cambio) + v38 (silencio >=189 s 14a vez consecutiva + K07 efimero + LM K01 nueva generacion LAX 18:39:38 + K02 nueva generacion SJC EXPIRED + X-Clerk-Cell cell_01 DESAPARECE de las 5 respuestas Clerk + device_id se mantiene en 27af5841 7a/8a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + .mitm del DIRECTO LLEGO (1.648 flujos, router 305->306 con B270 + 19 endpoints a real_local con cuerpos reales) + mi-uso (B198 409 + B165 revisiones), con cambio):')
replace(srv, 'CAPTURA_PRO_PATH = ROOT / "datos" / "captura-pro-bodies.json"\nCAPTURA_PRO = _load_json(CAPTURA_PRO_PATH)\nassert len(CAPTURA_PRO) == 37, \\\n    f"captura-pro-bodies.json debe tener 37, tiene {len(CAPTURA_PRO)}"',
        'CAPTURA_PRO_PATH = ROOT / "datos" / "captura-pro-bodies.json"\nCAPTURA_PRO = _load_json(CAPTURA_PRO_PATH)\nassert len(CAPTURA_PRO) == 37, \\\n    f"captura-pro-bodies.json debe tener 37, tiene {len(CAPTURA_PRO)}"\nDIRECTO_BODIES_PATH = ROOT / "datos" / "directo-bodies.json"\nDIRECTO_BODIES = _load_json(DIRECTO_BODIES_PATH)\nassert len(DIRECTO_BODIES) == 4, \\\n    f"directo-bodies.json debe tener 4, tiene {len(DIRECTO_BODIES)}"\n')
replace(srv, 'def _cp_ahora_iso() -> str:\n    return time.strftime("%Y-%m-%dT%H:%M:%S.", time.gmtime()) + \\\n        f"{int(time.time() * 1000) % 1000:03d}Z"',
        'def _cp_ahora_iso() -> str:\n    return time.strftime("%Y-%m-%dT%H:%M:%S.", time.gmtime()) + \\\n        f"{int(time.time() * 1000) % 1000:03d}Z"\n\ndef _cp_ahora_iso_off() -> str:\n    # v38 (mi-uso/directo): formato +00:00 con microsegundos, como los\n    # updated_at reales de B48/B165 (2026-12-06T21:17:00.574971+00:00).\n    now = time.time()\n    base = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(now))\n    return f"{base}.{int(now * 1000000) % 1000000:06d}+00:00"\n\n\ndef _directo_view(scanned_at: str) -> dict:\n    # v38 (directo): la view observada de B113/B114; el scan la sirve\n    # con scanned_at en Z+ms y el state en +00:00 sin fraccion.\n    view = json.loads(json.dumps(DIRECTO_BODIES["VIEW"]))\n    view["scanned_at"] = scanned_at\n    return view')
replace(srv, 'def _cp_body(eid: str):\n    # Copia profunda via JSON (sin importar copy): los cuerpos son\n    # solo JSON y los tokens se sustituyen en la copia, nunca en\n    # CAPTURA_PRO.\n    return _cp_render(json.loads(json.dumps(CAPTURA_PRO[eid])))',
        'def _cp_body(eid: str):\n    # Copia profunda via JSON (sin importar copy): los cuerpos son\n    # solo JSON y los tokens se sustituyen en la copia, nunca en\n    # CAPTURA_PRO.\n    return _cp_render(json.loads(json.dumps(CAPTURA_PRO[eid])))\n\ndef _directo_body(eid: str):\n    # Copia profunda via JSON (como _cp_body): los tokens se sustituyen\n    # en la copia, nunca en DIRECTO_BODIES.\n    return _cp_render(json.loads(json.dumps(DIRECTO_BODIES[eid])))')
replace(srv, '\nESPECIAL = {\n    "B89", "B90", "B91", "B108", "B97", "B98", "B109", "B110", "B111",\n    "B196", "B197", "B198", "B199", "B200", "B201", "B202", "B203", "B204",\n    "B205", "B206", "B207", "B208", "B263", "B77", "B244",\n    "N02", "N03", "N04", "N06", "N07", "N08", "N09", "N10",\n    "T01", "T02", "T03", "T04", "U01", "U02", "U03", "U04", "W01",\n    "B135", "B139", "B214", "B47", "B48", "B85", "B82", "B76", "B75",\n    "B175", "B174", "B190", "B125", "B49", "B226", "B74", "B122",\n    "B126", "B253", "B254", "B172", "B33", "B34", "B162", "B164",\n    "B169", "B231", "B20", "B246",\n}\n',
        '\nESPECIAL = {\n    "B89", "B90", "B91", "B108", "B97", "B98", "B109", "B110", "B111",\n    "B196", "B197", "B198", "B199", "B200", "B201", "B202", "B203", "B204",\n    "B205", "B206", "B207", "B208", "B263", "B77", "B244",\n    "N02", "N03", "N04", "N06", "N07", "N08", "N09", "N10",\n    "T01", "T02", "T03", "T04", "U01", "U02", "U03", "U04", "W01",\n    "B135", "B139", "B214", "B47", "B48", "B85", "B82", "B76", "B75",\n    "B175", "B174", "B190", "B125", "B49", "B226", "B74", "B122",\n    "B126", "B253", "B254", "B172", "B33", "B34", "B162", "B164",\n    "B169", "B231", "B20", "B246", "B165",\n    "B04", "B104", "B110", "B112", "B113", "B114", "B116", "B117",\n    "B118", "B119", "B132", "B133", "B193", "B57", "B59", "B70",\n    "B73", "N05", "B270",\n}\n')
replace(srv, 'CAPTURA_PRO_ESPECIAL = {\n    "B135", "B139", "B214", "B47", "B48", "B85", "B82", "B76", "B75",\n    "B175", "B174", "B190", "B125", "B49", "B226", "B74", "B122",\n    "B126", "B253", "B254", "B172", "B33", "B34", "B162", "B164",\n    "B169", "B231", "B20", "B246",\n}\n',
        'CAPTURA_PRO_ESPECIAL = {\n    "B135", "B139", "B214", "B47", "B48", "B85", "B82", "B76", "B75",\n    "B175", "B174", "B190", "B125", "B49", "B226", "B74", "B122",\n    "B126", "B253", "B254", "B172", "B33", "B34", "B162", "B164",\n    "B169", "B231", "B20", "B246", "B165",\n}\n\nCAPTURA_DIRECTO_ESPECIAL = {\n    "B04", "B104", "B110", "B112", "B113", "B114", "B116", "B117",\n    "B118", "B119", "B132", "B133", "B193", "B57", "B59", "B70",\n    "B73", "N05", "B270",\n}\n')
replace(srv, '    if ruta.startswith("/cdn-cgi/"):\n        return ruta\n    return "/v1" + ruta',
        '    if ruta.startswith("/cdn-cgi/"):\n        return ruta\n    if ruta.startswith("/public/"):\n        # v38 (B270, directo): endpoint publico sin prefijo /v1.\n        return ruta\n    return "/v1" + ruta')
replace(srv, '        # v37 (captura Pro): cuerpos reales autenticados.\n        if eid in CAPTURA_PRO_ESPECIAL:\n            self._captura_pro(eid, params, query)\n            return\n',
        '        # v37 (captura Pro): cuerpos reales autenticados.\n        if eid in CAPTURA_PRO_ESPECIAL:\n            self._captura_pro(eid, params, query)\n            return\n        # v38 (directo): cuerpos reales del directo con OBS.\n        if eid in CAPTURA_DIRECTO_ESPECIAL:\n            self._captura_directo(eid, params, query)\n            return\n')
replace(srv, '    def _generico(self, route, params: dict, query: dict, path: str):\n', '    def _captura_directo(self, eid: str, params: dict, query: dict):\n        # v38: cuerpos reales de la captura del directo con OBS\n        # (directo-implementacion-v38.md). Los estaticos se sirven\n        # tal cual (tokens dinamicos sustituidos); B57/B113/B114/\n        # B116/B132/B133 tienen logica propia. Sin contenido personal\n        # de javier: respuestas neutralizadas (ver el doc).\n        if eid == "B04":  # GET /v1/user/onboarding-progress (OBSERVADO)\n            self._send_json(200, _directo_body("B04"))\n            return\n        if eid == "B112":  # GET /v1/stream-manager/prep (OBSERVADO)\n            self._send_json(200, _directo_body("B112"))\n            return\n        if eid == "B113":  # POST /v1/stream-manager/scan (OBSERVADO)\n            body = {"ok": True,\n                    "view": _directo_view(_cp_ahora_iso()),\n                    "missing": []}\n            self._send_json(200, body)\n            return\n        if eid == "B114":  # GET /v1/stream-manager/state (OBSERVADO)\n            # scanned_at en +00:00 sin fraccion (como en la muestra).\n            scanned = time.strftime("%Y-%m-%dT%H:%M:%S+00:00",\n                                    time.gmtime())\n            body = {"ok": True, "view": _directo_view(scanned)}\n            self._send_json(200, body)\n            return\n        if eid == "B116":  # POST /v1/stream-manager/moment (OBSERVADO)\n            payload, _ = self._read_json()\n            kind = payload.get("kind") if isinstance(payload, dict) else None\n            if not isinstance(kind, str) or not kind:\n                kind = "go_live"\n            key = f"{kind}:{secrets.randbelow(90000000) + 10000000}"\n            self._send_json(200, {"ok": True, "speak": True,\n                                  "reason": None, "key": key})\n            return\n        if eid in ("B117", "B118"):  # moment/heard, went-live (OBSERVADO)\n            self._send_json(200, {"ok": True})\n            return\n        if eid == "B119":  # POST /v1/stream-manager/setup-snapshot (OBSERVADO)\n            self._send_json(200, {"ok": True, "stored": True,\n                                  "reason": None})\n            return\n        if eid == "B132":  # GET /v1/stream-panel/chat-stats (OBSERVADO)\n            self._send_json(200, {"ok": True, "live": False,\n                                  "platform": None, "total_messages": None,\n                                  "unique_chatters": None, "msgs_per_min": None,\n                                  "updated_at": _cp_ahora_iso()})\n            return\n        if eid == "B133":  # GET /v1/stream-panel/stream-stats (OBSERVADO)\n            self._send_json(200, {"ok": True, "live": False,\n                                  "started_at": None, "followers_gained": None,\n                                  "subs_gained": None, "gifted_subs": None,\n                                  "bits": None, "kicks": None,\n                                  "updated_at": _cp_ahora_iso()})\n            return\n        if eid == "B193":  # POST /v1/rewards/chat (OBSERVADO)\n            payload, _ = self._read_json()\n            cmd_on = payload.get("command_on") if isinstance(payload, dict) else None\n            if not isinstance(cmd_on, bool):\n                cmd_on = True\n            self._send_json(200, {"ok": True, "chat": {\n                "command_on": cmd_on, "command": "!dexter",\n                "command_conflict": False, "timer_on": False,\n                "timer_minutes": 30, "timer_text": None}})\n            return\n        if eid == "B57":  # POST /v1/stream-health/snapshot (OBSERVADO)\n            payload, _ = self._read_json()\n            snap = payload.get("snapshot") if isinstance(payload, dict) else None\n            if not isinstance(snap, dict):\n                snap = {}\n            target = snap.get("target_fps")\n            actual = snap.get("actual_fps")\n            ratio = (actual / target) if isinstance(target, (int, float)) and isinstance(actual, (int, float)) and target else None\n            dropped = snap.get("dropped_frames_percent")\n            congestion = snap.get("output_congestion")\n            captured = snap.get("captured_at")\n            if isinstance(captured, str) and captured.endswith("Z"):\n                captured_off = captured[:-1] + "+00:00"\n            elif isinstance(captured, str):\n                captured_off = captured\n            else:\n                captured_off = _cp_ahora_iso_off()\n            out = dict(snap)\n            out.pop("output_bytes", None)\n            out.pop("issue_flags", None)\n            out["id"] = str(uuid.uuid4())\n            out["user_id"] = CP_UUID_CHAT_USER\n            out["stream_id"] = None\n            out["captured_at"] = captured_off\n            # Umbrales NO VERIFICADOS (una sola muestra con valores\n            # sanos): se replica la forma y los derivados observables.\n            out["fps_health"] = "good" if (ratio is not None and ratio >= 0.9) else "poor"\n            out["bitrate_health"] = "unknown"\n            out["dropped_frames_health"] = "good" if dropped == 0 else "poor"\n            out["overall_status"] = "unknown"\n            out["likely_issue"] = "insufficient_data"\n            out["recommendation_summary"] = "I need a few more seconds of live stream data before judging health."\n            out["created_at"] = _cp_ahora_iso_off()\n            out["congestion_health"] = "good" if (isinstance(congestion, (int, float)) and congestion < 1) else "unknown"\n            out["recent_dropped_frames_percent"] = None\n            out["lifetime_dropped_frames_percent"] = dropped if isinstance(dropped, (int, float)) else None\n            out["avg_bitrate_60s"] = None\n            out["min_bitrate_60s"] = None\n            out["max_bitrate_60s"] = None\n            out["bitrate_jitter_ratio"] = None\n            out["diagnosis_score"] = 0\n            out["diagnosis_confidence"] = "low"\n            out["diagnosis_evidence"] = {\n                "encoder": snap.get("encoder"),\n                "fps_ratio": ratio,\n                "actual_fps": actual,\n                "target_fps": target,\n                "bitrate_ratio": None,\n                "avg_bitrate_60s": None,\n                "max_bitrate_60s": None,\n                "min_bitrate_60s": None,\n                "output_congestion": congestion,\n                "current_resolution": snap.get("current_resolution"),\n                "actual_bitrate_kbps": snap.get("actual_bitrate_kbps"),\n                "target_bitrate_kbps": snap.get("target_bitrate_kbps"),\n                "bitrate_jitter_ratio": None,\n                "target_bitrate_trusted": False,\n                "recent_dropped_frames_percent": None,\n                "lifetime_dropped_frames_percent": out["lifetime_dropped_frames_percent"],\n            }\n            out["recommendation"] = {\n                "action": "wait_for_more_data",\n                "summary": "I need a few more seconds of live stream data before judging health.",\n            }\n            out["raw_snapshot"] = snap\n            self._send_json(200, {"ok": True, "stored": True, "snapshot": out})\n            return\n        if eid == "B70":  # GET /v1/orchestrator/realtime-context/dexter-context (OBSERVADO)\n            self._send_json(200, {"ok": True,\n                                  "dexter_context": DIRECTO_BODIES["B70"]})\n            return\n        if eid == "B73":  # GET /v1/orchestrator/realtime-context/stream-manager (OBSERVADO)\n            # El contenido real es un contexto generado por el backend\n            # a partir de los datos del usuario (no reproducible); el\n            # clon sirve la forma con el contenido vacio.\n            self._send_json(200, {"ok": True, "stream_manager": ""})\n            return\n        if eid == "B59":  # POST /v1/orchestrator/transcript-turn (OBSERVADO)\n            self._send_json(200, {"ok": True})\n            return\n        if eid == "N05":  # GET /v1/dexter-chat/thread (OBSERVADO)\n            # El real acumula los mensajes del usuario; el clon sirve\n            # el hilo vacio de un estado fresco.\n            self._send_json(200, {"ok": True, "thread": {\n                "id": "77777777-7777-4777-8777-777777777777",\n                "status": "idle", "last_seq": 0},\n                "items": [], "run": None})\n            return\n        if eid == "B104":  # POST /v1/dexter-chat/lines (OBSERVADO)\n            self._send_json(200, {"ok": True, "written": True})\n            return\n        if eid == "B110":  # POST /v1/realtime/usage (OBSERVADO)\n            payload, _ = self._read_json()\n            db_insert("evento_telemetria",\n                      {"fuente": "B110", "payload": payload or {}})\n            self._send_json(200, {"ok": True})\n            return\n        if eid == "B270":  # POST /public/invite/{slug}/click (OBSERVADO)\n            self._send_json(200, {"ok": True})\n            return\n        self._send_json(200, _directo_body(eid))\n\n' + '    def _generico(self, route, params: dict, query: dict, path: str):\n')
replace(srv, '        if eid in S500:\n            # B146-B149: 500 INTERNAL_ERROR sistematico (37 B).\n            self._send_json(500, {"ok": False, "error": "INTERNAL_ERROR"})\n            return\n',
        '        if eid in S500:\n            # B146-B149: 500 INTERNAL_ERROR sistematico (37 B) SIN\n            # Authorization (sondeo). v38 (directo): B146 CON sesion\n            # devuelve 200 {"ok": true} (11 B); B147-B149 siguen en\n            # 500 (sin evidencia nueva). Hipotesis alternativa NO\n            # VERIFICADA: el discriminador podria ser que el id de\n            # notificacion exista (el sondeo usaba un id fabricado).\n            if eid == "B146" and self.headers.get("Authorization"):\n                self._send_json(200, {"ok": True})\n                return\n            self._send_json(500, {"ok": False, "error": "INTERNAL_ERROR"})\n            return\n')
replace(srv, '        if eid == "B90":  # POST /v1/events/ticket\n            payload, _ = self._read_json()\n            ticket = secrets.token_hex(16)\n            with DB_LOCK:\n                DB.execute("INSERT INTO tickets_sse(ticket, device_id) VALUES(?,?)",\n                           (ticket, (payload or {}).get("device_id") if isinstance(payload, dict) else None))\n                DB.commit()\n            self._send_json(200, {"ok": True, "ticket": ticket, "expires_in": 60})\n            return\n',
        '        if eid == "B90":  # POST /v1/events/ticket\n            payload, _ = self._read_json()\n            # v38 (directo): el ticket real tiene 22 caracteres\n            # [A-Za-z0-9_-] (estilo nanoid), no 32 hex.\n            ticket = "".join(secrets.choice(\n                "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-")\n                for _ in range(22))\n            with DB_LOCK:\n                DB.execute("INSERT INTO tickets_sse(ticket, device_id) VALUES(?,?)",\n                           (ticket, (payload or {}).get("device_id") if isinstance(payload, dict) else None))\n                DB.commit()\n            self._send_json(200, {"ok": True, "ticket": ticket, "expires_in": 60})\n            return\n')
replace(srv, '        if eid in ("B98", "B110"):  # usage: registro local\n            payload, _ = self._read_json()\n            db_insert("evento_telemetria",\n                      {"fuente": eid, "payload": payload or {}})\n            self._send_json(200, {"ok": True, "registrado": True})\n            return\n',
        '        if eid == "B98":  # usage: registro local (B110 es directo en v38)\n            payload, _ = self._read_json()\n            db_insert("evento_telemetria",\n                      {"fuente": eid, "payload": payload or {}})\n            self._send_json(200, {"ok": True, "registrado": True})\n            return\n')
replace(srv, '        if eid == "B198":  # portal (MOCK)\n            self._send_json(200, {"ok": True, "mock": True, "portal_url": None,\n                                  "detalle": "MOCK: sin portal de facturacion real en v1."})\n            return\n',
        '        if eid == "B198":  # portal (OBSERVADO, mi-uso: 409, 41 B)\n            # El trial sin suscripcion no tiene cuenta de facturacion;\n            # el clon nunca la tiene (sin Stripe), asi que el 409 es\n            # siempre. Un Pro de pago con portal Stripe devolveria una\n            # URL (no implementado: sin Stripe).\n            self._send_json(409, {"ok": False, "error": "NO_BILLING_ACCOUNT"})\n            return\n')
replace(srv, '        if eid == "B47":  # GET /v1/chat-assist (OBSERVADO)\n            body = _cp_body("B47")\n            for ft in body["features"]:\n                ov = recurso_get("chat_assist_feature", ft["feature"])\n                if ov:\n                    ft["config"] = ov.get("config", ft["config"])\n                    ft["revision"] = ov.get("revision", ft["revision"])\n                    ft["updated_at"] = ov.get("updated_at", ft["updated_at"])\n                    ft["status"] = ov.get("status", ft["status"])\n            self._send_json(200, body)\n            return\n',
        '        if eid == "B47":  # GET /v1/chat-assist (OBSERVADO)\n            body = _cp_body("B47")\n            for ft in body["features"]:\n                ov = recurso_get("chat_assist_feature", ft["feature"])\n                if ov:\n                    ft["config"] = ov.get("config", ft["config"])\n                    ft["revision"] = ov.get("revision", ft["revision"])\n                    ft["generation"] = ov.get("generation", ft["generation"])\n                    ft["effective"] = ov.get("config", ft["effective"])\n                    ft["updated_at"] = ov.get("updated_at", ft["updated_at"])\n                    ft["status"] = ov.get("status", ft["status"])\n            self._send_json(200, body)\n            return\n')
replace(srv, '        if eid == "B48":  # PATCH /v1/chat-assist/{id} (OBSERVADO)\n            rid = params.get("p0", "")\n            payload, _ = self._read_json()\n            body = _cp_body("B47")\n            feat = next((f for f in body["features"]\n                         if f["feature"] == rid), None)\n            if feat is None:\n                self._send_json(404, {"ok": False,\n                                      "error": "recurso_no_encontrado",\n                                      "kind": "chat_assist_feature",\n                                      "id": rid})\n                return\n            ov = recurso_get("chat_assist_feature", rid) or {}\n            if ov:\n                feat["config"] = ov.get("config", feat["config"])\n                feat["revision"] = ov.get("revision", feat["revision"])\n                feat["updated_at"] = ov.get("updated_at",\n                                            feat["updated_at"])\n                feat["status"] = ov.get("status", feat["status"])\n            if isinstance(payload, dict):\n                patch = payload.get("patch")\n                if isinstance(patch, dict) and patch:\n                    cfg = dict(feat["config"])\n                    cfg.update(patch)\n                    feat["config"] = cfg\n                    feat["revision"] = feat["revision"] + 1\n                    feat["updated_at"] = _cp_ahora_iso()\n                    # Twitch siempre desconectado en lo observado\n                    # (B07): enabled=true -> "unavailable", no "on".\n                    feat["status"] = ("unavailable" if cfg.get("enabled")\n                                      else "off")\n                    recurso_put("chat_assist_feature", rid, {\n                        "feature": rid, "config": cfg,\n                        "revision": feat["revision"],\n                        "updated_at": feat["updated_at"],\n                        "status": feat["status"]})\n            self._send_json(200, feat)\n            return\n',
        '        if eid == "B48":  # PATCH /v1/chat-assist/{id} (OBSERVADO)\n            rid = params.get("p0", "")\n            payload, _ = self._read_json()\n            body = _cp_body("B47")\n            feat = next((f for f in body["features"]\n                         if f["feature"] == rid), None)\n            if feat is None:\n                self._send_json(404, {"ok": False,\n                                      "error": "recurso_no_encontrado",\n                                      "kind": "chat_assist_feature",\n                                      "id": rid})\n                return\n            ov = recurso_get("chat_assist_feature", rid) or {}\n            if ov:\n                feat["config"] = ov.get("config", feat["config"])\n                feat["revision"] = ov.get("revision", feat["revision"])\n                feat["generation"] = ov.get("generation", feat["generation"])\n                feat["effective"] = ov.get("config", feat["effective"])\n                feat["updated_at"] = ov.get("updated_at",\n                                            feat["updated_at"])\n                feat["status"] = ov.get("status", feat["status"])\n            if isinstance(payload, dict):\n                patch = payload.get("patch")\n                if isinstance(patch, dict) and patch:\n                    cfg = dict(feat["config"])\n                    cfg.update(patch)\n                    feat["config"] = cfg\n                    # v38 (mi-uso): revision Y generation suben juntas.\n                    feat["revision"] = feat["revision"] + 1\n                    feat["generation"] = feat["generation"] + 1\n                    feat["effective"] = cfg\n                    feat["updated_at"] = _cp_ahora_iso_off()\n                    # Twitch siempre desconectado en lo observado\n                    # (B07): enabled=true -> "unavailable", no "on".\n                    feat["status"] = ("unavailable" if cfg.get("enabled")\n                                      else "off")\n                    recurso_put("chat_assist_feature", rid, {\n                        "feature": rid, "config": cfg,\n                        "revision": feat["revision"],\n                        "generation": feat["generation"],\n                        "updated_at": feat["updated_at"],\n                        "status": feat["status"]})\n            # v38 (mi-uso): el real devuelve el objeto COMPLETO de B47,\n            # no solo la feature parcheada.\n            self._send_json(200, body)\n            return\n')
replace(srv, '        if eid == "B162":  # GET /v1/workflows (OBSERVADO)\n            self._send_json(200, _cp_body("B162"))\n            return\n        if eid == "B164":  # GET /v1/workflows/{id} (OBSERVADO)\n            rid = params.get("p0", "")\n            if rid == CP_UUID_WORKFLOW:\n                self._send_json(200, _cp_body("B164"))\n            else:\n                self._send_json(404, {"ok": False,\n                                      "error": "recurso_no_encontrado",\n                                      "kind": "workflows",\n                                      "id": rid})\n            return\n',
        '        if eid == "B162":  # GET /v1/workflows (OBSERVADO)\n            body = _cp_body("B162")\n            ov = recurso_get("workflows", CP_UUID_WORKFLOW)\n            if ov:\n                body["workflows"] = [ov]\n            self._send_json(200, body)\n            return\n        if eid == "B164":  # GET /v1/workflows/{id} (OBSERVADO)\n            rid = params.get("p0", "")\n            if rid == CP_UUID_WORKFLOW:\n                ov = recurso_get("workflows", CP_UUID_WORKFLOW)\n                self._send_json(200, ov if ov else _cp_body("B164"))\n            else:\n                self._send_json(404, {"ok": False,\n                                      "error": "recurso_no_encontrado",\n                                      "kind": "workflows",\n                                      "id": rid})\n            return\n        if eid == "B165":  # PUT /v1/workflows/{id} (OBSERVADO, mi-uso)\n            rid = params.get("p0", "")\n            payload, _ = self._read_json()\n            if rid != CP_UUID_WORKFLOW:\n                self._send_json(404, {"ok": False,\n                                      "error": "recurso_no_encontrado",\n                                      "kind": "workflows",\n                                      "id": rid})\n                return\n            ov = recurso_get("workflows", CP_UUID_WORKFLOW)\n            current = ov if ov else _cp_body("B164")\n            if isinstance(payload, dict) and "expected_revision" in payload:\n                exp = payload.get("expected_revision")\n                if isinstance(exp, int) and exp != current.get("revision"):\n                    # OBSERVADO (mi-uso): revision optimista, 409 40 B.\n                    self._send_json(409, {"ok": False,\n                                          "error": "REVISION_CONFLICT"})\n                    return\n            wf = dict(current)\n            if isinstance(payload, dict):\n                for campo in ("name", "description", "enabled", "steps",\n                              "cooldown_seconds",\n                              "privileged_actions_acknowledged",\n                              "trigger_type", "trigger_phrase"):\n                    if campo in payload:\n                        wf[campo] = payload[campo]\n                trig = wf.get("trigger_phrase")\n                if isinstance(trig, str):\n                    wf["trigger_phrase_normalized"] = trig.lower()\n            wf["revision"] = current.get("revision", 1) + 1\n            wf["updated_at"] = _cp_ahora_iso_off()\n            recurso_put("workflows", CP_UUID_WORKFLOW, wf)\n            self._send_json(200, {"ok": True, "workflow": wf})\n            return\n')
replace(srv, 'assert len(ENDPOINTS) == 305',
        'assert len(ENDPOINTS) == 306')
replace(srv, 'assert len(ROUTES) == 305',
        'assert len(ROUTES) == 306')
replace(srv, '= 305 endpoints en endpoints.json. Entidades',
        '= 306 endpoints en endpoints.json. Entidades')
replace(srv, 'Ruta fuera del contrato v8 + OTA + AutoBlur (305 endpoints).',
        'Ruta fuera del contrato v8 + OTA + AutoBlur (306 endpoints).')

# --- P4: tests ----------------------------------------------------------
tst = os.path.join(BASE, "tests", "test_server.py")
backup(tst)
replace(tst, 'self.assertIn("dexter-clon-backend-v37", hdrs["X-Dexter-Clon"])',
        'self.assertIn("dexter-clon-backend-v38", hdrs["X-Dexter-Clon"])', count=17)
replace(tst, '# La cabecera del clon ya dice v37.',
        '# La cabecera del clon ya dice v38.', count=17)
# El literal "28 tests" de realtime/README-realtime.md sigue en 28
# (test_67/test_68 son tests de servidor, no realtime); no se toca.
replace(tst, '    def test_13_router_305(self):\n        status, _, obj, _ = self.jreq("GET", "/__clon/router")\n        self.assertEqual(status, 200)\n        self.assertEqual(obj["total"], 305)\n        self.assertEqual(len(obj["endpoints"]), 305)\n        ids = {e["id"] for e in obj["endpoints"]}\n        self.assertEqual(ids, {e["id"] for e in SPEC_EPS})\n        locales = [e for e in obj["endpoints"] if e["local_path"]]\n        self.assertEqual(len(locales), 282)\n        sin_local = [e for e in obj["endpoints"] if not e["local_path"]]\n        self.assertEqual(len(sin_local), 23)\n        impl = ESTADO["resumen"]["por_implementacion"]\n        self.assertEqual(impl, {"persistido": 179, "real_local": 101,\n                                "501_sin_clave": 2, "no_http": 4, "externo_501": 14,\n                                "sin_implementar": 5})',
        '    def test_13_router_306(self):\n        status, _, obj, _ = self.jreq("GET", "/__clon/router")\n        self.assertEqual(status, 200)\n        self.assertEqual(obj["total"], 306)\n        self.assertEqual(len(obj["endpoints"]), 306)\n        ids = {e["id"] for e in obj["endpoints"]}\n        self.assertEqual(ids, {e["id"] for e in SPEC_EPS})\n        locales = [e for e in obj["endpoints"] if e["local_path"]]\n        self.assertEqual(len(locales), 283)\n        sin_local = [e for e in obj["endpoints"] if not e["local_path"]]\n        self.assertEqual(len(sin_local), 23)\n        impl = ESTADO["resumen"]["por_implementacion"]\n        self.assertEqual(impl, {"persistido": 160, "real_local": 121,\n                                "501_sin_clave": 2, "no_http": 4, "externo_501": 14,\n                                "sin_implementar": 5})')
# test_49..test_65 afirman el total del router de su version
# (305 desde v20); en v38 el router es 306 (B270 nuevo).
replace(tst, 'self.assertEqual(obj["total"], 305)',
        'self.assertEqual(obj["total"], 306)', count=17)
replace(tst, 'elif status not in (200, 201, 400, 404, 500, 501, 502):',
        'elif status not in (200, 201, 400, 404, 409, 500, 501, 502):')
replace(tst, 'Un request por cada endpoint local (282): ninguno debe caer',
        'Un request por cada endpoint local (283): ninguno debe caer')
replace(tst, '# Conteo verificado por el test: 282 locales - 1 SSE = 281 requests.',
        '# Conteo verificado por el test: 283 locales - 1 SSE = 282 requests.')
replace(tst, 'self.assertEqual(sum(1 for e in SPEC_EPS if by_id[e["id"]]["local_path"]) - 1, 281)',
        'self.assertEqual(sum(1 for e in SPEC_EPS if by_id[e["id"]]["local_path"]) - 1, 282)')
replace(tst, '        self.assertEqual(len(ticket), 32)\n',
        '        self.assertEqual(len(ticket), 22)\n')
replace(tst, '        status, _, obj2, raw2 = self.jreq("GET", "/v1/events?ticket=" + "0" * 32)\n',
        '        status, _, obj2, raw2 = self.jreq("GET", "/v1/events?ticket=" + "0" * 22)\n')
replace(tst, '        status, _, obj, _ = self.jreq("POST", "/v1/billing/checkout", {"plan": "max"})\n        self.assertEqual(status, 200)\n        self.assertTrue(obj["mock"])\n',
        '        status, _, obj, _ = self.jreq("POST", "/v1/billing/checkout", {"plan": "max"})\n        self.assertEqual(status, 200)\n        self.assertTrue(obj["mock"])\n        # v38 (mi-uso): B198 portal es 409 NO_BILLING_ACCOUNT (41 B)\n        # para el trial sin suscripcion (5x identico en la captura).\n        status, _, obj, raw = self.jreq("POST", "/v1/billing/portal", {})\n        self.assertEqual(status, 409)\n        self.assertEqual(len(raw), 41)\n        self.assertEqual(obj, {"ok": False, "error": "NO_BILLING_ACCOUNT"})\n')
replace(tst, 'self.assertRegex(obj["ticket"], r"^[0-9a-f]{32}$")',
        'self.assertRegex(obj["ticket"], r"^[A-Za-z0-9_-]{22}$")')
replace(tst, '        # B48: PATCH con el cuerpo real de mi-uso (id="reading").\n        status, _, obj, _ = self.jreq(\n            "PATCH", "/v1/chat-assist/reading",\n            {"expected_revision": 0,\n             "patch": {"enabled": True, "paused": False},\n             "scope": "persistent", "request_id": "test-v37"})\n        self.assertEqual(status, 200)\n        self.assertEqual(obj["feature"], "reading")\n        self.assertEqual(obj["revision"], 1)\n        self.assertEqual(obj["status"], "unavailable")\n        self.assertTrue(obj["config"]["enabled"])\n        # B47 refleja el override persistido.\n        status, _, obj, _ = self.jreq("GET", "/v1/chat-assist", headers=auth)\n        reading = [f for f in obj["features"] if f["feature"] == "reading"][0]\n        self.assertEqual(reading["revision"], 1)\n        self.assertEqual(reading["status"], "unavailable")\n        # PATCH vacio: devuelve el objeto actual 200.\n        status, _, obj, _ = self.jreq("PATCH", "/v1/chat-assist/reading", {})\n        self.assertEqual(status, 200)\n        self.assertEqual(obj["revision"], 1)\n',
        '        # B48: PATCH con el cuerpo real de mi-uso (id="reading").\n        # v38: el real devuelve el objeto COMPLETO de B47 y la\n        # revision Y la generation suben juntas (1/1).\n        status, _, obj, _ = self.jreq(\n            "PATCH", "/v1/chat-assist/reading",\n            {"expected_revision": 0,\n             "patch": {"enabled": True, "paused": False},\n             "scope": "persistent", "request_id": "test-v37"})\n        self.assertEqual(status, 200)\n        self.assertTrue(obj["ok"])\n        reading = [f for f in obj["features"] if f["feature"] == "reading"][0]\n        self.assertEqual(reading["revision"], 1)\n        self.assertEqual(reading["generation"], 1)\n        self.assertEqual(reading["status"], "unavailable")\n        self.assertTrue(reading["config"]["enabled"])\n        self.assertTrue(reading["effective"]["enabled"])\n        replies = [f for f in obj["features"] if f["feature"] == "replies"][0]\n        self.assertEqual(replies["revision"], 0)\n        self.assertEqual(replies["generation"], 1)\n        self.assertEqual(replies["status"], "off")\n        # B47 refleja el override persistido.\n        status, _, obj, _ = self.jreq("GET", "/v1/chat-assist", headers=auth)\n        reading = [f for f in obj["features"] if f["feature"] == "reading"][0]\n        self.assertEqual(reading["revision"], 1)\n        self.assertEqual(reading["generation"], 1)\n        self.assertEqual(reading["status"], "unavailable")\n        # PATCH vacio: devuelve el objeto actual 200.\n        status, _, obj, _ = self.jreq("PATCH", "/v1/chat-assist/reading", {})\n        self.assertEqual(status, 200)\n        reading = [f for f in obj["features"] if f["feature"] == "reading"][0]\n        self.assertEqual(reading["revision"], 1)\n        self.assertEqual(reading["generation"], 1)\n')
replace(tst, 'self.assertEqual(len(obj["ticket"]), 32)',
        'self.assertEqual(len(obj["ticket"]), 22)')
run = os.path.join(BASE, "tests", "run_tests.py")
backup(run)
replace(run, '"- 281/281 requests a endpoints locales (282 locales - 1 SSE, probado en test_17): "',
        '"- 282/282 requests a endpoints locales (283 locales - 1 SSE, probado en test_17): "')
replace(run, '"- 305/305 endpoints presentes en el router (`/__clon/router`, test_13).",',
        '"- 306/306 endpoints presentes en el router (`/__clon/router`, test_13).",')

test_67 = r'''
    def test_67_silencio_189_dur195_v38_y_k07_y_x_clerk_cell_y_release_y_directo(self):
        # v38 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por decimocuarta vez consecutiva (v25, v26, v27,
        # v28, v29, v30, v31, v32, v33, v34, v35, v36, v37, v38):
        # (a) [203,922, 204,922] s y (b) [204,310, 205,310] s por
        # fin.txt - ultimo POST; gap 18,741/18,054 s (en rango, sin
        # aviso; el minimo sigue 17,539 s de v24a); el device_id /
        # install_id se MANTIENE en 27af5841... (7a/8a pasada
        # consecutiva con el nuevo valor establecido en v35; causa
        # del cambio sigue NO VERIFICADA). Y K07 /v1/client solo
        # cambia el id de cliente anonimo efimero + timestamps
        # (normalizado byte-identico a v37); JWKS sin rotacion 23a
        # ventana; LM de K01 18:39:38 GMT (LAX, nueva generacion),
        # K02 21:55:30 GMT (SJC, EXPIRED, nueva generacion);
        # NOVEDAD: X-Clerk-Cell: cell_01 DESAPARECE de las 5
        # respuestas Clerk; redaccion Authorization: aplicada por 5a
        # vez. Y el release de /health sigue fc04fdd (verificado en
        # vivo v38, sin redespliegue). Y el directo LLEGO (1.648
        # flujos): B270 nuevo + 19 endpoints a real_local; la
        # segunda captura (mi-uso) trae B198 409 y B165 revisiones.
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v38.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "203,922", "204,310", "18,741", "18,054", "27af5841"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v38.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("a12b4481", "byte-id", "23", "18:39:38", "21:55:30", "X-Clerk-Cell", "DESAPARECE"):
            self.assertIn(frag, doc_k07, frag)
        with open(os.path.join(base, "mi-uso-implementacion-v38.md"), encoding="utf-8") as f:
            doc_mi = f.read()
        for frag in ("NO_BILLING_ACCOUNT", "REVISION_CONFLICT", "generation"):
            self.assertIn(frag, doc_mi, frag)
        with open(os.path.join(base, "directo-implementacion-v38.md"), encoding="utf-8") as f:
            doc_dir = f.read()
        for frag in ("1.648", "B270", "22 caracteres", "AutoBlur"):
            self.assertIn(frag, doc_dir, frag)
        # Y el router esta en 306: B270 real_local, B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 306)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B270"]["implementacion"], "real_local")
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        self.assertEqual(rb["B198"]["implementacion"], "real_local")
        self.assertEqual(rb["B165"]["implementacion"], "real_local")
        # La cabecera del clon ya dice v38.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v38", hdrs["X-Dexter-Clon"])


if __name__ == "__main__":

'''
test_68 = r'''
    def test_68_directo_y_mi_uso_cuerpos_reales(self):
        # v38 (directo + mi-uso): B198 409, B165 PUT con revision
        # optimista, B48 objeto completo + generation, B146 puerta
        # por Authorization, B90 ticket 22 chars, B110/B59/B104/N05/
        # B70/B73/B132/B133/B112/B270/B57 con cuerpos reales.
        # B198: 409 41 B siempre.
        status, _, obj, raw = self.jreq("POST", "/v1/billing/portal", {})
        self.assertEqual(status, 409)
        self.assertEqual(len(raw), 41)
        self.assertEqual(obj, {"ok": False, "error": "NO_BILLING_ACCOUNT"})
        # B165: leer la revision actual, PUT con expected_revision
        # correcto -> 200 revision+1; PUT con revision vieja -> 409.
        status, _, wf, _ = self.jreq(
            "GET", "/v1/workflows/51054761-dab2-4a94-86f9-147224730a60")
        self.assertEqual(status, 200)
        rev = wf["revision"]
        status, _, obj, _ = self.jreq(
            "PUT", "/v1/workflows/51054761-dab2-4a94-86f9-147224730a60",
            {"name": "prep my stream", "description": wf["description"],
             "enabled": True, "steps": wf["steps"], "cooldown_seconds": 60,
             "privileged_actions_acknowledged": False,
             "expected_revision": rev, "trigger_type": "voice_phrase",
             "trigger_phrase": "prep my stream"})
        self.assertEqual(status, 200)
        self.assertEqual(obj["workflow"]["revision"], rev + 1)
        self.assertTrue(obj["workflow"]["enabled"])
        self.assertEqual(obj["workflow"]["trigger_phrase_normalized"],
                         "prep my stream")
        self.assertEqual(obj["workflow"]["created_at"], wf["created_at"])
        # B162/B164 reflejan el override.
        status, _, obj, _ = self.jreq("GET", "/v1/workflows")
        self.assertEqual(obj["workflows"][0]["revision"], rev + 1)
        self.assertTrue(obj["workflows"][0]["enabled"])
        status, _, obj, _ = self.jreq(
            "GET", "/v1/workflows/51054761-dab2-4a94-86f9-147224730a60")
        self.assertEqual(obj["revision"], rev + 1)
        # PUT con revision vieja -> 409 REVISION_CONFLICT 40 B.
        status, _, obj, raw = self.jreq(
            "PUT", "/v1/workflows/51054761-dab2-4a94-86f9-147224730a60",
            {"name": "prep my stream", "expected_revision": rev})
        self.assertEqual(status, 409)
        self.assertEqual(len(raw), 40)
        self.assertEqual(obj, {"ok": False, "error": "REVISION_CONFLICT"})
        # PUT a id desconocido -> 404.
        status, _, obj, _ = self.jreq(
            "PUT", "/v1/workflows/11111111-1111-4111-8111-111111111111",
            {"name": "x", "expected_revision": 1})
        self.assertEqual(status, 404)
        self.assertEqual(obj["error"], "recurso_no_encontrado")
        # B48: leer revision/generation actuales y parchear con
        # expected_revision actual -> revision+1, generation+1, off.
        status, _, obj, _ = self.jreq("GET", "/v1/chat-assist")
        reading = [f for f in obj["features"] if f["feature"] == "reading"][0]
        rev48 = reading["revision"]
        gen48 = reading["generation"]
        status, _, obj, _ = self.jreq(
            "PATCH", "/v1/chat-assist/reading",
            {"expected_revision": rev48, "patch": {"enabled": False},
             "scope": "persistent", "request_id": "test-v38"})
        self.assertEqual(status, 200)
        reading = [f for f in obj["features"] if f["feature"] == "reading"][0]
        self.assertEqual(reading["revision"], rev48 + 1)
        self.assertEqual(reading["generation"], gen48 + 1)
        self.assertEqual(reading["status"], "off")
        self.assertFalse(reading["config"]["enabled"])
        self.assertFalse(reading["effective"]["enabled"])
        # B146: sin Authorization -> 500; con ella -> 200 {"ok": true}.
        status, _, obj, raw = self.jreq(
            "POST", "/v1/notifications/11111111-1111-4111-8111-111111111111/read", {})
        self.assertEqual(status, 500)
        self.assertEqual(len(raw), 37)
        self.assertEqual(obj, {"ok": False, "error": "INTERNAL_ERROR"})
        auth = {"Authorization": "Bearer test-clon-v38"}
        status, _, obj, _ = self.jreq(
            "POST", "/v1/notifications/11111111-1111-4111-8111-111111111111/read", {},
            headers=auth)
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": True})
        # B147 sigue en 500 incluso con Authorization.
        status, _, obj, _ = self.jreq(
            "POST", "/v1/notifications/read-all", {},
            headers=auth)
        self.assertEqual(status, 500)
        # B90: ticket de 22 caracteres [A-Za-z0-9_-].
        status, _, obj, _ = self.jreq(
            "POST", "/v1/events/ticket", {"device_id": "f" * 32})
        self.assertEqual(status, 200)
        self.assertEqual(len(obj["ticket"]), 22)
        self.assertRegex(obj["ticket"], r"^[A-Za-z0-9_-]{22}$")
        self.assertEqual(obj["expires_in"], 60)
        # B110/B59/B104: {"ok": true} (B110 sin "registrado").
        status, _, obj, _ = self.jreq(
            "POST", "/v1/realtime/usage", {"model": "grok-voice-latest"})
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": True})
        status, _, obj, _ = self.jreq(
            "POST", "/v1/orchestrator/transcript-turn",
            {"role": "user", "text": "hola", "turn_id": "voice:x:user", "kind": "user"})
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": True})
        status, _, obj, _ = self.jreq(
            "POST", "/v1/dexter-chat/lines",
            {"source": "said", "text": "hola", "key": "said:1"})
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": True, "written": True})
        # N05: hilo vacio.
        status, _, obj, _ = self.jreq("GET", "/v1/dexter-chat/thread")
        self.assertEqual(status, 200)
        self.assertEqual(obj["thread"]["status"], "idle")
        self.assertEqual(obj["thread"]["last_seq"], 0)
        self.assertEqual(obj["items"], [])
        self.assertIsNone(obj["run"])
        # B70: texto verbatim del estado "nada conectado".
        status, _, obj, _ = self.jreq(
            "GET", "/v1/orchestrator/realtime-context/dexter-context")
        self.assertEqual(status, 200)
        self.assertIn("Reading chat aloud: off.", obj["dexter_context"])
        self.assertIn("No Twitch or Kick account connected.", obj["dexter_context"])
        # B73: forma con contenido vacio.
        status, _, obj, _ = self.jreq(
            "GET", "/v1/orchestrator/realtime-context/stream-manager")
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": True, "stream_manager": ""})
        # B132/B133: live false, todo null, updated_at ahora.
        status, _, obj, _ = self.jreq("GET", "/v1/stream-panel/chat-stats")
        self.assertEqual(status, 200)
        self.assertFalse(obj["live"])
        self.assertIsNone(obj["total_messages"])
        self.assertIn("T", obj["updated_at"])
        status, _, obj, _ = self.jreq("GET", "/v1/stream-panel/stream-stats")
        self.assertEqual(status, 200)
        self.assertFalse(obj["live"])
        self.assertIsNone(obj["started_at"])
        self.assertIn("T", obj["updated_at"])
        # B112: prep con title/category a null.
        status, _, obj, _ = self.jreq("GET", "/v1/stream-manager/prep")
        self.assertEqual(status, 200)
        self.assertEqual(obj["prep"]["kick"], "not_connected")
        self.assertIsNone(obj["prep"]["title"])
        self.assertIsNone(obj["prep"]["category"])
        # B270: POST /public/invite/{slug}/click -> 200 {"ok": true}.
        status, _, obj, _ = self.jreq("POST", "/public/invite/DEXMEDIA/click")
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": True})
        # B57: eco del snapshot + diagnostico.
        status, _, obj, _ = self.jreq(
            "POST", "/v1/stream-health/snapshot",
            {"snapshot": {"captured_at": "2026-12-06T21:29:56.971Z",
                          "obs_connected": True, "obs_streaming": True,
                          "obs_recording": False, "target_fps": 60,
                          "actual_fps": 60, "target_bitrate_kbps": None,
                          "actual_bitrate_kbps": None, "output_bytes": 91,
                          "output_skipped_frames": 0, "output_total_frames": 5,
                          "dropped_frames_percent": 0, "output_congestion": 0.048,
                          "bitrate_stability": "unknown",
                          "current_resolution": "1920x1080",
                          "encoder": "obs_x264", "overall_status": "healthy",
                          "issue_flags": []}})
        self.assertEqual(status, 200)
        self.assertTrue(obj["stored"])
        snap = obj["snapshot"]
        self.assertEqual(snap["fps_health"], "good")
        self.assertEqual(snap["dropped_frames_health"], "good")
        self.assertEqual(snap["overall_status"], "unknown")
        self.assertEqual(snap["likely_issue"], "insufficient_data")
        self.assertEqual(snap["recommendation"]["action"], "wait_for_more_data")
        self.assertEqual(snap["diagnosis_score"], 0)
        self.assertEqual(snap["diagnosis_confidence"], "low")
        self.assertEqual(snap["diagnosis_evidence"]["fps_ratio"], 1)
        self.assertEqual(snap["raw_snapshot"]["output_bytes"], 91)
        self.assertNotIn("output_bytes", snap)
        # B04/B113/B114: formas observadas.
        status, _, obj, _ = self.jreq("GET", "/v1/user/onboarding-progress")
        self.assertEqual(status, 200)
        self.assertEqual(obj["progress"]["current_step"], "complete")
        self.assertEqual(obj["progress"]["state"]["answers"]["name"], "")
        self.assertEqual(obj["progress"]["state"]["answers"]["platforms"], [])
        status, _, obj, _ = self.jreq("POST", "/v1/stream-manager/scan", {"tz": "Europe/Paris"})
        self.assertEqual(status, 200)
        self.assertEqual(obj["view"]["classification"]["flow"], "kick_not_connected")
        self.assertEqual(obj["missing"], [])
        self.assertEqual(len(obj["view"]["questions"]), 6)
        self.assertIsNone(obj["view"]["questions"][3]["guess"])
        status, _, obj, _ = self.jreq("GET", "/v1/stream-manager/state")
        self.assertEqual(status, 200)
        self.assertEqual(obj["view"]["classification"]["platform"], "kick")
        self.assertEqual(obj["view"]["plan"]["mode"], "daily")
        # B116: key go_live:<8 digitos>; B117/B118/B119: {"ok": true}.
        status, _, obj, _ = self.jreq(
            "POST", "/v1/stream-manager/moment",
            {"kind": "go_live", "started_at": "2026-12-06T21:29:56.342Z",
             "title": None, "category": None, "dial": "calm", "live_now": True})
        self.assertEqual(status, 200)
        self.assertTrue(obj["speak"])
        self.assertRegex(obj["key"], r"^go_live:\d{8}$")
        status, _, obj, _ = self.jreq(
            "POST", "/v1/stream-manager/moment/heard", {"key": obj["key"]})
        self.assertEqual(obj, {"ok": True})
        status, _, obj, _ = self.jreq(
            "POST", "/v1/stream-manager/went-live",
            {"live": True, "started_at": "2026-12-06T21:29:56.342Z"})
        self.assertEqual(obj, {"ok": True})
        status, _, obj, _ = self.jreq(
            "POST", "/v1/stream-manager/setup-snapshot",
            {"stream_started_at": "2026-12-06T21:29:56.342Z", "kind": "start", "setup": {}})
        self.assertEqual(obj, {"ok": True, "stored": True, "reason": None})
        # B193: eco de command_on.
        status, _, obj, _ = self.jreq("POST", "/v1/rewards/chat", {"command_on": False})
        self.assertEqual(obj["chat"]["command_on"], False)
        self.assertEqual(obj["chat"]["command"], "!dexter")


if __name__ == "__main__":

'''
replace(tst, '\n\nif __name__ == "__main__":', test_67, count=1)
replace(tst, '\n\nif __name__ == "__main__":', test_68, count=1)

# --- P5: README ---------------------------------------------------------
rdm = os.path.join(BASE, "README.md")
backup(rdm)
replace(rdm, "# Clon del backend de Dexter Copilot — v37",
        "# Clon del backend de Dexter Copilot — v38")
replace(rdm, "Tests 118/118, router 305/305.",
        "Tests 118/118, router 305/305. **v38 establece el silencio ≥189 s en ambas pasadas con DUR=195 por decimocuarta vez consecutiva; release `/health` sigue `fc04fdd` (verificado en vivo 2026-12-06 21:50:20 UTC: uptime 28477 s, 72 B; sin redespliegue desde v37) y `/widgets/health` sigue en puerta + 404 NestJS 86 B (sin cambio)** — con cambio de comportamiento: la captura mitmproxy del DIRECTO LLEGO (cerrada 23:00 CET, 1.648 flujos, ~29 min, plataforma Kick) y el router crece 305 -> 306 con B270 (POST /public/invite/{slug}/click, publico, 2x 200 `{ok:true}`) + 19 endpoints pasan de `inferido`/`persistido` a `observado`/`real_local` con cuerpos reales (B04/B104/B110/B112/B113/B114/B116/B117/B118/B119/B132/B133/B193/B57/B59/B70/B73/N05/B165; B198 409 `NO_BILLING_ACCOUNT` para el trial sin suscripcion; B165 PUT con revision optimista 409 `REVISION_CONFLICT`; B48 devuelve el objeto completo con revision y generation subiendo juntas; B146 con puerta por `Authorization`; B57 eco del snapshot + diagnostico): (a) [203,922, 204,922] s y (b) [204,310, 205,310] s desde el último POST; gap 18,741/18,054 s (en rango, sin aviso; mínimo sigue 17,539 s de v24a); el `device_id`/`install_id` se MANTIENE en `27af5841…` (7ª/8ª pasada consecutiva con el nuevo valor; causa del cambio de v35 NO VERIFICADA); lección v38: el `cp -a` de `packed/` puede detenerse a mitad sin avisar — verificar con `diff` de `find` o `rsync -a` antes de lanzar la sesión; sin outlier nuevo de latencia salvo ui-updates (b) 551,8 ms (nuevo máximo de la serie, sin efecto); propuesta: mantener DUR=195 en v39. Feed + Clerk 22ª ventana sin cambios reales de cuerpo (3.5.4 sigue, JWKS sin rotación, 23ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v37); LM de K01 18:39:38 GMT (LAX, nueva generación), K02 21:55:30 GMT (SJC, EXPIRED, nueva generación); NOVEDAD: la cabecera `X-Clerk-Cell: cell_01` DESAPARECE de las 5 respuestas Clerk (cuerpos sin cambio, sin parche); redacción `Authorization:` aplicada por 5ª vez (K07, 1 línea; 0 `Authorization:` con valor en ningún fichero). Corrección: el ticket SSE real tiene 22 caracteres `[A-Za-z0-9_-]` (5 muestras, 3 en la captura Pro + 2 en el directo) — el clon emitía 32 hex desde v7 por invención propia. B91 stream 200 real es 0 bytes también en directo (el clon mantiene los eventos demo, divergencia documentada). AutoBlur B265–B269, C07, B178, ui-updates y access/status siguen en 0 en las 3 capturas (también con OBS en directo); `device_id` sigue sin verificar. Tests 120/120, router 306/306.")

print("Parche v38 aplicado: P1 spec (B270 nuevo + 17 estado + 20 impl), P2 docs nuevos (4), P3 server.py (VERSION + gate + directo + mi-uso), P4 tests (test_67 + test_68 nuevos), P5 README.")
