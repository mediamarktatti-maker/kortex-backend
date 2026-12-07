# Informe v66 — clon Dexter backend

## Resumen

v66 es la versión del **veredicto realtime Puter** (orden de javier
2026-12-07 08:23 CET, BLOQUE 1 de ENTRADA-v66.md): **§ GAPS A CERO
delta v66: cerrados 0, nuevos 0, quedan 18 de 25**. Router **308/308**,
tests **128/128 PASS** (test_76 nuevo guarda el veredicto en código).
El realtime por Puter queda **NO APTO por plan de pago, medido en
vivo**: el WebSocket beta de Puter abre el handshake en 0,71 s y
Puter lo cierra con `subscription_required` (código 1008) a los
0,72 s; el SDK 2.6.5 no trae módulo realtime (0 ocurrencias en
`puter.cjs`) y `/drivers/call` no expone ningún driver realtime.
B97 sigue solo-OpenAI y B109 solo-xAI (purpose `transcri`: OpenAI).
Sesión 3.5.4 vs clon v65, DUR=195: **sin regresión, silencio ≥189 s
en ambas pasadas (42ª vez consecutiva)**; gaps 19,142/19,067 s (en
rango; mínimo de la serie sigue 17,539 s de v24a). El
`device_id`/`install_id` **SE MANTIENE en `5154008e…` 2ª/3ª pasada**
(sin reinicio nuevo en v66; la derivación exacta sigue sin verificar,
G-13 sigue abierto). La 2ª consulta absoluta (a) **VUELVE A BANDA**
(+26,592 s, a 1,252 s del borde inferior — v65a cayó por debajo por
0,049 s) y la (b) **sigue en banda** (+25,659 s, a 0,319 s del borde
inferior) — solo observación, decisión v24.
Feed + Clerk, 50ª ventana: **sin cambios reales de cuerpo**
(3.5.4; JWKS 51ª ventana sin rotación), pero **`X-Clerk-Cell`
sigue AUSENTE** (29ª ventana consecutiva); K01 LM retrocede a
11:48:28 GMT Dec 6 (PoP ATL, HIT, Age 73469 — 34 líneas),
K02 nueva generación 08:12:59 GMT (PoP SJC, HIT, sin `Age` — 34 líneas).
`/health` en vivo sigue `fc04fdd` (~08:07 UTC, uptime 65.540 s, 71 B;
Railway uptime 127.416 s, 72 B). **OpenAI y xAI siguen sin llegar.**
El replay strict se mantiene en **273/5/18** (las 5 divergencias
restantes son todas confirmadas/correctas, 0 gaps reales; 0 cambios
de clase vs v65; 50 filas difieren solo en `sha_clon` — 49 ids únicos,
49 en modo dev + H01 en strict, que es una divergencia conocida).
**Texto heredado "(clon v64, …)" de los scripts de sesión CORREGIDO
a "(clon v65, …)"** (lección v62).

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

**Actualizaciones de javier durante v66:** ninguna nueva orden en
esta versión; sigue vigente la orden de 2026-12-07 08:23 CET
(cubrir OpenAI/xAI con Puter.js gratuito o un puente
OpenAI-compatible con modelos gratuitos, y cerrar los 20 gaps) y
la de 2026-12-06 10:22 CET ("nunca te pares hasta tener el clon
idéntico"). Railway sigue EN VIVO (kortex-backend, release
`fc04fdd`; 9 claves puestas 01:31 CET — **faltan solo
OPENAI_API_KEY y XAI_API_KEY**).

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

## 1. Bloque 1 — realtime Puter NO APTO por plan de pago (medido en vivo)

v66 cierra la investigación del realtime Puter con un veredicto
**NO APTO, medido en vivo** — no es una suposición: la superficie
existe en la documentación actual, el handshake abre, y Puter
misma lo cierra por plan. Tres capas verificadas:

- **Documentación actual (verificada 2026-12-07 08:08 UTC, página
  rastreada <1 min antes de leerla): Realtime WebSocket API (Beta)**
  en `docs.puter.com/AI/realtime-websocket/`: `wss://api.puter.com/
  puterai/openai/v1/realtime?model=gpt-realtime-2.1-mini` (también
  acepta `gpt-realtime-2.1`, `gpt-realtime-2`, `gpt-realtime-1.5`,
  `gpt-realtime`, `gpt-realtime-mini`). Auth: `Authorization: Bearer
  <PUTER_TOKEN>` (servidor), o subprotocolos `realtime` +
  `openai-insecure-api-key.<PUTER_TOKEN>` (navegador), o query
  `auth_token`. Eventos JSON nativos de OpenAI realtime; audio PCM16
  24 kHz mono en base64; `puter.ai.realtime()` existe en la
  documentación actual (receta "Add a Voice Conversation": preparar
  con `puter.ai.realtime()`, conectar desde un clic; **"Connecting
  requires a paid Puter plan and enough credit"**). **"The endpoint
  requires a paid Puter plan."** Errores: `subscription_required`,
  `insufficient_funds`, `invalid_api_key`; los fallos de política
  cierran con 1008; máximo 20 sesiones por cuenta.
- **SDK Puter.js 2.6.5 instalado — sin realtime:** `dist/puter.cjs`
  contiene **0 ocurrencias de "realtime"** (grep -c). Interfaces
  presentes: puter-chat-completion, puter-speech2txt,
  puter-speech2speech, puter-tts, puter-ocr, puter-image-generation,
  puter-video-generation, puter-net, puter-kvstore, etc. Drivers
  ai-*: ai-chat, ai-image, ai-ocr, ai-speech2speech, ai-speech2txt,
  ai-tts, ai-video. **No hay interfaz ni driver realtime** —
  `/drivers/call` no expone ningún driver realtime.
  `puter-speech2speech` / `ai-speech2speech` es un voice changer
  de una pasada ("Convert speech in one voice to another voice"),
  no una sesión realtime bidireccional — no apto para B97/B109 por
  definición (no probado en vivo: no es la capacidad pedida).
- **Sonda en vivo `puter-v66/node/prueba-puter-realtime-v66.mjs`**
  (Node v24.22.1, `ws` 8.18.0 + `https-proxy-agent`, instalados en
  `puter-v66/node/`; token leído de `docs-servicios/.env.puter`,
  nunca impreso): primer intento sin proxy falló el TLS de inmediato
  a los 0,02 s (`write EPROTO... wrong version number`) — el `ws`
  de Node no usa el proxy HTTP de salida de la VM; corregido con
  `HttpsProxyAgent` (variable `HTTPS_PROXY`, túnel CONNECT).
  Segundo intento (con proxy): **handshake WS OK a los 0,71 s**,
  y a los 0,72 s Puter envió
  `{"type":"error","error":{"code":"subscription_required",
  "message":"Realtime conversations require a subscription"}}`
  y cerró con **código 1008, motivo `subscription_required`**.
  Eventos recibidos: `["error"]`. Texto de respuesta: `""`. No hubo
  `session.created` — la sesión nunca se abre. Mismo gating que el
  endpoint OpenAI-compatible en v65 (402). No se reintentó con otro
  modelo (el error es de plan, no de modelo).

**Consecuencia:** B97/B109 siguen solo con clave de proveedor
(`501_sin_clave` sin `OPENAI_API_KEY` / `XAI_API_KEY`). El puente
Puter NO se extiende al realtime. G-06/G-07 siguen cerrados (el
puente cubre STT y visión, no realtime). El realtime xAI
(grok-voice) no tiene superficie equivalente en Puter (el WS beta
es OpenAI-nativo con modelos `gpt-realtime-*`); sigue bloqueado
por `XAI_API_KEY`. **Corrección de precisión (v66): B109 sin
`purpose` es la efímera xAI** (501 `Falta XAI_API_KEY. La efimera
xAI no se puede acuñar sin ella.`); solo con `purpose=transcri`
usa la puerta OpenAI (501 `OPENAI_API_KEY`). El test_73 de v65
solo ejercitó B97 — el test_76 de v66 cubre los tres casos
(§7 P3). Evidencia completa en
`puter-v66/informe-puter-realtime-v66.md` (sonda + `package.json`
con `ws` + `https-proxy-agent`; `node_modules/` excluido del ZIP).

## 2. GAPS A CERO — delta v66 (sección permanente desde v42)

Medido 2026-12-07 08:27 UTC sobre el estado v66
(`endpoints.json` md5 `61fee774…`, `endpoints-estado.json` md5
`1c19b126…`, `replay-v11/resultados-replay-v66.json`, 592 filas,
`server.py` sha256 `8d7e1424…`). Delta en v66: **cerrados 0**;
**nuevos 0**. Quedan **18 gaps itemizados abiertos** de 25.
El realtime Puter NO es un gap nuevo: es la confirmación medida
de que esa vía no existe sin plan de pago (§1); B97/B109 siguen
abiertos por las claves de proveedor, como en v65.

### 2.1 Resumen medido

| Categoría | Medida v66 | Fuente |
|---|---|---|
| Router | 308/308 (locales 285, sin_local 23) | `endpoints-estado.json` |
| `sin_implementar` | **5** (B265–B269) | §2.2 G-01–G-05 |
| `501_sin_clave` | **2** (B271, B272) | §2.2 G-08–G-09 |
| `externo_501` | 14 (hosts de terceros, fuera del backend) | §2.5 |
| `no_http` | 4 (B264 WS, R01/R02 WSS, C05 IPC) | §2.2 G-24 + §2.5 |
| Inferido / observado | **143 / 165** de 308 | `endpoints.json` |
| Respuestas reconstruidas (grupo) | **118** (109 `persistido` + 9 `real_local` inferidos) | §2.4 |
| Replay strict | 273 EXACTO / **5 DIVERGENTE** / 18 NO_COMPARABLE (de 296) | §2.3 |
| Replay dev | 115 EXACTO / 163 DIVERGENTE / 18 NO_COMPARABLE (de 296) | §2.3 |
| Gaps itemizados abiertos | **18** (G-01–G-05, G-08/G-09, G-13–G-20, G-23–G-25) | §2.2 |
| Gaps cerrados en v66 | **0** | §2.6 |
| Endpoints observados sin implementar (backend) | **0** | §2.2 |
| `device_id` sin verificar (derivación exacta) | **1** (G-13, SE MANTIENE en `5154008e…` 2ª/3ª pasada en v66, sin reinicio nuevo; derivación exacta pendiente) | §2.2 |

### 2.2 Gaps itemizados abiertos (18)

| ID | Gap | Estado medido | Bloqueo / vía de cierre |
|---|---|---|---|
| G-01 | B265 `POST /auto-blur/session/start` | `sin_implementar`, inferido; 0 llamadas en las 3 capturas | Cuenta: Pro de pago + horas compradas (decisión y gasto de javier) |
| G-02 | B266 `POST /auto-blur/session/end` | `sin_implementar`, inferido; 0 llamadas en las 3 capturas | Cuenta: Pro de pago + horas compradas |
| G-03 | B267 `GET /auto-blur/status` | `sin_implementar`, inferido; 0 llamadas en las 3 capturas | Cuenta: Pro de pago + horas compradas |
| G-04 | B268 `POST /auto-blur/notice` | `sin_implementar`, inferido; 0 llamadas en las 3 capturas | Cuenta: Pro de pago + horas compradas |
| G-05 | B269 `POST /billing/blur-hours` | `sin_implementar`, inferido; respuesta real NUNCA observada (exige compra real) | Cuenta: compra real de horas |
| G-08 | B271 `GET /discord/oauth/callback` | `501_sin_clave`; canje real implementado en v41, NO ejercitado | `DISCORD_CLIENT_SECRET`+ID, redirect URI propia registrada, `code` real (un solo uso) |
| G-09 | B272 `GET /auth/twitch/callback` | `501_sin_clave`; canje real implementado en v41, NO ejercitado | `TWITCH_CLIENT_SECRET`+ID, redirect URI propia registrada, `code` real (un solo uso) |
| G-13 | `device_id`/`install_id` `5154008e…` | **SE MANTIENE 2ª/3ª pasada en v66** (antes `b95bed3a…` en v61–v65a, 9 pasadas; antes `5ed50dbd…` en v55–v60, 12 pasadas; antes `987207e7…` en v39–v54, 32 pasadas; causa del cambio verificada por 3ª vez en v65: reinicio VM 07:42:14 UTC → `/etc/machine-id` regenerado, nuevo valor `aac9ff14…`; **sin reinicio nuevo en v66** — `/etc/machine-id` con mtime 07:42:14, mismo valor `aac9ff14…`; `uptime` 37 min a las 08:19:50 UTC); **función exacta de derivación NO VERIFICADA** (sha256/md5/sha1 y uuid5 del machine-id no reproducen el valor; `main.js` no contiene la generación) | Derivación exacta (renderer del cliente) o tráfico que la discrimine |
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

### 2.3 Diffs del replay strict (5 divergencias + 18 no comparables)

**5 DIVERGENTE en strict** (de 296 filas; `resultados-replay-v66.json`).
Las 5 son **confirmadas/correctas — 0 gaps reales** (idénticas a v65):

| Fila | Real | Clon | Veredicto |
|---|---|---|---|
| H01 `GET /health` | 200, 72 B, release `8effdc3` | 200, 72 B, release `fc04fdd` | **Confirmada/correcta: referencia del replay desactualizada** (el sondeo es anterior al redespliegue; el vivo actual es `fc04fdd`, verificado en v66) — no es gap del clon |
| H05 `GET /widgets/health` | 200, 81 B | 401, 38 B | **Confirmada/correcta: otro host** (`dexter.up.railway.app`, hoy dado de baja); en el host backend el 401 es correcto |
| H06 `GET /widgets/health` | 200, 81 B | 401, 38 B | **Confirmada/correcta: otro host** (`widgets.up.railway.app`, hoy dado de baja) |
| T04 `GET /cdn-cgi/trace` | 200, 266 B | 401, 38 B | **Confirmada/correcta: fuera del backend** (endpoint de diagnóstico Cloudflare, no del backend Dexter) |
| U01a `GET /updater/latest.yml` | 200, 357 B, sha `b02433fc…` | 200, 357 B, sha `dcee3111…` | **Confirmada/correcta: referencia desactualizada** (el vivo actual es `dcee3111…`, byte-idéntico al clon — feed v66) |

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
contadas.**

**0 cambios de clase vs v65** (590 claves comparadas una por una,
por índice (id, modo); 592 filas con B264 duplicado por modo).
50 filas difieren solo en `sha_clon` con mismo status y mismos
bytes (contenido dinámico: timestamps/UUIDs generados en cada ejecución; 49 en modo dev, 49 ids únicos,
**más H01 en strict — que ya es una de las 5 divergencias
confirmadas, cuyo sha se mueve con el `uptime_s`**; **0 strict
sha-only entre las filas EXACTO**, como en v65). En v64→v65 eran
51 filas (51 ids únicos); en v65→v66 salen de la lista B108 y
B111 — el puente Puter se cableó en v65 y no cambió en v66, así
que sus shas ya no difieren. Sin regresión.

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

### 2.6 Cerrados en v66 (0)

Ningún gap se cierra en v66. El realtime Puter queda NO APTO por
plan de pago (§1) — es la confirmación medida de que esa vía no
existe sin plan, no un cierre: B97/B109 siguen abiertos por las
claves de proveedor (OPENAI_API_KEY / XAI_API_KEY). G-06/G-07
siguen cerrados desde v65 con el puente Puter (STT y visión).

### 2.7 Bloqueados por cuenta/claves de javier (resumen)

G-01–G-05 (AutoBlur, Pro de pago + horas),
G-08/G-09 (client secrets Discord/Twitch + redirect URIs +
`code` real), G-19 (Pro de pago), G-15–G-18/G-20 (tráfico
autenticado), grupo de 118 (tráfico autenticado), realtime
B97/B109 (OPENAI_API_KEY / XAI_API_KEY, o plan de pago de Puter
para el WS beta — ver §1), rotación de la secret key de Clerk
(pasó por el chat — ver §6) y revocación/regeneración del token
de Puter (pasó por el chat — ver §1).
Todos quedan en la lista hasta que llegue la evidencia; **ninguno
se da por cerrado sin ella**.

## 3. Bloque 2 — sesión packed 3.5.4 vs clon v65 (dos pasadas, DUR=195)

Setup: `cliente-local/sesion-v66/` copiado de sesion-v65 con
`rsync -a --no-owner --no-group` (lección v38 aplicada desde el
montaje: `diff` de `find` idéntico salvo los renombres v65→v66 y
`deriva-informe-v66.py`, propio de v66 — se
escribe fresco en v66, asar md5
`a33e5397c9acb2d3104e779c8694d2d7`, binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a`). Scripts renombrados con
`sed -i` (sin `sed > mismo-fichero`; esta vez en DOS pasadas,
`V65→V66` y `v65→v66`, así que la `V` mayúscula de
`V66-passthrough` quedó bien desde el montaje — lección v46
aplicada, sin renombre manual). **Texto heredado "(clon v64, …)"
CORREGIDO a "(clon v65, …)"** con `sed s/clon v64/clon v65/g`
sobre los 8 scripts de sesión (lección v62 aplicada; también el
comentario "Clon v64 propio" → "Clon v65 propio" en
`start-clon-v66.sh` / `start-clon-v66b.sh`). `logs/` creado en el montaje
ANTES de arrancar el clon (lección v43 aplicada: el `tee` funcionó
a la primera). `app-update.yml` cambiado a
`http://127.0.0.1:18087/prod` antes de la pasada (a) y restaurado a
`/updater` después de la (b) (`diff` limpio contra
`app-update.yml.v66-backup`; copia de la versión `/prod` usada
guardada en `app-update.yml.v66-prod-used`). `sesion-v65/` intacto (solo
`logs/tmp/norm-v65a.txt` y `norm-v65b.txt` leídos para la
comparación de multisets).

- **Pasada (a) 08:10:33–08:14:07 UTC** (clon v65 PID 6568, sin clave):
  1er manifiesto +7,450 s, 2º +26,592 s, **gap 19,142 s**; silencio
  **[205,000, 206,000] s**; última línea Chromium +201,075 s tras el último
  POST; Electron vivo en los 14 muestreos; `device_id`/`install_id`
  **5154008e… (SE MANTIENE, 2ª pasada con el nuevo valor)**. Sondas (a) 12/12 con los valores de v65
  (diff normalizado 0 salvo la cabecera de versión v64→v65 y los
  `x-request-id` efímeros; 188 líneas).
- **Pasada (b) 08:15:16–08:18:49 UTC** (clon v65 PID 7416, CON la clave
  fallback real extraída de main.js solo en memoria, sha256[:8] `933ad702`,
  longitud 14, valor nunca mostrado — mismo método que el sondeo
  `get_api_key()`): 1er manifiesto +6,592 s, 2º +25,659 s,
  **gap 19,067 s**; silencio **[205,110, 206,110] s**; última línea Chromium
  +202,355 s; Electron vivo en los 14 muestreos; `device_id`
  **5154008e… (SE MANTIENE, 3ª pasada con el nuevo valor)**. Sondas (b) 13/13 (shas idénticos a v65b;
  diff normalizado 0 salvo los contadores RL — `remaining`
  599→598/597, `reset` 60→43 — por la re-ejecución de las sondas
  en el mismo bucket de 60 s, §3.13).
- Ambas: manifiesto OTA ×2 (65.621 B, md5 `236079a2…`), `ui-updates` 200 con
  `app_version` 3.5.4, `channel: "prod"`, `reason: 'main_mismatch'`,
  364 ficheros, 52.408.703 bytes; `access/status` 200, 48 B exactos;
  `electron.log` 94 líneas, `proxy.ndjson` 7 eventos; 26 líneas ERROR,
  0 sentry, `music warmup skipped` 1; AutoBlur en frío 0 intentos.
  `state.json` final:
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`.
  Multiset Electron (a) vs (b) 0 líneas (ordenado); vs v65a/v65b idéntico salvo las 4
  líneas de ruta (sesion-v65→sesion-v66) — comparado con
  `normaliza-electron.py` + `LC_ALL=C sort`. Eventos proxy idénticos (7 en ambas, normalizados).
  Gap mínimo de la serie sigue 17,539 s (v24a). **Silencio ≥189 s
  establecido en ambas pasadas — 42ª vez consecutiva.** Probes post-sesión
  AutoBlur/B269/C07 6/6 con los shas de v20–v65 (B265 49f86dea, B266
  99284e92, B267 939e19a6, B268 49cc7f60, B269 00c4992f, C07 5f82b1bb).
  Clones parados por PID exacto (6568, 7416); puertos 18084/18087 libres;
  server.py md5 intacto (v65, pre-parche).
- Latencias por el proxy (a): ui-updates 202,1 ms, access/status 101,7 ms.
  Latencias (b): ui-updates 233,5 ms, access/status 89,5 ms. En línea con
  la serie (máximo ui-updates 551,8 ms de v38b); sin outlier con efecto.
  Líneas de log del clon: (a) 19, (b) 41 — la (a) igual que v65a (19) por
  UNA sonda manual `GET /health` previa contra el clon (08:10:27.019);
  la (b) tiene 41 (3 inicio/clave + 1 health + 13 sondas ×2 + 5 sesión
  + 6 AutoBlur post-sesión; la repetición de sondas del §3.13 suma
  13 líneas). Las líneas extra son esas sondas, no tráfico
  del cliente. Sin efecto en el veredicto.
  electron.log 92 líneas no vacías en ambas.
  BD del clon: `sesion_acceso` 2 filas en (a) y 3 en (b), `evento_telemetria` 1,
  `eventos_telemetria` **0** en cada DB — **cambio deliberado v43
  (G-12)**: el clon v65 rechaza los envelopes sin DSN con 401 Sentry exacto
  y NO los almacena. 0 filas es el comportamiento correcto, no una regresión.
  Las 3 filas `sesion_acceso` de (b) son 2 CHUNKED `07d4b22b…` (una por
  cada ejecución de las sondas, §3.13) + 1 de la sesión.
- **Seguimiento (§3.12 del informe de sesión): el `device_id` /
  `install_id` SE MANTIENE en `5154008e…` 2ª/3ª pasada en v66** —
  (antes `b95bed3a…` en v61–v65a, 9 pasadas; antes `5ed50dbd…` en
  v55–v60, 12 pasadas; antes `987207e7…` en v39–v54, 32 pasadas).
  **Sin reinicio nuevo en v66**: `/etc/machine-id` con mtime
  07:42:14, mismo valor `aac9ff14…` (el del reinicio de v65);
  `uptime` 37 min a las 08:19:50 UTC. La causa del cambio (reinicio
  VM 07:42:14 UTC) sigue VERIFICADA por 3ª vez (v55, v61, v65).
  La función exacta de derivación sigue NO VERIFICADA
  (sha256/md5/sha1 del machine-id en texto o bytes crudos y
  uuid5 con los 4 namespaces estándar no reproducen el valor —
  verificado en v61 con el par anterior; `main.js` no contiene la
  generación). **Gap G-13: causa identificada y verificada (tercera
  vez); derivación exacta pendiente; estabilidad en curso (2ª/3ª
  pasada). Se vigila en v67 (¿se mantiene `5154008e…` 4ª/5ª pasada?).**
- **2ª absoluta (a) +26,592 s: VUELVE A LA BANDA** 25,34–30,00 s
  (a 1,252 s del borde inferior; v65a +25,291 s cayó POR DEBAJO por
  0,049 s — 1ª (a) por debajo de la serie). **2ª absoluta (b)
  +25,659 s: SIGUE EN BANDA** (a 0,319 s del borde inferior).
  Solo observación (decisión v24: el gap es el único criterio;
  gaps 19,142/19,067 s en rango). Se vigila en v67 (la (b) se acerca
  al borde inferior tras alejarse en v65b).
  Precedentes (b): v65b +27,421 s (a 2,081 s del borde inferior), v64b +25,968 s (a 0,628 s del borde), v63b +26,584 s (a 1,244 s del borde), v62b +26,426 s (a 1,086 s del borde), v61b +25,800 s (a 0,460 s del borde), v60b +26,133 s (a 0,793 s del borde), v59b +26,312 s (a 0,972 s del borde), v58b +25,646 s (a 0,306 s del borde), v57b +25,896 s (a 0,556 s del borde), v56b +26,266 s (a 0,926 s del borde), v55b +25,360 s (a 0,020 s del borde — el valor
  más ajustado de la serie), v54b +25,908 s (a 0,568 s), v53b
  +25,740 s (a 0,400 s), v52b +24,903 s (por debajo por 0,437 s,
  2ª vez en la serie tras v39b), v51b +26,037 s (a 0,697 s),
  v50b +27,543 s (a 2,203 s), v49b +25,469 s (a 0,129 s), v48b
  +25,390 s (a 0,050 s), v47b +25,499 s (a 0,159 s), v46b
  +26,037 s (a 0,697 s), v45b +25,795 s (a 0,455 s), v43b
  +25,562 s (a 0,222 s del borde), v44b +27,278 s, v42b +27,020 s, v41b
  +26,766 s, v40b +26,179 s.
- **Incidencia de harness en v66 (sin efecto en el veredicto): las
  sondas (b) se ejecutaron dos veces** — la primera con
  `python3 probes-v66b.py > logs/probes-v66b.txt`, que duplicó la
  cabecera en el fichero porque el script ya escribe él mismo ese
  fichero vía `OUT` (lección v61: invocar con `python3` sin
  redirigir). La segunda ejecución, sin redirección, es la válida
  (13/13, shas idénticos a v65b; diff normalizado 0 salvo los
  contadores RL por la re-ejecución en el mismo bucket de 60 s).
  El log del clon (b) suma 41 líneas y la DB tiene 3 filas
  `sesion_acceso` por la repetición. Sin efecto en el veredicto:
  las sondas de la sesión (manifiesto ×2, `ui-updates`,
  `access/status`) son las mismas en ambas ejecuciones.
  Detalle en `informe-sesion-v66.md` §3.13. **Lección v66: nunca
  redirigir la salida de `probes-v66b.py` (ni de sus sucesores).**
- Sin incidencia de fecha en v66: `analiza-sesion.py` ya fija
  `datetime(2026, 12, 7, …)` desde v44 (lección v44 aplicada) y la
  sesión v66 corre el mismo día — los silencios salieron correctos
  al primer análisis.
- Detalle completo en `cliente-local/sesion-v66/informe-sesion-v66.md` y
  `silencio-189-v66.md`.

## 4. Bloque 3 — feed R2 + Clerk, quincuagésima ventana: sin cambios reales de cuerpo; `X-Clerk-Cell` sigue ausente (29ª ventana)

Ventana 2026-12-07 08:12:49–08:13:07 UTC. 11/11 sondas, sin cambio de cuerpo.
Feed sigue 3.5.4 (no hay 3.5.5): latest.yml 357 B `dcee3111`,
latest-mac.yml 864 B `a7fb4f23`, manifiesto 65.621 B `8015aa08`,
latest-linux.yml 404 27.150 B `62c1c0b2`, HEAD instalador
`Content-Length: 115048880`, mismo ETag/LM (PoP DEN esta ventana).

- K01 JWKS 450 B `5d8dd15b` — **51ª ventana sin rotación**; LM
  `Sun, 06 Dec 2026 11:48:28 GMT` (retrocede; v65: 15:18:50 GMT,
  SEA, HIT, `Age: 64315`), PoP ATL, HIT, **con cabecera `Age: 73469`**
  esta ventana (el fichero de cabeceras se mantiene en 34 líneas);
  el cuerpo es byte-idéntico.
  K02 environment 9.510 B raw `17a4a508` — LM
  `Mon, 07 Dec 2026 08:12:59 GMT` (nueva generación; v65: 07:39:04 GMT),
  PoP SJC, `CF-Cache-Status: HIT` (v65: EXPIRED, SEA), **sin cabecera
  `Age:`** esta ventana (el fichero de cabeceras se mantiene en
  34 líneas; el cuerpo guardado redactado tiene diff 0 contra v65).
  K03 bundle 5.125.12 320.433 B `905c8681`, mismo ETag.
  K08 404 19 B `b16e1576`, K09 302 74 B `15591e66` (misma Location).
- K07 `/v1/client` 300 B, raw sha `003412b4…` (v65 `ac862d92…`) —
  solo el id efímero (`client_3N8WP9IOP2cXDkbzDrI6IqJccUQ` →
  `client_3N8aX0peYFyPbot9V5UCDPSUKYU`) + timestamps (1796629147730 →
  1796631183043); **normalizado byte-idéntico a v65** (JSON
  `sort_keys=True`, sha `7838f44486fed793` — mismo sha normalizado que
  en v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60/v61/v62/v63/v64/v65).
- **`X-Clerk-Cell` sigue AUSENTE en v66: 0 ocurrencias en las 6
  respuestas Clerk** (29ª ventana consecutiva sin ella; v37 la tenía
  en 5; K03 nunca). Cuerpos sin cambio; el clon nunca sirvió
  `X-Clerk-Cell`, así que sin parche. Se confirma la tendencia a
  retirada.
- Redacción: NEL + set-cookie redactados en 6/6 ficheros Clerk; líneas
  preservadas 34/34/23/35/26/25 (K01 se mantiene en 34; K02 se
  mantiene en 34; sin pérdida de líneas; K03 se mantiene
  en 23 con `Cache-Control` con `s-maxage=31536000, immutable`
  y sin `Expires:` — la forma de v65 se mantiene, ver
  `feed-clerk-v66/informe-feed-clerk-v66.md` §4); solo K07 tiene una línea real
  `Authorization:` redactada (1, el JWT anónimo efímero del cliente);
  0 `Authorization:` con valor en ningún fichero (los `eyJ` del
  árbol son base64 dentro del cuerpo del manifiesto OTA U03, igual
  que en v65). `pk_live` en K03: 1 línea con el prefijo literal, sin valor.
  Redacción `Authorization:` aplicada por 33ª vez.
- Comparación vs clon v65 (puerto 18097, PID 7196 del proceso
  `python3`, parado después por PID exacto; puerto libre):
  **16/16 rutas idénticas a la comparación de v65**
  (`clon-comparacion-v66.json` vs `clon-comparacion-v65.json`, 0 rutas
  distintas; solo cambia la etiqueta `clon` v65→v66). Las 8 rutas de feed/manifiesto son byte-idénticas al real; las 8 rutas
  Clerk dan el mismo 404 NestJS / 401 que en v65 (el clon no sirve
  la Frontend API de Clerk por diseño; sin decisión de javier no
  cambia).
- Sin incidencia de ejecución en v66: la sonda completó 11/11 al
  primer intento.
- Detalle en `feed-clerk-v66/informe-feed-clerk-v66.md` y
  `k07-efimero-v66.md` (raíz del clon, lección v40). Trabajo en
  `feed-clerk-v66/` (scripts copiados de v65 con sed; etiquetas
  actualizadas "clon v65"→"clon v66",
  "dexter-clon-backend-v65"→"dexter-clon-backend-v66",
  "Cuadragésima novena"→"Quincuagésima").

## 5. Bloque 4 — verificación en vivo de `/health`: release sigue `fc04fdd`

2026-12-07 ~08:07 UTC: raíz `/health` → 200,
`{"status":"ok","api_version":"v1","uptime_s":65540,"release":"fc04fdd"}`,
71 B. (Railway, ~08:07 UTC: uptime 127.416 s, release `fc04fdd`,
72 B.) `/v1/health` → 401; `/widgets/health` sin clave → 401,
`{"ok":false,"error":"MISSING_API_KEY"}`, 38 B (cuerpo verificado
en v41). Release sigue `fc04fdd`; sin parche en este punto.
El clon sirve 72 B por diseño (uptime propio de 6 dígitos, como el
real antes del redespliegue; el real con uptime de 5 dígitos mide
71 B — ver el comentario de `health_body()` en server.py).
Railway kortex-backend ~08:07 UTC: `/health` → 200, release
`fc04fdd`, uptime 127.416 s.

## 6. Bloque 1 (continuación) — claves de terceros (OpenAI/xAI/Clerk)

- **OpenAI (`OPENAI_API_KEY` — realtime) y
  xAI (`XAI_API_KEY` — realtime): siguen sin llegar**
  (re-comprobado al arrancar v66, antes de empaquetar y en el
  entorno por nombre de variable: ninguna variable OPENAI/XAI; solo el falso
  positivo `JARVIS_TRACE_CONTEXT`). Sin ellas no hay pruebas reales de
  realtime OpenAI/xAI contra el clon. Quedan para v67, cuando javier
  las dé por variables de entorno / Secure Vault (nunca por chat).
  **STT y visión ya no dependen de ellas: G-06/G-07 CERRADOS en
  v65 con el puente Puter (§1, §2.6).** B97 sigue solo-OpenAI y
  B109 solo-xAI (purpose `transcri`: OpenAI); el realtime por Puter
  queda NO APTO por plan de pago, medido en vivo en v66 (§1).
- **Puter (`PUTER_AUTH_TOKEN`): sigue presente** (guardado en
  `docs-servicios/.env.puter`, modo 600, 381 B, 1 línea; JWT 3 partes,
  HS256/kid v2/typ JWT verificado en v65 — el valor NUNCA se reproduce).
  Verificado en vivo en v66: el WS beta exige plan de pago
  (`subscription_required`, cierre 1008 — §1). Como pasó por el chat,
  conviene revocarlo/regenerarlo en el dashboard de Puter cuando
  javier pueda (aviso, no se hace aquí).
- **Clerk: rotación de la secret key pendiente** (pasó por el chat;
  javier debe rotarla en el Dashboard y enviar la nueva como
  archivo). `clerk.txt` sigue en 283 líneas, md5 `fcf3fe6be55bb82100fcb1a3fa62f253`
  (misma clave, sin rotación en v66). Con la rotación, re-verificar
  la Backend API en v67. La secret key vive en
  `~/workspace/dexter-clon/docs-servicios/.env.clerk` (modo 600) —
  su valor NUNCA se reproduce.
- **Frontend API de Kortex**: el clon sigue sirviendo el Clerk
  capturado de Dexter; el override a la app de Kortex
  (`CLERK_PUBLISHABLE_KEY`/`CLERK_APP_ID`) queda para v67, cuando
  javier decida.
- **Inworld**: clave verificada en vivo en v42/v43 (§1.4 de v43) y TTS real
  funcionando contra el clon (WAV con audioConfig); la clave NO queda en el entorno del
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
  `/health` en Railway 200, release `fc04fdd` (verificado ~08:07
  UTC). **Faltan solo OPENAI_API_KEY y XAI_API_KEY.**

## 7. Parches aplicados (coordinador)

`aplicar-parche-v66.py` (escrito directamente, no derivado del
generador de v38: el alcance es el veredicto realtime Puter + bump
de versión + test_76, pero el script es reproducible y autónomo,
con backups `.v65` y asserts de verificación por `count()`;
aplicado limpio al segundo intento — ver §12). Backups `.v65`
verificados (md5 idénticos a los pre-parche:
server.py `f901fc15…`, test_server.py `19067e93…`, run_tests.py
`c98ca01a…`, README.md `0b162674…`).

- P1 server.py (VERSION v65→v66 + entrada v66 en el comentario de
  historial; 3.001 líneas, sin cambio de comportamiento): el
  realtime Puter NO se cablea (NO APTO por plan de pago, §1);
  B97/B109 sin cambio de puerta.
- P2: sin cambios en endpoints.json / endpoints-estado.json
  (router 308; locales 285, sin_local 23; inferido 143, observado
  165 — iguales a v42/v43/v44/v45/v46/v47/v48/v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60/v61/v62/v63/v64/v65).
- P3 tests/test_server.py (1 test nuevo 76 + bump de 18
  literales de cabecera `dexter-clon-backend-v65`→v66 y 18
  comentarios "ya dice v65."→v66 — paso P4c2, en el MISMO paso que
  el parche, lección v65): test_76 (realtime sin puente Puter con
  token presente: servidor propio con `PUTER_AUTH_TOKEN=
  test-puter-token-xyz` y sin OPENAI/XAI, `DEXTER_CLON_PUTER_API_ORIGIN`
  a `http://127.0.0.1:1` inalcanzable a propósito — el realtime no
  debe llamar a Puter jamás; B97 → 501 `OPENAI_API_KEY`; B109 sin
  purpose → 501 `XAI_API_KEY`; B109 con `purpose: "transcri"` → 501
  `OPENAI_API_KEY`; `/__clon/info` confirma `PUTER_AUTH_TOKEN`
  True y `OPENAI_API_KEY` False; el token falso nunca aparece en
  las respuestas). `start_server` ya quitaba `PUTER_AUTH_TOKEN` /
  `DEXTER_CLON_PUTER_API_ORIGIN` del entorno de la suite (v65).
- P4 tests/run_tests.py (prosa "endpoints-estado.json v65"→v66).
- P5 README.md (título v65→v66 + sección v66 con las cifras reales
  de esta versión).

## 8. Cambios en v66 (ficheros)

- `server.py`: 3.001 líneas (v65: 3.001 — sin cambio de líneas:
  solo VERSION + entrada v66 del historial), md5
  `b9849bfa387f2cf6cb54c62943df6c6d`, sha256 `8d7e1424879e3ed4262fca0dd57db9cfdfde2692cc92e5edd14593e99cb14509`,
  VERSION = "dexter-clon-backend-v66" (línea 84),
  `assert len(ROUTES) == 308` (línea 690).
- `tests/test_server.py`: 3.241 líneas, md5
  `d95b40938429ed4623aa5e6741637206`, 76 tests (test_01..test_76).
- `tests/run_tests.py`: md5 `33f4cb80c93f87c0be8d55dc4215fea4`,
  prosa con "endpoints-estado.json v66".
- `endpoints.json`: md5 `61fee7742ee39bcfd2896fa68baa8139` (308 endpoints,
  sin cambio vs v42/v43/v44/v45/v46/v47/v48/v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60/v61/v62/v63/v64/v65).
- `endpoints-estado.json`: md5 `1c19b12602411599d47cf10b63019b2e`
  (sin cambio vs v42/v43/v44/v45/v46/v47/v48/v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60/v61/v62/v63/v64/v65).
- `README.md`: md5 `38d25d96b1aff9ad6c0ec1ae82fc2053`
  (título v66 + sección v66).
- `tests/RESULTADOS.md`: md5 `cb109127116b8b49a388839cf4a48ba6`,
  128/128 PASS.
- Docs nuevos: `silencio-189-v66.md`, `k07-efimero-v66.md`,
  `cliente-local/sesion-v66/informe-sesion-v66.md`,
  `feed-clerk-v66/informe-feed-clerk-v66.md`,
  `puter-v66/informe-puter-realtime-v66.md`,
  `replay-v11/resultados-replay-v66.json`,
  `aplicar-parche-v66.py`. (`tools/deriva-package-v66.py` y
  `tools/package-v66.py` quedan en disco, fuera del ZIP — como
  `package-v65.py` en v65.)
- En el ZIP van además, sanitizados: `docs-servicios/INFORME-servicios.md`
  y `docs-servicios/.env.example` (sanitizados, 0 valores secretos),
  `docs-servicios/integracion-kortex-v41.md`,
  `docs-servicios/verificacion-clerk-v41.md` y
  `docs-servicios/verificacion-tts-inworld-v42.md`.
  NO van: `.env.clerk`, `.env.puter`, `verifica-clerk-v41.py`,
  `prueba-tts-inworld-v42.py`, `prueba-tts-inworld-v43.py`,
  `prueba-tts-v42-respuesta.bin`, `prueba-tts-v42.mp3`,
  `compara-v43.db`, `compara-v44.db`, `compara-v45.db`, `compara-v46.db`, `compara-v48.db`, `compara-v49.db`, `compara-v50.db`, `compara-v51.db`, `compara-v52.db`, `compara-v53.db`, `compara-v54.db`, `compara-v55.db`, `compara-v56.db`, `compara-v57.db`, `compara-v58.db`, `compara-v59.db`, `compara-v60.db`, `compara-v61.db`, `compara-v62.db`, `compara-v63.db`, `compara-v64.db`, `compara-v65.db`, `compara-v66.db`, `prueba-tts-v43.db` ni los 6 ficheros en bruto de
  `docs-servicios/zip/` (credenciales de javier, nunca en un ZIP).

## 9. Tests

**128/128 PASS, 0 FAIL** (`python3 tests/run_tests.py`):
76 servidor + 28 realtime + 24 STRICT_AUTH. 1 test nuevo en
v66 (76, realtime sin puente Puter — ver §7 P3). El primer run
post-parche fue 127/128 con 1 FAIL (test_76): mi suposición de
que B109 nombraba `OPENAI_API_KEY` era incorrecta — B109 sin
`purpose` es la efímera xAI y su 501 nombra `XAI_API_KEY`
(`Falta XAI_API_KEY. La efimera xAI no se puede acuñar sin
ella.`); solo con `purpose: "transcri"` usa la puerta OpenAI.
Se corrigió el test (tres casos: B97 OpenAI, B109 xAI sin
purpose, B109 OpenAI con purpose transcri), se revirtieron los 4
ficheros parcheados desde sus backups `.v65` (md5 verificados) y
se re-aplicó el parche corregido; el segundo run fue **128/128
PASS**. El bump de cabecera (18 literales + 18 comentarios, paso
P4c2) se aplicó en el mismo paso que el parche — lección v65
aplicada: sin FAILs de cabecera en ningún run.

## 10. Replay clon vs sondeo (post-parche)

`replay-v11/replay.py` (arranca/para el clon en 18081 dev y 18082 strict):
**strict 273/5/18, dev 115/163/18** (592 filas; server sha256 v66
`8d7e1424…` vs v65 `b36d4c8a…`). Frente a v65
(strict 273/5/18, dev 115/163/18): **SIN CAMBIOS de clase** (0
filas cambian de clase, comparadas por índice (id, modo) una por
una, 590 claves; 50 filas difieren solo en `sha_clon` con mismo status y mismos
bytes — contenido dinámico, 49 en modo dev, 49 ids únicos, **más
H01 en strict (divergencia confirmada, sha movido por el
`uptime_s`); 0 strict sha-only entre las filas EXACTO, como en
v65**; en v64→v65 habían sido 51 filas — salen B108 y B111, cuyo
puente se cableó en v65 y no cambió en v66);
las 5 divergencias strict restantes son
todas confirmadas/correctas (H01, H05, H06, T04, U01a — §2.3, 0
gaps reales). B90 strict sigue EXACTO (el replay normaliza el ticket).
B270/B271/B272 no aparecen en el replay (sin referencia de sondeo).
**No se fuerzan los números.** Detalle y enumeración completa de
las 5 divergencias strict en §2.3. El replay se ejecutó una vez
en v66, contra el server v66 post-parche (273/5/18) — el veredicto
realtime Puter no cambia ninguna clase. (Nota: B264 aparece duplicado por
modo en el JSON — 592 filas = 295 ids × 2 modos, con B264 ×2 por
modo; el conteo por clase es el del resumen del replay.)

## 11. Qué sigue NO VERIFICADO (acumulado — ver § GAPS A CERO)

La lista completa y medida está en **§2 GAPS A CERO** (18 gaps
itemizados abiertos + grupo de 118 respuestas reconstruidas +
fuera del backend). Resumen de lo que sigue pendiente:

- **OpenAI / xAI: siguen sin llegar** (re-comprobado al arrancar
  v66 y antes de empaquetar: ninguna variable OPENAI/XAI en el
  entorno por nombre; solo el falso positivo `JARVIS_TRACE_CONTEXT`). Sin
  ellas no hay pruebas reales de realtime OpenAI/xAI ni login Clerk
  real contra el clon. Quedan para v67.
  **STT y visión ya no dependen de ellas: G-06/G-07 CERRADOS en v65
  con el puente Puter (§1).** B97 sigue solo-OpenAI, B109 solo-xAI
  (purpose `transcri`: OpenAI); el realtime por Puter queda
  NO APTO por plan de pago, medido en vivo en v66 (§1) — no es un
  gap nuevo, es la confirmación medida de que esa vía no existe
  sin plan de pago.
- **Canje real B271/B272 sin probar en vivo**: el código del canje
  existe y responde 501 sin clave, pero el intercambio real contra
  Discord/Twitch no se ha ejecutado (faltan los client secrets en
  el entorno del clon + las redirect URIs propias registradas +
  un `code` real). **Gaps G-08/G-09.**
- **Clerk: rotación de la secret key pendiente** (pasó por el chat;
  javier debe rotarla en el Dashboard y enviar la nueva como
  archivo). Con la rotación, re-verificar la Backend API en v67.
- **Puter: revocación/regeneración del token pendiente** (pasó por
  el chat; javier debe hacerlo en el dashboard de Puter cuando
  pueda). El token actual sigue funcionando; el WS beta exige plan
  de pago además del token.
- **Frontend API de Kortex**: el clon sigue sirviendo el Clerk
  capturado de Dexter; el override a la app de Kortex
  (`CLERK_PUBLISHABLE_KEY`/`CLERK_APP_ID`) queda para v67, cuando
  javier decida. **Gap G-23** (JWT en modo dev) también espera
  decisión.
- **AutoBlur B265–B269: 0 llamadas en las 3 capturas** (Pro, mi-uso,
  directo con OBS en vivo). La vía ya no es el directo: es cuenta/backend
  (trial sin créditos comprables); siguiente prueba sería Pro de pago +
  horas compradas, decisión y gasto de javier. Siguen `sin_implementar`.
  **Gaps G-01–G-05.**
- **`device_id`/`install_id`: SE MANTIENE en `5154008e…` 2ª/3ª pasada
  en v66** (sin reinicio nuevo; `/etc/machine-id` con mtime
  07:42:14, mismo valor `aac9ff14…`; `uptime` 37 min a las 08:19:50 UTC);
  **la función exacta de derivación sigue sin verificar**
  (sha256/md5/sha1 y uuid5 del machine-id no reproducen el
  valor; `main.js` no contiene la generación). **Gap G-13
  (causa del cambio verificada 3ª vez en v65, estabilidad en curso).**
- **Voz (audio/WSS) no capturable por el método WinINET**: 0 flujos
  directos a OpenAI/Inworld/xAI, 0 websockets en las 3 capturas. Solo el
  lado backend de la voz quedó (transcript-turn, realtime/usage,
  realtime-context, dexter-chat/lines). El TTS Inworld real SÍ quedó
  verificado en v42/v43 por el lado del clon (§1.4 de v43); el STT/realtime real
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
  vuelve (ausente 29ª ventana consecutiva).
- **JWKS 52ª ventana** en v67; sesión vs v66 (¿se mantiene
  `5154008e…` 4ª/5ª pasada? ¿la 2ª absoluta (b) sigue en banda
  tras acercarse a 0,319 s del borde inferior en v66b?).
- **B264 WS local** (`ws://127.0.0.1:4455`): protocolo sin evidencia.
  **Gap G-24.**
- Deriva U01 preexistente: `inferido` en `endpoints.json`, `observado` en
  `endpoints-estado.json` (no introducida por v42, no tocada).
  **Gap G-25.**
- **Docker**: bloqueado en esta VM (documentado, no reintentado sin
  cambio de entorno).

## 12. Incidencias

- **Sondas (b) ejecutadas dos veces por error de harness:** la
  primera con `python3 probes-v66b.py > logs/probes-v66b.txt`
  duplicó la cabecera en el fichero porque el script ya escribe él
  mismo ese fichero vía `OUT` (lección v61: invocar con `python3`
  sin redirigir). La segunda ejecución, sin redirección, es la
  válida (13/13, shas idénticos a v65b; diff normalizado 0 salvo
  los contadores RL por la re-ejecución en el mismo bucket de 60 s).
  El log del clon (b) suma 41 líneas y la DB tiene 3 filas
  `sesion_acceso` por la repetición. Sin efecto en el veredicto.
  **Lección v66: nunca redirigir la salida de `probes-v66b.py`
  (ni de sus sucesores).**
- **2ª absoluta (a) +26,592 s VUELVE A LA BANDA** (a 1,252 s del
  borde inferior — en v65a +25,291 s, por debajo por 0,049 s, 1ª
  (a) por debajo de la serie). Solo observación (decisión v24:
  el gap es el único criterio; gap (a) 19,142 s en rango). No es
  una regresión.
- **2ª absoluta (b) +25,659 s SIGUE EN BANDA** (a 0,319 s del
  borde inferior — en v65b +27,421 s, a 2,081 s del borde inferior;
  la (b) se acerca al borde inferior tras alejarse en v65b).
  Solo observación (decisión v24: el gap es el único criterio; gap (b) 19,067 s en rango). No es una regresión.
- **Gap (a) 19,142 s / (b) 19,067 s, ambos en rango** — el mínimo
  histórico sigue 17,539 s (v24a). Sin re-apertura de v19.
- **`device_id` SE MANTIENE en `5154008e…` 2ª/3ª pasada en v66**:
  sin reinicio nuevo en v66 (`/etc/machine-id` con mtime 07:42:14,
  mismo valor `aac9ff14…`; `uptime` 37 min a las 08:19:50 UTC).
  La función exacta de derivación sigue sin verificar (los hashes
  simples del machine-id no reproducen el valor). G-13 sigue
  abierto (causa verificada 3ª vez en v65, estabilidad en curso).
- **Parche v66 al segundo intento**: el primer run post-parche fue
  127/128 con test_76 FAIL (mi suposición de que B109 nombraba
  `OPENAI_API_KEY` era incorrecta — B109 sin `purpose` es la
  efímera xAI, 501 `XAI_API_KEY`; ver §9). Se corrigió el test,
  se revirtieron los 4 ficheros desde sus backups `.v65` (md5
  verificados) y se re-aplicó el parche corregido; el segundo run
  fue **128/128 PASS**. Anclas verificadas con `count()` en Python
  contra el texto original antes de escribir el script; solo
  sustituciones dirigidas.
- **Puter realtime: WS beta con plan de pago** — handshake OK a
  los 0,71 s, cierre 1008 `subscription_required` a los 0,72 s;
  SDK 2.6.5 sin módulo realtime (0 ocurrencias en `puter.cjs`);
  `/drivers/call` sin driver realtime. El puente Puter NO se
  extiende al realtime. B97/B109 siguen solo con clave de
  proveedor. Sin efecto en el clon (sin parche de comportamiento).
- **Log del clon (a) con 19 líneas (igual que v65a)**: una sola sonda
  manual `GET /health` previa contra el clon (08:10:27.019).
  La (b) tiene 41 líneas (3 inicio/clave + 1 health + 13 sondas ×2
  + 5 sesión + 6 AutoBlur post-sesión). Sin efecto en el veredicto.
- **Clon 18097 arrancado limpio con redirección directa a fichero**
  (`> feed-clerk-v66/logs/logs-compara-v66.log 2>&1`, PID 7196 del proceso `python3`,
  parado después por PID exacto; puerto libre). Sin `| tee | head`
  (lección v49 aplicada). Sin efecto en los datos. (El exec en
  segundo plano de ese clon termina con exit 143 SIGTERM al
  pararlo — es el kill esperado, no un fallo.)
- **Texto heredado CORREGIDO en v66**: la cabecera de
  `run-sesion-v66.sh` / `run-sesion-v66b.sh` y de
  `probes-autoblur-v66b.py` ya dice "(clon v65, …)" — el `sed`
  adicional `s/clon v64/clon v65/g` se aplicó a los 8 scripts de
  sesión al derivarlos (lección v62 aplicada). El clon real de v66
  es v65 (`server.py` md5 `f901fc15c8eb844206ee2b5248f0f9e5` verificado al arrancar cada
  pasada y al final).
- **`V` mayúscula bien desde el montaje**: el `sed` de sesión se
  aplicó en dos pasadas (`V65→V66` y `v65→v66`), así que los
  directorios `logs/V66-passthrough/` y `logs/V66b-passthrough/`
  nacieron con el nombre correcto (lección v46 aplicada, sin
  renombre manual).
- **Comparación clon 18097:** el clon se arrancó en primer plano
  de `muse.exec` (sin `&`, lección v47 aplicada); el proceso
  `python3` quedó vivo (PID 7196, verificado con `ss -ltnp`)
  y se paró después por PID exacto; puerto 18097 libre verificado.
- **Multiset Electron sin ordenar muestra reordenación** de líneas
  (orden asíncrono de Chromium entre ejecuciones); la comparación canónica
  es la ordenada (`normaliza-electron.py` + `LC_ALL=C sort`): 0 diff
  (a) vs (b) y vs v65 salvo las 4 líneas de ruta. Sin efecto en el veredicto.
- **Replay v66: 50 filas difieren solo en `sha_clon` vs v65**
  (49 en modo dev, 49 ids únicos, más H01 en strict — divergencia
  confirmada, sha movido por el `uptime_s`; **0 strict sha-only
  entre las filas EXACTO**, como en v65; en v64→v65 habían sido 51
  filas — salen B108 y B111, cuyo puente se cableó en v65 y no
  cambió en v66). 0 cambios de clase.
- **K01 LM RETROCEDE a 11:48:28 GMT Dec 6 ATL HIT** (v65: 15:18:50 GMT
  SEA HIT, con `Age: 64315`) con el mismo cuerpo sha `5d8dd15b` y **con
  cabecera `Age: 73469`** esta ventana (el fichero de cabeceras se
  mantiene en 34 líneas); K02 NUEVA generación 08:12:59 GMT SJC HIT
  (v65: 07:39:04 GMT SEA EXPIRED) **sin cabecera `Age:`**
  (el fichero de cabeceras se mantiene en 34 líneas). Sin rotación JWKS (51ª ventana).
- **K03: sin cambio en v66** — `Cache-Control` con
  `s-maxage=31536000, immutable`, sin `Expires:`, cuerpo byte-idéntico
  (sha `905c8681…`) — el fichero de cabeceras se mantiene en 23 líneas.
  Sin efecto en el clon.
- **Sondas (b) con `python3`, no con `bash`:** `probes-v66b.py` se
  invocó directamente con `python3` (lección v61 aplicada, sin el
  rc=2 de v61) — 13/13 sondas, diff normalizado 0 contra v65b
  (salvo los contadores RL por la doble ejecución, §3.13).
  Sin efecto en los datos.
- **Docker:** bloqueado en esta VM (documentado, no reintentado sin
  cambio de entorno).

## 13. Integridad de v1–v65 (re-verificada en v66)

Re-verificación 2026-12-07 ~08:18 UTC, con `zipfile.testzip()` en memoria
(sin extraer en /tmp) sobre los 65 ZIPs de `~/workspace/your_files/`
(v1–v41 con sufijo 20261206, v42–v65 con sufijo 20261207): **65/65 OK, 0 corruptos**. Captura total intacta:
`dexter-captura-total-20261206.zip`, 5.708.831 B,
md5 `40be5a21ea2320a7385cd65d7e3f3154`, testzip OK, 1.505 archivos.
v65 intacto: `dexter-clon-backend-v65-20261207.zip`, 5.724.787 B,
md5 `b7e9c1bdfa838c0966b352b4c2886754`.
v64 intacto: `dexter-clon-backend-v64-20261207.zip`, 5.443.986 B,
md5 `e045410c4c788f0636cdd9df514e6bb6`.
v63 intacto: `dexter-clon-backend-v63-20261207.zip`, 5.339.636 B,
md5 `65070eeb16dd57a7cab73150e95612b2`.
v62 intacto: `dexter-clon-backend-v62-20261207.zip`, 5.237.721 B,
md5 `d3e102ca9757c8ecbd228577bfeefd4a`.
v61 intacto: `dexter-clon-backend-v61-20261207.zip`, 5.136.358 B,
md5 `8d89629dfa7f9f06e3aa0ce3d513d95c`.
v60 intacto: `dexter-clon-backend-v60-20261207.zip`, 5.034.676 B,
md5 `3a2c9155cfd73017b6ec8ce1be49ffbf`.
v59 intacto: `dexter-clon-backend-v59-20261207.zip`, 4.935.364 B,
md5 `21fcf7e5ac135a628c5d0446297f3f77`.
Capturas Pro en disco (md5 re-verificados en v64, sin cambios desde
v38): `captura-pro/dexter-captura-pro.mitm` 10.575.847 B md5
`daf342157f90e7a12e9ff7e4622a7249`; `captura-pro/mi-uso-trafico.mitm`
13.886.835 B md5 `a51ee93f81fa4525b56a6c71f2f2bd17`;
`captura-pro/dexter-directo.mitm` 14.592.912 B md5
`5e31803045f875eb0abe706846e1f71f`.

## 14. Empaquetado

`~/workspace/your_files/dexter-clon-backend-v66-20261207.zip`, generado por
`tools/package-v66.py` (derivado de `tools/package-v65.py` con
`tools/deriva-package-v66.py`). Contiene server.py v66 (md5
`b9849bfa387f2cf6cb54c62943df6c6d`, sha256 `8d7e1424879e3ed4262fca0dd57db9cfdfde2692cc92e5edd14593e99cb14509`, 3.001 líneas),
tests/ (RESULTADOS.md, 128/128 PASS), informe-v66.md (este informe,
completo, sin placeholders), INDICE.md, MD5SUMS.txt, endpoints.json (308),
endpoints-estado.json, los 8 docs nuevos de v66
(silencio-189-v66, k07-efimero-v66, informe-sesion-v66,
informe-feed-clerk-v66, informe-puter-realtime-v66,
resultados-replay-v66.json, aplicar-parche-v66.py,
ENTRADA-v67.md) + la evidencia Puter realtime
(`puter-v66/node/prueba-puter-realtime-v66.mjs`,
`puter-v66/node/package.json` — sin `node_modules/`) +
`docs-servicios/INFORME-servicios.md` y
`.env.example` (sanitizados) + `docs-servicios/integracion-kortex-v41.md`
y `verificacion-clerk-v41.md`, `verificacion-tts-inworld-v42.md`,
`ENTRADA-v65.md` y **`ENTRADA-v67.md` DENTRO del ZIP** (lección v40: en v40 faltó la ENTRADA siguiente),
y la herramienta de parche v66. Verificación:
`unzip -t` limpio (sin errores), `zipfile.testzip()` OK en memoria,
informe dentro del ZIP completo (sin placeholders — verificado por
lectura directa del contenido del ZIP, byte-idéntico al de disco) y
`ENTRADA-v67.md` presente dentro del ZIP. No incluye los 364 archivos
OTA (52 MB), los modelos ONNX, la copia parcheada del cliente (62 MB),
la BD, `.env.clerk`, `.env.puter`, `verifica-clerk-v41.py`,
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
