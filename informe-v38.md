# Informe v38 — clon Dexter backend

## Resumen

v38 implementa con evidencia las **dos capturas autenticadas que llegaron durante
la versión**: el **DIRECTO** (1.648 flujos, ~29 min, OBS en vivo, plataforma Kick)
y **mi-uso** (1.132 flujos, ~336 s, su propio uso sin filtro). Router **305 → 306**
(nuevo endpoint público `POST /public/invite/{slug}/click`, B270). **17 endpoints
pasan de inferido a observado; 20 pasan de impl persistido a real_local.**
Persistido 179 → 160; real_local 101 → 121; inferido 141; observado 165;
`sin_implementar` sigue en 5 (B265–B269, AutoBlur: 0 llamadas en las 3 capturas,
también con OBS en directo).

Cambios de comportamiento verificados: B90 genera tickets de **22 caracteres**
nanoid (`[A-Za-z0-9_-]`), no 32 hex (invención de v7 corregida con 5 muestras
reales); B146 con `Authorization` → 200 `{"ok": true}`, sin ella → 500
preservado; B198 `billing/portal` → 409 `NO_BILLING_ACCOUNT` (41 B) siempre;
B165 PUT con control de `expected_revision` (200 rev+1 / 409
`REVISION_CONFLICT` 40 B / 404 id desconocido); B48 devuelve el **objeto B47
completo** y `revision` **y** `generation` incrementan juntas en cada PATCH.
B91 200 real es **vacío (0 B, 0 eventos)** también en directo — se mantiene el
demo del clon y se documenta la divergencia confirmada. B196 sin cambio
(`chat.used` 6 es uso en vivo; el clon sirve 0 = valor de trial fresco).

Sesión 3.5.4 vs clon v37, DUR=195: **sin regresión, silencio ≥189 s en ambas
pasadas (14ª vez consecutiva)**; gaps 18,741/18,054 s (en rango; mínimo de la
serie sigue 17,539 s de v24a); `device_id`/`install_id` se mantiene en
`27af5841…` (7ª/8ª pasada). Feed + Clerk, 22ª ventana: **sin cambios reales de
cuerpo** (3.5.4; JWKS 23ª ventana sin rotación), pero **`X-Clerk-Cell: cell_01`
DESAPARECE de las 5 respuestas Clerk** (v37 lo tenía en 5; K03 nunca).
`/health` en vivo sigue `fc04fdd` (21:50:20 UTC, uptime 28.477 s).
**Tests 120/120 PASS** (68 servidor + 28 realtime + 24 STRICT_AUTH; nuevos
test_67 y test_68). Replay post-parche idéntico a v37: strict 270/8/18,
dev 112/166/18.

**Objetivo rector (javier, 2026-12-06 22:46 CET): CLON EXACTO 100% REAL E
IDÉNTICO, backend real y frontend iguales.** Techo honesto ya dicho: el código
fuente original, el código del backend y la DB real no existen en público y no
se pueden capturar — el clon es reconstrucción del comportamiento (respuestas
exactas) + el frontend ES el cliente real (mismo asar) apuntado al clon.
**Claves mañana (2026-12-06 22:55 CET):** javier dará las claves
(OpenAI/Inworld/xAI y, si quiere login real, su propia app Clerk) NUNCA por
chat: por variables de entorno / Secure Vault. Nunca su login de Dexter ni
contraseñas. El clon arranca sin ellas en modo local.

Llegadas tardías durante v38 (23:21 y 23:26 CET, fuera del router, §4.5):
javier pegó las URLs de callback OAuth de **Discord**
(`GET /discord/oauth/callback`, raíz, params code/state/iss/guild_id/permissions)
y **Twitch** (`GET /auth/twitch/callback`, raíz, params code/scope/state).
Los `code` son de un solo uso, caducan en ~10 min y necesitan el client secret
de Dexter — no reutilizables, **no se guarda ningún valor**. Documentadas, sin
inventar respuesta; candidatas a v39 como entradas documentadas. La lista
exacta de 32 scopes de Twitch queda citada como anotada en
`ENTRADA-v26-captura.md`, pero ese fichero (mtime 21:13, anterior a las URLs)
no la contiene en este workspace — **NO VERIFICADO en v38, no se listan scopes
que no se hayan visto**.

## 1. Bloque 1 — sesión packed 3.5.4 vs clon v37 (dos pasadas, DUR=195)

Setup: `cliente-local/sesion-v38/` copiado de sesion-v37. El primer `cp -a` se
detuvo a mitad de copia en silencio (solo `packed/resources/` y luego solo
parte de `packed/`); corregido con copias por entrada +
`rsync -a --no-owner --no-group sesion-v37/packed/ sesion-v38/packed/` —
lista de ficheros idéntica, 318M, asar md5 `a33e5397c9acb2d3104e779c8694d2d7`,
binario Dexter md5 `272f33ab818d012fe1ca0bfafb8f1a8a`. Lección: el `cp -a`
también destruyó `analiza-sesion.py`/`normaliza-electron.py` por un `sed >
fichero` sobre el mismo fichero en mi bucle de renombrado — restaurados desde
sesion-v37 con sed a `.tmp` primero. `app-update.yml` cambiado a
`http://127.0.0.1:18087/prod` antes de la pasada (a) y restaurado a `/updater`
después de la (b) (diff limpio vs `app-update.yml.v38-backup`). Primer intento
de la pasada (a) FALLIDO (Electron murió en <10 s, `packed/Dexter: No such
file or directory`, electron.log de 1 línea) — logs preservados como
`logs/V38-passthrough-FALLIDO-cp-incompleto/`; re-ejecución limpia.

- **Pasada (a) 21:53:06–21:56:39 UTC** (clon v37 PID 18280, sin clave):
  1er manifiesto +8,253 s, 2º +26,994 s, **gap 18,741 s**; silencio
  **[203,922, 204,922] s**; última línea Chromium +200,346 s tras el último
  POST; Electron vivo en los 14 muestreos; `device_id`/`install_id`
  **27af5841… mantenido (7ª pasada)**. Sondas (a) 12/12 byte-idénticas a v37
  salvo la cabecera de versión v36→v37.
- **Pasada (b) 21:57:44–22:01:17 UTC** (clon v37 PID 19382, CON la clave
  fallback real extraída de main.js solo en memoria, sha256[:8] `933ad702`,
  longitud 14, valor nunca mostrado — mismo método que el sondeo
  `get_api_key()`): 1er manifiesto +7,879 s, 2º +25,933 s, **gap 18,054 s**;
  silencio **[204,310, 205,310] s**; última línea Chromium +201,067 s;
  Electron vivo en los 14 muestreos; `device_id` **27af5841… mantenido
  (8ª pasada)**. Sondas (b) 13/13 byte-idénticas a v37b (diff limpio).
- Ambas: manifiesto OTA ×2 (65.621 B, md5 `236079a2…`), `ui-updates` 200 con
  `app_version` 3.5.4, `channel: "prod"`, `reason: 'main_mismatch'`,
  364 ficheros, 52.408.703 bytes; `access/status` 200, 48 B exactos;
  `electron.log` 94 líneas, `proxy.ndjson` 7 eventos; 26 líneas ERROR,
  0 sentry, `music warmup skipped` 1; AutoBlur en frío 0 intentos.
  `state.json` final:
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`.
  Multiset Electron (a) vs (b) 0 líneas; vs v37a/v37b idéntico salvo las 4
  líneas de ruta (sesion-v37→sesion-v38) — comparado con
  `normaliza-electron.py` + `LC_ALL=C sort`. Eventos proxy idénticos. Gap
  mínimo de la serie sigue 17,539 s (v24a); gaps en rango, sin re-apertura
  de la clasificación de v19 (el gap es el único criterio; 2ª consulta
  absoluta en banda 25,34–30,00 s). **Silencio ≥189 s establecido en ambas
  pasadas — 14ª vez consecutiva.** Probes post-sesión AutoBlur/B269/C07 6/6
  con los shas de v20–v37 (B265 49f86dea, B266 99284e92, B267 939e19a6,
  B268 49cc7f60, B269 00c4992f, C07 5f82b1bb). `sesion-v37/` intacto. Clon (b)
  parado por PID exacto 19382; puerto 18087 libre; server.py md5 intacto.
- Latencias (a): ui-updates 154,0 ms, access/status 167,7 ms, OPTIONS
  2,5 ms. Latencias (b): ui-updates 551,8 ms (nuevo máximo de la serie,
  era 222,4 ms en v37a — solo latencia, sin efecto), access/status
  105,7 ms, OPTIONS 1,8 ms. Líneas de log del clon: (a) 19, (b) 27
  (13 sondas + 5 sesión + 6 probes autoblur + 3); 5 líneas en la ventana
  de sesión en cada pasada. electron.log 92 líneas no vacías en ambas.
- Detalle completo en `cliente-local/sesion-v38/informe-sesion-v38.md` y
  `silencio-189-v38.md`.

## 2. Bloque 2 — feed R2 + Clerk, vigesimosegunda ventana: sin cambios reales de cuerpo; `X-Clerk-Cell` desaparece

Ventana 2026-12-06 21:55:29–21:55:36 UTC. 11/11 sondas, sin cambio de cuerpo.
Feed sigue 3.5.4 (no hay 3.5.5): latest.yml 357 B `dcee3111`,
latest-mac.yml 864 B `a7fb4f23`, manifiesto 65.621 B `8015aa08`,
latest-linux.yml 404 27.150 B `62c1c0b2`, HEAD instalador
`Content-Length: 115048880`, mismo ETag/LM.

- K01 JWKS 450 B `5d8dd15b` — **23ª ventana sin rotación**; LM
  `Sun, 06 Dec 2026 18:39:38 GMT` (nueva generación; v37: 14:31:04 GMT,
  ORD), PoP LAX, `CF-Cache-Status: HIT`. K02 environment 9.510 B raw
  `17a4a508` — LM `Sun, 06 Dec 2026 21:55:30 GMT` (nueva generación; v37:
  20:53:57 GMT), PoP SJC, `CF-Cache-Status: EXPIRED`. K03 bundle 5.125.12
  320.433 B `905c8681`, mismo ETag. K08 404 19 B `b16e1576`, K09 302 74 B
  `15591e66` (misma Location).
- K07 `/v1/client` 300 B, raw sha `a12b4481e17a…` (v37 `cf71b1a6beb1`) —
  solo el id efímero (`client_3N7J7ZQ3DbmfrO7PY3SkRnhuhnC` →
  `client_3N7NQxQGeeBDGgnFD1pCbErUMIm`) + timestamps (1796592005181 →
  1796594133490); **normalizado byte-idéntico a v37**.
- **CAMBIO: `X-Clerk-Cell: cell_01` DESAPARECE de las 5 respuestas Clerk**
  (estaba en K01/K02/K07/K08/K09 en v37; K03 nunca lo tuvo; v38: 0 en los
  6 ficheros). Cuerpos sin cambio; el clon nunca sirvió `X-Clerk-Cell`
  (solo mencionado en un comentario de server.py), así que sin parche.
  La nueva generación de K02 (EXPIRED, SJC) tampoco lo trae — probable
  retirada de la cabecera por parte de Clerk. Vigilar en la próxima
  ventana si vuelve.
- Redacción: NEL + set-cookie redactados en 6/6 ficheros Clerk; líneas
  preservadas 34/34/23/35/26/25 (K01/K02/K07/K08/K09 pierden 1 línea cada
  uno por el `X-Clerk-Cell` perdido; K02 pierde además `Age:` al pasar a
  EXPIRED; v37 era 35/36/23/36/27/26); solo K07 tiene una línea real
  `Authorization:` redactada (1, el JWT anónimo efímero del cliente);
  0 `Authorization:` con valor en ningún fichero (`grep Bearer`/`eyJ`:
  0). `pk_live` en K03 = 1 (prefijo literal, sin valor).
- Comparación vs clon v37 (puerto 18097, PID 19144, parado después;
  puerto libre): **16/16 rutas byte-idénticas a la comparación de v37**.
  `/prod/latest-linux.yml`: clon 404 NestJS 93 B vs R2 404 propio
  27.150 B (situación conocida, sin parche).
- Detalle en `feed-clerk-v38/informe-feed-clerk-v38.md` y
  `k07-efimero-v38.md`. Trabajo en `feed-clerk-v38/` (scripts copiados de
  v37 con sed; corregidas etiquetas obsoletas en `compara-clon-v38.py`:
  "clon v35"→"clon v37", "dexter-clon-backend-v34"→"dexter-clon-backend-v37").

## 3. Bloque 3 — verificación en vivo de `/health`: release sigue `fc04fdd`

2026-12-06 21:50:20 UTC: raíz `/health` → 200,
`{"status":"ok","api_version":"v1","uptime_s":28477,"release":"fc04fdd"}`.
Release sigue `fc04fdd`; sin parche en este punto. `/widgets/health` sin
clave → 401, 38 B. (Nota: `/v1/health` devuelve `MISSING_API_KEY` — el
`/health` real está en la raíz, no en `/v1`.)

## 4. Bloque 4 — capturas del DIRECTO + mi-uso: implementadas en v38

### 4.1 El directo (llegó durante v38)

`captura-pro/dexter-directo.mitm`, 14.592.912 B, md5
`5e31803045f875eb0abe706846e1f71f` (verificado idéntico al del PC). Cerrado y
analizado 2026-12-06 23:00 CET. Análisis: `INFORME-dexter-directo.md`
(189 líneas), `flows-directo.json` (1.648 flujos), `muestras-directo.json`,
scripts `analizar-directo.py`, `analizar-directo-fase2.py`,
`scrub-directo.py`. PC restaurado (mitmdump pid 12112 parado, proxy WinINET
restaurado ProxyEnable=0/127.0.0.1:9000/<-loopback>, CA thumbprint `533BE360…`
borrada, Dexter vivo y logueado, OBS 0 procesos).

**1.648 flujos, ~29 min 26 s (1.765,9 s), 0 sin respuesta, 0 websockets**:
backend 1.567 + Clerk 79 + accounts 2. Métodos OPTIONS 743, GET 635,
POST 270. 112 endpoints Dexter distintos (59 no-OPTIONS).

- **AutoBlur: NO — 0 en las 3 capturas, también con OBS en directo.**
  screen-watch NO (B178 0, aunque el payload reporta dimensiones
  `screen_watch_*`), ui-updates NO, C07 NO, access/status NO →
  **device_id sigue sin verificar**. Plataforma del directo: **Kick**
  (`kick_not_connected`, twitchConnected false). **VOZ: 0 flujos directos
  a OpenAI/Inworld/xAI, 0 websockets** — el audio/WSS no pasa por el proxy
  WinINET y no es capturable por este método; pero el lado backend de la voz
  SÍ quedó: transcript-turn 36×, realtime/usage 22×, realtime-context 9×,
  dexter-chat/lines 3×. **24 endpoints observados por primera vez**
  (stream-health 68×, chat-stats 51×, transcript-turn, realtime/usage,
  dexter-chat/thread 11×, went-live, setup-snapshot, scan, moment,
  stream-health 60fps 0% dropped, obs-summary 32×). **1 endpoint NUEVO vs
  router 305: POST /public/invite/{slug}/click → 200** (router pasa a 306).
  **119 endpoints distintos observados en las 3 capturas.** La vía AutoBlur
  ya no es el directo: es cuenta/backend (trial sin créditos comprables);
  siguiente prueba sería Pro de pago + horas compradas, decisión y gasto
  de javier.
- B01 /v1/me 108×, B196 billing/me 25× (trial Pro, voice.allowed true,
  chat 6/1000), B244 templates byte-idéntico (3ª vez), B109 client-secret
  xAI 1×, B90 ticket 2×, B91 events 3× (401×2 → 200).

### 4.2 Mi-uso (ya en disco)

`captura-pro/mi-uso-trafico.mitm`, 13.886.835 B, md5 `a51ee93f…`, 1.132
flujos, ~336 s. Extractor `captura-pro/extrae-mi-uso-v38.py` →
`captura-pro/muestras-mi-uso-v38.json` (guardado, redactado).

- **B198 POST /v1/billing/portal → 409, 41 B,
  `{"ok": false, "error": "NO_BILLING_ACCOUNT"}`, 5× idéntico**,
  request `{}` (2 B). Trial sin suscripción.
- **B165 PUT /v1/workflows/{id}** (ya en router, estado observado, impl
  persistido): 200×1 + 409×1. Request: objeto workflow completo con
  `expected_revision: 1`, name, description, enabled, steps (Steam open_app
  + music lofi chill, provider built_in, volume 20), cooldown_seconds 60,
  privileged_actions_acknowledged false, trigger_type voice_phrase,
  trigger_phrase "prep my stream". Respuesta 200:
  `{"ok": true, "workflow": {...}}` revision 1→2, `risk_level: "medium"`,
  `trigger_phrase_normalized: "prep my stream"`, `trigger_event: null`,
  `trigger_event_config: {}`, `trigger_last_fired_at: null`,
  `execution_device_id: null`, `schema_version: 1`, created_at
  `2026-12-06T18:56:05.14+00:00`, updated_at `2026-12-06T21:17:33.148+00:00`.
  Respuesta 409: 40 B `{"ok": false, "error": "REVISION_CONFLICT"}` cuando
  expected_revision (1) ≠ actual (2). Workflow plantilla en
  `datos/captura-pro-bodies.json`: B162 `{"ok": true, "workflows": [...]}`, B164
  el objeto workflow directamente; revision 1, enabled false, name
  "prep my stream", id placeholder `51054761-dab2-4a94-86f9-147224730a60`
  (`CP_UUID_WORKFLOW`).
- **B48 PATCH /v1/chat-assist/reading — 2 muestras, semántica exacta**
  (request `{expected_revision, patch, scope: "persistent",
  request_id: <uuid>}`): muestra 1 expected_revision 0, patch
  {enabled: true, paused: false} → 200, la respuesta es el objeto B47
  COMPLETO `{ok, available, personality: "npc", session_id, features:
  [reading rev 1 gen 1, replies rev 0 gen 1]}`; muestra 2 expected_revision
  1, patch {enabled: false} → reading rev 2 gen 2, status "off". Es decir:
  **revision Y generation incrementan juntas en cada patch; la respuesta es
  el objeto completo, no la feature sola**. Plantilla B47: reading rev 0
  gen 0 status off enabled False; replies rev 0 gen 1 status off enabled
  False. Config completa de la feature: ask_streamer true, ask_streamer_when
  "", stream_warnings true, mode "selected", paused false, enabled
  (parcheado), live_only true, instructions "", speak_replies false;
  `effective` refleja config; `override: null`, `engine_owner: "v2"`,
  `legacy_rules: []`, `broadcaster_id: ""`, scope persistent. El caso
  `expected_revision` distinto (¿409?) sigue NO observado — NO se implementa
  409 para B48; se mantiene el comportamiento v37 (ignorar
  expected_revision) y se documenta como NO VERIFICADO.
- Clerk POST `/v1/client/sessions/{id}/tokens` (11×) + `/touch` (9×):
  Clerk, no backend — documentado, no en el router. B109 en mi-uso: 1× 200,
  forma real, provider xai, expires_at 1796592120.
- Mi-uso: B01 120×, B196 45× misma forma trial Pro, B244 byte-idéntico,
  B90/B91 0 en esta ventana. AutoBlur, C07, ui-updates, screen-watch,
  access/status siguen en 0.

### 4.3 Evidencia del directo extraída e implementada

Extractor `captura-pro/extrae-directo-v38.py` →
`captura-pro/muestras-directo-v38.json` (guardado; valores de ticket
redactados a `<ticket-22>`, contexto largo de B73 sustituido por nota de
forma + longitud; verificado 0 valores de ticket restantes). Muestras
redactadas del otro coordinador en `captura-pro/muestras-directo.json`
(claveadas por "METHOD /path" bajo `muestras`).

- **B90 formato de ticket — REAL: 22 caracteres, [A-Za-z0-9_-]
  (estilo nanoid)**, verificado con 5 muestras (3 en captura Pro + 2 en
  directo, todas de 22 caracteres, expires_in 60). El clon con 32-hex
  (`secrets.token_hex(16)`) era una invención de v7, nunca verificada
  contra el formato real. Respuesta con ticket de 22: 61 B
  (`{"ok":true,"ticket":"<22>","expires_in":60}`). Corregido en v38:
  tickets de 22 caracteres del alfabeto [A-Za-z0-9_-].
- **B91 stream 200: 0 bytes, 0 eventos** en el directo (1× 200,
  `resp_bytes: 0`, `events: []`) — el stream real NO envía nada en una
  ventana tranquila ni en directo. Decisión: SE MANTIENEN los eventos demo
  del clon (connected/heartbeat/ejemplo/fin) — necesarios para test_17 y
  para probar que SSE funciona — y se documenta la divergencia confirmada
  (el real no envía nada en ventana; los eventos demo son una fabricación).
  No se cambia a stream vacío.
- **B196 directo**: 2.381 B, idéntico a la plantilla v37 salvo `chat.used`
  6 (uso dinámico; el clon sirve 0 = valor de trial fresco, documentado)
  y un artefacto de redacción del plan-id en mi extracción.
  `voice.allowed: true`. SIN cambio en B196.
- **B146 POST /v1/notifications/{id}/read**: directo (CON Authorization +
  X-API-Key) → 200 `{"ok": true}` (11 B); sondeo (sin sesión) → 500
  INTERNAL_ERROR 37 B sistemáticamente. El clon servía 500 siempre (set
  S500). Corrección: puerta por presencia de Authorization — con Auth →
  200 `{"ok": true}`; sin ella → 500 preservado (test_29 afirma el 500
  sin auth). Ambigüedad documentada: hipótesis alternativa es id-existe
  (el sondeo usó un id fabricado, el directo uno real) — NO VERIFICADO; la
  puerta por auth sigue el patrón de dualidad establecido. B147
  (`POST /v1/notifications/read-all`, sin {id}), B148
  (`POST /v1/notifications/{id}/dismiss`), B149
  (`POST /v1/notifications/dismiss-all`) siguen 500 siempre (sin evidencia).
- **B270 invite/click**: SIN Authorization, SIN X-API-Key — endpoint
  realmente público. 200 `{"ok": true}` (2×). Ruta
  `/public/invite/{slug}/click`, sin prefijo `/v1`; slug observado
  `DEXMEDIA`.
- Muestras del directo (coordinador): B109 forma, B196 cuerpo trial
  completo (§5.1), estructura de request de realtime/usage (14 campos incl.
  `screen_watch_*`, modelo `grok-voice-latest`, respuesta `{"ok": true}`),
  respuesta de scan (view.classification kick_not_connected etc.),
  went-live req `{live, started_at}` resp `{"ok": true}`, setup-snapshot
  resp `{"ok": true, "stored": true, "reason": null}`, moment resp
  `{"ok": true, "speak": true, "reason": null, "key": "go_live:29943210"}`,
  moment/heard resp `{"ok": true}`, respuesta completa de
  stream-health/snapshot (echo + campos de diagnosis), obs-summary
  req/resp, obs-status req/resp, rewards/chat resp, transcript-turn
  req/resp, dexter-chat/lines req/resp, invite/click resp.
- Mi extracción (`muestras-directo-v38.json`, claves `B04_onboarding_progress`,
  `B114_state`, `B73_rtctx_sm`, `B112_prep`, `B132_chat_stats`,
  `B133_stream_stats`, `B70_rtctx_dexter`, `B59_transcript_turn`,
  `B90_ticket`, `B91_sse_200`, `B196_billing_me`, `B146_notif_read`,
  `N05_thread`): B04 onboarding-progress 1.896 B (respuestas personales
  dentro — nombre "Media", plataformas ["kick"], categorías ["valorant"],
  found_via "tiktok" — NEUTRALIZADAS en el clon: se sirven los estados de
  paso + timestamps observados, respuestas neutralizadas a name "",
  platforms [], categories [], found_via "", name_saved "",
  workflow_prep → placeholder CP_UUID_WORKFLOW); B112 prep 321 B
  (title/category redactados = título/categoría del stream de javier → se
  sirven null; twitch/kick "not_connected", sameTitleStreak 0, dexterMod
  off/0 reglas, recipe [], timers 0); B114 state 1.973 B (view idéntica a la
  del scan; `guess: "mostly valorant"` → null; ids de question/play →
  UUIDs placeholder fijos); B132 chat-stats 145 B
  `{"ok": true, "live": false, "platform": null, "total_messages": null,
  "unique_chatters": null, "msgs_per_min": null, "updated_at": <ahora Z>}`;
  B133 stream-stats 169 B (mismo patrón, `live: false`, todo nulls); B70
  dexter-context 429 B (cadena generada literal para el estado desconectado
  — copia propia del producto Dexter, sin datos personales); B73
  stream-manager context 6.920–7.043 B (contexto largo generado por usuario
  con hechos personales — NO reproducible; el clon sirve
  `{"ok": true, "stream_manager": ""}` y lo documenta); N05 thread 415/380 B
  (thread idle, last_seq 46/47, items con sus mensajes — el clon sirve
  thread vacío: `{"ok": true, "thread": {"id": <placeholder>, "status":
  "idle", "last_seq": 0}, "items": [], "run": null}`; B104 lines devuelve
  written true sin acumular el thread — gap documentado); B59
  transcript-turn resp `{"ok": true}` (11 B), req `{role, text, turn_id,
  kind}` (role user/assistant, kind user/frontal, turn_id
  `voice:<uuid>:user|frontal`); B146 `{"ok": true}`; B90 61 B.
- B114/B113 view (literal de las muestras): classification
  `{flow: "kick_not_connected", streams: "yes", platform: "kick",
  twitchConnected: false, platformConnected: false, streamPlatforms: [],
  software: "obs_connected", size: "unknown", flags:
  ["kick_not_connected"]}`; intro_open true; intro
  `{status: "not_started", offers: 1, last_offer_at:
  "2026-12-06T19:16:40.939Z", finished_at: null, touched_at:
  "2026-12-06T19:16:40.939Z"}`; answers {}, goal null; 6 preguntas
  (campos id/field/topic/guess): kick_why, goal, schedule, format (guess
  "mostly valorant" → null), help_wanted, vibe; 1 play (prioridad 100,
  noticed "Kick isn't connected to Dexter.", offer "Say what connecting
  unlocks (seeing chat, thanking followers, setting the title and category)
  and offer to open the connection page with open_app_page."); plan
  `{at: "2026-12-06T20:16:57.410Z", mode: "daily", focus: null, today:
  "Connect Kick so titles, chat and thanks become possible on the next
  stream.", prep: []}`; findings [], preparing false, launch_moment null,
  slots [], schedule null, followers null; scanned_at: scan
  "2026-12-06T21:29:41.025Z" (Z+ms), state "2026-12-06T21:29:41+00:00"
  (sin fracción). B113 añade `"missing": []` en el nivel superior. B04
  timestamps (observados, fijos en el clon): started_at
  2026-12-06T18:54:52.439+00:00, completed_at 2026-12-06T18:58:55.409+00:00,
  pasos begin/welcome completed, twitch/obs/socials/discord/telegram/
  notifications skipped, behavior/ready completed, interaction pending;
  state.moment "plan", moment_at "2026-12-06T18:56:28.401Z",
  created.skipped ["connect", "design", "routine"], voice_try {v: 1, ab:
  "tests", can: true, why: null}, routine_scene_bound/false,
  routine_scene_fallback false; resume_step "ready".
- B57 stream-health/snapshot (68×): request `{snapshot: {captured_at,
  obs_connected, obs_streaming, obs_recording, target_fps, actual_fps,
  target_bitrate_kbps, actual_bitrate_kbps, output_bytes,
  output_skipped_frames, output_total_frames, dropped_frames_percent,
  output_congestion, bitrate_stability, current_resolution, encoder,
  overall_status, issue_flags}}`; muestra: obs_streaming true, target_fps
  60, actual_fps 60, dropped 0, overall_status "healthy", resolución
  "1920x1080", encoder "obs_x264", output_bytes 91, output_total_frames 5,
  output_congestion 0.048. Respuesta snapshot: id/user_id (redactados),
  stream_id null, captured_at convertido a +00:00, fps_health "good",
  bitrate_health "unknown", dropped_frames_health "good", overall_status
  "unknown", likely_issue "insufficient_data", recommendation_summary "I
  need a few more seconds of live stream data before judging health.",
  created_at +00:00 con microsegundos, congestion_health "good",
  recent_dropped_frames_percent null, lifetime_dropped_frames_percent 0,
  avg/min/max_bitrate_60s null, bitrate_jitter_ratio null, diagnosis_score
  0, diagnosis_confidence "low", diagnosis_evidence {encoder, fps_ratio 1,
  actual_fps 60, target_fps 60, bitrate_ratio null, avg/max/min_bitrate_60s
  null, output_congestion 0.048, current_resolution, actual/target_bitrate_kbps
  null, bitrate_jitter_ratio null, target_bitrate_trusted false,
  recent_dropped_frames_percent null, lifetime_dropped_frames_percent 0},
  recommendation {action: "wait_for_more_data", summary: la misma};
  raw_snapshot = echo exacto del request; la snapshot de respuesta NO tiene
  output_bytes ni issue_flags. Umbrales (fps ratio ≥0,9, dropped==0,
  congestion <1) NO VERIFICADOS (una sola muestra sana).

### 4.4 Mapeo inventario del directo → router

51 emparejados, 51 sin emparejar (de los cuales 50 son preflights OPTIONS +
1 genuinamente nuevo, B270):

- Estado inferido→observado (17): B04, B104, B110, B112, B113, B114, B116,
  B117, B118, B119, B132, B133, B193, B57, B70, B73, B198.
- Ya observado, impl persistido→real_local: B59, N05.
- Nuevo endpoint B270: POST /public/invite/{slug}/click, estado observado,
  impl real_local, local true → router 305→306.
- Lista completa impl persistido→real_local (20): B04, B104, B110, B112,
  B113, B114, B116, B117, B118, B119, B132, B133, B193, B57, B59, B70, B73,
  N05, B165, B270.
- Cuentas resultantes (verificadas tras el parche): endpoints-estado.json
  persistido 179−19=160, real_local 101+20=121, 501_sin_clave 2, no_http 4,
  externo_501 14, sin_implementar 5 (suma 306); por_estado inferido
  158−17=141, observado 147+17+1=165. endpoints.json totales por_estado
  inferido 159→142, observado 146→164 (deriva U01 de 1 preexistente, sin
  tocar). Rutas locales 282→283, sin_local se mantiene en 23. Totales spec:
  endpoints 306, por_grupo backend 280, por_metodo POST 154, con_literal
  300, sin_literal 6.

### 4.5 Llegadas tardías: callbacks OAuth de Discord y Twitch (fuera del router)

- **2026-12-06 23:21 CET** — javier pegó la URL del callback OAuth de
  Discord del backend: **nuevo endpoint fuera del router:
  `GET /discord/oauth/callback`** (raíz, sin /v1; params
  code/state/iss/guild_id/permissions). El `code` es de un solo uso, caduca
  en ~10 min y necesita el client secret de Discord de Dexter — no
  reutilizable, **no se guarda ningún valor**. Anotado en
  ENTRADA-v26-captura.md para la v26 (ruta documentada, sin inventar
  respuesta).
- **2026-12-06 23:26 CET** — javier pegó la URL del callback OAuth de
  Twitch: **nuevo endpoint fuera del router: `GET /auth/twitch/callback`**
  (raíz, sin /v1; params code/scope/state). Mismo tratamiento del `code`
  (un solo uso, secreto de Twitch de Dexter, sin valores guardados).
  **Hallazgo útil: la lista exacta de 32 scopes que Dexter pide a Twitch**
  (chat, moderación, canal, bits, predicciones, hype train…) — anotada en
  ENTRADA-v26-captura.md para la integración de Twitch del clon.
- Ninguno de los dos entra en el router v38: **no se observó ninguna
  respuesta** (solo la URL pegada por javier) e inventar una violaría la
  regla de precisión. La lista de 32 scopes citada queda **NO VERIFICADA en
  v38**: el fichero ENTRADA-v26-captura.md en este workspace tiene mtime
  21:13 (anterior a ambas URLs) y no contiene ni "callback" ni la lista de
  scopes — no se listan scopes que no se hayan visto. Candidatos a v39
  como entradas documentadas (sin_implementar) o, si llega una captura del
  callback, con respuesta real.

## 5. Parches aplicados (coordinador)

Generador `tools/gen-parche-v38.py` (derivado del patrón
`tools/gen-parche-v37.py`; deriva `aplicar-parche-v38.py` desde
`aplicar-parche-v37.py`, 759 líneas; P1 líneas 70–106, P2 108–467,
P3 468–500, P4 501–750, P5 751–759; helpers `backup()`/`replace()` en
54–67). Generado `aplicar-parche-v38.py` (1.172 líneas).

- P1 spec: B270 nuevo + 17 cambios de estado + 20 de implementación.
- P2 docs nuevos (4): `silencio-189-v38.md`, `k07-efimero-v38.md`,
  `mi-uso-implementacion-v38.md`, `directo-implementacion-v38.md`.
- P3 server.py (VERSION + gate + directo + mi-uso).
- P4 tests (test_67 + test_68 nuevos).
- P5 README.
- Nuevo set `CAPTURA_DIRECTO_ESPECIAL` + método
  `_captura_directo(eid, params, query)` despachado en `_especial`:
  {B04, B104, B112, B113, B114, B116, B117, B118, B119, B132, B133, B193,
  B57, B59, B70, B73, N05, B270} (18 ids). `_captura_pro` intacto salvo la
  corrección B48/B47 y B165. B165 añadido a `CAPTURA_PRO_ESPECIAL` **y a
  `ESPECIAL`** (ver §10: la primera aplicación lo dejó fuera de ESPECIAL y
  el PUT caía en `_generico`).
- B165: en `_captura_pro` (familia workflows): rid ≠ CP_UUID_WORKFLOW →
  404 recurso_no_encontrado; carga el workflow actual (plantilla B164 +
  override guardado, kind "workflows", id CP_UUID_WORKFLOW);
  `expected_revision` presente y ≠ revisión actual → 409
  `{"ok": false, "error": "REVISION_CONFLICT"}` (40 B compacto); si no,
  aplica los campos del request (name, description, enabled, steps,
  cooldown_seconds, privileged_actions_acknowledged, trigger_type,
  trigger_phrase; trigger_phrase_normalized = trigger_phrase en minúsculas),
  revision += 1, updated_at = ahora (+00:00), mantiene created_at/
  schema_version 1/risk_level "medium"/trigger_event null/
  trigger_event_config {}/trigger_last_fired_at null/execution_device_id
  null; respuesta 200 `{"ok": true, "workflow": {...}}`. Sin
  expected_revision → aplica sin comprobar (no verificado, documentado).
  B162/B164 también aplican el override guardado (como B47 hace con las
  features).
- B198: en `_billing`, POST /v1/billing/portal → 409
  `{"ok": false, "error": "NO_BILLING_ACCOUNT"}` (41 B compacto) SIEMPRE
  (el clon nunca tiene cuenta de facturación Stripe; la URL de portal de un
  usuario de pago no es verificable). El `suscripcion_dev()` por defecto es
  estado 'activa'/plan 'free' — NO se puerta sobre él.
- Corrección B48/B47 (en `_captura_pro`): devuelve el objeto B47 COMPLETO
  (no solo la feature); al parchear, revision += 1 Y generation += 1;
  `effective` = config; persiste generation en el store
  `chat_assist_feature`; B47 aplica también el override de generation.
  Nuevo helper `_cp_ahora_iso_off()` que devuelve
  `%Y-%m-%dT%H:%M:%S.%f+00:00` (microsegundos, +00:00) para updated_at de
  B48/B165 (las muestras reales usan +00:00; la muestra B48 tiene 6 dígitos
  fraccionarios, la B165 3). `_send_json` usa separadores compactos
  `(',', ':')` — verificado: NO_BILLING_ACCOUNT compacto = 41 B ✓,
  REVISION_CONFLICT compacto = 40 B ✓, INVALID_TICKET compacto = 37 B ✓.
- B90: `secrets.token_hex(16)` → ticket de 22 caracteres del alfabeto
  [A-Za-z0-9_-] (estilo nanoid); respuesta
  `{"ok": true, "ticket": <22>, "expires_in": 60}` = 61 B.
- B146: en la rama de despacho S500, puerta por presencia de Authorization:
  con Auth → 200 `{"ok": true}` (11 B); sin ella → 500 INTERNAL_ERROR
  preservado. B147/B148/B149 siguen 500 siempre (sin evidencia).
- B110: en la rama B98/B110, B110 → `{"ok": true}` (se mantiene el insert
  de evento_telemetria); B98 mantiene `{"ok": true, "registrado": true}`
  (sin evidencia para B98). La rama pasa a ser solo B98, ya que B110 la
  captura antes el despacho directo.
- Enrutado B270: `_local_path` necesita un caso especial `/public/`
  (hoy una ruta no-/v1|/api|/cdn-cgi recibe `/v1` + ruta, lo que daría
  erróneamente `/v1/public/invite/{slug}/click`). Entrada endpoints.json:
  id B270, grupo backend, metodo POST, ruta `/public/invite/{slug}/click`,
  base `https://dexter-backend-prod.up.railway.app` (sin /v1), estado
  observado, call_site honesto ("Sin literal en el codigo del cliente
  (endpoint publico de invite; observado en la captura del directo
  2026-12-06, 2x 200)"), headers_requeridos [] (verificado: sin
  Authorization, sin X-API-Key), body sin cuerpo, respuesta
  `{"ok": true}`. También `assert len(ROUTES) == 305` en server.py → 306
  (y `assert len(ENDPOINTS) == 305` → 306; comentario línea 8 y nota de
  `_not_found` "(305 endpoints)" → 306).
- Cuerpos directo: datos/directo-bodies.json (4 claves: B04, B112, VIEW,
  B70) construido por el generador desde las muestras redactadas con
  neutralización (B04 user_id → {{UUID_USER}}, respuestas name "",
  platforms [], categories [], found_via "", name_saved "",
  workflow_prep → {{UUID_WORKFLOW}}; B112 title/category → null; VIEW ids
  de pregunta → UUIDs placeholder fijos
  `33333333-3333-4333-8333-333333333331`…`336`, guess → null, id de play →
  `44444444-4444-4444-8444-444444444444`, scanned_at → null, fijado por
  llamada por `_directo_view(scanned_at)`); cargador `DIRECTO_BODIES` +
  `_directo_body(eid)` (copia profunda vía JSON + `_cp_render`, como
  `_cp_body`); helper `_cp_ahora_iso_off()`. B04 (respuestas neutralizadas;
  estados/timestamps observados fijos); B112 (title null, category null,
  resto literal); B113/B114 comparten `_directo_view()` (classification
  literal; intro status not_started, offers 1, last_offer_at/touched_at
  `2026-12-06T19:16:40.939Z`, finished_at null; 6 preguntas con UUIDs
  placeholder fijos, guess null; 1 play, id placeholder, prioridad 100,
  noticed/offer literales copia de Dexter; plan at
  `2026-12-06T20:16:57.410Z`, mode daily, focus null, today literal,
  prep []; answers {}, goal null, findings [], preparing false,
  launch_moment null, slots [], schedule null, followers null; scanned_at =
  ahora — formato scan Z+ms, formato state +00:00 sin fracción); B113 añade
  `"missing": []`. B132/B133 forma literal, updated_at = ahora (Z+ms).
  B70 cadena literal de 429 B (396 caracteres en JSON). B73
  `stream_manager: ""`. N05 thread vacío (id placeholder UUID
  `77777777-7777-4777-8777-777777777777`, status idle, last_seq 0,
  items [], run null). B104 `{"ok": true, "written": true}` (sin store).
  B116 `{"ok": true, "speak": true, "reason": null, "key": "<kind>:<8
  dígitos aleatorios>"}` (muestra `go_live:29943210`). B117/B118
  `{"ok": true}`. B119 `{"ok": true, "stored": true, "reason": null}`.
  B193 hace echo del `command_on` del payload (defecto true):
  `{"ok": true, "chat": {"command_on": <echo>, "command": "!dexter",
  "command_conflict": false, "timer_on": false, "timer_minutes": 30,
  "timer_text": null}}`. B59 `{"ok": true}`. B57 stream-health: echo de la
  snapshot del request en la estructura de respuesta; fps_ratio =
  actual/target; fps_health "good" si ratio ≥0,9 si no "poor" (umbral no
  verificado, documentado); bitrate_health "unknown" (bitrates null en la
  muestra; sin verificar en otro caso, se mantiene "unknown", documentado);
  dropped_frames_health "good" si dropped==0 si no "poor" (no verificado);
  overall_status "unknown", likely_issue "insufficient_data",
  diagnosis_score 0, diagnosis_confidence "low", recommendation
  `{action: "wait_for_more_data", summary: "I need a few more seconds of
  live stream data before judging health."}`, created_at ahora+00:00, id
  uuid4, user_id placeholder CP_UUID_CHAT_USER, stream_id null,
  raw_snapshot = echo de la snapshot del request, diagnosis_evidence con
  valores echo + nulls como en la muestra; la snapshot de respuesta omite
  output_bytes e issue_flags.
- B91: SIN cambio (se mantienen los eventos demo; divergencia confirmada
  documentada).
- B196: SIN cambio (chat.used 0 = valor de trial fresco; used 6 es
  crecimiento de uso en vivo).
- VERSION v37→v38; comentario gate (server.py línea 568, historial
  acumulado) añade "+ v38 (...)".
- Tests: literales de cabecera v37→v38, count=17 (verificado con `grep -c`
  — 17 ocurrencias de `dexter-clon-backend-v37` y 17 de
  `# La cabecera del clon ya dice v37` en test_server.py). test_13
  renombrado test_13_router_306, afirma total 306, locales 283, sin_local
  23, impl {persistido 160, real_local 121, 501_sin_clave 2, no_http 4,
  externo_501 14, sin_implementar 5}. test_14: 409 añadido a los statuses
  aceptados (era (200, 201, 400, 404, 500, 501, 502)); docstring
  (282)→(283); comentario count 282→283 locales, 281→282 requests; assert
  final 281→282. test_17: longitud de ticket 32→22, ticket falso
  `"0"*32`→`"0"*22`. test_18: añadida comprobación B198 409 (41 B,
  NO_BILLING_ACCOUNT). test_41 (línea 1171): regex de ticket
  `^[0-9a-f]{32}$`→`^[A-Za-z0-9_-]{22}$`. test_65: se mantiene (referencia
  docs v37 que siguen en disco) PERO su aserción de cabecera X-Dexter-Clon
  cambia v37→v38 (parte de los 17 literales). test_66: sección B48
  reescrita a respuesta de objeto completo (afirma obj["features"][0]
  reading revision 1, generation 1, status unavailable, config.enabled
  true, effective.enabled true; replies revision 0, generation 1, status
  off; PATCH {} → objeto completo, reading revision sigue 1, generation 1);
  longitud de ticket B90 32→22. Nuevo test_67: silencio v38 + K07 v38 +
  desaparición de X-Clerk-Cell + release fc04fdd + docs mi-uso/directo
  (lee `silencio-189-v38.md`, `k07-efimero-v38.md`,
  `directo-implementacion-v38.md`; afirma fragmentos: DUR=195, gaps
  18,741/18,054, 27af5841, a12b4481, byte-id, 23, 18:39:38, 21:55:30,
  X-Clerk-Cell, NO_BILLING_ACCOUNT, REVISION_CONFLICT, 1.648; router
  305→306, B269 sin_implementar, C07 externo_501, B198/B165/B270
  real_local, cabecera v38). Nuevo test_68: B198 409 41 B; flujo B165 PUT
  (lee la revisión actual de B164 primero; PUT con
  expected_revision=actual + cuerpo completo → 200 revision+1, enabled
  true, updated_at ahora, trigger_phrase_normalized; PUT de nuevo con
  expected_revision obsoleto → 409 REVISION_CONFLICT 40 B; GET B164 refleja
  revision+1/enabled; PUT id desconocido → 404; B162 lista refleja la
  actualización); semántica de segundo PATCH B48 (lee revisión/generación
  actual de B47 primero, luego PATCH con expected_revision=actual +
  {enabled: false} → revision+1, generation+1, status off, objeto completo
  — robusto al orden ya que test_66 deja reading en rev 1); B146 con
  Authorization → 200 `{"ok": true}`; B90 ticket 22 caracteres + regex;
  B110 `{"ok": true}`; B59 `{"ok": true}`; B104
  `{"ok": true, "written": true}`; N05 thread vacío; B70 cadena literal;
  B73 cadena vacía; B132/B133 live false + nulls; B112 prep not_connected;
  B270 POST /public/invite/DEXMEDIA/click → 200 `{"ok": true}`; prueba
  echo B57 (snapshot de muestra → stored true, fps_health good,
  overall_status unknown, recommendation wait_for_more_data).
  run_tests.py líneas fijas "281/281"→"282/282" y "305/305"→"306/306" en el
  texto de RESULTADOS.md (líneas 70/72; líneas 82–83 "186/305 RECONSTRUIDAS;
  119/305 tienen base observada" + "release 8effdc3" son prosa OBSOLETA de
  una versión anterior, dejada intacta también por v37 — apunte de limpieza
  en ENTRADA-v39, no recalcular en silencio).
- Sondas post-parche (clon v38, puerto 18099, parado al final por PID
  exacto): /health 200, 72 B, fc04fdd; B198 409 41 B; B165 flujo completo
  (B164 rev 1 enabled False → PUT rev 2 enabled True normalized
  "prep my stream" → stale 409 40 B); B48 objeto completo (reading rev 1
  gen 1 unavailable enabled True effective True; replies rev 0 gen 1 off);
  B90 ticket `kd2cUqrcnRvSHqzYX_-ONR` (22 caracteres, alfabeto nanoid);
  B270 200; B146 sin auth 500 37 B / con auth 200; B114 flow
  kick_not_connected, 6 preguntas, guess q4 null, scanned_at +00:00;
  B57 stored True, fps_health good, overall unknown, rec wait_for_more_data,
  fps_ratio 1.0, raw bytes 91, output_bytes ausente en snap.

## 6. Cambios en v38 (ficheros)

- `server.py`: 2.655 líneas (v37: 2.384), md5
  `fcbed55bb9f35732c893bfe3881de201`, sha256 `e64e7435b86b…`,
  VERSION = "dexter-clon-backend-v38" (línea 84),
  `assert len(ROUTES) == 306` (línea 672).
- `tests/test_server.py`: 2.768 líneas, md5
  `f4f209d3be30d41704da1a85534dd7ad`, 68 tests (test_01..test_68).
- `tests/run_tests.py`: md5 `fb9c5f1887e9a268e3bdab4d1df023fb`.
- `endpoints.json`: md5 `7fdec8c7a32c05ec06783a55648a477d` (306 endpoints).
- `endpoints-estado.json`: md5 `8fae7f54c69f19259f52f39dbaeb6116`.
- `README.md`: md5 `9b48ca330964e602cc904cae3fa2d95a`.
- `datos/directo-bodies.json` (nuevo): md5
  `f2389cd3c662a26158bf9beb18fe709e`.
- `tests/RESULTADOS.md`: md5 `2717460fda34c1a53a788678c203a25c`,
  120/120 PASS.
- Docs nuevos: `silencio-189-v38.md`, `k07-efimero-v38.md`,
  `mi-uso-implementacion-v38.md`, `directo-implementacion-v38.md`,
  `cliente-local/sesion-v38/informe-sesion-v38.md`,
  `feed-clerk-v38/informe-feed-clerk-v38.md`,
  `captura-pro/muestras-mi-uso-v38.json`,
  `captura-pro/muestras-directo-v38.json`,
  `captura-pro/extrae-mi-uso-v38.py`,
  `captura-pro/extrae-directo-v38.py`,
  `replay-v11/resultados-replay-v38.json`,
  `tools/gen-parche-v38.py`, `aplicar-parche-v38.py`.

## 7. Tests

**120/120 PASS, 0 FAIL** (`python3 tests/run_tests.py`, ~84 s):
68 servidor + 28 realtime + 24 STRICT_AUTH. Nuevos test_67 (silencio/K07/
X-Clerk-Cell/release/docs) y test_68 (flujos B198/B165/B48/B146/B90/B110/
B59/B104/N05/B70/B73/B132/B133/B112/B270/B57).

Primera pasada 101/120, 19 fallos, 3 causas distintas, todas diagnosticadas
y corregidas en el generador (ver §10):

1. test_49..test_65 (17 tests) — cada uno afirmaba `obj["total"] == 305`
   del `/__clon/router`. Corregido: replace total 305→306 con count=17
   tras el replace de test_13.
2. test_66 ERROR — KeyError: 'status' (línea 2451). El span del generador
   para la sección B48 usaba como ancla de fin
   `self.assertEqual(obj["revision"], 1)\n`, que casaba con la PRIMERA
   ocurrencia (tras el PATCH) en vez de la última (bloque PATCH-vacio),
   dejando líneas viejas duplicadas. Corregido: ancla de fin al comentario
   `# B246: preview real byte-identico al .mitm (16.301 B).` con
   include_end=False.
3. test_68 ERROR — KeyError: 'workflow' (línea 2563). El PUT B165 devolvía
   `{"ok": true, "reconstruido": true, ...}` de `_generico`: B165 estaba en
   `CAPTURA_PRO_ESPECIAL` pero NO en `ESPECIAL`, así que el despacho
   `_especial` nunca lo alcanzaba. Corregido: B165 añadido a ESPECIAL en el
   generador (con verificación de que ningún id de CAPTURA_PRO_ESPECIAL ni
   de CAPTURA_DIRECTO_ESPECIAL queda fuera de ESPECIAL).

Tras restaurar desde los backups `.v37` y reaplicar limpio: **120/120 PASS**.

## 8. Replay clon vs sondeo (post-parche)

`replay-v11/replay.py` (arranca/para el clon en 18081 dev y 18082 strict):
**strict 270/8/18, dev 112/166/18 — idénticos a v37** (592 filas en ambas
versiones; server sha256 v38 `e64e7435b86b…` vs v37 `c12c39fe8c9d…`).
10 filas cambian solo el motivo (no la clase), todas en modo dev (el modo
dev no envía auth: el real devuelve 401 mientras el clon sirve su cuerpo
real; el motivo refleja el nuevo status/cuerpo del clon): B57, B104, B113,
B116, B117, B118, B119, B193, B198 (ahora 409 en vez de 200), H01.
B90 strict sigue EXACTO (el replay normaliza el ticket). B91/B91a siguen
DIVERGENTE en ambos modos (real 0 B vs clon 37 B — divergencia confirmada y
documentada, §4.3). B270 no aparece en el replay (sin referencia de sondeo).
B198 strict sigue EXACTO. B146 sigue EXACTO en ambos modos (la referencia
del replay es el 500 sin auth). B48 strict sigue EXACTO; dev sigue
DIVERGENTE (real 401 vs clon 404). **No se fuerzan los números.**

## 9. Qué sigue NO VERIFICADO (acumulado)

- **AutoBlur B265–B269: 0 llamadas en las 3 capturas** (Pro, mi-uso,
  directo con OBS en vivo). La vía ya no es el directo: es cuenta/backend
  (trial sin créditos comprables); siguiente prueba sería Pro de pago +
  horas compradas, decisión y gasto de javier. Siguen `sin_implementar`.
- **device_id/install_id sigue sin verificar**: 0 llamadas a access/status,
  C07, ui-updates, screen-watch en las 3 capturas (la app ya estaba
  desbloqueada antes de cada captura). El valor `27af5841…` se mantiene 8
  pasadas de sesión, pero su origen real no está verificado.
- **Voz (audio/WSS) no capturable por el método WinINET**: 0 flujos
  directos a OpenAI/Inworld/xAI, 0 websockets en las 3 capturas. Solo el
  lado backend de la voz quedó (transcript-turn, realtime/usage,
  realtime-context, dexter-chat/lines).
- **B73 contenido real no reproducible**: contexto largo generado por
  usuario (6.920–7.043 B, con hechos personales); el clon sirve
  `stream_manager: ""`.
- **B91 demo vs vacío**: el real envía 0 eventos en ventana tranquila
  (confirmado en directo); el clon mantiene eventos demo (necesarios para
  test_17 y para probar SSE). Divergencia confirmada, no un bug.
- **B48 `expected_revision` distinto**: caso 409 no observado; el clon
  ignora expected_revision.
- **B146 ambigüedad id-vs-auth**: la puerta por Authorization sigue el
  patrón de dualidad, pero la hipótesis alternativa (id existe) no está
  descartada.
- **B57 umbrales** (fps ratio ≥0,9, dropped==0, congestion <1): una sola
  muestra sana; no verificados.
- **B104 no acumula el thread**: lines devuelve written true sin poblar
  el thread N05 (gap documentado).
- **B196 cuerpo de Pro de pago**: todo lo observado es TRIAL (subscription
  null); el cuerpo de pago sigue inferido.
- **Callbacks OAuth Discord/Twitch** (§4.5): rutas documentadas, sin
  respuesta observada; lista de 32 scopes de Twitch NO VERIFICADA en v38.
- **K07 / X-Clerk-Cell**: vigilar en la próxima ventana si la cabecera
  vuelve (desapareció en v38 de las 5 respuestas).
- **JWKS 24ª ventana** en v39; sesión vs v38; claves de terceros que
  llegan mañana (OpenAI/Inworld/xAI, app Clerk) habilitarán pruebas reales
  de STT/TTS/realtime.
- **B47/B48 con patch vacío/inválido** devuelve el objeto actual 200
  (comportamiento no verificado, documentado).
- Deriva U01 preexistente: `inferido` en `endpoints.json`, `observado` en
  `endpoints-estado.json` (no introducida por v38, no tocada).
- **run_tests.py líneas 82–83**: prosa obsoleta ("186/305 RECONSTRUIDAS;
  119/305 tienen base observada" + "release 8effdc3") — limpieza pendiente
  en v39, no recalcular en silencio.

## 10. Incidencias

- **Parche v38, primera aplicación:** falló en P1 línea 137
  (`assert ep["implementacion"] == "persistido"` sobre B270 — B270 se
  añadía a los endpoints est antes del bucle IMPL_REAL, pero su
  implementación ya es real_local). Corregido en el generador: el append de
  B270_EST se movió DESPUÉS del bucle.
- **Parche v38, segunda aplicación:** aplicada limpia pero rompió
  `tests/test_server.py` (SyntaxError línea 350: el reemplazo del ticket
  falso de test_17 perdió su `\n` final, y el span de la longitud se comió
  todo el bloque SSE hasta el assert VALIDATION_FAILED, borrando ~15
  líneas). Siguiendo el precedente de v37, TODOS los ficheros se
  restauraron desde los backups `.v37` (md5 verificados de vuelta a los
  originales v37: server.py `63cfb238…`, test_server.py `2dad0740…`,
  endpoints.json `267380c6…`), se corrigió el generador (t17_old ahora un
  span de una sola línea de `self.assertEqual(len(ticket), 32)` con `\n`
  preservado; t17_fake_new termina con `\n`; asserts de que viejo y nuevo
  terminan ambos con `\n`), se regeneró y se reaplicó limpio.
- **Primera pasada de tests 101/120:** 19 fallos en 3 causas (§7). La
  tercera (B165) exigió depuración con sonda directa: el PUT devolvía el
  cuerpo de `_generico` porque B165 no estaba en `ESPECIAL`. Lección v38
  (generador): **al añadir un id a un set ESPECIAL_*, verificar que también
  esté en ESPECIAL** — el despacho `_especial` solo se alcanza si el id
  está en ESPECIAL. Añadida verificación automática tras aplicar el parche
  (ningún id de CAPTURA_PRO_ESPECIAL ni CAPTURA_DIRECTO_ESPECIAL fuera de
  ESPECIAL).
- **Sesión v38, primer intento de pasada (a) FALLIDO:** Electron murió en
  <10 s por copia `cp -a` incompleta de `packed/` (ver §1). Logs preservados
  en `logs/V38-passthrough-FALLIDO-cp-incompleto/`; re-ejecución limpia.
  Lección v38 (harness): **el `cp -a` de `packed/` puede detenerse en
  silencio a mitad de copia** — verificar la lista de ficheros (o usar
  rsync) antes de lanzar la pasada; y **nunca `sed > mismo-fichero`**
  (destruye el fichero; usar `.tmp` intermedio).
- **MEMORY.md cambió dos veces durante v38** (llegadas de javier 23:21 y
  23:26 CET): callbacks OAuth de Discord y Twitch (§4.5). No entraron en el
  router v38 por falta de respuesta observada; documentados y derivados a
  v39.
- **Docker:** bloqueado en esta VM (dockerd arranca, `docker run` falla
  setns — documentado, no reintentado sin cambio de entorno).

## 11. Integridad de v1–v37 (re-verificada en v38)

Re-verificación 2026-12-06 22:25 UTC, con `zipfile.testzip()` en memoria
(sin extraer en /tmp) sobre los 37 ZIPs de `~/workspace/your_files/`
(v1–v37): **37/37 OK, 0 corruptos**. md5 re-verificados coinciden con los
entregados (v37 `d9c1dd0f8511…`, 281 archivos; v36 `27fdee0fa0d2…`, 259;
v35 `7f90589ba70c…`, 251; v34 `84263bcce533…`, 243; v33 `6e5854a6e6ab…`,
235; v32 `72b36d86911c…`, 218; v31 `c9af5dd67868…`, 210; v30 `d3a71a8f1f4d…`,
202; v24 `eac05a55b463…`, 154; v17 `ba9e0d96b4d5…`, 98).
Captura total intacta: `dexter-captura-total-20261206.zip`, 5.708.831 B,
md5 `40be5a21ea2320a7385cd65d7e3f3154`, testzip OK, 1.505 archivos.
Capturas Pro en disco (md5 re-verificados 22:25 UTC):
`captura-pro/dexter-captura-pro.mitm` 10.575.847 B md5
`daf342157f90e7a12e9ff7e4622a7249`; `captura-pro/mi-uso-trafico.mitm`
13.886.835 B md5 `a51ee93f81fa4525b56a6c71f2f2bd17`;
`captura-pro/dexter-directo.mitm` 14.592.912 B md5
`5e31803045f875eb0abe706846e1f71f`. Ningún fichero nuevo en `captura-pro/`
desde las 22:03 UTC (últimos ficheros: mis propios extractores v38).

## 12. Empaquetado

`~/workspace/your_files/dexter-clon-backend-v38-20261206.zip`, generado por
`tools/package-v38.py` (derivado de `tools/package-v37.py` vía
`tools/gen-package-v37.py`). Contiene server.py v38 (md5
`fcbed55bb9f35732c893bfe3881de201`, sha256 `e64e7435b86b…`, 2.655 líneas),
tests/ (RESULTADOS.md, 120/120 PASS), informe-v38.md (este informe,
completo, sin placeholders), INDICE.md, MD5SUMS.txt, endpoints.json (306),
endpoints-estado.json, datos/directo-bodies.json, los 4 docs nuevos de v38,
informes de sesión y feed-clerk v38, resultados-replay-v38.json y las
herramientas de parche v38. Verificación: `unzip -t` limpio (sin errores),
`zipfile.testzip()` OK en memoria, informe dentro del ZIP completo (sin
placeholders — verificado por lectura directa del contenido del ZIP).
No incluye los 364 archivos OTA (52 MB), los modelos ONNX, la copia
parcheada del cliente (62 MB) ni la BD: se referencian por ruta (ver
README.md).

Nota de autorreferencia: el tamaño y el md5 del propio ZIP **no se escriben
en este informe**, porque el informe va dentro del ZIP y su contenido
determinaría su propio hash (un número aquí quedaría obsoleto en cuanto se
re-empaquetara). Tamaño y md5 del ZIP entregado constan en el **informe de
entrega del coordinador** (fuera del ZIP) y se verifican con `md5sum` sobre
el fichero entregado; los md5 de cada fichero contenido están en
`MD5SUMS.txt` dentro del ZIP.
