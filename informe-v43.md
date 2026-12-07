# Informe v43 — clon Dexter backend

## Resumen

v43 es una versión **con cambio de comportamiento deliberado**
(router **308/308**, tests **124/124 PASS**): **cierra 5 gaps de la
lista § GAPS A CERO** — G-10/G-11 (B91/B91a), G-12 (T01 Sentry),
G-21 (`/prod/latest-linux.yml`) y G-22 (R03b TTS WAV vs MP3) — y
el replay strict pasa de 270/8/18 a **273/5/18** (las 5
divergencias restantes son todas confirmadas/correctas, 0 gaps
reales). Sesión 3.5.4 vs clon v42, DUR=195: **sin regresión,
silencio ≥189 s en ambas pasadas (19ª vez consecutiva)**; gaps
18,577/18,978 s (en rango; mínimo de la serie sigue 17,539 s de
v24a). El `device_id`/`install_id` **se MANTIENE en `987207e7…`**
(9ª/10ª pasada consecutiva). La 2ª consulta absoluta (b)
**se mantiene en la banda** (+25,562 s, a 0,222 s del borde
inferior). Feed + Clerk, 27ª ventana: **sin cambios reales de
cuerpo** (3.5.4; JWKS 28ª ventana sin rotación), pero
**`X-Clerk-Cell` sigue AUSENTE** (6ª ventana consecutiva).
`/health` en vivo sigue `fc04fdd` (~00:16 UTC, uptime 37.008 s;
71 B). **OpenAI y xAI siguen sin llegar.**

**Nuevo requisito permanente (javier, 2026-12-07 00:56 CET):
BACKEND 100% IDÉNTICO. El listón es cero gaps, no "casi".**
Desde v42, cada informe lleva § GAPS A CERO con la lista medida
de los ficheros reales (endpoints.json / endpoints-estado.json /
resultados del replay / datos de sesión), nunca inventada, con el
delta frente a la versión anterior. La lista debe encoger versión
a versión; lo bloqueado por falta de cuenta/claves queda en la
lista como bloqueado con su evidencia (no se borra ni se da por
cerrado). **No se da por terminado hasta 100% verificado en todo
lo verificable sin su cuenta. Sigue sin parar.**

**Actualizaciones de javier durante v43 (fuera del backend, trabajo
del padre, se recogen como contexto):** (1) Railway EN VIVO
(Opción A, GitHub → Railway):
`https://kortex-backend-production-28fa32fb.up.railway.app/health`
→ 200, release `fc04fdd`, despliegue SUCCESS 01:22 CET; cada push
a main redespliega; (2) 9 claves puestas en Railway por el padre
(CLerK secret, Telegram, Discord, Twitch, Kick, Inworld) —
**faltan solo OPENAI_API_KEY y XAI_API_KEY** (javier no las ha
dado); (3) el builder del .exe sigue corriendo en paralelo.
Ninguna de las tres cambia el backend v43.

**Objetivo rector (javier, 2026-12-06 22:46 CET, reafirmado
2026-12-07 00:13 CET y 00:56 CET): CLON EXACTO 100% REAL E
IDÉNTICO, backend real y frontend iguales.** Techo honesto ya
dicho: el código fuente original, el código del backend y la DB
real no existen en público y no se pueden capturar — el clon es
reconstrucción del comportamiento (respuestas exactas) + el
frontend ES el cliente real (mismo asar) apuntado al clon.
**Claves (2026-12-06 22:55 CET):** javier dará las claves
(OpenAI/Inworld/xAI y, si quiere login real, su propia app Clerk)
NUNCA por chat: por variables de entorno / Secure Vault. Nunca su
login de Dexter ni contraseñas. El clon arranca sin ellas en modo
local.

## 1. Bloque 1 — cinco gaps cerrados (CON cambio)

### 1.1 G-10/G-11 (B91/B91a) — CERRADOS: nunca fueron un gap del clon

La divergencia del replay (real 401 **0 B** vs clon 401 **37 B**
`{"ok":false,"error":"INVALID_TICKET"}`) se re-verificó en vivo
antes de parchear nada (`probe-b91-v43.py`, 2026-12-07 ~00:16 UTC):
el backend real devuelve **401, 37 B, sha `ed808a9e…`,
byte-idéntico al clon, en 4/4 formas** (con/sin X-API-Key, Accept
text/event-stream vs application/json, ticket `test-ticket-0001`
vs 22 ceros). Confirmado de forma independiente con curl (401,
37 B, Content-Length 37). El 0 B almacenado en el sondeo era un
artefacto de lectura de `sondeo_extra.py` (`sse()` no enviaba
X-API-Key y registraba el cuerpo del HTTPError como 0 B), no un
gap del clon. **Sin cambio en el handler `_sse` ni en test_17**
(sus asserts de 37 B ya eran correctos). La corrección vive solo
en `replay-v11/replay.py`: `real_body()` devuelve el cuerpo
verificado de 37 B para B91/B91a con fuente documentada
`correccion-v43: vivo verificado 4/4 (probe-b91-v43.py), sha
ed808a9e...`, y la fila ajusta `bytes_real`/`sha_real` al cuerpo
verificado. **Los ficheros `.body` del sondeo NO se tocan**
(material forense). En el replay v43, B91 y B91a pasan a EXACTO
en ambos modos.

### 1.2 G-12 (T01 Sentry) — CERRADO: 401 Sentry exacto 99 B

El cuerpo real 401 del ingest Sentry es exactamente 99 B, sha
`e4ac73bd4ec52def42cbf3b6bf6b36fe61436c9e99fa698325cc12f80058c66b`
(de `sin-sondeo-v18/T02-sentry.curl-body`; cabeceras reales:
server nginx, content-type application/json, sin x-*). Con DSN
válido el real responde 200 `{}` (tráfico v3, flows.json idx 50,
sha `44136fa3…`). Parche v43:

- Constante `SENTRY_401_BODY` (99 B + assert de sha) en `server.py`.
- Handler T01/T02: parsea la primera línea del envelope como
  JSON; con DSN → almacena en `eventos_telemetria` y 200 `{}`;
  sin DSN → **401 con el cuerpo exacto, `api_headers=False`, sin
  almacenar** (el real lo rechaza).
- La ruta `/api/4512100240130048/envelope` queda **exenta de la
  puerta X-API-Key** (el ingest Sentry es OTRO host, sin puerta;
  el 401 exacto lo sirve el handler). Verificado en test_20
  (caso sin DSN con y sin clave → 401 exacto + sha + sin fila
  nueva; envelope multilínea con DSN → 200) y en test_14 (el
  barrido envía `{"dsn": "test"}` a T01/T02). En el replay v43,
  T01 pasa a EXACTO en ambos modos. `auth/401-observados.json`
  (158 ids, todos B-series) NO contiene T01/T02/T03/T04/B91/U01/
  U02/W01, así que en modo STRICT_AUTH T01 llega al handler — la
  corrección funciona en ambos modos de replay.

### 1.3 G-21 (`/prod/latest-linux.yml`) — CERRADO: cuerpo R2 404 exacto

El cuerpo 404 de R2 es la página HTML de Cloudflare, 27.150 B,
sha `62c1c0b235e26952857139537b65f8272026cd1c385c1bf6dba20481ee8a6619`,
content-type text/html, ya cargado en `server.py` como
`R2_404_HTML_BYTES` desde `datos/r2-404.html`. Parche v43: nuevo
elif en `_dispatch_inner` — `/prod/latest-linux.yml` → 404 con
`R2_404_HTML_BYTES`, `text/html`, `api_headers=False` (sin
Cache-Control ni ETag en el real). `/updater/latest-linux.yml` ya
lo servía (U02). Test_41 reforzado: ambas rutas → 404, 27.150 B,
sha exacto, Content-Type `text/html`, sin `x-api-version`.
Comparación vs clon v43: `/prod/latest-linux.yml` (con y sin
clave) 404 27.150 B sha `62c1c0b2…`, byte-idéntico al real.

### 1.4 G-22 (R03b WAV vs MP3) — CERRADO: el formato depende de audioConfig, no de la voz

Hipótesis de v42 confirmada en vivo (`probe-tts-g22-v43.py`,
2026-12-07): (a) Mark sin audioConfig → **MP3 (FF FB)**,
38.784 B de audio; (b) Mark con audioConfig LINEAR16/48000/0.7/1
→ **WAV (RIFF)**, 224.860 B de audio; (c) Omar con audioConfig →
**WAV (RIFF)**, 213.340 B de audio. El cliente real envía
audioConfig — verificado en `main.js` `aoe()` (extracto
`main.js` ~línea 24838, `fuente/src-main/main.js:38190`).
Voces listadas: 447. Parche v43: `_local_tts` envía
`audioConfig: {"audioEncoding":"LINEAR16","sampleRateHertz":48000,
"temperature":0.7,"speakingRate":1}` como el cliente real, y la
respuesta se etiqueta por magic bytes (`_audio_content_type`:
RIFF → `audio/wav`, resto → `audio/mpeg`); el helper se renombra
a `_inworld_stream_a_audio` (decodificador agnóstico al formato).
Verificado en vivo contra el clon v43 parcheado
(`prueba-tts-inworld-v43.py`, clave solo en el entorno del
proceso hijo): **200, `audio/wav`, WAV RIFF 244.104 B, sha
`1682fb58…`, primeros bytes `RIFF…WAVEfmt `**. Cubierto por
test_71 (renombrado, + caso WAV) y test_72 nuevo
(`_audio_content_type`: RIFF→wav, FF FB/ID3→mpeg, vacío→mpeg).
La clave Inworld (longitud 76, valor nunca mostrado) vive solo en
`docs-servicios/zip/inword.txt`.

## 2. GAPS A CERO — delta v43 (sección permanente desde v42)

Medido 2026-12-07 00:43 UTC sobre el estado v43
(`endpoints.json` md5 `61fee774…`, `endpoints-estado.json` md5
`1c19b126…`, `replay-v11/resultados-replay-v43.json`, 592 filas,
`server.py` sha256 `7d533a30…`). Delta en v43: **cerrados 5**
(G-10, G-11 — no eran gap del clon, verificados en vivo; G-12;
G-21; G-22); **nuevos 0**. Quedan **20 gaps itemizados abiertos**
de 25.

### 2.1 Resumen medido

| Categoría | Medida v43 | Fuente |
|---|---|---|
| Router | 308/308 (locales 285, sin_local 23) | `endpoints-estado.json` |
| `sin_implementar` | **5** (B265–B269) | §2.2 G-01–G-05 |
| `501_sin_clave` | **4** (B108, B111, B271, B272) | §2.2 G-06–G-09 |
| `externo_501` | 14 (hosts de terceros, fuera del backend) | §2.5 |
| `no_http` | 4 (B264 WS, R01/R02 WSS, C05 IPC) | §2.2 G-24 + §2.5 |
| Inferido / observado | **143 / 165** de 308 | `endpoints.json` |
| Respuestas reconstruidas (grupo) | **118** (109 `persistido` + 9 `real_local` inferidos) | §2.4 |
| Replay strict | 273 EXACTO / **5 DIVERGENTE** / 18 NO_COMPARABLE (de 296) | §2.3 |
| Replay dev | 115 EXACTO / 163 DIVERGENTE / 18 NO_COMPARABLE (de 296) | §2.3 |
| Gaps itemizados abiertos | **20** (G-01–G-09, G-13–G-20, G-23–G-25) | §2.2 |
| Gaps cerrados en v43 | **5** (G-10, G-11, G-12, G-21, G-22) | §2.6 |
| Endpoints observados sin implementar (backend) | **0** | §2.2 |
| `device_id` sin verificar | **1** (G-13) | §2.2 |

### 2.2 Gaps itemizados abiertos (20)

| ID | Gap | Estado medido | Bloqueo / vía de cierre |
|---|---|---|---|
| G-01 | B265 `POST /auto-blur/session/start` | `sin_implementar`, inferido; 0 llamadas en las 3 capturas | Cuenta: Pro de pago + horas compradas (decisión y gasto de javier) |
| G-02 | B266 `POST /auto-blur/session/end` | `sin_implementar`, inferido; 0 llamadas en las 3 capturas | Cuenta: Pro de pago + horas compradas |
| G-03 | B267 `GET /auto-blur/status` | `sin_implementar`, inferido; 0 llamadas en las 3 capturas | Cuenta: Pro de pago + horas compradas |
| G-04 | B268 `POST /auto-blur/notice` | `sin_implementar`, inferido; 0 llamadas en las 3 capturas | Cuenta: Pro de pago + horas compradas |
| G-05 | B269 `POST /billing/blur-hours` | `sin_implementar`, inferido; respuesta real NUNCA observada (exige compra real) | Cuenta: compra real de horas |
| G-06 | B108 `POST /dexter-chat/transcribe` (STT gpt-4o-transcribe) | `501_sin_clave`; mock documentado | `OPENAI_API_KEY` (sin llegar) |
| G-07 | B111 `POST /vision/screen` (OpenAI vision) | `501_sin_clave`; mock documentado | `OPENAI_API_KEY` (sin llegar) |
| G-08 | B271 `GET /discord/oauth/callback` | `501_sin_clave`; canje real implementado en v41, NO ejercitado | `DISCORD_CLIENT_SECRET`+ID, redirect URI propia registrada, `code` real (un solo uso) |
| G-09 | B272 `GET /auth/twitch/callback` | `501_sin_clave`; canje real implementado en v41, NO ejercitado | `TWITCH_CLIENT_SECRET`+ID, redirect URI propia registrada, `code` real (un solo uso) |
| G-13 | `device_id`/`install_id` `987207e7…` | Origen y causa del valor actual **NO VERIFICADOS** (9ª/10ª pasada consecutiva en v43; cambió en v39 desde `27af5841…` sin causa; el clon no lo genera, solo lo almacena) | Sin vía conocida sin su cuenta; se vigila cada versión |
| G-14 | B73 contenido real no reproducible | Contexto largo de usuario (6.920–7.043 B, hechos personales); el clon sirve `stream_manager: ""` | Sin vía (contenido personal no reproducible) |
| G-15 | B48 `expected_revision` distinto | Caso 409 no observado; el clon ignora `expected_revision` | Tráfico con 409 real (cuenta) |
| G-16 | B146 ambigüedad id-vs-auth | Puerta por `Authorization` según dualidad; hipótesis alternativa (id existe) no descartada | Tráfico que discrimine (cuenta) |
| G-17 | B57 umbrales (fps ratio ≥0,9, dropped==0, congestion <1) | Una sola muestra sana; no verificados | Más muestras sanas/enfermas (cuenta) |
| G-18 | B104 no acumula el thread | `lines` devuelve written true sin poblar el thread N05 | Tráfico con thread real (cuenta) |
| G-19 | B196 cuerpo de Pro de pago | Todo lo observado es TRIAL (subscription null); el cuerpo de pago sigue inferido | Cuenta Pro de pago |
| G-20 | B47/B48 patch vacío/inválido | Devuelve el objeto actual 200 (comportamiento no verificado) | Tráfico con patch vacío/inválido (cuenta) |
| G-23 | JWT en modo dev | El clon **no verifica Bearer** en modo dev: 161 filas dev-status (real 401 vs clon 200/201) — divergencia **deliberada y documentada** en README; `STRICT_AUTH` existe y pasa 24/24 | **Decisión pendiente:** ¿el clon por defecto debe exigir Bearer como el real? |
| G-24 | B264 WS `ws://127.0.0.1:4455` | `no_http`; protocolo WS local sin evidencia observada | Sin evidencia para implementar |
| G-25 | Deriva U01 | `inferido` en `endpoints.json`, `observado` en `endpoints-estado.json` (preexistente, no introducida por v42) | Documentación (no tocar sin evidencia) |

### 2.3 Diffs del replay strict (5 divergentes + 18 no comparables)

**5 DIVERGENTE en strict** (de 296 filas; `resultados-replay-v43.json`).
Las 5 son **confirmadas/correctas — 0 gaps reales**:

| Fila | Real | Clon | Veredicto |
|---|---|---|---|
| H01 `GET /health` | 200, 72 B, release `8effdc3` | 200, 72 B, release `fc04fdd` | **Confirmada/correcta: referencia del replay desactualizada** (el sondeo es anterior al redespliegue; el vivo actual es `fc04fdd`, verificado en v43) — no es gap del clon |
| H05 `GET /widgets/health` | 200, 81 B | 401, 38 B | **Confirmada/correcta: otro host** (`dexter.up.railway.app`, hoy dado de baja); en el host backend el 401 es correcto |
| H06 `GET /widgets/health` | 200, 81 B | 401, 38 B | **Confirmada/correcta: otro host** (`widgets.up.railway.app`, hoy dado de baja) |
| T04 `GET /cdn-cgi/trace` | 200, 266 B | 401, 38 B | **Confirmada/correcta: fuera del backend** (endpoint de diagnóstico Cloudflare, no del backend Dexter) |
| U01a `GET /updater/latest.yml` | 200, 357 B, sha `b02433fc…` | 200, 357 B, sha `dcee3111…` | **Confirmada/correcta: referencia desactualizada** (el vivo actual es `dcee3111…`, byte-idéntico al clon — feed v43) |

**18 NO_COMPARABLE en strict:** 13 filas de **hosts externos**
(H03 `dexterbackend-production.up.railway.app`; W07a–d
`dexter.up`/`widgets.up.railway.app`; W02 `www.youtube.com`;
W03a–b `youtube-nocookie`/`i.ytimg.com`; W04a–b
`api.deezer.com`; W05 `open.spotify.com`; W06
`music.apple.com`; C03 `accounts.dexterai.org`) + 5 filas **sin
dato real** (B264 ×2, H04, R03, T03 — timeout/TCP sin respuesta
en el sondeo). Ninguna es una ruta del backend Dexter.

**163 DIVERGENTE en dev** (de 296 filas): 161 son **status
distinto** — real 401 vs clon 200/201 (98), 404 (13), 400 (6),
501 (4), 409 (1) — porque el replay dev no lleva sesión Clerk y
el clon en modo dev no verifica Bearer (G-23, deliberado); 1 es
U01a y 1 es H01 (referencias desactualizadas, §2.3). **No son 163
gaps independientes: son 161 manifestaciones de G-23 + 2 filas ya
contadas.** B91/B91a/T01 ya no divergen en dev (EXACTO tras v43).

### 2.4 Grupo no itemizado: 118 respuestas reconstruidas

**118 endpoints con implementación local y cuerpo reconstruido
(109 `persistido` + 9 `real_local` inferidos)** — el clon los
sirve desde lo inferido del cliente JS, sin observación en
tráfico real. Solo se cierran con tráfico autenticado (cuenta de
javier): cada uno que se observe en una captura pasa a
`observado`/`real_local` con cuerpo real (como ocurrió con ~30
endpoints en v37 y 19 en v38). No se itemizan uno por uno aquí
(serían 118 filas); el conteo se re-mide en cada versión.

### 2.5 Fuera del backend (listados, no cuentan para cero gaps)

- **`externo_501` (14):** R03 (Inworld TTS — verificado en vivo
  en v42/v43 vía `/v1/local/tts`, G-22 cerrado en v43), C01–C04, C06, C07
  (Clerk Frontend API), U05 (Keygen), W02–W07 (YouTube, Deezer,
  Spotify, Apple Music, widgets). 12 inferidos + 2 observados
  (W02, W03 — YouTube). Son hosts de terceros, no el backend
  Dexter; el clon responde 501 por diseño.
- **`no_http` (3 restantes):** R01/R02 (WSS realtime OpenAI/xAI),
  C05 (IPC Electron `clerk-oauth:*`). No son HTTP del backend.
- **Endpoints observados sin implementar (backend): 0.** Ningún
  endpoint del backend observado en las capturas (Pro / directo /
  mi-uso / captura-total) queda sin implementar: los 5
  `sin_implementar` son todos inferidos y con 0 llamadas en las 3
  capturas.
- **Docker:** bloqueado en esta VM (dockerd arranca, `docker run`
  falla setns). No es un gap del clon; no se reintenta sin cambio
  de entorno.

### 2.6 Cerrados en v43 (5)

| ID | Gap | Cómo se cerró |
|---|---|---|
| G-10 | B91 401 0 B vs 37 B | **No era gap del clon:** verificado en vivo 4/4 (probe-b91-v43.py, sha `ed808a9e…` == clon); el 0 B era artefacto del sondeo; corrección documentada en `replay.py` |
| G-11 | B91a (idem) | Idem G-10 |
| G-12 | T01 Sentry 401 38 B vs 99 B | Servido el cuerpo Sentry 401 exacto (99 B, sha `e4ac73bd…`) sin DSN + exención de la puerta X-API-Key; 200 `{}` con DSN |
| G-21 | U01 `/prod/latest-linux.yml` 93 B vs 27.150 B | Servido el cuerpo R2 404 exacto (27.150 B, sha `62c1c0b2…`) |
| G-22 | R03b WAV vs MP3 | Confirmado en vivo: el formato depende de audioConfig, no de la voz (Mark sin audioConfig MP3; Mark/Omar con audioConfig WAV); el clon envía audioConfig como el cliente real y etiqueta por magic bytes |

### 2.7 Bloqueados por cuenta/claves de javier (resumen)

G-01–G-05 (AutoBlur, Pro de pago + horas), G-06/G-07 (OpenAI),
G-08/G-09 (client secrets Discord/Twitch + redirect URIs +
`code` real), G-19 (Pro de pago), G-15–G-18/G-20 (tráfico
autenticado), grupo de 118 (tráfico autenticado), rotación de la
secret key de Clerk (pasó por el chat — ver §6). Todos quedan en
la lista hasta que llegue la evidencia; **ninguno se da por
cerrado sin ella**.

## 3. Bloque 2 — sesión packed 3.5.4 vs clon v42 (dos pasadas, DUR=195)

Setup: `cliente-local/sesion-v43/` copiado de sesion-v42 con
`rsync -a --no-owner --no-group` (lección v38 aplicada desde el
montaje: `diff` de `find` idéntico excluidos `logs/`, `*.db` e
informes, asar md5 `a33e5397c9acb2d3104e779c8694d2d7`, binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a`). Scripts renombrados con
`sed -i` (sin `sed > mismo-fichero`). `app-update.yml` cambiado a
`http://127.0.0.1:18087/prod` antes de la pasada (a) y restaurado a
`/updater` después de la (b) (`diff` limpio contra
`app-update.yml.v43-backup`). `sesion-v42/` intacto (solo
`logs/tmp/norm-v42a.txt` y `norm-v42b.txt` regenerados para la
comparación de multisets).

- **Pasada (a) 00:20:25–00:23:58 UTC** (clon v42 PID 22221, sin clave):
  1er manifiesto +8,080 s, 2º +26,657 s, **gap 18,577 s**; silencio
  **[203,700, 204,700] s**; última línea Chromium +200,627 s tras el último
  POST; Electron vivo en los 14 muestreos; `device_id`/`install_id`
  **987207e7… (9ª pasada consecutiva)**. Sondas (a) 12/12 idénticas a v42
  normalizadas (diff 0 diferencias de fondo).
- **Pasada (b) 00:25:11–00:28:44 UTC** (clon v42 PID 23193, CON la clave
  fallback real extraída de main.js solo en memoria, sha256[:8] `933ad702`,
  longitud 14, valor nunca mostrado — mismo método que el sondeo
  `get_api_key()`): 1er manifiesto +6,584 s, 2º +25,562 s,
  **gap 18,978 s**; silencio **[205,387, 206,387] s**; última línea Chromium
  +202,065 s; Electron vivo en los 14 muestreos; `device_id`
  **987207e7… (10ª pasada consecutiva)**. Sondas (b) 13/13 idénticas a v42b
  (diff normalizado 0).
- Ambas: manifiesto OTA ×2 (65.621 B, md5 `236079a2…`), `ui-updates` 200 con
  `app_version` 3.5.4, `channel: "prod"`, `reason: 'main_mismatch'`,
  364 ficheros, 52.408.703 bytes; `access/status` 200, 48 B exactos;
  `electron.log` 94 líneas, `proxy.ndjson` 7 eventos; 26 líneas ERROR,
  0 sentry, `music warmup skipped` 1; AutoBlur en frío 0 intentos.
  `state.json` final:
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`.
  Multiset Electron (a) vs (b) 0 líneas; vs v42a/v42b idéntico salvo las 4
  líneas de ruta (sesion-v42→sesion-v43) — comparado con
  `normaliza-electron.py` + `LC_ALL=C sort`. Eventos proxy idénticos. Gap
  mínimo de la serie sigue 17,539 s (v24a); gaps en rango, sin re-apertura
  de la clasificación de v19 (el gap es el único criterio; 2ª consulta
  absoluta en banda 25,34–30,00 s, solo observación). **Silencio ≥189 s
  establecido en ambas pasadas — 19ª vez consecutiva.** Probes post-sesión
  AutoBlur/B269/C07 6/6 con los shas de v20–v42 (B265 49f86dea, B266
  99284e92, B267 939e19a6, B268 49cc7f60, B269 00c4992f, C07 5f82b1bb).
  Clones parados por PID exacto (22221, 23193); puertos 18084/18087 libres;
  server.py md5 intacto.
- Latencias por el proxy (a): ui-updates 306,1 ms, access/status 188,2 ms.
  Latencias (b): ui-updates 189,6 ms, access/status 127,7 ms. En línea con
  la serie (máximo ui-updates 551,8 ms de v38b); sin outlier con efecto.
  (Nota de método: v42 reportó 229,5/109,9 ms (a) y 228,9/161,2 ms (b) con
  un método no reproducible desde los artefactos guardados; las cifras de
  v43 son las del proxy y no son comparables 1:1 con las de v42.)
  Líneas de log del clon: (a) 19, (b) 28 (2 clave + 1 arranque + 13 sondas
  + 5 sesión + 6 sondas AutoBlur post-sesión + 1 health).
  electron.log 92 líneas no vacías en ambas.
  BD del clon: `sesion_acceso` 2 filas, `evento_telemetria` 1,
  `eventos_telemetria` 1 en cada DB; sin filas nuevas tras la ventana.
- **Seguimiento (§3.12 del informe de sesión): el `device_id` /
  `install_id` SE MANTIENE en `987207e7f69fd061bd1a01e929f990ea`** —
  9ª/10ª pasada consecutiva con el nuevo valor de v39 (antes
  `27af5841…` en v35–v38, 8 pasadas). El `userdata-prev` de la pasada
  (a) ya contiene `987207e7…` (resto del userData de v42 (b)). Causa
  del cambio de v39 sigue NO VERIFICADA (precedente v35; el cliente
  es idéntico — mismo `packed/`, mismo asar md5 — y el clon no genera
  el id, solo lo almacena; el cambio es ambiental, no del clon). Se
  vigila en v44. **Gap G-13.**
- **2ª absoluta (b) +25,562 s: SE MANTIENE EN LA BANDA** 25,34–30,00 s
  (solo observación, decisión v24, sin re-apertura). Precedente:
  v42b +27,020 s, v41b +26,766 s, v40b +26,179 s, v39b +25,184 s.
  La (b) queda a 0,222 s del borde inferior de la banda — la más
  cercana desde v39b (+25,184 s, 0,156 s bajo la banda); se vigila
  en v44.
- Incidencia de harness (§0.3 del informe de sesión, sin efecto en
  el veredicto): `logs/` no existía cuando `start-clon-v43.sh`
  arrancó la pasada (a), así que `tee` falló y
  `logs/clon-sesion-v43.log` no se escribió; el clon sirvió igual y
  sus 19 líneas se recuperaron completas de la salida de la sesión
  y el fichero se reconstruyó y verificó línea a línea. **Lección
  v43: crear `logs/` en el montaje antes de arrancar el clon.**
- Detalle completo en `cliente-local/sesion-v43/informe-sesion-v43.md` y
  `silencio-189-v43.md`.

## 4. Bloque 3 — feed R2 + Clerk, vigesimoseptima ventana: sin cambios reales de cuerpo; `X-Clerk-Cell` sigue ausente (6ª ventana)

Ventana 2026-12-07 00:31:28–00:31:43 UTC. 11/11 sondas, sin cambio de cuerpo.
Feed sigue 3.5.4 (no hay 3.5.5): latest.yml 357 B `dcee3111`,
latest-mac.yml 864 B `a7fb4f23`, manifiesto 65.621 B `8015aa08`,
latest-linux.yml 404 27.150 B `62c1c0b2`, HEAD instalador
`Content-Length: 115048880`, mismo ETag/LM.

- K01 JWKS 450 B `5d8dd15b` — **28ª ventana sin rotación**; LM
  `Sun, 06 Dec 2026 13:47:07 GMT` (misma generación que v30/v33,
  SJC, HIT; oscilación de cache del edge — la LM retrocede a una
  generación ya vista; v42: 16:05:06 GMT, DFW).
  K02 environment 9.510 B raw `17a4a508` — LM
  `Mon, 07 Dec 2026 00:31:36 GMT` (nueva generación; v42:
  23:53:06 GMT), PoP DEN, `CF-Cache-Status: EXPIRED`. K03 bundle 5.125.12 320.433 B `905c8681`, mismo ETag.
  K08 404 19 B `b16e1576`, K09 302 74 B `15591e66` (misma Location).
- K07 `/v1/client` 300 B, raw sha `90f30c0e9eeb…` (v42 `85e0ad18c070…`) —
  solo el id efímero (`client_3N7bjk3aChkNDljI3e0NDHlY3PG` →
  `client_3N7gQ2AVjZ6G29Ig2XtyPUyUrXS`) + timestamps (1796601189993 →
  1796603499901); **normalizado byte-idéntico a v42**.
- **`X-Clerk-Cell` sigue AUSENTE en v43: 0 ocurrencias en las 6
  respuestas Clerk** (6ª ventana consecutiva sin ella; v37 la tenía
  en 5; K03 nunca). Cuerpos sin cambio; el clon nunca sirvió
  `X-Clerk-Cell`, así que sin parche. Se confirma la tendencia a
  retirada.
- Redacción: NEL + set-cookie redactados en 6/6 ficheros Clerk; líneas
  preservadas 34/34/23/35/26/25 (idénticas a v42, sin pérdida de
  líneas esta ventana); solo K07 tiene una línea real
  `Authorization:` redactada (1, el JWT anónimo efímero del cliente);
  0 `Authorization:` con valor en ningún fichero (los `eyJ` del
  árbol son base64 dentro del cuerpo del manifiesto OTA U03, igual
  que en v42). `pk_live` en K03: 1 línea con el prefijo literal, sin valor.
- Comparación vs clon v43 (puerto 18097, PID 28875 del proceso
  `python3`, parado después por PID exacto; puerto libre):
  **14/16 rutas idénticas a la comparación de v42**; las 2 rutas
  distintas son el cambio deliberado de v43 (G-21): 
  `/prod/latest-linux.yml` (con y sin clave) pasa de 404 NestJS 93 B
  (sha `17a6768f…`) a **404 con el cuerpo R2 exacto, 27.150 B
  (sha `62c1c0b2…`)**, byte-idéntico al real. El resto byte-idéntico
  a v42.
- Detalle en `feed-clerk-v43/informe-feed-clerk-v43.md` y
  `k07-efimero-v43.md` (raíz del clon, lección v40). Trabajo en
  `feed-clerk-v43/` (scripts copiados de v42 con sed; etiquetas
  actualizadas "clon v42"→"clon v43",
  "dexter-clon-backend-v42"→"dexter-clon-backend-v43",
  "Vigesimosexta"→"Vigesimoseptima").

## 5. Bloque 4 — verificación en vivo de `/health`: release sigue `fc04fdd`

2026-12-07 ~00:16 UTC: raíz `/health` → 200,
`{"status":"ok","api_version":"v1","uptime_s":37008,"release":"fc04fdd"}`,
71 B. `/widgets/health` sin clave → 401,
`{"ok":false,"error":"MISSING_API_KEY"}`, 38 B (cuerpo verificado
en v41). Release sigue `fc04fdd`; sin parche en este punto.
El clon sirve 72 B por diseño (uptime propio de 6 dígitos, como el
real antes del redespliegue; el real con uptime de 5 dígitos mide
71 B — ver el comentario de `health_body()` en server.py).

## 6. Bloque 1 (continuación) — claves de terceros (OpenAI/xAI/Clerk)

- **OpenAI (`OPENAI_API_KEY` — STT `gpt-4o-transcribe` + realtime) y
  xAI (`XAI_API_KEY` — realtime): siguen sin llegar**
  (re-comprobado al arrancar v43, antes de empaquetar y en el
  entorno: ninguna variable OPENAI/XAI; solo el falso positivo
  `JARVIS_TRACE_CONTEXT`). Sin ellas no hay pruebas reales de STT
  ni realtime xAI contra el clon. Quedan para v44, cuando javier
  las dé por variables de entorno / Secure Vault (nunca por chat).
  El clon sigue en modo local con mocks documentados.
  **Gaps G-06/G-07.**
- **Clerk: rotación de la secret key pendiente** (pasó por el chat;
  javier debe rotarla en el Dashboard y enviar la nueva como
  archivo). `clerk.txt` sigue en 283 líneas, md5 `fcf3fe6b…`
  (misma clave, sin rotación en v43). Con la rotación, re-verificar
  la Backend API en v44. La secret key vive en
  `~/workspace/dexter-clon/docs-servicios/.env.clerk` (modo 600) —
  su valor NUNCA se reproduce.
- **Frontend API de Kortex**: el clon sigue sirviendo el Clerk
  capturado de Dexter; el override a la app de Kortex
  (`CLERK_PUBLISHABLE_KEY`/`CLERK_APP_ID`) queda para v44, cuando
  javier decida.
- **Inworld**: clave verificada en vivo en v42/v43 (§1.4) y TTS real
  funcionando contra el clon (ahora WAV con audioConfig); la clave NO queda en el entorno del
  clon (solo en `inword.txt`; el cableado se activa exportando
  `INWORLD_API_KEY`). **Gap G-22 CERRADO en v43.**
- **Discord/Twitch/Kick/Telegram**: client secrets verificados en
  vivo por el analizador, pero **no puestos en el entorno del clon**
  (los valores viven solo en `docs-servicios/zip/*.txt`). El canje
  real B271/B272 se activa exportando `DISCORD_CLIENT_SECRET` /
  `TWITCH_CLIENT_SECRET` (+ IDs y redirect URIs). Sin ellos, el
  clon responde 501 `sin_clave_configurada` (test_69/test_70).
  **Gaps G-08/G-09.**
- **Railway (trabajo del padre, contexto):** 9 claves puestas en
  Railway 2026-12-07 01:31 CET (CLERK_SECRET_KEY,
  TELEGRAM_BOT_TOKEN, DISCORD_CLIENT_ID/SECRET,
  TWITCH_CLIENT_ID/SECRET, KICK_CLIENT_ID/SECRET, INWORLD_API_KEY);
  redespliegue SUCCESS, `/health` en Railway 200, release
  `fc04fdd`. **Faltan solo OPENAI_API_KEY y XAI_API_KEY.**

## 7. Parches aplicados (coordinador)

`aplicar-parche-v43.py` (escrito directamente, no derivado del
generador de v38: el alcance es mediano pero el script es
reproducible y autónomo, con backups `.v42` y asserts de
verificación por `count()`; aplicado limpio al tercer intento —
el primer intento falló en el ancla del bloque MP3-crudo de
test_71 (la línea del bytes literal lleva `\n` y el ancla usaba
el nombre ya renombrado); el segundo falló en el ancla del
bloque de documentación de test_71 (el comentario no existe en
el fichero); el tercero falló en `real_body()` de replay.py
(`rec.get("endpoint")` no existe — el registro usa `"id"` — y
`sha` se referenciaba antes de asignarse); en los tres casos se
restauró desde los backups `.v42` (md5 verificados) y se reaplicó
limpio con las anclas corregidas y el orden de sustitución
ajustado (los anclajes de test_71 se aplican ANTES del renombre
global, o el replace sería un no-op silencioso).
Backups `.v42` verificados (md5 idénticos a los pre-parche:
server.py `445dce06…`, test_server.py `dfd36922…`, run_tests.py
`82f38c43…`, README.md `2e70407d…`, replay.py `a146ea12…`).

- P1 server.py (VERSION v42→v43 + entrada v43 en el comentario de
  historial; constante `SENTRY_401_BODY` + handler T01/T02 con
  chequeo de DSN + exención de la puerta X-API-Key para el ingest
  Sentry; elif `/prod/latest-linux.yml` con el cuerpo R2 404;
  corrección del comentario de la puerta B91 (401 37 B, no 0 B) +
  nota v43; `_inworld_stream_a_mp3` → `_inworld_stream_a_audio` +
  `_audio_content_type` + `audioConfig` LINEAR16/48000 en
  `_local_tts`).
- P2: sin cambios en endpoints.json / endpoints-estado.json
  (router 308; locales 285, sin_local 23; inferido 143, observado
  165 — iguales a v42).
- P3 tests/test_server.py (19 literales de cabecera
  `dexter-clon-backend-v42`→v43 + 18 comentarios "ya dice v42."→v43;
  test_17 comentario v43 (B91 vivo 4/4); test_20: caso sin DSN →
  401 Sentry exacto + envelope multilínea con DSN → 200;
  test_41: `/prod` y `/updater` latest-linux.yml con cuerpo R2
  exacto; test_71 renombrado a `_a_audio` + caso WAV; test_72 nuevo
  (`_audio_content_type`); test_14: T01/T02 envían `{"dsn":
  "test"}` en el barrido).
- P4 tests/run_tests.py (prosa "endpoints-estado.json v42"→v43).
- P5 README.md (título v42→v43 + párrafo v43 con las cifras reales
  de esta versión).
- P6 replay-v11/replay.py (corrección documentada del cuerpo real
  B91/B91a: 0 B almacenado → 37 B verificado en vivo 4/4 + ajuste
  de `bytes_real`/`sha_real` en la fila).

## 8. Cambios en v43 (ficheros)

- `server.py`: 2.892 líneas (v42: 2.830), md5
  `1b26b67ae3cad6ff7b676396ae5ec445`, sha256 `7d533a30430a1914…`,
  VERSION = "dexter-clon-backend-v43" (línea 84),
  `assert len(ROUTES) == 308` (línea 690).
- `tests/test_server.py`: 2.976 líneas, md5
  `e424b5452a53906288bfa2e640a8a1bb`, 72 tests (test_01..test_72).
- `tests/run_tests.py`: md5 `002d95151b8581c54777f85cefc20ac9`,
  prosa con "endpoints-estado.json v43" y 284/284 requests.
- `endpoints.json`: md5 `61fee7742ee39bcfd2896fa68baa8139` (308 endpoints,
  sin cambio vs v42).
- `endpoints-estado.json`: md5 `1c19b12602411599d47cf10b63019b2e`
  (sin cambio vs v42).
- `README.md`: md5 `3262adc8ef52e11914d803936f53ee31`
  (título v43 + párrafo v43).
- `tests/RESULTADOS.md`: md5 `99b9e7f9e7c260d73385f3dbd266e654`,
  124/124 PASS.
- Docs nuevos: `silencio-189-v43.md`, `k07-efimero-v43.md`,
  `cliente-local/sesion-v43/informe-sesion-v43.md`,
  `feed-clerk-v43/informe-feed-clerk-v43.md`,
  `replay-v11/resultados-replay-v43.json`,
  `aplicar-parche-v43.py`, `prueba-tts-inworld-v43.py` (no va en el ZIP).
- En el ZIP van además, sanitizados: `docs-servicios/INFORME-servicios.md`
  y `docs-servicios/.env.example` (sanitizados, 0 valores secretos),
  `docs-servicios/integracion-kortex-v41.md`,
  `docs-servicios/verificacion-clerk-v41.md` y
  `docs-servicios/verificacion-tts-inworld-v42.md`.
  NO van: `.env.clerk`, `verifica-clerk-v41.py`,
  `prueba-tts-inworld-v42.py`, `prueba-tts-inworld-v43.py`,
  `prueba-tts-v42-respuesta.bin`, `prueba-tts-v42.mp3`,
  `compara-v43.db`, `prueba-tts-v43.db` ni los 6 ficheros en bruto de
  `docs-servicios/zip/` (credenciales de javier, nunca en un ZIP).

## 9. Tests

**124/124 PASS, 0 FAIL** (`python3 tests/run_tests.py`, ~80 s):
72 servidor + 28 realtime + 24 STRICT_AUTH. Dos tests nuevos en v43
(test_72: `_audio_content_type`; test_71 ampliado con el caso WAV;
test_20 y test_41 reforzados; test_14 con DSN para T01/T02).
test_13/test_14/test_15 sin cambio de conteo (285 locales / 284
requests / 23 sin local). La suite pasó al tercer intento tras el
parche: el primer run dio 122/124 (test_72 sin importar
`clon_server` — NameError — y test_14 con T01/T02 en 401 por el
cuerpo `{}` sin DSN); corregidos ambos en el parche y re-aplicado
limpio desde los backups `.v42`, el run final es 124/124.

Verificación TTS post-parche (clon v43 en 18098, clave solo en el
entorno del proceso hijo): `POST /v1/local/tts` → **200,
`audio/wav`, WAV RIFF 244.104 B, sha `1682fb58…`, primeros bytes
`RIFF…WAVEfmt `** (G-22 verificado en el clon; antes del parche el
mismo test devolvía MP3 con audioConfig ausente).

## 10. Replay clon vs sondeo (post-parche)

`replay-v11/replay.py` (arranca/para el clon en 18081 dev y 18082 strict):
**strict 273/5/18, dev 115/163/18** (592 filas; server sha256 v43
`7d533a30430a1914…` vs v42 `4f1c8b872a922c33…`). Frente a v42
(strict 270/8/18, dev 112/166/18): **+3 EXACTO en ambos modos**
(B91, B91a, T01 — los tres gaps cerrados en v43); las 5
divergencias strict restantes son todas confirmadas/correctas
(H01, H05, H06, T04, U01a — §2.3, 0 gaps reales). B90 strict sigue
EXACTO (el replay normaliza el ticket). B270/B271/B272 no aparecen
en el replay (sin referencia de sondeo). **No se fuerzan los
números.** Detalle y enumeración completa de las 5 divergencias
strict en §2.3. El primer replay post-parche dio 271/7/18 porque
la corrección B91/B91a no se activaba (`rec.get("endpoint")` no
existe); corregido a `rec.get("id")`, re-aplicado el parche desde
los backups y re-ejecutado el replay con el resultado final
273/5/18.

## 11. Qué sigue NO VERIFICADO (acumulado — ver § GAPS A CERO)

La lista completa y medida está en **§2 GAPS A CERO** (20 gaps
itemizados abiertos + grupo de 118 respuestas reconstruidas +
fuera del backend). Resumen de lo que sigue pendiente:

- **OpenAI / xAI: siguen sin llegar** (re-comprobado al arrancar
  v43 y antes de empaquetar: ninguna variable OPENAI/XAI en el
  entorno; solo el falso positivo `JARVIS_TRACE_CONTEXT`). Sin
  ellas no hay pruebas reales de STT (gpt-4o-transcribe),
  realtime xAI ni login Clerk real contra el clon. Quedan para v44.
  **Gaps G-06/G-07.**
- **Canje real B271/B272 sin probar en vivo**: el código del canje
  existe y responde 501 sin clave, pero el intercambio real contra
  Discord/Twitch no se ha ejecutado (faltan los client secrets en
  el entorno del clon + las redirect URIs propias registradas +
  un `code` real). **Gaps G-08/G-09.**
- **Clerk: rotación de la secret key pendiente** (pasó por el chat;
  javier debe rotarla en el Dashboard y enviar la nueva como
  archivo). Con la rotación, re-verificar la Backend API en v44.
- **Frontend API de Kortex**: el clon sigue sirviendo el Clerk
  capturado de Dexter; el override a la app de Kortex
  (`CLERK_PUBLISHABLE_KEY`/`CLERK_APP_ID`) queda para v44, cuando
  javier decida. **Gap G-23** (JWT en modo dev) también espera
  decisión.
- **AutoBlur B265–B269: 0 llamadas en las 3 capturas** (Pro, mi-uso,
  directo con OBS en vivo). La vía ya no es el directo: es cuenta/backend
  (trial sin créditos comprables); siguiente prueba sería Pro de pago +
  horas compradas, decisión y gasto de javier. Siguen `sin_implementar`.
  **Gaps G-01–G-05.**
- **device_id/install_id sigue sin verificar**: 0 llamadas a access/status,
  C07, ui-updates, screen-watch en las 3 capturas (la app ya estaba
  desbloqueada antes de cada captura). El valor `987207e7…` se
  mantiene en v43 (9ª/10ª pasada); su origen real no está
  verificado y la causa del cambio de v39 tampoco. **Gap G-13.**
- **Voz (audio/WSS) no capturable por el método WinINET**: 0 flujos
  directos a OpenAI/Inworld/xAI, 0 websockets en las 3 capturas. Solo el
  lado backend de la voz quedó (transcript-turn, realtime/usage,
  realtime-context, dexter-chat/lines). El TTS Inworld real SÍ quedó
  verificado en v42/v43 por el lado del clon (§1.4); el STT/realtime real
  sigue pendiente de las claves.
- **B73 contenido real no reproducible**: contexto largo generado por
  usuario (6.920–7.043 B, con hechos personales); el clon sirve
  `stream_manager: ""`. **Gap G-14.**
- **B91 demo vs vacío**: el real envía 0 eventos en ventana tranquila
  (confirmado en directo); el clon mantiene eventos demo (necesarios para
  test_17 y para probar SSE). Divergencia confirmada, no un bug. El 401
  de ticket inválido ya es byte-idéntico (G-10/G-11 cerrados en v43).
- **B48 `expected_revision` distinto**: caso 409 no observado; el clon
  ignora expected_revision. **Gap G-15.**
- **B146 ambigüedad id-vs-auth**: la puerta por Authorization sigue el
  patrón de dualidad, pero la hipótesis alternativa (id existe) no está
  descartada. **Gap G-16.**
- **B57 umbrales** (fps ratio ≥0,9, dropped==0, congestion <1): una sola
  muestra sana; no verificados. **Gap G-17.**
- **B104 no acumula el thread**: lines devuelve written true sin poblar
  el thread N05 (gap documentado). **Gap G-18.**
- **B196 cuerpo de Pro de pago**: todo lo observado es TRIAL (subscription
  null); el cuerpo de pago sigue inferido. **Gap G-19.**
- **B47/B48 con patch vacío/inválido** devuelve el objeto actual 200
  (comportamiento no verificado, documentado). **Gap G-20.**
- **Callbacks OAuth Discord/Twitch** (B271/B272): respuesta real no
  observada; canje del `code` real no probado en vivo (falta la clave
  en el entorno + redirect URI propia). El 501/400 del clon es
  comportamiento documentado, no la respuesta real. **Gaps G-08/G-09.**
- **Twitch: confirmar que el Client ID es el de la app de Kortex**
  (el archivo no trae el nombre; la página pegada es de Dexter
  Forge). Discord: faltan scopes OAuth y bot token. Kick: falta
  redirect URI propia.
- **K07 / X-Clerk-Cell**: vigilar en la próxima ventana si la cabecera
  vuelve (ausente 6ª ventana consecutiva).
- **JWKS 29ª ventana** en v44; sesión vs v43 (¿se mantiene
  `987207e7…` 11ª/12ª pasada? ¿la 2ª absoluta (b) se mantiene en
  banda, a 0,222 s del borde?).
- **B264 WS local** (`ws://127.0.0.1:4455`): protocolo sin evidencia.
  **Gap G-24.**
- Deriva U01 preexistente: `inferido` en `endpoints.json`, `observado` en
  `endpoints-estado.json` (no introducida por v42, no tocada).
  **Gap G-25.**
- **Docker**: bloqueado en esta VM (dockerd arranca, `docker run` falla
  setns — documentado, no reintentado sin cambio de entorno).

## 12. Incidencias

- **Parche v43, tres intentos (todos resueltos por restauración desde
  backups `.v42`):** (1) ancla del bloque MP3-crudo de test_71: la
  línea del bytes literal lleva `\n` y el ancla usaba el nombre ya
  renombrado `_inworld_stream_a_audio` (el renombre global se aplica
  antes en la lista); (2) ancla del bloque de documentación de
  test_71: el comentario "La documentación describe…" no existe en
  el fichero; (3) `real_body()` en replay.py: `rec.get("endpoint")`
  no existe (el registro usa `"id"`) y `sha` se referenciaba antes
  de asignarse — el primer replay post-parche dio 271/7/18 y no
  273/5/18. Lecciones v43: verificar cada ancla con `count()` en
  Python contra el texto ORIGINAL antes de fijarla (la verificación
  del parche las cazó las tres antes de aplicar nada); el orden de
  las sustituciones importa (un ancla que depende de un renombre
  debe aplicarse ANTES que él); no referenciar variables antes de
  asignarlas en el código generado.
- **Tests 122/124 en el primer run post-parche:** test_72 sin
  importar `clon_server` (NameError) y test_14 con T01/T02 en 401
  (cuerpo `{}` sin DSN). Corregidos en el parche (import local en
  test_72; `{"dsn": "test"}` para T01/T02 en el barrido) y
  re-aplicado limpio; run final 124/124.
- **Sesión v43, incidencia de harness (sin efecto):** `logs/` no
  existía al arrancar la pasada (a) y `tee` falló; el log del clon
  se reconstruyó completo desde la salida de la sesión y se
  verificó línea a línea. **Lección v43: crear `logs/` en el
  montaje antes de arrancar el clon.**
- **Comparación clon 18097:** el clon se arrancó con `&` en segundo
  plano de `muse.exec`; parado después por PID exacto del proceso
  `python3` (28875, no el PID del envoltorio bash); puertos
  18097/18098 libres verificados.
- **MEMORY.md cambió durante v43** (tres actualizaciones externas
  del contexto: Railway EN VIVO + 9 claves puestas, builder del
  .exe). Las tres se recogen en el Resumen como contexto; ninguna
  cambia el backend v43.
- **Docker:** bloqueado en esta VM (documentado, no reintentado sin
  cambio de entorno).

## 13. Integridad de v1–v42 (re-verificada en v43)

Re-verificación 2026-12-07 00:43 UTC, con `zipfile.testzip()` en memoria
(sin extraer en /tmp) sobre los 42 ZIPs de `~/workspace/your_files/`
(v1–v42): **42/42 OK, 0 corruptos**. Captura total intacta:
`dexter-captura-total-20261206.zip`, 5.708.831 B,
md5 `40be5a21ea2320a7385cd65d7e3f3154`, testzip OK, 1.505 archivos.
v42 intacto: `dexter-clon-backend-v42-20261207.zip`, 3.333.250 B,
md5 `82ade3e8b8644a34c9d3bf45a2b08036`.
Capturas Pro en disco (md5 re-verificados en v38, sin cambios desde
entonces): `captura-pro/dexter-captura-pro.mitm` 10.575.847 B md5
`daf342157f90e7a12e9ff7e4622a7249`; `captura-pro/mi-uso-trafico.mitm`
13.886.835 B md5 `a51ee93f81fa4525b56a6c71f2f2bd17`;
`captura-pro/dexter-directo.mitm` 14.592.912 B md5
`5e31803045f875eb0abe706846e1f71f`.

## 14. Empaquetado

`~/workspace/your_files/dexter-clon-backend-v43-20261207.zip`, generado por
`tools/package-v43.py` (derivado de `tools/package-v42.py`). Contiene server.py v43 (md5
`1b26b67ae3cad6ff7b676396ae5ec445`, sha256 `7d533a30430a1914…`, 2.892 líneas),
tests/ (RESULTADOS.md, 124/124 PASS), informe-v43.md (este informe,
completo, sin placeholders), INDICE.md, MD5SUMS.txt, endpoints.json (308),
endpoints-estado.json, los 6 docs nuevos de v43
(silencio-189-v43, k07-efimero-v43, informe-sesion-v43,
informe-feed-clerk-v43, resultados-replay-v43.json,
verificacion-tts-inworld-v42 — heredado) + `docs-servicios/INFORME-servicios.md` y
`.env.example` (sanitizados) + `docs-servicios/integracion-kortex-v41.md`
y `verificacion-clerk-v41.md`, `ENTRADA-v43.md` y **`ENTRADA-v44.md`
DENTRO del ZIP** (lección v40: en v40 faltó la ENTRADA siguiente),
y la herramienta de parche v43. Verificación:
`unzip -t` limpio (sin errores), `zipfile.testzip()` OK en memoria,
informe dentro del ZIP completo (sin placeholders — verificado por
lectura directa del contenido del ZIP, byte-idéntico al de disco) y
`ENTRADA-v44.md` presente dentro del ZIP. No incluye los 364 archivos
OTA (52 MB), los modelos ONNX, la copia parcheada del cliente (62 MB),
la BD, `.env.clerk`, `verifica-clerk-v41.py`,
`prueba-tts-inworld-v42.py`, `prueba-tts-inworld-v43.py`,
`prueba-tts-v42-respuesta.bin`, `prueba-tts-v42.mp3` ni los 6 ficheros en bruto
de `docs-servicios/zip/` (credenciales de javier, nunca en un ZIP): se
referencian por ruta (ver README.md).

Nota de autorreferencia: el tamaño y el md5 del propio ZIP **no se escriben
en este informe**, porque el informe va dentro del ZIP y su contenido
determinaría su propio hash (un número aquí quedaría obsoleto en cuanto se
re-empaquetara). Tamaño y md5 del ZIP entregado constan en el **informe de
entrega del coordinador** (fuera del ZIP) y se verifican con `md5sum` sobre
el fichero entregado; los md5 de cada fichero contenido están en
`MD5SUMS.txt` dentro del ZIP.
