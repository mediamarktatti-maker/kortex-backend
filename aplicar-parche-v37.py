#!/usr/bin/env python3
"""Parche v37 del clon Dexter (reproducible; backups .v36).

P1 — spec: captura Pro autenticada (1.196 flujos): 27 estado
     inferido->observado (24 persistido-inferido + B196, B90, B109)
     y 30 implementacion persistido->real_local; resumenes
     recomputados (persistido 209->179, real_local 71->101, inferido
     185->158, observado 120->147 en endpoints-estado.json).
P2 — docs nuevos `silencio-189-v37.md` (silencio >=189 s establecido
     en ambas pasadas con DUR=195, decimotercera vez consecutiva; gap
     18,623/18,334 s — en rango, sin aviso —; el device_id /
     install_id se MANTIENE en 27af5841... (5a/6a pasada consecutiva
     con el nuevo valor; causa del cambio de v35 NO VERIFICADA)),
     `k07-efimero-v37.md` (K07 /v1/client solo cambia el id de
     cliente anonimo efimero + timestamps; normalizado byte-identico
     a v36; JWKS 22a ventana sin rotacion; LM K01 14:31:04 GMT (ORD,
     nueva generacion), K02 misma LM 20:53:57 GMT (LAX, HIT);
     X-Clerk-Cell: cell_01 se mantiene en las 5 respuestas Clerk;
     redaccion Authorization: aplicada por 4a vez) y
     `captura-pro-implementacion-v37.md` (bloque 4: ~30 endpoints
     con cuerpos reales autenticados, puerta por Authorization,
     B265-B269 siguen sin_implementar, correccion B246 48.903 B ->
     16.301 B). Sin doc de release: el release /health sigue
     `fc04fdd` (verificado en vivo 2026-12-06 21:06:36 UTC, uptime
     25861 s).
P3 — server.py: VERSION v36 -> v37; comentario del gate actualizado;
     loader + helpers `_cp_*` (captura-pro-bodies.json, 37 cuerpos);
     rama B01 con puerta; rama S200_NO_AUTH con puerta (8 ids);
     ESPECIAL +29 ids; dispatch `_captura_pro` + metodo
     `_captura_pro` (B47/B48 con estado persistido, B162/B164, B246
     previews byte-identicos); B90 expires_in 60; _sse 401 con
     cuerpo real INVALID_TICKET (37 B); _billing B196 cuerpo trial
     Pro real; N06 reason too_new; B109 sin proposito -> xAI;
     _b109_xai forma real (session + provider). Router sigue 305/305.
P4 — tests: literales de cabecera v36 -> v37 en test_49..64
     (count=16); test_13 resumen impl (179/101); test_17 SSE 401
     37 B + cuerpo; test_18 billing reescrito (cuerpo trial real);
     test_28 N06 reason too_new; test_46 SSE 401 37 B (correccion de
     la observacion del sondeo); nuevos test_65 (silencio v37 + K07
     + captura Pro + release fc04fdd) y test_66 (cuerpos reales +
     puerta Auth).
P5 — README: titulo v37 + parrafo v37 (incluye la captura Pro que
     LLEGO y los ~30 endpoints a real_local, el device_id que se
     mantiene en 27af5841 5a/6a pasada consecutiva y la correccion
     B246).
"""
import json
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))


def backup(path):
    dst = path + ".v36"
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


# --- P1: spec (captura Pro: 27 estado inferido->observado, 30 impl persistido->real_local) ---
spec_path = os.path.join(BASE, "endpoints.json")
estado_path = os.path.join(BASE, "endpoints-estado.json")
backup(spec_path)
backup(estado_path)
ESTADO_OBS = ["B135", "B139", "B214", "B47", "B48", "B85", "B82", "B76", "B190", "B125", "B49", "B226", "B122", "B126", "B253", "B254", "B172", "B33", "B34", "B162", "B169", "B231", "B20", "B246", "B196", "B90", "B109"]
IMPL_REAL = ["B135", "B139", "B214", "B47", "B48", "B85", "B82", "B76", "B75", "B175", "B174", "B74", "B164", "B190", "B125", "B49", "B226", "B122", "B126", "B253", "B254", "B172", "B33", "B34", "B162", "B169", "B231", "B20", "B246", "N06"]
with open(spec_path, encoding="utf-8") as f:
    spec = json.load(f)
for ep in spec["endpoints"]:
    if ep["id"] in ESTADO_OBS:
        assert ep["estado"] == "inferido", ep["id"]
        ep["estado"] = "observado"
spec["totales"]["por_estado"] = {
    "inferido": sum(1 for e in spec["endpoints"] if e["estado"] == "inferido"),
    "observado": sum(1 for e in spec["endpoints"] if e["estado"] == "observado")}
with open(estado_path, encoding="utf-8") as f:
    est = json.load(f)
for ep in est["endpoints"]:
    if ep["id"] in ESTADO_OBS:
        assert ep["estado"] == "inferido", ep["id"]
        ep["estado"] = "observado"
    if ep["id"] in IMPL_REAL:
        assert ep["implementacion"] == "persistido", ep["id"]
        ep["implementacion"] = "real_local"
est["resumen"]["por_estado"] = {
    "inferido": sum(1 for e in est["endpoints"] if e["estado"] == "inferido"),
    "observado": sum(1 for e in est["endpoints"] if e["estado"] == "observado")}
impl_orden = ["501_sin_clave", "externo_501", "no_http", "persistido", "real_local", "sin_implementar"]
est["resumen"]["por_implementacion"] = {
    k: sum(1 for e in est["endpoints"] if e["implementacion"] == k) for k in impl_orden}
with open(spec_path, "w", encoding="utf-8") as f:
    json.dump(spec, f, ensure_ascii=False, indent=1)
    f.write("\n")
with open(estado_path, "w", encoding="utf-8") as f:
    json.dump(est, f, ensure_ascii=False, indent=1)
    f.write("\n")

# --- P2: docs nuevos ----------------------------------------------------
doc_silencio = r"""# Silencio >=189 s con DUR=195 — clon Dexter backend v37

**RECONSTRUIDO, no el backend real.** Bloque 1 de v37: sesión del
cliente packed 3.5.4 contra el clon v36 (feed `.../prod`, dos
pasadas, DUR=195). Informe en
`cliente-local/sesion-v37/informe-sesion-v37.md`.

## Veredicto

**Silencio ≥189 s ESTABLECIDO EN AMBAS PASADAS con DUR=195,
decimotercera vez consecutiva** (v25, v26, v27, v28, v29, v30, v31, v32,
v33, v34, v35, v36, v37): (a) [204,201, 205,201] s y (b)
[202,864, 203,864] s por fin.txt − último POST. Gaps 18,623/18,334 s
— en rango, sin aviso (mínimo de la serie sigue 17,539 s de v24a;
clasificación v19 confirmada, NO reabierta). **El `device_id` /
`install_id` se MANTIENE en `27af5841…`** (5ª/6ª pasada consecutiva
con el nuevo valor, establecido en v35; verificado también en el
leveldb del userData final de (a) y de (b): contienen `27af5841`,
NO `6ef83b0d`). Causa del cambio de v35 sigue NO VERIFICADA (ver §
Datos).

## Datos

- Pasada (a) 21:08:42–21:12:16 UTC (clon v36 PID 11282, sin clave):
  1ª consulta manifiesto +8,397 s, 2ª +27,020 s, **gap 18,623 s**;
  último POST (clon) 21:08:51.799, fin 21:12:16 → silencio
  **[204,201, 205,201] s**; última línea Chromium +200,679 s tras el
  último POST. Electron vivo en los 14 muestreos.
- Pasada (b) 21:14:24–21:17:57 UTC (clon v36 PID 12260, CON clave
  real, sha `933ad702`): 1ª consulta manifiesto +8,735 s, 2ª
  +27,069 s, **gap 18,334 s**; último POST (clon) 21:14:34.136, fin
  21:17:57 → silencio **[202,864, 203,864] s**; última línea Chromium
  +199,740 s tras el último POST. Electron vivo en los 14 muestreos.
- Ambas: manifiesto OTA ×2 (65.621 B, md5 `236079a2…`), `ui-updates`
  200 con `app_version` 3.5.4 y `reason: 'main_mismatch'`,
  `access/status` 200, 48 B exactos, `electron.log` 94 líneas,
  `proxy.ndjson` 7 eventos, log del clon 1 línea por petición real
  ((a) 18 líneas, (b) 27 líneas), 0 401s en sesión, AutoBlur en frío
  0 intentos. Sondas (a) 12/12 y (b) 13/13 byte-idénticas a v18–v36.
  AutoBlur/B269/C07 post-sesión 6/6 con los shas de v20–v36.
- Latencias sin outlier nuevo: ui-updates 176,1/222,4 ms,
  access/status 124,3/193,8 ms, OPTIONS 4,6/2,0 ms (el máximo de la
  serie para OPTIONS sigue 27,0 ms de v36b — no se repite en v37;
  solo latencia de preflight, sin efecto; el máximo de la serie
  access/status sigue 318,9 ms de v32b).
- Lección v31/v32/v33/v34/v35/v36 aplicada sin incidencia:
  `app-update.yml` cambiado a `.../prod` ANTES de la primera pasada
  y restaurado después (diff limpio contra
  `app-update.yml.v37-backup`); primer `ui-updates` con `channel:
  "prod"` y la línea `[ota]` fue `reason: 'main_mismatch'` desde el
  primer intento. Textos "clon v36" corregidos en los scripts ANTES
  de las sesiones.
- Manifiesto fuera del proxy (comportamiento establecido, no un
  cambio): `proxy.ndjson` tiene 7 eventos sin ninguna línea de
  manifiesto en v37 **y en v36/v35/v34** (grep 0 en ambos); las 2
  consultas al manifiesto van directas al clon, no por el proxy
  18084; los tiempos se toman del log del clon, como en v36.
- Matiz de harness (sin efecto en los resultados): el `cp -a` de
  `packed/` devolvió errores de preservación de ownership (sandbox),
  pero la copia quedó completa (asar md5 `a33e5397…` idéntico).
  Matiz de comparación (sin efecto): el diff directo de los
  `electron-*-sorted.txt` de v37 contra los de v36 daba 142 líneas
  porque los ficheros de v36 se ordenaron con otra locale; con
  `LC_ALL=C sort` en ambos lados el multiset difiere solo en las 4
  líneas de ruta. **Lección v37: ordenar siempre con `LC_ALL=C` al
  comparar multisets entre versiones.**
- Sin parche propuesto desde este bloque. DUR=195 se mantiene como
  valor de trabajo para v38.

## El `device_id` se mantiene en `27af5841…` (seguimiento de v35)

- `sesion_acceso` de cada pasada: `device_id` **`27af5841…`**
  (truncado en este informe); `install_id` del `ui-updates` de la
  misma sesión es el mismo valor. Verificado también en el leveldb
  del userData final de (a)
  (`logs/V37b-passthrough/userdata-prev/Partitions/moderai/Local
  Storage/leveldb/000003.log` contiene `27af5841`, NO `6ef83b0d`) y
  en el leveldb final de (b) (`~/.config/Dexter`, mismo resultado).
- Es la **5ª/6ª pasada consecutiva con el nuevo valor**: v35a, v35b,
  v36a, v36b, v37a, v37b. El cambio de v35 (primer cambio desde v30,
  tras 11 pasadas consecutivas con `6ef83b0d…`) no revierte. **No es
  regresión del clon**: el clon v36 es el mismo que en v36 (md5
  `4dfd4058…` verificado al arrancar cada pasada) y el cliente no
  recibió ningún cambio. **Causa del cambio de v35 sigue NO
  VERIFICADA.** Vigilar en v38 si se mantiene `27af5841…` o cambia
  de nuevo.
- **La captura Pro autenticada (22:14 CET) NO verifica el
  `device_id`**: `access/status` tuvo 0 llamadas en esa sesión (la
  app ya estaba desbloqueada antes de arrancar la captura) y ningún
  cuerpo de petición contenía el campo. La captura del DIRECTO (en
  curso desde 22:27 CET) sí podría traerlo si la app vuelve a
  desbloquear la puerta en vivo.
"""
with open(os.path.join(BASE, "silencio-189-v37.md"), "w", encoding="utf-8") as f:
    f.write(doc_silencio)

doc_k07 = r"""# K07 efímero + LM K01/K02 + redacción `Authorization:` + `X-Clerk-Cell` se mantiene — clon Dexter backend v37

**RECONSTRUIDO, no el backend real.** Bloque 2 de v37: vigesimoprimera
ventana feed + Clerk (2026-12-06 21:19:53–21:20:08 UTC). Informe en
`feed-clerk-v37/informe-feed-clerk-v37.md`.

## 1. K07 `/v1/client`: solo id efímero + timestamps

El cuerpo crudo de K07 cambia de sha (`c71c397a…` en v36 →
`cf71b1a6beb1…` en v37) con el mismo tamaño (300 B). El diff muestra
solo dos campos:

- `response.id`: `client_3N7FwvxLInL0n…` (v36) → `client_3N7J7ZQ…`
  (v37) — id de cliente anónimo nuevo por petición (sin cookie de
  sesión, Clerk crea un cliente efímero en cada `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796590440342` →
  `1796592005181` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v36** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que
v25/v26/v27/v28/v29/v30/v31/v32/v33/v34/v35/v36 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## 2. LM de K01/K02

- K01 JWKS 450 B sha `5d8dd15b…` — **22ª ventana sin rotación**.
  LM `Sun, 06 Dec 2026 14:31:04 GMT`, PoP ORD, `CF-Cache-Status:
  HIT` — **nueva generación** (v36: 11:48:28 GMT, ATL, HIT).
  Cuerpo byte-idéntico.
- K02 environment 9.510 B crudo sha `17a4a508…`: LM `Sun, 06 Dec
  2026 20:53:57 GMT`, PoP LAX, `CF-Cache-Status: HIT` —
  **MISMA LM que v36** (v36: 20:53:57 GMT, DFW, EXPIRED; cambia el
  PoP y el estado de caché, no la generación). Cuerpo
  byte-idéntico. La cabecera `Age:` aparece ahora (HIT); en v36 no
  estaba (EXPIRED) — por eso el fichero de cabeceras de K02 pasa de
  35 a 36 líneas.

La lección de v25 sigue vigente: el LM NO es un observable estable
(varias generaciones en caché a la vez, una por PoP); un LM nuevo,
antiguo o que retrocede no es señal de nada mientras el cuerpo sea
byte-idéntico. En ventanas futuras basta anotar LM + PoP.

## 3. `X-Clerk-Cell: cell_01` se mantiene en las 5 respuestas Clerk

En v37, las cabeceras de K01, K02, K07, K08 y K09 llevan
`X-Clerk-Cell: cell_01` (mismo valor en las 5, como en v36).
K03 (bundle clerk-js) sigue sin ella (23 líneas en v36 y en v37).
Los cuerpos no cambian; es solo una cabecera de respuesta de Clerk
(probable marcador de celda/región). **Sin parche**: el clon no
reproduce las cabeceras reales de Clerk en esas rutas (las sirve
como 401 sin clave / 404 NestJS con clave, divergencia de host
documentada desde v17); añadir una cabecera de Clerk a una respuesta
NestJS del clon no acercaría al original. Queda documentada como
observación para v38 (¿se mantiene el valor `cell_01`?).

## 4. Redacción `Authorization:` — lección v33 aplicada (4ª vez)

El script `redact-headers-v37.py` sigue incluyendo la regla
`^Authorization:\s*\S+` → `Authorization: <redacted>` y se aplicó
automáticamente: K07 quedó con `Authorization: <redacted>` (1
línea); **0 `Authorization:` con valor en ningún fichero**
(verificado por `grep -c` por fichero — lección v36: el contador
del script no distingue "cabecera redactada" de "nombre mencionado":
K02 tiene 1 mención del nombre en `access-control-expose-headers`;
K01/K03/K08/K09 tienen 0 menciones; K07 tiene 2: la redactada + el
nombre en `access-control-expose-headers`). Conteo de líneas preservado en los 6 ficheros (35/36/23/36/27/26 —
la +1 de K02 respecto a v36 es la cabecera `Age:`, ver §2).
El JWT era del cliente anónimo efímero creado por la propia sonda
(no de javier) y no se reproduce en ningún informe.

## 5. Comparación con el clon v36: 16/16 byte-idénticas

Las 16 rutas de `compara-clon-v37.py` (clon v36, puerto 18097) son
byte-idénticas a la comparación v36 (mismos status, bytes y sha256).
El feed sigue en 3.5.4 (no hay 3.5.5). `/prod/latest-linux.yml`:
clon 404 NestJS 93 B vs R2 404 propia 27.150 B, misma situación
conocida, sin parche. C02/C04 siguen bloqueados (aprobación expirada
desde v17/v18), no reintentados.
"""

doc_captura = r"""# Captura Pro autenticada — implementacion en el clon v37

**RECONSTRUIDO, no el backend real.** Bloque 4 de v37: los cuerpos
autenticados reales de la primera captura mitmproxy (cerrada y
analizada 2026-12-06 22:14 CET por la otra via) pasan del
`inferido` al `observado` en el clon. La captura esta en
`captura-pro/dexter-captura-pro.mitm` (10.575.847 B, md5
`daf342157f90e7a12e9ff7e4622a7249`). **El .mitm en bruto contiene
sesiones en vivo (tokens efimeros, JWT de Clerk): NUNCA compartir,
nunca subir, analisis solo local.** Los cuerpos servidos por el clon
proceden de las muestras redactadas (`flows-inventario.json`,
`flows-fase2.json`, `muestras-cola.json`) y estan en
`datos/captura-pro-bodies.json` + `datos/captura-pro/previews/*.html`
(los 9 HTML de B246).

## 1. Que trajo la captura

- ~21:32–22:08 CET (2.156 s), **1.196 flujos HTTP, 0 sin
  respuesta, 0 websockets**: backend 1.097 + Clerk 99. Metodos GET
  510, POST 160, OPTIONS 526 (44% preflights). Status 200 x676,
  204 x517, **401 x3** (solo `GET /v1/events`). Sin trafico a
  widgets/openai/inworld/x.ai (no hubo voz en esa sesion).
- **102 endpoints distintos (52 no-OPTIONS); 0 genuinamente nuevos**
  — todos los no-OPTIONS casan con el router 305; los 48 "sin
  coincidencia" de la primera pasada eran solo preflights OPTIONS
  (el clon ya responde 204 generico).
- Trial: status `trial`, plan `pro`, 2026-12-06 → 09, subscription
  null, `free_plan` true, `can_buy_credits` false. **Es un TRIAL Pro
  (termina el 9 dic, sin tarjeta, no se cobrara nada)** — no un Pro
  de pago. Todo lo observado es TRIAL; el cuerpo de `billing/me`
  de Pro de pago sigue inferido.

## 2. Dualidad de autenticacion (evidencia, no suposicion)

Los 7 endpoints `S200_NO_AUTH` tienen DOS comportamientos
observados: sin sesion Clerk -> 200 `{"ok":false,"error":"Not
authenticated"}` (40 B, captura-total/sondeo); con sesion Clerk ->
datos reales (captura Pro). Verificado en el .mitm: **todas** las
peticiones Pro a `/v1/integrations`, `/v1/me`, `/v1/billing/me`,
`/v1/moderation/config`, `/v1/timers/all`, `/v1/commands` y
`/v1/integrations/settings` llevan AMBOS `Authorization` y
`X-API-Key` (16/1/40/10/40/18/20 llamadas).

**Decision v37: puerta por presencia del header `Authorization`.**
Conjunto con puerta: **B01, B07, B08, B37, B142, B152, B217, B221**.
Sin `Authorization` -> comportamiento actual preservado (B01:
`{"ok":false,"user":null}` 24 B; resto: 40 B "Not authenticated") —
test_09 y test_29 siguen pasando. Con `Authorization: Bearer ...`
-> cuerpo real observado (en modo dev el JWT no se verifica; en
STRICT_AUTH si — documentado). Los demas endpoints sirven el cuerpo
real siempre. B196 sirve el cuerpo trial siempre (no hay forma sin
autenticar observada que preservar).

## 3. Que se implementa en v37 (~30 endpoints)

Con cuerpo real: B01 (con puerta), B07, B08, B37, B142, B152, B217,
B221 (con puerta), B135, B139, B214, B47, B48 (PATCH con estado
persistido), B85, B82, B76, B75, B175, B174, B190, B125, B49, B226,
B74, B122, B126, B253, B254, B172, B33, B34, B162, B164, B169, B231,
B20, B246 (9 previews HTML reales), B196 (cuerpo trial en
`_billing`), B90 (+`expires_in: 60`), B91 (401 con cuerpo real),
B109 (forma real + `session`/`provider`; sin proposito -> xAI),
N06 (`too_new`).

- **B244**: ya era byte-identico; se marca observado-autenticado,
  sin cambio de cuerpo.
- **B91 stream 200**: se mantiene el stream demo
  (connected/heartbeat/ejemplo/fin). La captura muestra 0 bytes en
  la ventana (no hubo eventos), pero cambiar a stream vacio romperia
  el proposito del test SSE; se documenta el gap para v38. **El 401
  cambia al cuerpo real** `{"ok":false,"error":"INVALID_TICKET"}`
  (37 B, verificado en el .mitm).
- **B109**: sin proposito (o xai/read_aloud/grok) -> `_b109_xai`;
  se anade `session` (generado por llamada) + `provider: "xai"` al
  200 y al mock; sigue 501 sin XAI_API_KEY. La clave real es
  `client_secret` (verificado en el .mitm: claves
  `['ok','client_secret','value','expires_at','session','provider']`,
  provider `xai`, expires_at int). La forma del valor real es
  `xai-realtime-client-secret-max-<random>` (solo el prefijo, nunca
  un valor real).
- **B47 clave real**: `user_id` (verificado en el .mitm: las
  features llevan `user_id` primero). Los `user_<redacted>` /
  `client_<redacted>` de los JSON redactados son artefactos del
  redactor; el INFORME §6.1/§6.3 muestra las claves reales
  (`moderai_user_id`, `twitch_user_id`, `kick_user_id`,
  `client_secret`).
- **B48 logica de status**: enabled=false -> status "off";
  enabled=true + twitch desconectado -> status "unavailable" (como
  se observo en mi-uso). Persistencia por feature en el store de
  recursos (kind `chat_assist_feature`); B47 aplica los overrides
  sobre la plantilla; B48 sube revision, pone updated_at a ahora y
  devuelve el objeto completo. Patch vacio/invalido -> devuelve el
  objeto actual 200 (comportamiento no verificado, documentado).
- **B162/B164**: B162 devuelve la lista con el workflow de
  onboarding (UUID placeholder fijo). B164 lo devuelve cuando el id
  es el placeholder, si no 404 `recurso_no_encontrado` (como
  `_generico` hace hoy).
- **B246**: sirve los ficheros de preview extraidos como bytes JSON
  cuando el id de plantilla existe; id desconocido -> 404
  `recurso_no_encontrado`.
- **Correccion B246 (verificada por mi en el .mitm)**: el INFORME
  decia "gta-scene-starting 48.903 B" — **el .mitm dice 16.301 B**
  (x3 flujos identicos). Las 9 respuestas reales de preview son de
  13.388 a 20.742 B. El cuerpo real es JSON
  `{"ok":true,"srcdoc":"<!doctype html>...","width":...,"height":...}`.

## 4. Que NO se copia (contenido personal de javier)

- B174 `summary`: el resumen real es texto de SU sesion
  (YouTube/email) -> el clon sirve `{"ok":true,"summary":""}`.
- B172 `notes: "Call me Media."` -> `notes: ""`
  (`updated_at` dinamico).
- B190 `earning.email` -> null (el codigo DEXMEDIA + el enlace +
  el copy de marketing son publicos por diseno segun el INFORME /
  ENTRADA-v26, se mantienen verbatim).
- B162 workflow: el UUID real NO se copia — UUID placeholder fijo
  nuevo; el nombre es "prep my stream" (del trigger_phrase,
  workflow de onboarding por defecto).
- B01 `moderai_user_id` -> UUID placeholder fijo;
  `onboarding_completed_at` se mantiene como observado
  (`2026-12-06T18:58:55.409+00:00`, evidencia, no secreto).
- B47 session_id/user_id -> UUIDs placeholder fijos. B109 session
  -> generado por llamada; secret/value -> falsos con la forma
  real del prefijo.

## 5. Campos dinamicos (segun ENTRADA-v26 §1.2)

- B196: periodo/ventana trial = ahora -> ahora+3d, usage 0/0,
  chat.used 0, resets_at = proximo lunes 00:00 UTC.
- B214 server_now/state_at = ahora; B125 generated_at = ahora;
  B74 captured_at = ahora, app_count 262 (valor del snapshot
  observado, documentado).
- B33 chart from = hoy-6d, to = hoy, points [].
- B47/B48 updated_at = ahora al parchear.

## 6. Que sigue sin implementar (evidencia 0 en la captura)

- **B265–B269 (AutoBlur)**: 0 llamadas en la captura Pro. Siguen
  `sin_implementar`. La sesion no tuvo directo ni blur.
- **C07** `GET /v1/commerce/products`: 0 llamadas. Sigue
  `externo_501`.
- **B178** (7 sub-paths `/screen-watch/*`): 0 llamadas. Sigue
  sin evidencia real.
- `access/status`: 0 llamadas (la app ya estaba desbloqueada antes
  de la captura) -> **device_id/install_id sigue sin verificar**
  por la captura. `ui-updates`: 0 llamadas. `screen-watch`: 0.
- **Segunda captura (mi-uso, cerrada 22:24 CET, 1.132 flujos,
  ~336 s)**: material para v38, NO entra en v37 (llego despues de
  cerrar el alcance). Hallazgos que se llevan a v38: 2 endpoints
  "nuevos" segun la otra via — **corregido por mi: PATCH
  `/v1/chat-assist/reading` NO es nuevo** (casa con B48 PATCH
  `/v1/chat-assist/{id}` con id="reading"; la muestra da la
  peticion/respuesta exactas y se implementa B48 en v37) — y Clerk
  POST `/v1/client/sessions/{id}/tokens` (11x) + `/touch` (9x)
  (Clerk, no backend). **409s: billing/portal 5x (trial sin
  suscripcion), workflows PUT 1x 409 + 1x 200** (cuerpo aun no
  verificado por mi — v38). Siguen en 0: AutoBlur, C07,
  ui-updates, screen-watch, access/status. Uso real: integrations
  269 flujos, moderation/config, timers, automations, 10 looks
  anadidos. **Captura del DIRECTO lanzada 22:24 CET
  (`dexter-directo.mitm`, filtro Dexter)** — javier entra en
  directo 22:22 CET; es lo que desbloquea AutoBlur / screen-watch /
  voz en vivo. **Para v38, no v37.**

## 7. Cambios de spec en v37

- `endpoints.json`: estado inferido -> observado en **27 ids**: los
  24 persistido-inferido (B135, B139, B214, B47, B48, B85, B82, B76,
  B190, B125, B49, B226, B122, B126, B253, B254, B172, B33, B34,
  B162, B169, B231, B20, B246) + B196, B90, B109.
- `endpoints-estado.json`: implementacion persistido -> real_local
  en **30 ids** (los 24 + B75, B175, B174, B74, B164, N06); estado
  inferido -> observado en los 27. Resumen: persistido 209 -> **179**,
  real_local 71 -> **101**, inferido 185 -> **158**, observado 120 ->
  **147**; 501_sin_clave 2, no_http 4, externo_501 14,
  sin_implementar 5 sin cambios. B109 sigue `501_sin_clave`.
"""
with open(os.path.join(BASE, "k07-efimero-v37.md"), "w", encoding="utf-8") as f:
    f.write(doc_k07)
with open(os.path.join(BASE, "captura-pro-implementacion-v37.md"), "w", encoding="utf-8") as f:
    f.write(doc_captura)

# --- P3: server.py ------------------------------------------------------
srv = os.path.join(BASE, "server.py")
backup(srv)
replace(srv, 'VERSION = "dexter-clon-backend-v36"',
        'VERSION = "dexter-clon-backend-v37"')
replace(srv, '# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio) + v28 (silencio >=189 s 4a vez consecutiva + K07 efimero + LM K01 11:48:28 ATL, sin cambio) + v29 (silencio >=189 s 5a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones, sin cambio) + v30 (silencio >=189 s 6a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones + device_id cambia a 6ef83b0d tras reinicio del servicio, sin cambio) + v31 (silencio >=189 s 7a vez consecutiva + K07 efimero + LM K01 quinta generacion distinta en cinco ventanas + device_id se mantiene en 6ef83b0d 5a pasada consecutiva + primer intento (a) con feed .../updater repetido, sin cambio) + v32 (silencio >=189 s 8a vez consecutiva + K07 efimero + LM K01 retrocede a sexta generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 6a/7a pasada consecutiva + leccion v31 aplicada sin incidencia, sin cambio) + v33 (silencio >=189 s 9a vez consecutiva + K07 efimero + LM K01 retrocede a septima generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 8a/9a pasada consecutiva + release /health fc04fdd + puerta y 404 NestJS en /widgets/health, con cambio) + v34 (silencio >=189 s 10a vez consecutiva + K07 efimero + LM K01 vuelve a la generacion de v31 + K02 nueva generacion + device_id se mantiene en 6ef83b0d 10a/11a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + redaccion Authorization: en el script de feed, sin cambio) + v35 (silencio >=189 s 11a vez consecutiva + K07 efimero + LM K01 misma generacion que v31 + K02 nueva generacion + device_id CAMBIA a 27af5841 en ambas pasadas + release /health sigue fc04fdd verificado en vivo + captura mitmproxy grabando en su PC, sin cambio) + v36 (silencio >=189 s 12a vez consecutiva + K07 efimero + LM K01 nueva generacion ATL 11:48:28 + K02 nueva generacion DFW + cabecera nueva X-Clerk-Cell cell_01 en 5 respuestas Clerk + device_id se mantiene en 27af5841 3a/4a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + .mitm Pro sigue sin llegar, sin cambio):',
        '# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio) + v28 (silencio >=189 s 4a vez consecutiva + K07 efimero + LM K01 11:48:28 ATL, sin cambio) + v29 (silencio >=189 s 5a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones, sin cambio) + v30 (silencio >=189 s 6a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones + device_id cambia a 6ef83b0d tras reinicio del servicio, sin cambio) + v31 (silencio >=189 s 7a vez consecutiva + K07 efimero + LM K01 quinta generacion distinta en cinco ventanas + device_id se mantiene en 6ef83b0d 5a pasada consecutiva + primer intento (a) con feed .../updater repetido, sin cambio) + v32 (silencio >=189 s 8a vez consecutiva + K07 efimero + LM K01 retrocede a sexta generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 6a/7a pasada consecutiva + leccion v31 aplicada sin incidencia, sin cambio) + v33 (silencio >=189 s 9a vez consecutiva + K07 efimero + LM K01 retrocede a septima generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 8a/9a pasada consecutiva + release /health fc04fdd + puerta y 404 NestJS en /widgets/health, con cambio) + v34 (silencio >=189 s 10a vez consecutiva + K07 efimero + LM K01 vuelve a la generacion de v31 + K02 nueva generacion + device_id se mantiene en 6ef83b0d 10a/11a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + redaccion Authorization: en el script de feed, sin cambio) + v35 (silencio >=189 s 11a vez consecutiva + K07 efimero + LM K01 misma generacion que v31 + K02 nueva generacion + device_id CAMBIA a 27af5841 en ambas pasadas + release /health sigue fc04fdd verificado en vivo + captura mitmproxy grabando en su PC, sin cambio) + v36 (silencio >=189 s 12a vez consecutiva + K07 efimero + LM K01 nueva generacion ATL 11:48:28 + K02 nueva generacion DFW + cabecera nueva X-Clerk-Cell cell_01 en 5 respuestas Clerk + device_id se mantiene en 27af5841 3a/4a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + .mitm Pro sigue sin llegar, sin cambio) + v37 (silencio >=189 s 13a vez consecutiva + K07 efimero + LM K01 nueva generacion ORD 14:31:04 + K02 misma LM LAX HIT + X-Clerk-Cell cell_01 se mantiene en 5 respuestas Clerk + device_id se mantiene en 27af5841 5a/6a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + .mitm Pro LLEGO (captura autenticada, ~30 endpoints a real_local con cuerpos reales), con cambio):')
replace(srv, '_TEMPLATES = json.loads(TEMPLATES_BYTES.decode("utf-8"))\n', '_TEMPLATES = json.loads(TEMPLATES_BYTES.decode("utf-8"))\n' + '\n' + '# ---- cuerpos reales de la captura Pro autenticada (v37) --------------\n# Captura mitmproxy cerrada 2026-12-06 22:14 CET (1.196 flujos, ~36 min,\n# trial Pro): los cuerpos autenticados reales pasan de `inferido` a\n# `observado`. Ver captura-pro-implementacion-v37.md. Los UUID de\n# cuenta/sesion/workflow son PLACEHOLDERS fijos (no los reales de\n# javier); los secretos/tokens/tickets NUNCA se copian. Los campos\n# temporales se sustituyen en cada respuesta (tokens {{...}}).\nCAPTURA_PRO_PATH = ROOT / "datos" / "captura-pro-bodies.json"\nCAPTURA_PRO = _load_json(CAPTURA_PRO_PATH)\nassert len(CAPTURA_PRO) == 37, \\\n    f"captura-pro-bodies.json debe tener 37, tiene {len(CAPTURA_PRO)}"\n# Endpoints con puerta por Authorization (dualidad observada §2):\n# sin Authorization -> 200 sin autenticar (B01: 24 B; resto: 40 B);\n# con Authorization -> cuerpo real. En STRICT_AUTH el JWT se verifica.\nCAPTURA_PRO_GATED = {\n    "B01", "B07", "B08", "B37", "B142", "B152", "B217", "B221",\n}\n# Endpoints servidos por _captura_pro (en ESPECIAL). B196 se sirve en\n# _billing y B01/B07/B08/B37/B142/B152/B217/B221 en las ramas de\n# arriba; B90/B91/B109/N06 tienen su propia rama en _especial.\nCAPTURA_PRO_ESPECIAL = {\n    "B135", "B139", "B214", "B47", "B48", "B85", "B82", "B76", "B75",\n    "B175", "B174", "B190", "B125", "B49", "B226", "B74", "B122",\n    "B126", "B253", "B254", "B172", "B33", "B34", "B162", "B164",\n    "B169", "B231", "B20", "B246",\n}\nCP_UUID_USER = "2b26c000-8efc-4601-859e-430a8e582649"\nCP_UUID_SESSION = "284269f0-2caa-4556-b551-39b730675601"\nCP_UUID_CHAT_USER = "10f06da1-79c1-42dc-a0e9-fd1406d99cbe"\nCP_UUID_WORKFLOW = "51054761-dab2-4a94-86f9-147224730a60"\nPREVIEWS_DIR = ROOT / "datos" / "captura-pro" / "previews"\n\n\ndef _cp_ahora_iso() -> str:\n    return time.strftime("%Y-%m-%dT%H:%M:%S.", time.gmtime()) + \\\n        f"{int(time.time() * 1000) % 1000:03d}Z"\n\n\ndef _cp_token(v: str) -> str:\n    now = time.time()\n    ahora_z = _cp_ahora_iso()\n    ahora_tz = ahora_z[:-1] + "+00:00"\n    fin_z = time.strftime("%Y-%m-%dT%H:%M:%S.000Z",\n                          time.gmtime(now + 3 * 86400))\n    fin_tz = fin_z[:-1] + "+00:00"\n    lunes = time.strftime("%Y-%m-%dT00:00:00.000Z", time.gmtime(\n        now + ((7 - time.gmtime(now).tm_wday) % 7 or 7) * 86400))\n    repl = {\n        "{{UUID_USER}}": CP_UUID_USER,\n        "{{UUID_SESSION}}": CP_UUID_SESSION,\n        "{{UUID_CHAT_USER}}": CP_UUID_CHAT_USER,\n        "{{UUID_WORKFLOW}}": CP_UUID_WORKFLOW,\n        "{{NOW_ISO}}": ahora_z,\n        "{{TRIAL_START_Z}}": ahora_z,\n        "{{TRIAL_START_TZ}}": ahora_tz,\n        "{{TRIAL_END_Z}}": fin_z,\n        "{{TRIAL_END_TZ}}": fin_tz,\n        "{{NEXT_MONDAY}}": lunes,\n        "{{TODAY}}": time.strftime("%Y-%m-%d", time.gmtime(now)),\n        "{{TODAY_MINUS_6}}": time.strftime(\n            "%Y-%m-%d", time.gmtime(now - 6 * 86400)),\n    }\n    for k, r in repl.items():\n        v = v.replace(k, r)\n    return v\n\n\ndef _cp_render(obj):\n    if isinstance(obj, str):\n        return _cp_token(obj)\n    if isinstance(obj, list):\n        return [_cp_render(x) for x in obj]\n    if isinstance(obj, dict):\n        return {k: _cp_render(v) for k, v in obj.items()}\n    return obj\n\n\ndef _cp_body(eid: str):\n    # Copia profunda via JSON (sin importar copy): los cuerpos son\n    # solo JSON y los tokens se sustituyen en la copia, nunca en\n    # CAPTURA_PRO.\n    return _cp_render(json.loads(json.dumps(CAPTURA_PRO[eid])))\n')
replace(srv, '        if eid == "B01":\n            # OBSERVADO: 200 {"ok":false,"user":null} (24 B).\n            self._send_json(200, {"ok": False, "user": None})\n            return\n',
        '        if eid == "B01":\n            # v37 (captura Pro): con Authorization -> cuerpo real\n            # observado; sin ella -> 200 {"ok":false,"user":null} (24 B).\n            if self.headers.get("Authorization"):\n                self._send_json(200, _cp_body("B01"))\n            else:\n                self._send_json(200, {"ok": False, "user": None})\n            return\n')
replace(srv, '        if eid in S200_NO_AUTH:\n            # OBSERVADO: 200 {"ok":false,"error":"Not authenticated"} (40 B).\n            self._send_json(200, {"ok": False, "error": "Not authenticated"})\n            return\n',
        '        if eid in S200_NO_AUTH:\n            # v37 (captura Pro): los 8 con puerta sirven el cuerpo\n            # real observado cuando hay Authorization; sin ella,\n            # 200 {"ok":false,"error":"Not authenticated"} (40 B).\n            if eid in CAPTURA_PRO_GATED and self.headers.get("Authorization"):\n                self._send_json(200, _cp_body(eid))\n            else:\n                self._send_json(200, {"ok": False, "error": "Not authenticated"})\n            return\n')
replace(srv, 'ESPECIAL = {\n    "B89", "B90", "B91", "B108", "B97", "B98", "B109", "B110", "B111",\n    "B196", "B197", "B198", "B199", "B200", "B201", "B202", "B203", "B204",\n    "B205", "B206", "B207", "B208", "B263", "B77", "B244",\n    "N02", "N03", "N04", "N06", "N07", "N08", "N09", "N10",\n    "T01", "T02", "T03", "T04", "U01", "U02", "U03", "U04", "W01",\n}\n',
        'ESPECIAL = {\n    "B89", "B90", "B91", "B108", "B97", "B98", "B109", "B110", "B111",\n    "B196", "B197", "B198", "B199", "B200", "B201", "B202", "B203", "B204",\n    "B205", "B206", "B207", "B208", "B263", "B77", "B244",\n    "N02", "N03", "N04", "N06", "N07", "N08", "N09", "N10",\n    "T01", "T02", "T03", "T04", "U01", "U02", "U03", "U04", "W01",\n    "B135", "B139", "B214", "B47", "B48", "B85", "B82", "B76", "B75",\n    "B175", "B174", "B190", "B125", "B49", "B226", "B74", "B122",\n    "B126", "B253", "B254", "B172", "B33", "B34", "B162", "B164",\n    "B169", "B231", "B20", "B246",\n}\n')
replace(srv, '    def _especial(self, ep: dict, params: dict, query: dict, path: str):\n        eid = ep["id"]\n        method = self.command\n', '    def _especial(self, ep: dict, params: dict, query: dict, path: str):\n        eid = ep["id"]\n        method = self.command\n' + '        # v37 (captura Pro): cuerpos reales autenticados.\n        if eid in CAPTURA_PRO_ESPECIAL:\n            self._captura_pro(eid, params, query)\n            return\n')
replace(srv, '    def _generico(self, route, params: dict, query: dict, path: str):\n', '    def _captura_pro(self, eid: str, params: dict, query: dict):\n        # v37: cuerpos reales de la captura Pro autenticada\n        # (captura-pro-implementacion-v37.md). Los estaticos se sirven\n        # tal cual (tokens dinamicos sustituidos); B47/B48/B162/B164/\n        # B246 tienen logica propia. Las rutas con validacion Zod\n        # (B74/B75/B174/B175/B164) ya pasaron VALIDACION antes de\n        # llegar aqui.\n        if eid == "B47":  # GET /v1/chat-assist (OBSERVADO)\n            body = _cp_body("B47")\n            for ft in body["features"]:\n                ov = recurso_get("chat_assist_feature", ft["feature"])\n                if ov:\n                    ft["config"] = ov.get("config", ft["config"])\n                    ft["revision"] = ov.get("revision", ft["revision"])\n                    ft["updated_at"] = ov.get("updated_at", ft["updated_at"])\n                    ft["status"] = ov.get("status", ft["status"])\n            self._send_json(200, body)\n            return\n        if eid == "B48":  # PATCH /v1/chat-assist/{id} (OBSERVADO)\n            rid = params.get("p0", "")\n            payload, _ = self._read_json()\n            body = _cp_body("B47")\n            feat = next((f for f in body["features"]\n                         if f["feature"] == rid), None)\n            if feat is None:\n                self._send_json(404, {"ok": False,\n                                      "error": "recurso_no_encontrado",\n                                      "kind": "chat_assist_feature",\n                                      "id": rid})\n                return\n            ov = recurso_get("chat_assist_feature", rid) or {}\n            if ov:\n                feat["config"] = ov.get("config", feat["config"])\n                feat["revision"] = ov.get("revision", feat["revision"])\n                feat["updated_at"] = ov.get("updated_at",\n                                            feat["updated_at"])\n                feat["status"] = ov.get("status", feat["status"])\n            if isinstance(payload, dict):\n                patch = payload.get("patch")\n                if isinstance(patch, dict) and patch:\n                    cfg = dict(feat["config"])\n                    cfg.update(patch)\n                    feat["config"] = cfg\n                    feat["revision"] = feat["revision"] + 1\n                    feat["updated_at"] = _cp_ahora_iso()\n                    # Twitch siempre desconectado en lo observado\n                    # (B07): enabled=true -> "unavailable", no "on".\n                    feat["status"] = ("unavailable" if cfg.get("enabled")\n                                      else "off")\n                    recurso_put("chat_assist_feature", rid, {\n                        "feature": rid, "config": cfg,\n                        "revision": feat["revision"],\n                        "updated_at": feat["updated_at"],\n                        "status": feat["status"]})\n            self._send_json(200, feat)\n            return\n        if eid == "B162":  # GET /v1/workflows (OBSERVADO)\n            self._send_json(200, _cp_body("B162"))\n            return\n        if eid == "B164":  # GET /v1/workflows/{id} (OBSERVADO)\n            rid = params.get("p0", "")\n            if rid == CP_UUID_WORKFLOW:\n                self._send_json(200, _cp_body("B164"))\n            else:\n                self._send_json(404, {"ok": False,\n                                      "error": "recurso_no_encontrado",\n                                      "kind": "workflows",\n                                      "id": rid})\n            return\n        if eid == "B246":  # GET /v1/designer/templates/{id}/preview\n            # OBSERVADO: el fichero ES el cuerpo real (JSON compacto\n            # con srcdoc + width/height), byte-identico al .mitm.\n            rid = params.get("p0", "")\n            ruta = PREVIEWS_DIR / (rid + ".html")\n            if ruta.is_file():\n                self._send_bytes(200, ruta.read_bytes(),\n                                 "application/json; charset=utf-8")\n            else:\n                self._send_json(404, {"ok": False,\n                                      "error": "recurso_no_encontrado",\n                                      "kind": "designer_preview",\n                                      "id": rid})\n            return\n        self._send_json(200, _cp_body(eid))\n' + '\n' + '    def _generico(self, route, params: dict, query: dict, path: str):\n')
replace(srv, 'self._send_json(200, {"ok": True, "ticket": ticket})\n',
        'self._send_json(200, {"ok": True, "ticket": ticket, "expires_in": 60})\n')
replace(srv, '        if not row:\n            # OBSERVADO (B91a): 401, 0 B (el ticket se valida).\n            self._send_bytes(401, b"", "application/json; charset=utf-8")\n            return\n',
        '        if not row:\n            # OBSERVADO (B91a, v37 captura Pro): 401, 37 B con cuerpo\n            # real {"ok":false,"error":"INVALID_TICKET"}.\n            self._send_json(401, {"ok": False, "error": "INVALID_TICKET"})\n            return\n')
replace(srv, '        if eid == "B196":  # GET /v1/billing/me\n            self._send_json(200, {"ok": True, "reconstruido": True,\n                                  "plan": sub["plan"], "estado": sub["estado"],\n                                  "trial_ends_at": sub["trial_ends_at"],\n                                  "planes": planes()})\n            return\n',
        '        if eid == "B196":  # GET /v1/billing/me (v37: cuerpo trial Pro real, captura Pro)\n            self._send_json(200, _cp_body("B196"))\n            return\n')
replace(srv, '            self._send_json(200, {"ok": False, "reconstruido": True,\n                                  "reason": "sin_feedback_configurado"})',
        '            self._send_json(200, _cp_body("N06"))')
replace(srv, '        if eid == "B109" and query.get("purpose") in ("read_aloud", "xai", "grok"):\n            # xAI (v6): el proposito xAI se desvia ANTES del guardado\n            # OPENAI_API_KEY de _voz_con_clave; la efimera se acuña con\n            # XAI_API_KEY (docs.x.ai, ephemeral-tokens). Ver xai-efimera-v6.md.\n            self._b109_xai()\n            return\n',
        '        if eid == "B109":\n            # v37 (captura Pro): sin proposito -> xAI (como el cliente\n            # real, que llama sin ?purpose); read_aloud/xai/grok -> xAI.\n            # El proposito puede venir en el body; _read_body cachea.\n            purpose = query.get("purpose")\n            if purpose is None:\n                _payload, _ = self._read_json()\n                if isinstance(_payload, dict):\n                    purpose = _payload.get("purpose")\n            if purpose in (None, "read_aloud", "xai", "grok"):\n                self._b109_xai()\n                return\n')
replace(srv, '                "mock_ejemplo": {\n                    "MOCK": True,\n                    "client_secret": "[MOCK] clave efimera de ejemplo",\n                    "nota": "Ejemplo MOCK, nunca una clave real."}})',
        '                "mock_ejemplo": {\n                    "MOCK": True,\n                    "client_secret": "[MOCK] clave efimera de ejemplo",\n                    "value": "[MOCK] clave efimera de ejemplo",\n                    "expires_at": int(time.time()) + 300,\n                    "session": "[MOCK] sesion de ejemplo",\n                    "provider": "xai",\n                    "nota": "Ejemplo MOCK, nunca una clave real."}})')
replace(srv, '        # xAI responde {value, expires_at} (NO VERIFICADO en vivo; ver\n        # xai-efimera-v6.md §4.2). El cliente Dexter lee client_secret\n        # o value, así que se devuelven ambos con el mismo valor.\n',
        '        # xAI responde {value, expires_at}; VERIFICADO en vivo v37\n        # (captura Pro): la respuesta real lleva ademas session y\n        # provider ("xai"). El cliente Dexter lee client_secret o\n        # value, asi que se devuelven ambos con el mismo valor.\n')
replace(srv, '        out = {"ok": True, "client_secret": value, "value": value}\n',
        '        # v37 (captura Pro): la forma real incluye session + provider.\n        out = {"ok": True, "client_secret": value, "value": value,\n               "session": str(uuid.uuid4()), "provider": "xai"}\n')

# --- P4: tests ----------------------------------------------------------
tst = os.path.join(BASE, "tests", "test_server.py")
backup(tst)
replace(tst, 'self.assertIn("dexter-clon-backend-v36", hdrs["X-Dexter-Clon"])',
        'self.assertIn("dexter-clon-backend-v37", hdrs["X-Dexter-Clon"])', count=16)
replace(tst, '# La cabecera del clon ya dice v36.',
        '# La cabecera del clon ya dice v37.', count=16)
# El literal "28 tests" de realtime/README-realtime.md ya se
# corrigio en v35 (y el de run_tests.py en v34); no se toca.
replace(tst, '        self.assertEqual(impl, {"persistido": 209, "real_local": 71,\n                                "501_sin_clave": 2, "no_http": 4, "externo_501": 14,\n                                "sin_implementar": 5})',
        '        self.assertEqual(impl, {"persistido": 179, "real_local": 101,\n                                "501_sin_clave": 2, "no_http": 4, "externo_501": 14,\n                                "sin_implementar": 5})')
replace(tst, '        # Ticket inexistente -> 401, 0 B (B91a).\n        status, _, obj2, raw2 = self.jreq("GET", "/v1/events?ticket=" + "0" * 32)\n        self.assertEqual(status, 401)\n        self.assertEqual(len(raw2), 0)',
        '        # Ticket inexistente -> 401, 37 B con cuerpo real (B91a, v37).\n        status, _, obj2, raw2 = self.jreq("GET", "/v1/events?ticket=" + "0" * 32)\n        self.assertEqual(status, 401)\n        self.assertEqual(len(raw2), 37)\n        self.assertEqual(obj2, {"ok": False, "error": "INVALID_TICKET"})')
replace(tst, '    def test_18_billing_planes_y_trial(self):\n        status, _, obj, _ = self.jreq("GET", "/v1/billing/me")\n        self.assertEqual(status, 200)\n        precios = {p["plan"]: p["precio_mensual_usd"] for p in obj["planes"]}\n        self.assertEqual(precios, {"free": 0, "standard": 24, "pro": 54, "max": 180})\n        anuales = {p["plan"]: p["precio_anual_mensual_usd"] for p in obj["planes"]}\n        self.assertEqual(anuales, {"free": 0, "standard": 19, "pro": 43, "max": 144})\n        status, _, obj, _ = self.jreq(\n            "POST", "/v1/billing/change-plan", {"plan": "pro"})\n        self.assertEqual(status, 200)\n        status, _, obj, _ = self.jreq("GET", "/v1/billing/me")\n        self.assertEqual(obj["plan"], "pro")\n        status, _, obj, _ = self.jreq("POST", "/v1/billing/start-now", {})\n        self.assertEqual(status, 200)\n        self.assertEqual(obj["estado"], "trial")\n        self.assertEqual(obj["trial_dias"], 3)\n        self.assertIsNotNone(obj["trial_ends_at"])\n        status, _, obj, _ = self.jreq("POST", "/v1/billing/cancel", {})\n        self.assertEqual(obj["estado"], "cancelada")\n        status, _, obj, _ = self.jreq("POST", "/v1/billing/resume", {})\n        self.assertEqual(obj["estado"], "activa")\n        status, _, obj, _ = self.jreq(\n            "GET", "/v1/billing/change-preview?plan=max&interval=year")\n        self.assertEqual(obj["precio_mensual_usd"], 144)\n        # Correccion OTA (N03): el cliente usa POST para change-preview.\n        status, _, obj, _ = self.jreq(\n            "POST", "/v1/billing/change-preview", {"plan": "pro", "interval": "year"})\n        self.assertEqual(status, 200)\n        self.assertEqual(obj["precio_mensual_usd"], 43)\n        status, _, obj, _ = self.jreq("POST", "/v1/billing/checkout", {"plan": "max"})\n        self.assertEqual(status, 200)\n        self.assertTrue(obj["mock"])\n\n    # -- updater OTA',
        '    def test_18_billing_planes_y_trial(self):\n        # v37 (captura Pro): B196 devuelve el cuerpo trial Pro real\n        # (entitlements.status trial, plan pro; planes con price_usd\n        # 24/54/180 y annual.price_usd 228/516/1728). Ya NO refleja las\n        # mutaciones locales de suscripcion_dev (ver informe-v37).\n        status, _, obj, _ = self.jreq("GET", "/v1/billing/me")\n        self.assertEqual(status, 200)\n        self.assertEqual(obj["entitlements"]["status"], "trial")\n        self.assertEqual(obj["entitlements"]["plan"], "pro")\n        precios = {p["id"]: p["price_usd"] for p in obj["plans"]}\n        self.assertEqual(precios, {"standard": 24, "pro": 54, "max": 180})\n        anuales = {p["id"]: p["annual"]["price_usd"] for p in obj["plans"]}\n        self.assertEqual(anuales, {"standard": 228, "pro": 516, "max": 1728})\n        self.assertEqual(obj["entitlements"]["chat"]["per_week"], 1000)\n        # La maquina de estados local sigue en los endpoints propios.\n        status, _, obj, _ = self.jreq(\n            "POST", "/v1/billing/change-plan", {"plan": "pro"})\n        self.assertEqual(status, 200)\n        self.assertEqual(obj["plan"], "pro")\n        status, _, obj, _ = self.jreq("POST", "/v1/billing/start-now", {})\n        self.assertEqual(status, 200)\n        self.assertEqual(obj["estado"], "trial")\n        self.assertEqual(obj["trial_dias"], 3)\n        self.assertIsNotNone(obj["trial_ends_at"])\n        status, _, obj, _ = self.jreq("POST", "/v1/billing/cancel", {})\n        self.assertEqual(obj["estado"], "cancelada")\n        status, _, obj, _ = self.jreq("POST", "/v1/billing/resume", {})\n        self.assertEqual(obj["estado"], "activa")\n        status, _, obj, _ = self.jreq(\n            "GET", "/v1/billing/change-preview?plan=max&interval=year")\n        self.assertEqual(obj["precio_mensual_usd"], 144)\n        # Correccion OTA (N03): el cliente usa POST para change-preview.\n        status, _, obj, _ = self.jreq(\n            "POST", "/v1/billing/change-preview", {"plan": "pro", "interval": "year"})\n        self.assertEqual(status, 200)\n        self.assertEqual(obj["precio_mensual_usd"], 43)\n        status, _, obj, _ = self.jreq("POST", "/v1/billing/checkout", {"plan": "max"})\n        self.assertEqual(status, 200)\n        self.assertTrue(obj["mock"])\n\n    # -- updater OTA')
replace(tst, '        self.assertEqual(obj["reason"], "sin_feedback_configurado")\n',
        '        self.assertEqual(obj, {"ok": False, "reason": "too_new"})\n')
replace(tst, '        # /v1/events exento: la sonda SSE original no enviaba clave y\n        # el real devolvio 400 234 B (sin ticket) y 401 0 B (ticket\n        # malo), no MISSING_API_KEY (EventSource no envia cabeceras).\n        status, _, obj, raw = self.jreq("GET", "/v1/events", con_clave=False)\n        self.assertEqual(status, 400)\n        self.assertEqual(len(raw), 234)\n        status, _, _, raw = self.jreq(\n            "GET", "/v1/events?ticket=test-ticket-0001", con_clave=False)\n        self.assertEqual(status, 401)\n        self.assertEqual(len(raw), 0)',
        '        # /v1/events exento: la sonda SSE original no enviaba clave y\n        # el real devolvio 400 234 B (sin ticket) y 401 0 B (ticket\n        # malo), no MISSING_API_KEY (EventSource no envia cabeceras).\n        # CORREGIDO v37 (captura Pro): el 401 real lleva cuerpo\n        # {"ok":false,"error":"INVALID_TICKET"} (37 B).\n        status, _, obj, raw = self.jreq("GET", "/v1/events", con_clave=False)\n        self.assertEqual(status, 400)\n        self.assertEqual(len(raw), 234)\n        status, _, obj, raw = self.jreq(\n            "GET", "/v1/events?ticket=test-ticket-0001", con_clave=False)\n        self.assertEqual(status, 401)\n        self.assertEqual(len(raw), 37)\n        self.assertEqual(obj, {"ok": False, "error": "INVALID_TICKET"})')

test_65 = '''
    def test_65_silencio_189_dur195_v37_y_device_id_se_mantiene_y_k07_y_captura_pro(self):
        # v37 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por decimotercera vez consecutiva (v25, v26, v27,
        # v28, v29, v30, v31, v32, v33, v34, v35, v36, v37):
        # (a) [204,201, 205,201] s y (b) [202,864, 203,864] s por
        # fin.txt - ultimo POST; gap 18,623/18,334 s (en rango, sin
        # aviso; el minimo sigue 17,539 s de v24a); el device_id /
        # install_id se MANTIENE en 27af5841... (5a/6a pasada
        # consecutiva con el nuevo valor establecido en v35; causa
        # del cambio sigue NO VERIFICADA). Y K07 /v1/client solo
        # cambia el id de cliente anonimo efimero + timestamps
        # (normalizado byte-identico a v36); JWKS sin rotacion 22a
        # ventana; LM de K01 14:31:04 GMT (ORD, nueva generacion),
        # K02 misma LM 20:53:57 GMT (LAX, HIT); X-Clerk-Cell:
        # cell_01 se mantiene en las 5 respuestas Clerk; redaccion
        # Authorization: aplicada por 4a vez. Y el release de
        # /health sigue fc04fdd (verificado en vivo v37, sin
        # redespliegue). Y la captura Pro autenticada LLEGO (1.196
        # flujos): ~30 endpoints pasan a real_local con cuerpos
        # reales; B265-B269 siguen sin_implementar.
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v37.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "204,201", "202,864", "18,623", "18,334", "27af5841"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v37.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("cf71b1a6", "byte-id", "22", "14:31:04", "20:53:57", "Authorization", "X-Clerk-Cell"):
            self.assertIn(frag, doc_k07, frag)
        with open(os.path.join(base, "captura-pro-implementacion-v37.md"), encoding="utf-8") as f:
            doc_cap = f.read()
        for frag in ("1.196", "real_local", "B265", "sin_implementar"):
            self.assertIn(frag, doc_cap, frag)
        # Y el router sigue en 305: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 305)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        self.assertEqual(rb["B196"]["implementacion"], "real_local")
        self.assertEqual(rb["B47"]["implementacion"], "real_local")
        # La cabecera del clon ya dice v37.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v37", hdrs["X-Dexter-Clon"])


if __name__ == "__main__":

'''
test_66 = '''
    def test_66_captura_pro_cuerpos_reales_y_puerta_auth(self):
        # v37 (captura Pro): ~30 endpoints sirven cuerpos reales
        # autenticados; los 8 con puerta devuelven el 200 sin
        # autenticar sin Authorization y el cuerpo real con ella.
        # Sin Authorization (comportamiento preservado):
        status, _, obj, raw = self.jreq("GET", "/v1/me")
        self.assertEqual(status, 200)
        self.assertEqual(len(raw), 24)
        self.assertEqual(obj, {"ok": False, "user": None})
        status, _, obj, raw = self.jreq("GET", "/v1/integrations")
        self.assertEqual(status, 200)
        self.assertEqual(len(raw), 40)
        self.assertEqual(obj, {"ok": False, "error": "Not authenticated"})
        status, _, obj, raw = self.jreq("GET", "/v1/chat-assist")
        self.assertEqual(status, 200)
        # B47 no tiene puerta (no esta en S200_NO_AUTH): sirve el
        # cuerpo real siempre.
        self.assertEqual([f["feature"] for f in obj["features"]],
                         ["reading", "replies"])
        # Con Authorization: cuerpos reales (JWT no verificado en dev).
        auth = {"Authorization": "Bearer test-clon-v37"}
        status, _, obj, _ = self.jreq("GET", "/v1/me", headers=auth)
        self.assertEqual(status, 200)
        self.assertTrue(obj["ok"])
        self.assertEqual(obj["user"]["moderai_user_id"],
                         "2b26c000-8efc-4601-859e-430a8e582649")
        self.assertTrue(obj["user"]["onboarding_completed"])
        status, _, obj, _ = self.jreq("GET", "/v1/integrations", headers=auth)
        self.assertEqual(status, 200)
        self.assertEqual(len(obj["connections"]), 2)
        self.assertEqual(obj["connections"][0]["provider"], "spotify")
        self.assertFalse(obj["connections"][0]["connected"])
        status, _, obj, _ = self.jreq("GET", "/v1/integrations/settings", headers=auth)
        self.assertEqual(status, 200)
        self.assertEqual(len(obj["integrations"]), 7)
        status, _, obj, _ = self.jreq("GET", "/v1/chat-assist", headers=auth)
        self.assertEqual(status, 200)
        self.assertEqual([f["feature"] for f in obj["features"]],
                         ["reading", "replies"])
        self.assertEqual(obj["features"][0]["status"], "off")
        self.assertEqual(obj["session_id"],
                         "284269f0-2caa-4556-b551-39b730675601")
        # Estaticos (sin puerta):
        status, _, obj, _ = self.jreq("GET", "/v1/giveaways/state")
        self.assertEqual(obj, {"ok": True, "active": None, "last_ended": None})
        status, _, obj, _ = self.jreq("GET", "/v1/polls/state")
        self.assertEqual(obj, {"ok": True, "active": None, "last_ended": None})
        status, _, obj, _ = self.jreq("GET", "/v1/streams/active")
        self.assertFalse(obj["live"])
        self.assertEqual(obj["streams"], [])
        self.assertIn("T", obj["server_now"])
        status, _, obj, _ = self.jreq("GET", "/v1/timers/all", headers=auth)
        self.assertEqual(obj, {"ok": True, "timers": []})
        status, _, obj, _ = self.jreq("GET", "/v1/discord/status")
        self.assertFalse(obj["status"]["connected"])
        status, _, obj, _ = self.jreq("GET", "/v1/telegram/status")
        self.assertFalse(obj["connected"])
        self.assertIsNone(obj["channel"])
        status, _, obj, _ = self.jreq("POST", "/v1/desktop/obs-summary", {})
        self.assertFalse(obj["scene_changed"])
        status, _, obj, _ = self.jreq("POST", "/v1/desktop/obs-status", {"state": "ready"})
        self.assertFalse(obj["changed"])
        status, _, obj, _ = self.jreq("GET", "/v1/moderation/config", headers=auth)
        self.assertIsNone(obj["config"])
        status, _, obj, _ = self.jreq("POST", "/v1/diagnostics/report", {"kind": "session"})
        self.assertEqual(obj, {"ok": True})
        status, _, obj, _ = self.jreq("POST", "/v1/assistant-chat/summarize", {"messages": []})
        self.assertEqual(obj, {"ok": True, "summary": ""})
        status, _, obj, _ = self.jreq("GET", "/v1/rewards")
        self.assertEqual(obj["code"], "DEXMEDIA")
        self.assertIsNone(obj["earning"]["email"])
        status, _, obj, _ = self.jreq("GET", "/v1/stream-panel/automations")
        self.assertEqual(len(obj["items"]), 7)
        status, _, obj, _ = self.jreq("GET", "/v1/chat-assist/events")
        self.assertEqual(obj, {"ok": True, "rules": []})
        status, _, obj, _ = self.jreq("GET", "/v1/notes")
        self.assertEqual(obj, {"ok": True, "notes": []})
        status, _, obj, _ = self.jreq(
            "POST", "/v1/desktop/apps-snapshot",
            {"device_id": "e" * 32, "platform": "win32",
             "captured_at": "2026-12-06T20:46:48.837Z", "apps": []})
        self.assertEqual(obj["app_count"], 262)
        status, _, obj, _ = self.jreq("GET", "/v1/stream-panel/channel")
        self.assertEqual(obj["ok"], False)
        self.assertEqual(obj["code"], "not_connected")
        status, _, obj, _ = self.jreq("GET", "/v1/stream-panel/log")
        self.assertEqual(obj, {"ok": True, "entries": []})
        status, _, obj, _ = self.jreq("GET", "/v1/designer/library")
        self.assertEqual(obj, {"ok": True, "designs": []})
        status, _, obj, _ = self.jreq("GET", "/v1/designer/legacy")
        self.assertEqual(obj, {"ok": True, "overlays": []})
        status, _, obj, _ = self.jreq("GET", "/v1/assistant-settings")
        self.assertEqual(obj["settings"]["reply_length"], "short")
        self.assertEqual(obj["settings"]["notes"], "")
        status, _, obj, _ = self.jreq("GET", "/v1/analytics/channel")
        self.assertEqual(obj["platform"], None)
        self.assertEqual(obj["chart"]["points"], [])
        status, _, obj, _ = self.jreq("GET", "/v1/analytics/recent-streams")
        self.assertEqual(obj["platform"], None)
        self.assertEqual(obj["streams"], [])
        status, _, obj, _ = self.jreq("GET", "/v1/commands/placeholders", headers=auth)
        self.assertEqual(len(obj["placeholders"]), 30)
        status, _, obj, _ = self.jreq("GET", "/v1/workflows")
        self.assertEqual(len(obj["workflows"]), 1)
        self.assertEqual(obj["workflows"][0]["name"], "prep my stream")
        self.assertEqual(obj["workflows"][0]["id"],
                         "51054761-dab2-4a94-86f9-147224730a60")
        status, _, obj, _ = self.jreq("GET", "/v1/workflows/capabilities")
        self.assertEqual(len(obj["capabilities"]), 72)
        status, _, obj, _ = self.jreq(
            "GET", "/v1/workflows/51054761-dab2-4a94-86f9-147224730a60")
        self.assertEqual(status, 200)
        self.assertEqual(obj["name"], "prep my stream")
        status, _, obj, _ = self.jreq(
            "GET", "/v1/workflows/11111111-1111-4111-8111-111111111111")
        self.assertEqual(status, 404)
        self.assertEqual(obj["error"], "recurso_no_encontrado")
        status, _, obj, _ = self.jreq("GET", "/v1/reminders", headers=auth)
        self.assertEqual(obj, {"ok": True, "reminders": []})
        status, _, obj, _ = self.jreq("GET", "/v1/commands", headers=auth)
        self.assertEqual(obj, {"ok": True, "commands": []})
        status, _, obj, _ = self.jreq("GET", "/v1/tasks")
        self.assertEqual(obj, {"ok": True, "tasks": []})
        status, _, obj, _ = self.jreq("GET", "/v1/music/playlists")
        self.assertEqual(obj, {"ok": True, "playlists": []})
        # B48: PATCH con el cuerpo real de mi-uso (id="reading").
        status, _, obj, _ = self.jreq(
            "PATCH", "/v1/chat-assist/reading",
            {"expected_revision": 0,
             "patch": {"enabled": True, "paused": False},
             "scope": "persistent", "request_id": "test-v37"})
        self.assertEqual(status, 200)
        self.assertEqual(obj["feature"], "reading")
        self.assertEqual(obj["revision"], 1)
        self.assertEqual(obj["status"], "unavailable")
        self.assertTrue(obj["config"]["enabled"])
        # B47 refleja el override persistido.
        status, _, obj, _ = self.jreq("GET", "/v1/chat-assist", headers=auth)
        reading = [f for f in obj["features"] if f["feature"] == "reading"][0]
        self.assertEqual(reading["revision"], 1)
        self.assertEqual(reading["status"], "unavailable")
        # PATCH vacio: devuelve el objeto actual 200.
        status, _, obj, _ = self.jreq("PATCH", "/v1/chat-assist/reading", {})
        self.assertEqual(status, 200)
        self.assertEqual(obj["revision"], 1)
        # B246: preview real byte-identico al .mitm (16.301 B).
        status, _, obj, raw = self.jreq(
            "GET", "/v1/designer/templates/gta-scene-starting/preview")
        self.assertEqual(status, 200)
        self.assertEqual(len(raw), 16301)
        self.assertEqual(obj["width"], 1920)
        self.assertEqual(obj["height"], 1080)
        status, _, obj, _ = self.jreq(
            "GET", "/v1/designer/templates/no-existe/preview")
        self.assertEqual(status, 404)
        self.assertEqual(obj["error"], "recurso_no_encontrado")
        # B90: ticket con expires_in 60.
        status, _, obj, _ = self.jreq(
            "POST", "/v1/events/ticket", {"device_id": "f" * 32})
        self.assertEqual(status, 200)
        self.assertEqual(len(obj["ticket"]), 32)
        self.assertEqual(obj["expires_in"], 60)
        # B109 sin proposito -> xAI -> 501 sin XAI_API_KEY.
        status, _, obj, _ = self.jreq("POST", "/v1/realtime/client-secret", {})
        self.assertEqual(status, 501)
        self.assertEqual(obj["error"], "sin_clave_configurada")
        # N06: reason too_new.
        status, _, obj, _ = self.jreq("POST", "/v1/feedback/checkin", {})
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": False, "reason": "too_new"})


if __name__ == "__main__":

'''
replace(tst, '\n\nif __name__ == "__main__":', test_65, count=1)
replace(tst, '\n\nif __name__ == "__main__":', test_66, count=1)

# --- P5: README ---------------------------------------------------------
rdm = os.path.join(BASE, "README.md")
backup(rdm)
replace(rdm, "# Clon del backend de Dexter Copilot — v36",
        "# Clon del backend de Dexter Copilot — v37")
replace(rdm, "Tests 116/116, router 305/305.",
        "Tests 116/116, router 305/305. **v37 establece el silencio ≥189 s en ambas pasadas con DUR=195 por decimotercera vez consecutiva; release `/health` sigue `fc04fdd` (verificado en vivo 2026-12-06 21:06:36 UTC: uptime 25861 s, 71 B; sin redespliegue desde v36) y `/widgets/health` sigue en puerta + 404 NestJS 86 B (sin cambio)** — con cambio de comportamiento: la captura mitmproxy Pro autenticada LLEGO (cerrada 22:14 CET, 1.196 flujos, ~36 min, trial Pro hasta el 9 dic) y ~30 endpoints pasan de `inferido`/`persistido` a `observado`/`real_local` con cuerpos reales (B01/B07/B08/B37/B142/B152/B217/B221 con puerta por `Authorization`; B47/B48 con estado persistido; B246 con los 9 previews HTML reales; B196 con el cuerpo trial Pro; B90 con `expires_in: 60`; B91 401 con cuerpo `INVALID_TICKET`; B109 sin proposito -> xAI; N06 `too_new`): (a) [204,201, 205,201] s y (b) [202,864, 203,864] s desde el último POST; gap 18,623/18,334 s (en rango, sin aviso; mínimo sigue 17,539 s de v24a); el `device_id`/`install_id` se MANTIENE en `27af5841…` (5ª/6ª pasada consecutiva con el nuevo valor; causa del cambio de v35 NO VERIFICADA); lección v31/v32/v33/v34/v35/v36 aplicada: el cambio de `app-update.yml` a `.../prod` se hizo ANTES de la primera pasada, sin incidencia ni repetición; lección v37: ordenar multisets con `LC_ALL=C` al comparar entre versiones; sin outlier nuevo de latencia (OPTIONS máximo de la serie sigue 27,0 ms de v36b); propuesta: mantener DUR=195 en v38. Feed + Clerk 21ª ventana sin cambios reales de cuerpo (3.5.4 sigue, JWKS sin rotación, 22ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v36); LM de K01 14:31:04 GMT (ORD, nueva generación), K02 misma LM 20:53:57 GMT (LAX, HIT); `X-Clerk-Cell: cell_01` se mantiene en las 5 respuestas Clerk (cuerpos sin cambio, sin parche); redacción `Authorization:` aplicada por 4ª vez (K07, 1 línea; 0 `Authorization:` con valor en ningún fichero). Corrección: el INFORME de la captura decía que el preview gta-scene-starting medía 48.903 B — el `.mitm` dice 16.301 B (verificado). B265–B269 (AutoBlur), C07 y B178 siguen sin evidencia real (0 llamadas en la captura); la segunda captura (mi-uso, 1.132 flujos) y la del DIRECTO (en curso desde 22:27 CET) quedan para v38. Tests 118/118, router 305/305.")

print("Parche v37 aplicado: P1 spec (27 estado + 30 impl), P2 docs nuevos (3), P3 server.py (VERSION + gate + captura Pro), P4 tests (test_65 + test_66 nuevos), P5 README.")
