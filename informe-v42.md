# Informe v42 — clon Dexter backend

## Resumen

v42 es una versión **con cambio de comportamiento deliberado**
(router **308/308**, tests **123/123 PASS**): el **TTS real de
Inworld queda verificado en vivo contra el clon y corregido** —
el upstream devuelve JSON-lines con `audioContent` base64 (MP3
real, FF FB), no MP3 crudo; el clon ahora decodifica el stream y
sirve MP3 real (test_71). Y v42 establece la **línea base de gaps
hasta cero** (§ GAPS A CERO, requisito permanente de javier
desde las 00:56 CET: BACKEND 100% IDÉNTICO, listón cero gaps).
Sesión 3.5.4 vs clon v41, DUR=195: **sin regresión, silencio ≥189 s
en ambas pasadas (18ª vez consecutiva)**; gaps 18,282/18,219 s (en
rango; mínimo de la serie sigue 17,539 s de v24a). El `device_id`/
`install_id` **se MANTIENE en `987207e7…`** (7ª/8ª pasada
consecutiva). La 2ª consulta absoluta (b) **se mantiene en la banda**
(+27,020 s). Feed + Clerk, 26ª ventana: **sin cambios reales de
cuerpo** (3.5.4; JWKS 27ª ventana sin rotación), pero
**`X-Clerk-Cell` sigue AUSENTE** (5ª ventana consecutiva).
`/health` en vivo sigue `fc04fdd` (23:43:45 UTC, uptime 35.283 s;
71 B). Replay post-parche idéntico a v41: strict 270/8/18, dev
112/166/18. **OpenAI y xAI siguen sin llegar.**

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

**Actualizaciones de javier durante v42 (fuera del backend, trabajo
del padre, se recogen como contexto):** (1) GitHub conectado
(mediamarktatti-maker) y FULLSTACK v1 entregado y verificado
(`dexter-clon-fullstack-v1-20261207.zip`, backend v39 + cliente
real 3.5.3 parcheado); (2) preparación GitHub → Railway (repo
kortex-backend, token de Railway subido como archivo — su valor
NUNCA se reproduce); (3) orden de seguir sin parar hasta un .exe
IDÉNTICO AL ORIGINAL al 100% (builder lanzado; techo honesto: el
instalador NSIS incrusta marcas de tiempo y la firma requeriría el
certificado de Dexter). Ninguna de las tres cambia el backend v42.

**Objetivo rector (javier, 2026-12-06 22:46 CET, reafirmado
2026-12-07 00:13 CET): CLON EXACTO 100% REAL E IDÉNTICO, backend
real y frontend iguales.** Techo honesto ya dicho: el código
fuente original, el código del backend y la DB real no existen en
público y no se pueden capturar — el clon es reconstrucción del
comportamiento (respuestas exactas) + el frontend ES el cliente
real (mismo asar) apuntado al clon. **Claves (2026-12-06 22:55
CET):** javier dará las claves (OpenAI/Inworld/xAI y, si quiere
login real, su propia app Clerk) NUNCA por chat: por variables de
entorno / Secure Vault. Nunca su login de Dexter ni contraseñas. El
clon arranca sin ellas en modo local.

## 1. Bloque 1 — TTS real Inworld verificado en vivo + parche (CON cambio)

La clave `INWORLD_API_KEY` se probó en vivo contra el clon en v42
(`docs-servicios/verificacion-tts-inworld-v42.md`, 0 secretos; la
clave vive solo en `docs-servicios/zip/inword.txt` y viajó solo en
el entorno del proceso hijo — **su valor NUNCA se reproduce en
ningún informe, log, código ni ZIP**).

- `POST /v1/local/tts {"text": "Hello, this is a test."}` con la
  clave en el entorno → **200, `audio/mpeg`, 38.934 B en 0,8 s**
  (1ª llamada) y **47.231 B** (2ª llamada, cuerpo guardado para
  análisis). El esquema de auth del clon (Bearer + `POST
  https://api.inworld.ai/tts/v1/voice:stream`, `voiceId: "Mark"`,
  `modelId: "inworld-tts-1.5-mini"`) **queda VERIFICADO en vivo** —
  ya no es "no verificado" como decía el comentario de `_local_tts`.
  Gap R03 **CERRADO en v42** (ver § GAPS A CERO).
- **Hallazgo: el upstream devuelve JSON-lines con base64, no MP3
  crudo.** 6 líneas `{"result": {"audioContent": "<base64>",
  "usage": {...}}}`; concatenando el base64 decodificado: **34.944 B
  de MP3 real** (primeros bytes `ff fb 94 …`, frame sync MP3
  válido). El clon servía ese JSON-lines crudo con la etiqueta
  `audio/mpeg` — etiqueta falsa.
- **Parche v42:** `_local_tts` decodifica el stream con el helper
  `_inworld_stream_a_mp3()` y sirve **MP3 real** con `audio/mpeg`.
  Si el cuerpo no es un stream JSON-lines (p. ej. MP3 crudo
  directo), se sirve tal cual — sin regresión. Cubierto por
  `test_71` (unitario, sin red ni claves). Verificado en vivo
  contra el código v42 parcheado: **200, `audio/mpeg`, 34.176 B,
  primeros bytes `\xff\xfb`** (MP3 real; el tamaño varía entre
  llamadas porque el audio TTS es no determinista).
- **Sub-gap nuevo G-22 (ver § GAPS A CERO):** el contrato (R03)
  dice `audioEncoding: LINEAR16` (WAV) y que el cliente parsea la
  cabecera WAV — pero el upstream sirvió MP3 (FF FB) en las 3
  llamadas de v42. Contradicción abierta, NO VERIFICADA del todo.
- Artefactos de análisis `prueba-tts-v42-respuesta.bin` (47.231 B,
  crudo) y `prueba-tts-v42.mp3` (34.944 B, decodificado) quedan en
  la raíz del clon como evidencia; **NO van en el ZIP**. El script
  de prueba `prueba-tts-inworld-v42.py` tampoco va en el ZIP (igual
  que `verifica-clerk-v41.py`).

## 2. GAPS A CERO — línea base v42 (sección permanente desde v42)

Medido 2026-12-07 00:03 UTC sobre el estado v42
(`endpoints.json` md5 `61fee774…`, `endpoints-estado.json` md5
`1c19b126…`, `replay-v11/resultados-replay-v42.json`, 592 filas,
`server.py` sha256 `4f1c8b87…`). v41 no tenía lista de gaps: **v42
es la línea base**. Delta en v42: **cerrado 1** (R03: auth Inworld
+ formato del stream, era NO VERIFICADO); **nuevo 1** (G-22 R03b,
surgido al verificar R03); el resto, heredado de v41 y ahora
itemizado por primera vez.

### 2.1 Resumen medido

| Categoría | Medida v42 | Fuente |
|---|---|---|
| Router | 308/308 (locales 285, sin_local 23) | `endpoints-estado.json` |
| `sin_implementar` | **5** (B265–B269) | §2.2 G-01–G-05 |
| `501_sin_clave` | **4** (B108, B111, B271, B272) | §2.2 G-06–G-09 |
| `externo_501` | 14 (hosts de terceros, fuera del backend) | §2.5 |
| `no_http` | 4 (B264 WS, R01/R02 WSS, C05 IPC) | §2.2 G-24 + §2.5 |
| Inferido / observado | **143 / 165** de 308 | `endpoints.json` |
| Respuestas reconstruidas (grupo) | **118** (109 `persistido` + 9 `real_local` inferidos) | §2.4 |
| Replay strict | 270 EXACTO / **8 DIVERGENTE** / 18 NO_COMPARABLE (de 296) | §2.3 |
| Replay dev | 112 EXACTO / 166 DIVERGENTE / 18 NO_COMPARABLE (de 296) | §2.3 |
| Gaps itemizados abiertos | **25** (G-01–G-25) | §2.2 |
| Endpoints observados sin implementar (backend) | **0** | §2.2 |
| `device_id` sin verificar | **1** (G-13) | §2.2 |

### 2.2 Gaps itemizados abiertos (25)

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
| G-10 | B91 `GET /v1/events?ticket=…` | Replay strict DIVERGENTE: real 401 **0 B** vs clon 401 **37 B** `{"ok":false,"error":"INVALID_TICKET"}` | **Cerrable sin cuenta (candidato v43):** devolver 401 con cuerpo vacío en ticket inválido + actualizar los asserts de test que fijan los 37 B (test_17 y §B91) |
| G-11 | B91a (misma ruta, 2ª fila del replay) | Idem G-10 (misma causa, misma divergencia) | Idem G-10 |
| G-12 | T01 `POST /api/4512100240130048/envelope/` (Sentry) | Replay strict DIVERGENTE: real 401 **99 B** `{"detail":"bad envelope authentication header","causes":["missing field \`dsn\` at line 1 column 2"]}` (sha `e4ac73bd…`, cuerpo real conocido) vs clon 401 **38 B** `MISSING_API_KEY` | **Cerrable sin cuenta (candidato v43):** servir el cuerpo Sentry 401 exacto en esa ruta sin DSN válido |
| G-13 | `device_id`/`install_id` `987207e7…` | Origen y causa del valor actual **NO VERIFICADOS** (7ª/8ª pasada consecutiva en v42; cambió en v39 desde `27af5841…` sin causa; el clon no lo genera, solo lo almacena) | Sin vía conocida sin su cuenta; se vigila cada versión |
| G-14 | B73 contenido real no reproducible | Contexto largo de usuario (6.920–7.043 B, hechos personales); el clon sirve `stream_manager: ""` | Sin vía (contenido personal no reproducible) |
| G-15 | B48 `expected_revision` distinto | Caso 409 no observado; el clon ignora `expected_revision` | Tráfico con 409 real (cuenta) |
| G-16 | B146 ambigüedad id-vs-auth | Puerta por `Authorization` según dualidad; hipótesis alternativa (id existe) no descartada | Tráfico que discrimine (cuenta) |
| G-17 | B57 umbrales (fps ratio ≥0,9, dropped==0, congestion <1) | Una sola muestra sana; no verificados | Más muestras sanas/enfermas (cuenta) |
| G-18 | B104 no acumula el thread | `lines` devuelve written true sin poblar el thread N05 | Tráfico con thread real (cuenta) |
| G-19 | B196 cuerpo de Pro de pago | Todo lo observado es TRIAL (subscription null); el cuerpo de pago sigue inferido | Cuenta Pro de pago |
| G-20 | B47/B48 patch vacío/inválido | Devuelve el objeto actual 200 (comportamiento no verificado) | Tráfico con patch vacío/inválido (cuenta) |
| G-21 | U01 `/prod/latest-linux.yml` | Clon 404 NestJS **93 B** vs R2 404 propio **27.150 B** (sha `62c1c0b2…`, verificado en feed v42) | **Cerrable sin cuenta (candidato v43):** servir el cuerpo R2 exacto en esa ruta |
| G-22 | R03b audio WAV vs MP3 | Contrato R03: `audioEncoding: LINEAR16` (WAV) y cliente que parsea cabecera WAV; en vivo en v42 el upstream sirvió **MP3 (FF FB)** en las 3 llamadas | Verificar con más llamadas / otra voz; si se confirma MP3, corregir la nota R03 |
| G-23 | JWT en modo dev | El clon **no verifica Bearer** en modo dev: 161 filas dev-status (real 401 vs clon 200/201) — divergencia **deliberada y documentada** en README; `STRICT_AUTH` existe y pasa 24/24 | **Decisión pendiente:** ¿el clon por defecto debe exigir Bearer como el real? |
| G-24 | B264 WS `ws://127.0.0.1:4455` | `no_http`; protocolo WS local sin evidencia observada | Sin evidencia para implementar |
| G-25 | Deriva U01 | `inferido` en `endpoints.json`, `observado` en `endpoints-estado.json` (preexistente, no introducida por v42) | Documentación (no tocar sin evidencia) |

### 2.3 Diffs del replay strict (8 divergentes + 18 no comparables)

**8 DIVERGENTE en strict** (de 296 filas; `resultados-replay-v42.json`):

| Fila | Real | Clon | Veredicto |
|---|---|---|---|
| B91 | 401, 0 B | 401, 37 B | **Gap real G-10** |
| B91a | 401, 0 B | 401, 37 B | **Gap real G-11** |
| H01 `GET /health` | 200, 72 B, release `8effdc3` | 200, 72 B, release `fc04fdd` | **Confirmada/correcta: referencia del replay desactualizada** (el sondeo es anterior al redespliegue; el vivo actual es `fc04fdd`, verificado en v42) — no es gap del clon |
| H05 `GET /widgets/health` | 200, 81 B | 401, 38 B | **Confirmada/correcta: otro host** (`dexter.up.railway.app`, hoy dado de baja); en el host backend el 401 es correcto |
| H06 `GET /widgets/health` | 200, 81 B | 401, 38 B | **Confirmada/correcta: otro host** (`widgets.up.railway.app`, hoy dado de baja) |
| T01 | 401, 99 B | 401, 38 B | **Gap real G-12** |
| T04 `GET /cdn-cgi/trace` | 200, 266 B | 401, 38 B | **Confirmada/correcta: fuera del backend** (endpoint de diagnóstico Cloudflare, no del backend Dexter) |
| U01a `GET /updater/latest.yml` | 200, 357 B, sha `b02433fc…` | 200, 357 B, sha `dcee3111…` | **Confirmada/correcta: referencia desactualizada** (el vivo actual es `dcee3111…`, byte-idéntico al clon — feed v42) |

**18 NO_COMPARABLE en strict:** 13 filas de **hosts externos**
(H03 `dexterbackend-production.up.railway.app`; W07a–d
`dexter.up`/`widgets.up.railway.app`; W02 `www.youtube.com`;
W03a–b `youtube-nocookie`/`i.ytimg.com`; W04a–b
`api.deezer.com`; W05 `open.spotify.com`; W06
`music.apple.com`; C03 `accounts.dexterai.org`) + 5 filas **sin
dato real** (B264 ×2, H04, R03, T03 — timeout/TCP sin respuesta
en el sondeo). Ninguna es una ruta del backend Dexter.

**166 DIVERGENTE en dev** (de 296 filas): 161 son **status
distinto** — real 401 vs clon 200/201 (98), 404 (13), 400 (6),
501 (4), 409 (1) — porque el replay dev no lleva sesión Clerk y
el clon en modo dev no verifica Bearer (G-23, deliberado); 2 son
B91/B91a (G-10/G-11); 1 es T01 (G-12); 1 es U01a y 1 es H01
(referencias desactualizadas, §2.3). **No son 166 gaps
independientes: son 161 manifestaciones de G-23 + 5 filas ya
contadas.** 51 filas cambian sha/cuerpo entre v41 y v42 por UUIDs
aleatorios que el clon genera por petición; **0 cambios de clase**.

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
  en v42 vía `/v1/local/tts`, G-22 aparte), C01–C04, C06, C07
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

### 2.6 Bloqueados por cuenta/claves de javier (resumen)

G-01–G-05 (AutoBlur, Pro de pago + horas), G-06/G-07 (OpenAI),
G-08/G-09 (client secrets Discord/Twitch + redirect URIs +
`code` real), G-19 (Pro de pago), G-15–G-18/G-20 (tráfico
autenticado), grupo de 118 (tráfico autenticado), rotación de la
secret key de Clerk (pasó por el chat — ver §6). Todos quedan en
la lista hasta que llegue la evidencia; **ninguno se da por
cerrado sin ella**.

## 3. Bloque 2 — sesión packed 3.5.4 vs clon v41 (dos pasadas, DUR=195)

Setup: `cliente-local/sesion-v42/` copiado de sesion-v41 con
`rsync -a --no-owner --no-group` (lección v38 aplicada desde el
montaje: `diff` de `find` idéntico excluidos `logs/` e informes,
asar md5 `a33e5397c9acb2d3104e779c8694d2d7`, binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a`). Scripts renombrados con
`sed -i` (sin `sed > mismo-fichero`). `app-update.yml` cambiado a
`http://127.0.0.1:18087/prod` antes de la pasada (a) y restaurado a
`/updater` después de la (b) (`diff` limpio contra
`app-update.yml.v42-backup`). Sin intento fallido en v42.
`sesion-v41/` intacto (solo `logs/tmp/norm-v41a.txt` y
`norm-v41b.txt` regenerados para la comparación de multisets).

- **Pasada (a) 23:44:41–23:48:14 UTC** (clon v41 PID 14842, sin clave):
  1er manifiesto +9,017 s, 2º +27,299 s, **gap 18,282 s**; silencio
  **[203,139, 204,139] s**; última línea Chromium +200,060 s tras el último
  POST; Electron vivo en los 14 muestreos; `device_id`/`install_id`
  **987207e7… (7ª pasada consecutiva)**. Sondas (a) 12/12 idénticas a v41
  normalizadas (salvo `Date`, request-ids y la etiqueta de versión v40→v41).
- **Pasada (b) 23:49:06–23:52:39 UTC** (clon v41 PID 15689, CON la clave
  fallback real extraída de main.js solo en memoria, sha256[:8] `933ad702`,
  longitud 14, valor nunca mostrado — mismo método que el sondeo
  `get_api_key()`): 1er manifiesto +8,801 s, 2º +27,020 s,
  **gap 18,219 s**; silencio **[202,685, 203,685] s**; última línea Chromium
  +200,110 s; Electron vivo en los 14 muestreos; `device_id`
  **987207e7… (8ª pasada consecutiva)**. Sondas (b) 13/13 idénticas a v41b
  (diff solo las 2 líneas de etiqueta v41b→v42b).
- Ambas: manifiesto OTA ×2 (65.621 B, md5 `236079a2…`), `ui-updates` 200 con
  `app_version` 3.5.4, `channel: "prod"`, `reason: 'main_mismatch'`,
  364 ficheros, 52.408.703 bytes; `access/status` 200, 48 B exactos;
  `electron.log` 94 líneas, `proxy.ndjson` 7 eventos; 26 líneas ERROR,
  0 sentry, `music warmup skipped` 1; AutoBlur en frío 0 intentos.
  `state.json` final:
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`.
  Multiset Electron (a) vs (b) 0 líneas; vs v41a/v41b idéntico salvo las 4
  líneas de ruta (sesion-v41→sesion-v42) — comparado con
  `normaliza-electron.py` + `LC_ALL=C sort`. Eventos proxy idénticos. Gap
  mínimo de la serie sigue 17,539 s (v24a); gaps en rango, sin re-apertura
  de la clasificación de v19 (el gap es el único criterio; 2ª consulta
  absoluta en banda 25,34–30,00 s, solo observación). **Silencio ≥189 s
  establecido en ambas pasadas — 18ª vez consecutiva.** Probes post-sesión
  AutoBlur/B269/C07 6/6 con los shas de v20–v41 (B265 49f86dea, B266
  99284e92, B267 939e19a6, B268 49cc7f60, B269 00c4992f, C07 5f82b1bb).
  Clon (b) parado por PID exacto 15689; puertos 18084/18087 libres;
  server.py md5 intacto.
- Latencias (a): ui-updates 229,5 ms, access/status 109,9 ms, OPTIONS
  6,5 ms. Latencias (b): ui-updates 228,9 ms, access/status 161,2 ms,
  OPTIONS 2,9 ms. Líneas de log del clon: (a) 19, (b) 27 (2 clave + 1 arranque + 13 sondas + 5 sesión + 6
  sondas AutoBlur post-sesión; igual que v41b).
  electron.log 92 líneas no vacías en ambas.
- **Seguimiento (§3.12 del informe de sesión): el `device_id` /
  `install_id` SE MANTIENE en `987207e7f69fd061bd1a01e929f990ea`** —
  7ª/8ª pasada consecutiva con el nuevo valor de v39 (antes
  `27af5841…` en v35–v38, 8 pasadas). El `userdata-prev` de la pasada
  (a) ya contiene `987207e7…` (resto del userData de v41 (b)). Causa
  del cambio de v39 sigue NO VERIFICADA (precedente v35; el cliente
  es idéntico — mismo `packed/`, mismo asar md5 — y el clon no genera
  el id, solo lo almacena; el cambio es ambiental, no del clon). Se
  vigila en v43. **Gap G-13.**
- **2ª absoluta (b) +27,020 s: SE MANTIENE EN LA BANDA** 25,34–30,00 s
  (solo observación, decisión v24, sin re-apertura). Precedente:
  v41b +26,766 s, v40b +26,179 s, v39b +25,184 s.
- Detalle completo en `cliente-local/sesion-v42/informe-sesion-v42.md` y
  `silencio-189-v42.md`.

## 4. Bloque 3 — feed R2 + Clerk, vigesimosexta ventana: sin cambios reales de cuerpo; `X-Clerk-Cell` sigue ausente (5ª ventana)

Ventana 2026-12-06 23:52:58–23:53:13 UTC. 11/11 sondas, sin cambio de cuerpo.
Feed sigue 3.5.4 (no hay 3.5.5): latest.yml 357 B `dcee3111`,
latest-mac.yml 864 B `a7fb4f23`, manifiesto 65.621 B `8015aa08`,
latest-linux.yml 404 27.150 B `62c1c0b2`, HEAD instalador
`Content-Length: 115048880`, mismo ETag/LM.

- K01 JWKS 450 B `5d8dd15b` — **27ª ventana sin rotación**; LM
  `Sun, 06 Dec 2026 16:05:06 GMT` (nueva generación, PoP DFW,
  `CF-Cache-Status: HIT`; v41: 11:48:28 GMT, ATL).
  K02 environment 9.510 B raw `17a4a508` — LM
  `Sun, 06 Dec 2026 23:53:06 GMT` (nueva generación; v41:
  23:21:44 GMT), PoP EWR, `CF-Cache-Status: EXPIRED` (v41: SJC,
  HIT). K03 bundle 5.125.12 320.433 B `905c8681`, mismo ETag.
  K08 404 19 B `b16e1576`, K09 302 74 B `15591e66` (misma Location).
- K07 `/v1/client` 300 B, raw sha `85e0ad18c070` (v41 `5b3d51988f8c`) —
  solo el id efímero (`client_3N7XvGWcGFxZGbEhwlZv8Qp1rUU` →
  `client_3N7bjk3aChkNDljI3e0NDHlY3PG`) + timestamps (1796599307792 →
  1796601189993); **normalizado byte-idéntico a v41**.
- **`X-Clerk-Cell` sigue AUSENTE en v42: 0 ocurrencias en las 6
  respuestas Clerk** (5ª ventana consecutiva sin ella; v37 la tenía
  en 5; K03 nunca). Cuerpos sin cambio; el clon nunca sirvió
  `X-Clerk-Cell`, así que sin parche. Se confirma la tendencia a
  retirada.
- Redacción: NEL + set-cookie redactados en 6/6 ficheros Clerk; líneas
  preservadas 34/34/23/35/26/25 (idénticas a v41, sin pérdida de
  líneas esta ventana); solo K07 tiene una línea real
  `Authorization:` redactada (1, el JWT anónimo efímero del cliente);
  0 `Authorization:` con valor en ningún fichero (los `eyJ` del
  árbol son base64 dentro del cuerpo del manifiesto OTA U03, igual
  que en v41). `pk_live` en K03: 1 línea con el prefijo literal, sin valor.
- Comparación vs clon v41 (puerto 18097, PID 16756 del proceso
  `python3`, parado después por PID exacto; puerto libre):
  **16/16 rutas byte-idénticas a la comparación de v41**
  (0 rutas distintas vs `clon-comparacion-v41.json`).
  `/prod/latest-linux.yml`: clon 404 NestJS 93 B vs R2 404 propio
  27.150 B (situación conocida — **gap G-21**, candidato v43).
- Detalle en `feed-clerk-v42/informe-feed-clerk-v42.md` y
  `k07-efimero-v42.md` (raíz del clon, lección v40). Trabajo en
  `feed-clerk-v42/` (scripts copiados de v41 con sed; etiquetas
  actualizadas "clon v40"→"clon v41",
  "dexter-clon-backend-v40"→"dexter-clon-backend-v41",
  "Vigesimoquinta"→"Vigesimosexta").

## 5. Bloque 4 — verificación en vivo de `/health`: release sigue `fc04fdd`

2026-12-06 23:43:45 UTC: raíz `/health` → 200,
`{"status":"ok","api_version":"v1","uptime_s":35283,"release":"fc04fdd"}`,
71 B. `/widgets/health` sin clave → 401,
`{"ok":false,"error":"MISSING_API_KEY"}`, 38 B (cuerpo verificado
23:18:29 UTC en v41; en v42 se verificó `/health` 23:43:45 UTC).
Release sigue `fc04fdd`; sin parche en este punto.
El clon sirve 72 B por diseño (uptime propio de 6 dígitos, como el
real antes del redespliegue; el real con uptime de 5 dígitos mide
71 B — ver el comentario de `health_body()` en server.py).

## 6. Bloque 1 (continuación) — claves de terceros (OpenAI/xAI/Clerk)

- **OpenAI (`OPENAI_API_KEY` — STT `gpt-4o-transcribe` + realtime) y
  xAI (`XAI_API_KEY` — realtime): siguen sin llegar**
  (re-comprobado al arrancar v42, antes de empaquetar y en el
  entorno: ninguna variable OPENAI/XAI; solo el falso positivo
  `JARVIS_TRACE_CONTEXT`). Sin ellas no hay pruebas reales de STT
  ni realtime xAI contra el clon. Quedan para v43, cuando javier
  las dé por variables de entorno / Secure Vault (nunca por chat).
  El clon sigue en modo local con mocks documentados.
  **Gaps G-06/G-07.**
- **Clerk: rotación de la secret key pendiente** (pasó por el chat;
  javier debe rotarla en el Dashboard y enviar la nueva como
  archivo). `clerk.txt` sigue en 283 líneas, md5 `fcf3fe6b…`
  (misma clave, sin rotación en v42). Con la rotación, re-verificar
  la Backend API en v43. La secret key vive en
  `~/workspace/dexter-clon/docs-servicios/.env.clerk` (modo 600) —
  su valor NUNCA se reproduce.
- **Frontend API de Kortex**: el clon sigue sirviendo el Clerk
  capturado de Dexter; el override a la app de Kortex
  (`CLERK_PUBLISHABLE_KEY`/`CLERK_APP_ID`) queda para v43, cuando
  javier decida.
- **Inworld**: clave verificada en vivo en v42 (§1) y TTS real
  funcionando contra el clon; la clave NO queda en el entorno del
  clon (solo en `inword.txt`; el cableado se activa exportando
  `INWORLD_API_KEY`). **Gap R03 CERRADO en v42.**
- **Discord/Twitch/Kick/Telegram**: client secrets verificados en
  vivo por el analizador, pero **no puestos en el entorno del clon**
  (los valores viven solo en `docs-servicios/zip/*.txt`). El canje
  real B271/B272 se activa exportando `DISCORD_CLIENT_SECRET` /
  `TWITCH_CLIENT_SECRET` (+ IDs y redirect URIs). Sin ellos, el
  clon responde 501 `sin_clave_configurada` (test_69/test_70).
  **Gaps G-08/G-09.**

## 7. Parches aplicados (coordinador)

`aplicar-parche-v42.py` (escrito directamente, no derivado del
generador de v38: el alcance es mediano pero el script es
reproducible y autónomo, con backups `.v41` y asserts de
verificación; aplicado limpio al segundo intento — el primer
intento falló en P1e porque el ancla del detalle 502 terminaba en
`"})` y no en `")`; restaurado desde los backups `.v41` (md5
verificados) y reaplicado limpio).
Backups `.v41` verificados (md5 idénticos a los pre-parche:
server.py `bde5a854…`, test_server.py `0257e468…`, run_tests.py
`3e50795c…`, README.md `d994c14d…`).

- P1 server.py (VERSION v41→v42 + entrada v42 en el comentario de
  historial; helper `_inworld_stream_a_mp3` + decodificación del
  stream en `_local_tts`; comentario de auth Inworld NO
  VERIFICADO→VERIFICADO en vivo en v42; detalle 502 actualizado).
- P2: sin cambios en endpoints.json / endpoints-estado.json
  (router 308; locales 285, sin_local 23; inferido 143, observado
  165 — iguales a v41).
- P3 tests/test_server.py (18 literales de cabecera
  `dexter-clon-backend-v41`→v42 + 18 comentarios "La cabecera del
  clon ya dice v41."→v42; test_71 nuevo: `_inworld_stream_a_mp3`
  + doc de verificación TTS v42).
- P4 tests/run_tests.py (prosa "endpoints-estado.json v41"→v42).
- P5 README.md (título v41→v42 + párrafo v42 con las cifras reales
  de esta versión).

## 8. Cambios en v42 (ficheros)

- `server.py`: 2.830 líneas (v41: 2.788), md5
  `445dce06ae1680727d96cd66ec90997c`, sha256 `4f1c8b872a922c33…`,
  VERSION = "dexter-clon-backend-v42" (línea 84),
  `assert len(ROUTES) == 308` (línea 680).
- `tests/test_server.py`: 2.897 líneas, md5
  `dfd369222f13e498ece6100f32919cda`, 71 tests (test_01..test_71).
- `tests/run_tests.py`: md5 `82f38c439f76471b9aee362652104793`,
  prosa con "endpoints-estado.json v42" y 284/284 requests.
- `endpoints.json`: md5 `61fee7742ee39bcfd2896fa68baa8139` (308 endpoints,
  sin cambio vs v41).
- `endpoints-estado.json`: md5 `1c19b12602411599d47cf10b63019b2e`
  (sin cambio vs v41).
- `README.md`: md5 `2e70407d156bb25bd36689c433ce0b6e`
  (título v42 + párrafo v42).
- `tests/RESULTADOS.md`: md5 `35e67f23f361f8441619893f30dc5dd7`,
  123/123 PASS.
- Docs nuevos: `silencio-189-v42.md`, `k07-efimero-v42.md`,
  `cliente-local/sesion-v42/informe-sesion-v42.md`,
  `feed-clerk-v42/informe-feed-clerk-v42.md`,
  `docs-servicios/verificacion-tts-inworld-v42.md`,
  `replay-v11/resultados-replay-v42.json`,
  `aplicar-parche-v42.py`, `prueba-tts-inworld-v42.py` (no va en el ZIP).
- En el ZIP van además, sanitizados: `docs-servicios/INFORME-servicios.md`
  y `docs-servicios/.env.example` (sanitizados, 0 valores secretos),
  `docs-servicios/integracion-kortex-v41.md`,
  `docs-servicios/verificacion-clerk-v41.md` y
  `docs-servicios/verificacion-tts-inworld-v42.md` (nuevo).
  NO van: `.env.clerk`, `verifica-clerk-v41.py`,
  `prueba-tts-inworld-v42.py`, `prueba-tts-v42-respuesta.bin`,
  `prueba-tts-v42.mp3` ni los 6 ficheros en bruto de
  `docs-servicios/zip/` (credenciales de javier, nunca en un ZIP).

## 9. Tests

**123/123 PASS, 0 FAIL** (`python3 tests/run_tests.py`, ~85 s):
71 servidor + 28 realtime + 24 STRICT_AUTH. Un test nuevo en v42
(test_71: `_inworld_stream_a_mp3` + doc TTS v42); test_13/
test_14/test_15 sin cambio (285 locales / 284 requests / 23 sin
local). La suite pasa a la primera tras el parche. Nota: en la
salida del run puede aparecer un `ConnectionResetError` del servidor
HTTP (un cliente de test cierra la conexión a mitad de petición) —
ruido del servidor, sin efecto en el veredicto; no aparece en
RESULTADOS.md.

Smoke test previo a la suite (clon v42 en 18098, parado por PID
exacto 18359; incidencia: la primera invocación arrancó con
`--db /tmp/nonexistent` por error de tecleo y hubo que parar ese
proceso antes de la suite — el fichero se borró; la DB de sonda va
bajo el workspace, nunca en `/tmp`): `/__clon/info` 15 claves todas
`false`, scopes 35, polls 2; B271 con `code` sin clave → 501
`sin_clave_configurada`; `/v1/local/tts` sin clave → 501.

Verificación TTS post-parche (clon v42 en 18098, clave solo en el
entorno del proceso hijo): `POST /v1/local/tts` → **200,
`audio/mpeg`, 34.176 B, primeros bytes `\xff\xfb`** (MP3 real;
antes del parche el mismo test devolvía JSON-lines).

## 10. Replay clon vs sondeo (post-parche)

`replay-v11/replay.py` (arranca/para el clon en 18081 dev y 18082 strict):
**strict 270/8/18, dev 112/166/18 — idénticos a v41** (592 filas en ambas
versiones; server sha256 v42 `4f1c8b872a922c33…` vs v41 `d4720c732c075203…`).
51 filas cambian algún campo en dev (51 `sha_clon`/`cuerpo_clon_resumen`
por UUIDs aleatorios que el clon genera por petición) y 0
en strict — **0 cambios de clase**. B90 strict sigue EXACTO (el
replay normaliza el ticket). B91/B91a siguen DIVERGENTE en ambos
modos (real 0 B vs clon 37 B — **gaps G-10/G-11, candidatos v43**).
B270/B271/B272 no aparecen en el replay (sin referencia de sondeo).
**No se fuerzan los números.** Detalle y enumeración completa de
las 8 divergencias strict en §2.3.

## 11. Qué sigue NO VERIFICADO (acumulado — ver § GAPS A CERO)

La lista completa y medida está en **§2 GAPS A CERO** (25 gaps
itemizados G-01–G-25 + grupo de 118 respuestas reconstruidas +
fuera del backend). Resumen de lo que sigue pendiente:

- **OpenAI / xAI: siguen sin llegar** (re-comprobado al arrancar
  v42 y antes de empaquetar: ninguna variable OPENAI/XAI en el
  entorno; solo el falso positivo `JARVIS_TRACE_CONTEXT`). Sin
  ellas no hay pruebas reales de STT (gpt-4o-transcribe),
  realtime xAI ni login Clerk real contra el clon. Quedan para v43.
  **Gaps G-06/G-07.**
- **Canje real B271/B272 sin probar en vivo**: el código del canje
  existe y responde 501 sin clave, pero el intercambio real contra
  Discord/Twitch no se ha ejecutado (faltan los client secrets en
  el entorno del clon + las redirect URIs propias registradas +
  un `code` real). **Gaps G-08/G-09.**
- **Clerk: rotación de la secret key pendiente** (pasó por el chat;
  javier debe rotarla en el Dashboard y enviar la nueva como
  archivo). Con la rotación, re-verificar la Backend API en v43.
- **Frontend API de Kortex**: el clon sigue sirviendo el Clerk
  capturado de Dexter; el override a la app de Kortex
  (`CLERK_PUBLISHABLE_KEY`/`CLERK_APP_ID`) queda para v43, cuando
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
  mantiene en v42 (7ª/8ª pasada); su origen real no está
  verificado y la causa del cambio de v39 tampoco. **Gap G-13.**
- **Voz (audio/WSS) no capturable por el método WinINET**: 0 flujos
  directos a OpenAI/Inworld/xAI, 0 websockets en las 3 capturas. Solo el
  lado backend de la voz quedó (transcript-turn, realtime/usage,
  realtime-context, dexter-chat/lines). El TTS Inworld real SÍ quedó
  verificado en v42 por el lado del clon (§1); el STT/realtime real
  sigue pendiente de las claves.
- **B73 contenido real no reproducible**: contexto largo generado por
  usuario (6.920–7.043 B, con hechos personales); el clon sirve
  `stream_manager: ""`. **Gap G-14.**
- **B91 demo vs vacío**: el real envía 0 eventos en ventana tranquila
  (confirmado en directo); el clon mantiene eventos demo (necesarios para
  test_17 y para probar SSE). Divergencia confirmada, no un bug. Además
  el 401 de ticket inválido: real 0 B vs clon 37 B. **Gaps G-10/G-11.**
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
  vuelve (ausente 5ª ventana consecutiva).
- **JWKS 28ª ventana** en v43; sesión vs v42 (¿se mantiene
  `987207e7…` 9ª/10ª pasada? ¿la 2ª absoluta se mantiene en banda?).
- **B264 WS local** (`ws://127.0.0.1:4455`): protocolo sin evidencia.
  **Gap G-24.**
- **U01 `/prod/latest-linux.yml`**: clon 404 NestJS 93 B vs R2 404
  propio 27.150 B. **Gap G-21 (candidato v43).**
- **R03b WAV vs MP3**: el contrato dice LINEAR16/WAV, el vivo sirvió
  MP3. **Gap G-22.**
- **T01 Sentry 401**: cuerpo real conocido (99 B), clon sirve 38 B.
  **Gap G-12 (candidato v43).**
- Deriva U01 preexistente: `inferido` en `endpoints.json`, `observado` en
  `endpoints-estado.json` (no introducida por v42, no tocada).
  **Gap G-25.**
- **Docker**: bloqueado en esta VM (dockerd arranca, `docker run` falla
  setns — documentado, no reintentado sin cambio de entorno).

## 12. Incidencias

- **Parche v42, incidencia P1e (detalle 502) resuelta:** el primer intento
  falló porque el ancla del detalle 502 termina en `"})` y no en `")`;
  restaurado desde los backups `.v41` (md5 verificados) y reaplicado
  limpio con el ancla correcta (lección v41 aplicada: verificar el ancla
  con `count()` en Python antes de fijar — el ancla existía 0 veces,
  no 1).
- **Sesión v42, sin incidencia:** `rsync -a` desde el montaje y
  `sed -i` en los scripts (lección v38 aplicada); ambas pasadas
  limpias al primer intento.
- **Comparación clon 18097:** el clon se arrancó con `&` en segundo
  plano de `muse.exec`; parado después por PID exacto del proceso
  `python3` (16756, no el PID del envoltorio bash); puerto libre verificado.
- **Smoke test v42, incidencia de tecleo resuelta:** la primera
  invocación del clon de pruebas arrancó con `--db /tmp/nonexistent`
  por error; se paró por PID exacto (18359), puerto 18098 libre
  verificado, y el fichero se borró (la DB de sonda va bajo el
  workspace, nunca en `/tmp`).
- **MEMORY.md cambió durante v42** (tres actualizaciones externas del
  contexto: GitHub conectado + FULLSTACK v1 entregado, preparación
  Railway, orden del .exe idéntico). Las tres se recogen en el
  Resumen como contexto; ninguna cambia el backend v42.
- **Docker:** bloqueado en esta VM (documentado, no reintentado sin
  cambio de entorno).

## 13. Integridad de v1–v41 (re-verificada en v42)

Re-verificación 2026-12-07 00:03 UTC, con `zipfile.testzip()` en memoria
(sin extraer en /tmp) sobre los 41 ZIPs de `~/workspace/your_files/`
(v1–v41): **41/41 OK, 0 corruptos**. Captura total intacta:
`dexter-captura-total-20261206.zip`, 5.708.831 B,
md5 `40be5a21ea2320a7385cd65d7e3f3154`, testzip OK, 1.505 archivos.
Capturas Pro en disco (md5 re-verificados en v38, sin cambios desde
entonces): `captura-pro/dexter-captura-pro.mitm` 10.575.847 B md5
`daf342157f90e7a12e9ff7e4622a7249`; `captura-pro/mi-uso-trafico.mitm`
13.886.835 B md5 `a51ee93f81fa4525b56a6c71f2f2bd17`;
`captura-pro/dexter-directo.mitm` 14.592.912 B md5
`5e31803045f875eb0abe706846e1f71f`.

## 14. Empaquetado

`~/workspace/your_files/dexter-clon-backend-v42-20261207.zip`, generado por
`tools/package-v42.py` (derivado de `tools/package-v41.py`). Contiene server.py v42 (md5
`445dce06ae1680727d96cd66ec90997c`, sha256 `4f1c8b872a922c33…`, 2.830 líneas),
tests/ (RESULTADOS.md, 123/123 PASS), informe-v42.md (este informe,
completo, sin placeholders), INDICE.md, MD5SUMS.txt, endpoints.json (308),
endpoints-estado.json, los 6 docs nuevos de v42
(silencio-189-v42, k07-efimero-v42, informe-sesion-v42,
informe-feed-clerk-v42, verificacion-tts-inworld-v42,
resultados-replay-v42.json) + `docs-servicios/INFORME-servicios.md` y
`.env.example` (sanitizados) + `docs-servicios/integracion-kortex-v41.md`
y `verificacion-clerk-v41.md`, `ENTRADA-v42.md` y **`ENTRADA-v43.md`
DENTRO del ZIP** (lección v40: en v40 faltó la ENTRADA siguiente),
y la herramienta de parche v42. Verificación:
`unzip -t` limpio (sin errores), `zipfile.testzip()` OK en memoria,
informe dentro del ZIP completo (sin placeholders — verificado por
lectura directa del contenido del ZIP, byte-idéntico al de disco) y
`ENTRADA-v43.md` presente dentro del ZIP. No incluye los 364 archivos
OTA (52 MB), los modelos ONNX, la copia parcheada del cliente (62 MB),
la BD, `.env.clerk`, `verifica-clerk-v41.py`,
`prueba-tts-inworld-v42.py`, `prueba-tts-v42-respuesta.bin`,
`prueba-tts-v42.mp3` ni los 6 ficheros en bruto
de `docs-servicios/zip/` (credenciales de javier, nunca en un ZIP): se
referencian por ruta (ver README.md).

Nota de autorreferencia: el tamaño y el md5 del propio ZIP **no se escriben
en este informe**, porque el informe va dentro del ZIP y su contenido
determinaría su propio hash (un número aquí quedaría obsoleto en cuanto se
re-empaquetara). Tamaño y md5 del ZIP entregado constan en el **informe de
entrega del coordinador** (fuera del ZIP) y se verifican con `md5sum` sobre
el fichero entregado; los md5 de cada fichero contenido están en
`MD5SUMS.txt` dentro del ZIP.
