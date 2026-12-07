# Informe v85 — clon Dexter backend

## Resumen

v85 es una versión de **verificación, sin cambio de comportamiento**
(orden de javier 2026-12-06 10:22 CET, BLOQUE 1 de ENTRADA-v85.md):
**§ GAPS A CERO delta v85: cerrados 0, nuevos 0, quedan 18 de 25**.
Router **308/308**, tests **131/131 PASS** (sin test nuevo en v85).
**Sin créditos nuevos de OpenAI/xAI** — no se re-miden los
endpoints de pago en v85 (el 429 fue de facturación, no de
rate-limit: no es un stop, pero no gastar llamadas de pago sin
necesidad); el cableado realtime hecho y medido en vivo en v76
sigue vigente (B108/B111 → 502/429 `insufficient_quota`; B97/B109-transcri
→ 502/404 "Invalid URL (POST /v1/realtime/transcription_sessions)";
B109-xAI → 502/403 `permission-denied`); el WS beta de
Puter **no se re-probó** (NO APTO por plan de pago, medido en v66
— sin cambio de plan no hay nada nuevo que medir). Sesión 3.5.4
vs clon v84, DUR=195: **sin regresión de comportamiento, silencio
≥189 s en ambas pasadas (61ª vez consecutiva)**; gaps 17,374/18,123 s.
**Novedad de v85: el gap (a) 17,374 s cae POR DEBAJO de 17,5 s por 0,126 s** — segunda vez en la serie tras v82b (17,302 s, mínimo que se mantiene); el trigger de v19 §3.6 se cumple en (a) (2ª absoluta +27,172 s fuera de 25,5–26,7 s por 0,472 s por arriba), así que **la clasificación v19 se REABRE en v85 y se re-examina en §3.3** (método de v19 §3.6, como en v82b: el gap se estrecha porque la 1ª llegó tarde, no porque el clon respondiera antes — sin parche); la 1ª consulta (a) +9,798 s y (b) +10,515 s — nuevo máximo de la serie (antes 9,110 s), jitter de arranque, sin efecto. El `device_id`/`install_id` **SE MANTIENE
en v85 en `f51f922c…` 15ª/16ª pasada** (**sin reinicio nuevo de la
VM** en v85; `/etc/machine-id` con mtime 14:13:14, valor
`b31d1327…` — el mismo reinicio de v78; la derivación exacta sigue
sin verificar). La 2ª consulta absoluta (a) **+27,172 s, en banda**
(a 1,832 s del borde inferior) y la (b) **+28,638 s, EN BANDA**
(a 3,298 s del borde inferior — y se mantiene en banda tras volver
en v79b; solo observación, decisión v24). Las sondas (b) se
ejecutaron **una sola vez** (lección v66 aplicada: sin redirigir;
RL `remaining` 599, `reset` 60, bucket fresco). Latencias en
rango, sin outlier ((a) ui-updates 591,4 ms / access/status
201,0 ms; (b) 230,8 ms / 191,9 ms — el máximo de la serie sigue
753,8 ms de v82b).
Feed + Clerk, 69ª ventana: **sin cambios reales de cuerpo**
(3.5.4; JWKS 70ª ventana sin rotación), pero **`X-Clerk-Cell`
AUSENTE en 6/6** (parpadeo de una ventana en v84 — presente en 5/6 en v84, valor `cell_01`); K01 LM nueva generación
06:34:01 GMT Dec 7 (PoP MIA, HIT, Age 107839 — 34 líneas), K02
nueva generación 17:45:50 GMT (PoP IAD, EXPIRED, sin Age — 34
líneas, cuerpo redactado con diff 0 contra v84); K03 24 líneas CON `Expires:` (forma oscilante).
`/health` en vivo sigue `fc04fdd` (17:46:44 UTC, uptime 117,854 s,
72 B).
**La medición completa del realtime sigue bloqueada por los créditos.**
El replay strict se mantiene en **273/5/18** (las 5 divergencias
restantes son todas confirmadas/correctas, 0 gaps reales; 0 cambios
de clase vs v84; 50 filas difieren solo en `sha_clon` — 49 en dev + H01 en strict (sha DISTINTO `467187cb…` vs `af33a74d…` en v84).
**Texto heredado "(clon v83, …)" de los scripts de sesión CORREGIDO
a "(clon v84, …)"** (lección v62/v64). **Sin novedad de montaje en
v85:** `sesion-v85` se montó directa desde `sesion-v84`, sin intento
abortado ni reinicio de la VM. **Corrección v85 (lección
v85):** las cabeceras §2a/§2b del informe de sesión de v84
llevaban las horas y PID reales de v84 (la lección v84 se aplicó);
en v85 llevan las horas y PID reales
(17:36:15–17:39:48, PID 33866; 17:40:59–17:44:32, PID 34563).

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

**Actualizaciones de javier durante v85:** ninguna (sin claves
nuevas, sin créditos nuevos, sin decisiones). Sigue vigente la orden de 2026-12-07
08:23 CET (cubrir OpenAI/xAI con Puter.js gratuito o un puente
OpenAI-compatible con modelos gratuitos, y cerrar los 20 gaps) y
la de 2026-12-06 10:22 CET ("nunca te pares hasta tener el clon
idéntico"). Railway sigue EN VIVO (kortex-backend, release
`fc04fdd`; 11 claves — OPENAI_API_KEY y XAI_API_KEY puestas
13:54 CET por el padre en v75).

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

## 1. Bloque 1 — realtime: sin créditos nuevos, sin re-medición; canje sin novedad; tests sin cambio

Sin créditos nuevos en v85: javier no añadió créditos en OpenAI
(billing) ni compró créditos/licencias xAI para ese equipo antes de
empaquetar v85, así que **no se re-miden los endpoints de pago**
(BLOQUE 1 de ENTRADA-v85.md: el 429 fue de facturación, no de
rate-limit — no es un stop, pero no gastar llamadas de pago sin
necesidad). El cableado realtime hecho y **medido en vivo en v76**
(ver §6 y `keys-check-v76/NOTA-cableado-v76.md`, sanitizada — las
respuestas en bruto quedan fuera del ZIP) sigue vigente sin cambio:

- B108 STT real (`gpt-4o-transcribe`, WAV silencio 0,5 s) →
  **502, status_upstream 429** `insufficient_quota` /
  `credit_balance_exhausted` ("You have no credits remaining").
- B111 visión real (`gpt-4o`, PNG 1×1) → **502, 429** mismo error.
- B97 voice-turn → **502, status_upstream 404**
  `invalid_request_error` "Invalid URL (POST
  /v1/realtime/transcription_sessions)".
- B109 sin `purpose` (xAI) → **502, status_upstream 403**
  `permission-denied` ("Your newly created team doesn't have any
  credits or licenses yet").
- B109 con `purpose: "transcri"` (OpenAI) → **502, 404** mismo
  "Invalid URL" que B97.

El 404 es el **hallazgo de v76** (sigue vigente): las rutas realtime
REST son las correctas según la referencia oficial de OpenAI
(`POST /v1/realtime/sessions` y `POST
/v1/realtime/transcription_sessions`) y se probaron directas con
curl con la clave real — sin header beta, con
`OpenAI-Beta: realtime=v1` y con `OpenAI-Beta: assistants=v2` —
siempre 404 "Invalid URL". Para este equipo (recién creado, sin
créditos ni licencias) esas rutas **no están expuestas**; el 429
de facturación sí aparece en `/v1/audio/transcriptions`. El clon
propaga el estado del upstream tal cual (502 con
`status_upstream`), así que el cableado está verificado en vivo:
cuando javier añada créditos (OpenAI) o compre
créditos/licencias (xAI), B108/B111 deberían pasar a 200 y
B97/B109 a acuñar la efímera (o a 429 si el 429 es lo que toca).
Sin créditos no hay realtime real en vivo. **Sin test nuevo en
v85:** test_78 (OpenAI 429 → 502 `upstream_error`) y test_79 (xAI
403 → 502) de v76 siguen pinnando la propagación con mock local
(ver §9). test_77 de v67 sigue pinnando la matriz B109 sin token
Puter (ver §7 P3):

- B109 sin `purpose` → 501 `sin_clave_configurada`, detalle
  `Falta XAI_API_KEY. La efimera xAI no se puede acuñar sin ella.`
  (la efímera xAI, no OpenAI).
- B109 con `purpose: "transcri"` → 501, detalle
  `Falta OPENAI_API_KEY. OpenAI realtime (ephemeral client secret)
  no se puede llamar sin ella.`
- En ambos casos el detalle nombra **SOLO la clave del proveedor
  real — nunca `PUTER_AUTH_TOKEN`** (el puente Puter no cubre el
  realtime, ver test_76); `/__clon/info` confirma
  `PUTER_AUTH_TOKEN` False.
- B97 sin token sigue en test_73 (501 `OPENAI_API_KEY`).

**Puter no se re-probó en v85:** el veredicto de v66 (WS beta con
`subscription_required`, cierre 1008; SDK 2.6.5 sin módulo realtime;
`/drivers/call` sin driver realtime) sigue vigente sin cambio de
plan de pago — no hay nada nuevo que medir. Solo se re-verificaría
si javier contrata el plan de pago. B97 sigue solo-OpenAI y B109
solo-xAI (purpose `transcri`: OpenAI). G-06/G-07 siguen cerrados
por el puente Puter (STT y visión).

**Canje real B271/B272 (G-08/G-09):** sin novedad — no llegaron
client secrets, redirect URIs propias ni `code` real. El código del
canje existe y responde 501 sin clave (test_69/test_70); el
intercambio real contra Discord/Twitch sigue sin ejercitarse.
Queda para v86, cuando llegue la evidencia.

## 2. GAPS A CERO — delta v85 (sección permanente desde v42)

Medido 2026-12-07 ~17:55 UTC sobre el estado v85
(`endpoints.json` md5 `61fee774…`, `endpoints-estado.json` md5
`1c19b126…`, `replay-v11/resultados-replay-v85.json`, 592 filas,
`server.py` sha256 `41ea7816…`). Delta en v85: **cerrados 0**;
**nuevos 0**. Quedan **18 gaps itemizados abiertos** de 25.
Sin créditos nuevos, el realtime sigue bloqueado por
los créditos (B97/B109: 404/403 del upstream, medido en v76); la sesión, el feed
y el replay confirman que nada regresó. **Novedad de v85 (no es un
gap del clon):** el gap (a) de sesión cae por debajo de 17,5 s
(17,374 s, 2ª vez tras v82b) — trigger de v19, la clasificación se
REABRE y se re-examina en §3.3; la 1ª consulta queda en +9,798 s (a) y +10,515 s (b) — nuevo máximo de la serie (antes 9,110 s, jitter de arranque, sin efecto) — ver §3. **Novedad de
feed (no es un gap del clon):** `X-Clerk-Cell` AUSENTE en 6/6
(parpadeo de una ventana en v84) — ver §4.

### 2.1 Resumen medido

| Categoría | Medida v85 | Fuente |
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
| Gaps cerrados en v85 | **0** | §2.6 |
| Endpoints observados sin implementar (backend) | **0** | §2.2 |
| `device_id` sin verificar (derivación exacta) | **1** (G-13, **SE MANTIENE en v85 en `f51f922c…` 15ª/16ª pasada** — sin reinicio nuevo de la VM en v85; derivación exacta pendiente) | §2.2 |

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
| G-13 | `device_id`/`install_id` `f51f922c…` | **SE MANTIENE en v85 en `f51f922c…` 15ª/16ª pasada** (13ª/14ª pasada en v84; antes `e4c16dfd…` 15ª/16ª pasada en v77; antes `e4c16dfd…` 13ª/14ª pasada en v76; antes `e4c16dfd…` 11ª/12ª pasada en v75; antes `e4c16dfd…` 9ª/10ª pasada en v74; antes `e4c16dfd…` 7ª/8ª pasada en v73; antes `5154008e…` en v65b–v69b, 9 pasadas; antes `b95bed3a…` en v61–v65a, 9 pasadas; antes `5ed50dbd…` en v55–v60, 12 pasadas; antes `987207e7…` en v39–v54, 32 pasadas; causa del cambio verificada por 5ª vez en v78: reinicio VM ~14:12:58 UTC → `/etc/machine-id` regenerado, nuevo valor `b31d1327…`; sin reinicio nuevo en v85, `uptime` 211 min a las 17:44:56 UTC); **función exacta de derivación NO VERIFICADA** (sha256/md5/sha1 y uuid5 del machine-id no reproducen el valor; `main.js` no contiene la generación) | Derivación exacta (renderer del cliente) o tráfico que la discrimine |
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

**5 DIVERGENTE en strict** (de 296 filas; `resultados-replay-v85.json`).
Las 5 son **confirmadas/correctas — 0 gaps reales** (idénticas a v84):

| Fila | Real | Clon | Veredicto |
|---|---|---|---|
| H01 `GET /health` | 200, 72 B, release `8effdc3` | 200, 72 B, release `fc04fdd` | **Confirmada/correcta: referencia del replay desactualizada** (el sondeo es anterior al redespliegue; el vivo actual es `fc04fdd`, verificado en v85) — no es gap del clon |
| H05 `GET /widgets/health` | 200, 81 B | 401, 38 B | **Confirmada/correcta: otro host** (`dexter.up.railway.app`, hoy dado de baja); en el host backend el 401 es correcto |
| H06 `GET /widgets/health` | 200, 81 B | 401, 38 B | **Confirmada/correcta: otro host** (`widgets.up.railway.app`, hoy dado de baja) |
| T04 `GET /cdn-cgi/trace` | 200, 266 B | 401, 38 B | **Confirmada/correcta: fuera del backend** (endpoint de diagnóstico Cloudflare, no del backend Dexter) |
| U01a `GET /updater/latest.yml` | 200, 357 B, sha `b02433fc…` | 200, 357 B, sha `dcee3111…` | **Confirmada/correcta: referencia desactualizada** (el vivo actual es `dcee3111…`, byte-idéntico al clon — feed v85) |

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

**0 cambios de clase vs v84** (590 claves comparadas una por una,
por índice (id, modo); 592 filas con B264 duplicado por modo).
50 filas difieren solo en `sha_clon` con mismo status y mismos
bytes (contenido dinámico: timestamps/UUIDs generados en cada ejecución; 49 en modo dev + H01 en strict;
**H01 en strict tiene sha DISTINTO** (`467187cb…` en v85 vs `af33a74d…` en v84 — la petición H01 strict del replay cayó en distinto segundo
de `uptime_s`);
**1 strict sha-only**). En
v84 habían sido 49 filas (todas en dev; H01 en strict con el MISMO sha `af33a74d…` que en v83);
la lista de ids es la de v84 (49 en dev: B02, B03, B107, B109, B113, B114, B115, B116, B120, B125,
B127, B132, B133, B137, B138, B141, B163, B172, B183, B184, B185,
B195, B196, B201, B210, B211, B212, B214, B223, B228, B233, B247,
B252, B31, B53, B56, B57, B62, B63, B64, B78, B80, B83, B84, B88,
B90, B96, B99, H01; strict: H01). Sin regresión.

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

### 2.6 Cerrados en v85 (0)

Ningún gap se cierra en v85. Sin créditos nuevos, el realtime sigue
bloqueado por los créditos (B108/B111: 429; B97/B109-transcri: 404
"Invalid URL" — rutas no expuestas a este equipo; B109-xAI: 403,
todo medido en vivo en v76) y el canje real sigue sin evidencia;
el bump de versión y la re-verificación de sesión, feed y replay
confirman que nada regresó. G-06/G-07 siguen cerrados desde v65
con el puente Puter (STT y visión).

### 2.7 Bloqueados por cuenta/claves de javier (resumen)

G-01–G-05 (AutoBlur, Pro de pago + horas),
G-08/G-09 (client secrets Discord/Twitch + redirect URIs +
`code` real), G-19 (Pro de pago), G-15–G-18/G-20 (tráfico
autenticado), grupo de 118 (tráfico autenticado), realtime
B97/B109 (créditos OpenAI / créditos-licencias xAI, o plan de pago
de Puter para el WS beta — ver §1), rotación de la secret key de
Clerk (pasó por el chat — ver §6) y revocación/regeneración del
token de Puter (pasó por el chat — ver §1).
Todos quedan en la lista hasta que llegue la evidencia; **ninguno
se da por cerrado sin ella**.

## 3. Bloque 2 — sesión packed 3.5.4 vs clon v84 (dos pasadas, DUR=195)

Setup: `cliente-local/sesion-v85/` copiado de sesion-v84 con
`rsync -a --no-owner --no-group` (excl. `logs/`, `*.db` e
`informe-sesion-v84.md`). Scripts renombrados con `sed`
en dos pasadas (`V84→V85` y `v84→v85`), así que los directorios
`logs/V85-passthrough/` y `logs/V85b-passthrough/` nacieron con el
nombre correcto (lección v46 aplicada, sin renombre manual). El
texto heredado "(clon v83, …)" se CORRIGIÓ a "(clon v84, …)" con el
sed adicional `s/clon v83/clon v84/g` aplicado a los 8 scripts de
sesión (lección v62/v64 aplicada; el segundo sed "Clon v83 propio"
→ "Clon v84 propio" es aparte porque el primero es case-sensitive).
Sin intento abortado en v85 (montaje directo, sin `restart drain`
ni reinicio de la VM).
`logs/` se creó en el montaje ANTES de arrancar el clon (lección v43). `app-update.yml` se cambió a
`http://127.0.0.1:18087/prod` antes de la pasada (a) y se restauró
a `.../updater` después de la pasada (b); `diff` limpio contra
`app-update.yml.v85-backup` y la copia usada en /prod guardada
como `app-update.yml.v85-prod-used`. `sesion-v84/` quedó intacto
(solo se regeneraron sus multisets desde sus `electron.log` y se
crearon retroactivamente `logs/norm-v84a.txt` y `logs/norm-v84b.txt` — ver §12).
Asar md5 `a33e5397c9acb2d3104e779c8694d2d7` y binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a` (idénticos a v84).
**Corrección v85 (lección v85):** las cabeceras §2a/§2b del
informe de sesión de v84 llevaban las horas y PID reales de v84
(la lección v84 se aplicó) — en v85 llevan las horas y PID reales
(ver
`cliente-local/sesion-v85/informe-sesion-v85.md` §0.3).

**Pasada (a) 17:36:15–17:39:48 UTC** (clon v84 PID 33866, sin
clave): `proxy_start` 17:36:15.641. 1er manifiesto +9,798 s
(17:36:25.439), 2º +27,172 s (17:36:42.813), gap 17,374 s.
Silencio **[201,751, 202,751] s** (fin.txt 17:39:48 − último POST);
última línea Chromium 17:39:45.603 (+199,354 s
tras el último POST). `device_id`/`install_id` **SE MANTIENE en
`f51f922c…`, 15ª pasada**. Sondas (a) 12/12
con los valores de v84 (diff normalizado 0 salvo la cabecera de
versión v83→v84, los `x-request-id` efímeros y los timestamps).
Latencias por el proxy: ui-updates 591,4 ms, access/status 201,0 ms. Log del clon
(a): 19 líneas (igual que v84a: 1 arranque + 1 sonda manual GET
/health 17:36:12.974 + 12 sondas + 5 sesión). DB:
`sesion_acceso` 2 filas, `evento_telemetria` 1,
`eventos_telemetria` 0 (deliberado v43, G-12).

**Pasada (b) 17:40:59–17:44:32 UTC** (clon v84 PID 34563, CON
clave fallback real, sha256[:8] `933ad702`, longitud 14, valor
nunca mostrado): `proxy_start` 17:40:59.535. 1er manifiesto
+10,515 s (17:41:10.050), 2º +28,638 s (17:41:28.173), gap
18,123 s. Silencio **[201,391, 202,391] s**; última línea
Chromium 17:44:30.005 (+199,396 s). `device_id` **`f51f922c…`
16ª pasada**. Sondas (b) 13/13 con los shas de v84b
(diff normalizado 0 salvo las etiquetas v84b→v85b — los contadores
RL coinciden, `remaining` 599, `reset` 60, bucket fresco por ejecución única, §3.13). Latencias
por el proxy: ui-updates 230,8 ms, access/status 191,9 ms. Log
del clon (b): 28 líneas (2 [key] + 1 arranque + 1 sonda manual GET
/health 17:40:46.918, mía, antes de las sondas + 13 sondas + 5
sesión + 6 AutoBlur post-sesión — igual que en v84b). DB: 2/1/0 (como en (a)).

**Ambas pasadas:** manifiesto OTA ×2 (65.621 B, md5
`236079a2…`), ui-updates 200 con `app_version` 3.5.4, channel
"prod", reason `main_mismatch`, 364 ficheros, 52.408.703 bytes;
access/status 200, 48 B exactos; `electron.log` 94 líneas (92 no
vacías), `proxy.ndjson` 7 eventos; 26 líneas ERROR, 0 sentry,
`music warmup skipped` 1; AutoBlur en frío 0 intentos. `state.json`
final: `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`.
Multiset Electron (a) vs (b): **0 diff** (normaliza-electron.py +
`LC_ALL=C sort`); vs v84a idéntico salvo 4 líneas de ruta y vs
v84b salvo 4 líneas de ruta (sesion-v84→sesion-v85). El manifiesto va fuera del proxy
(0 manifiestos en `proxy.ndjson`, conocido desde v34); los
tiempos de manifiesto salen del log del clon. **Silencio ≥189 s
establecido en ambas pasadas — 61ª vez consecutiva.** Gap (a)
17,374 s POR DEBAJO de 17,5 s por 0,126 s (2ª vez en la serie tras
v82b): **trigger de v19 en v85a** (la clasificación v19 se REABRE
y se re-examina en §3.3 de la sesión — ver §3.1). La 2ª absoluta (b) sigue en banda. Probes post-sesión
AutoBlur 6/6 (17:44:35.957–35.966, shas idénticos a v20–v84:
B267 `939e19a6`, B265 `49f86dea`, B266 `99284e92`, B268
`49cc7f60`, B269 `00c4992f`, C07 `5f82b1bb`). Ambos clones parados
por PID exacto; puertos 18084/18087 libres; `server.py` md5
intacto al final de las sesiones (`2a45a5d1…`, pre-parche).
Uptime 211 min a las 17:44:56 UTC.

### 3.1 2ª absoluta — (a) +27,172 s en banda; (b) +28,638 s EN BANDA (se mantiene tras v79b); gap (a) POR DEBAJO de 17,5 s — clasificación v19 REABIERTA y re-examinada

- **(a) +27,172 s: EN BANDA 25,34–30,00 s** (a 1,832 s del borde
  inferior). Solo observación (decisión v24: el gap es el único
  criterio; gap (a) 17,374 s).
- **(b) +28,638 s: EN BANDA 25,34–30,00 s** (a 3,298 s del borde
  inferior — **se mantiene en banda** tras volver en v79b). Solo observación (decisión v24; gap (b) 18,123 s).
- **Gap (a) 17,374 s: POR DEBAJO de 17,5 s por 0,126 s (2ª vez en la
  serie tras v82b +17,302 s, mínimo que se mantiene).** El trigger
  de v19 §3.6 (gap < 17,5 s con la 2ª absoluta fuera de
  25,5–26,7 s) SE CUMPLE en (a): la 2ª absoluta es +27,172 s,
  fuera de 25,5–26,7 por 0,472 s por arriba — la clasificación v19
  **se REABRE en v85 y se re-examina en §3.3 de la sesión**
  (método de v19 §3.6, como en v82b): `INe` = 2ª − 20,000 s; foco
  − `INe`: (a) 2,626 s (`INe` 7,172 s; foco +9,798 s), (b) 1,877 s
  (`INe` 8,638 s; foco +10,515 s). Veredicto: **timing de foco del
  cliente bajo Xvfb, no del clon** — el gap se estrecha porque la
  1ª consulta llegó tarde (nuevo máximo de la serie: (a) +9,798 s
  y (b) +10,515 s, ambas por encima del máximo anterior 9,110 s;
  mínimo de 1ª consulta sigue +6,764 s, v83b), mientras la 2ª
  llegó en banda. **Sin parche; sin regresión.** Detalle en
  `informe-sesion-v85.md` §3.3. Las latencias están en rango, sin
  outlier: (a) ui-updates 591,4 ms / access/status 201,0 ms; (b)
  ui-updates 230,8 ms / access/status 191,9 ms (el máximo de la
  serie sigue 753,8 ms de v82b).
- Precedentes (b): v84b +26,559 s (EN BANDA, a 1,219 s del borde inferior —
  se mantiene en banda tras volver en v79b),
  v83b +25,820 s (EN BANDA, a 0,480 s del borde inferior —
  se mantiene en banda tras volver en v79b),
  v82b +25,400 s (EN BANDA, a 0,060 s del borde inferior —
  se mantiene en banda tras volver en v79b; segundo valor (b) más
  ajustado de la serie tras v55b +25,360 s),
  v81b +26,526 s (EN BANDA, a 1,186 s del borde inferior —
  se mantiene en banda tras volver en v79b),
  v80b +25,770 s (EN BANDA, a 0,430 s del borde inferior —
  se mantiene en banda tras volver en v79b),
  v79b +26,354 s (EN BANDA, a 1,014 s del borde inferior —
  vuelve a la banda tras caer por debajo por 0,414 s en v78b),
  v78b +24,926 s (POR DEBAJO de la banda por 0,414 s — 5ª vez en la serie tras v39b, v52b, v72b y v75b),
  v77b +26,143 s (EN BANDA, a 0,803 s del borde inferior —
  se mantiene en banda tras volver en v76b), v76b +26,310 s (EN BANDA, a 0,970 s del borde inferior —
  vuelve a la banda tras caer por debajo por 0,053 s en v75b),
  v75b +25,287 s (POR DEBAJO de la banda por
  0,053 s — 4ª vez en la serie tras v39b, v52b y v72b),
  v74b +26,074 s (EN BANDA, a 0,734 s del borde inferior —
  se mantiene en banda tras volver en v73b), v73b +26,051 s (EN BANDA, a 0,711 s del borde inferior —
  vuelve a la banda tras caer por debajo por 0,232 s en v72b), v72b +25,108 s (POR DEBAJO de la banda por
  0,232 s — 3ª vez en la serie tras v39b y v52b), v71b +25,813 s (a 0,473 s del borde inferior),
  v70b +25,799 s (a 0,459 s del borde inferior),
  v69b +25,410 s (a 0,070 s del borde inferior —
  tercer valor (b) más ajustado de la serie tras v55b +25,360 s
  y v82b +25,400 s — corrección v83: en v82 decía "segundo"),
  v68b +26,318 s (a 0,978 s del borde inferior),
  v67b +25,895 s (a 0,555 s del borde inferior), v66b +25,659 s (a
  0,319 s del borde inferior), v65b +27,421 s (a 2,081 s del borde
  inferior), v64b +25,968 s (a 0,628 s del borde), v63b +26,584 s
  (a 1,244 s del borde), v62b +26,426 s (a 1,086 s del borde),
  v61b +25,800 s (a 0,460 s del borde), v60b +26,133 s (a 0,793 s
  del borde), v59b +26,312 s (a 0,972 s del borde), v58b +25,646 s
  (a 0,306 s del borde), v57b +25,896 s (a 0,556 s del borde),
  v56b +26,266 s (a 0,926 s del borde), v55b +25,360 s (a 0,020 s
  del borde — el valor más ajustado de la serie), v54b +25,908 s
  (a 0,568 s), v53b +25,740 s (a 0,400 s), v52b +24,903 s (por
  debajo por 0,437 s, 2ª vez en la serie tras v39b), v51b +26,037 s
  (a 0,697 s), v50b +27,543 s (a 2,203 s), v49b +25,469 s (a 0,129 s),
  v48b +25,390 s (a 0,050 s), v47b +25,499 s (a 0,159 s),
  v46b +26,037 s (a 0,697 s), v45b +25,795 s (a 0,455 s), v43b
  +25,562 s (a 0,222 s del borde), v44b +27,278 s, v42b +27,020 s,
  v41b +26,766 s, v40b +26,179 s.

### 3.12 Seguimiento device_id

**SE MANTIENE 15ª/16ª pasada en v85** — (13ª/14ª pasada en v84; antes
1ª/2ª pasada en v78; antes `e4c16dfd…` 15ª/16ª pasada en v77;
antes `e4c16dfd…` 13ª/14ª pasada en v76; antes `e4c16dfd…`
11ª/12ª pasada en v75; antes `e4c16dfd…` 9ª/10ª pasada en v74;
antes `e4c16dfd…` 7ª/8ª pasada en v73; antes `5154008e…` en v65b–v69b, 9 pasadas; antes
`b95bed3a…` en v61–v65a, 9 pasadas; antes `5ed50dbd…` en v55–v60,
12 pasadas; antes `987207e7…` en v39–v54, 32 pasadas). **Sin
reinicio nuevo en v85**: `/etc/machine-id` con mtime 14:13:14,
mismo valor `b31d1327…` (el del reinicio de las ~14:12:58 UTC de
v78); uptime 211 min a las 17:44:56 UTC. La causa del cambio
(reinicio VM ~14:12:58 UTC) queda **VERIFICADA por 5ª vez** (v55,
v61, v65, v70, v78). La función exacta de derivación sigue **NO
VERIFICADA**. Gap G-13: causa identificada y verificada (quinta
vez); derivación exacta pendiente; estabilidad en curso (15ª/16ª
pasada). Se vigila en v86 (¿se mantiene `f51f922c…` 17ª/18ª
pasada?).

### 3.13 Sondas (b) en una sola ejecución (lección v66)

Las sondas (b) se ejecutaron **una sola vez** — con `python3
probes-v85b.py` **sin redirigir** (lección v66 aplicada: el script
escribe él mismo `logs/probes-v85b.txt` vía OUT; redirigir
duplicaría la cabecera, como en v66). 13/13, shas idénticos a
v84b; diff normalizado 0 salvo las etiquetas v84b→v85b (los
contadores RL coinciden — `remaining` 599, `reset` 60, bucket
fresco por ejecución única; en v84 la repetición no existió y
también dio 599/60). El log del clon (b)
suma 28 líneas (2 [key] + 1 arranque + 1 sonda manual `GET /health` previa,
17:40:46.918, mía, antes de las sondas + 13 sondas + 5 sesión + 6
AutoBlur post-sesión) y la DB tiene 2 filas
`sesion_acceso` (no 3). Sin efecto en el veredicto. Detalle en
`informe-sesion-v85.md` §3.13. Lección v66 confirmada: nunca
redirigir la salida de `probes-v85b.py` (ni de sus sucesores).

**Sin incidencia de fecha en v85:** analiza-sesion.py ya fija
`datetime(2026, 12, 7, …)` desde v44 (lección v44 aplicada) y la
sesión v85 corre el mismo día — los silencios salieron correctos
al primer análisis.

Detalle completo en
`cliente-local/sesion-v85/informe-sesion-v85.md` y
`silencio-189-v85.md`.
## 4. Bloque 3 — feed R2 + Clerk, sexagésima novena ventana: sin cambios reales de cuerpo; `X-Clerk-Cell` AUSENTE en 6/6 (parpadeo de una ventana en v84)

Ventana 2026-12-07 17:45:40–17:45:57 UTC. 11/11 sondas ejecutadas
(sin cambios reales de cuerpo — byte-idéntico en 9/9 cuerpos,
cmp contra v84, redactados o no): sigue **3.5.4** (sin 3.5.5);
JWKS sigue sin rotar (70ª ventana, cuerpo `5d8dd15b`).

- **K01 JWKS** 450 B, sha `5d8dd15b` — LM Mon, 07 Dec 2026
  06:34:01 GMT (NUEVA generación que v84: 11:48:28 GMT Dec 6 ATL),
  PoP MIA, HIT, **`Age: 107839`** (34 líneas); cuerpo
  byte-idéntico. **70ª ventana sin rotación.**
- **K02 environment** 9.510 B, sha raw `17a4a508` — LM Mon, 07 Dec
  2026 17:45:50 GMT (NUEVA generación que v84: 16:32:09 GMT IAD),
  PoP IAD, **`CF-Cache-Status: EXPIRED`**, sin `Age`
  (34 líneas; cuerpo redactado con diff 0
  contra v84).
- **K03 bundle** 5.125.12, 320.433 B, sha `905c8681`, mismo ETag
  `W/"1218d-47c6c05ddc6d9c4e"`, 24 líneas, `Cache-Control: public,
  max-age=31536000` (sin `s-maxage` ni `immutable`, CON `Expires:`,
  forma oscilante, ver §4 de
  `informe-feed-clerk-v85.md`), PoP SJC.
- **K08** `/sign-in` 404, 19 B, sha `b16e1576`, 26 líneas;
  **K09** `/oauth/authorize` 302, 74 B, sha `15591e66`, misma
  `Location`, 25 líneas.
- **K07** `/v1/client` 300 B, raw sha `37c7423fac9e…` — solo cambia
  el id efímero (`client_3N9d0ghQZKINyM7YViBH7z4P0zj` →
  `client_3N9iCAaeifXw6ZEPpgQqtTRgC5b`) + timestamps
  (1796662995469 → 1796665553604). Normalizado (id→`client_<ID>`,
  `created_at`/`updated_at`→0, `sort_keys=True`) byte-idéntico
  (sha `7838f44486fed793` — mismo sha normalizado que en v49–v84),
  35 líneas, `CF-Cache-Status: DYNAMIC` (PoP SEA esta ventana).
  Detalle en
  `k07-efimero-v85.md`.
- **`X-Clerk-Cell` AUSENTE en v85** (0/6 respuestas Clerk),
  tras volver en v84 en 5/6 (valor `cell_01`) — fue un parpadeo de
  una sola ventana (ausente v38–v83, presente v84, ausente v85).
  Se vigila en v86 si reaparece.
- Redacción: NEL + set-cookie redactados en 6/6 ficheros Clerk
  (líneas 34/34/24/35/26/25: K01 34 — HIT con `Age: 107839`;
  K02 34 — EXPIRED sin `Age`;
  K03 24 CON `Expires:` (la forma oscila, ver
  `feed-clerk-v85/informe-feed-clerk-v85.md` §4); solo K07 tiene
  una línea `Authorization:` real redactada (1). **Redacción
  `Authorization:` aplicada por 52ª vez.**
- Comparación vs clon v84 (puerto 18097, PID 35527 del proceso
  `python3`, parado después por PID exacto; puerto libre):
  **16/16 idéntica a la comparación de v84**
  (`clon-comparacion-v85.json` vs `clon-comparacion-v84.json`, 0
  rutas distintas; solo cambia la etiqueta clon v83→v84). Las
  rutas del feed son byte-idénticas al real; las rutas Clerk dan
  el mismo 404 NestJS / 401 que en v84. Sin incidencia de
  ejecución en v85.

Trabajo en `feed-clerk-v85/` (scripts copiados de v84 con `sed`;
etiquetas actualizadas "clon v83"→"clon v84",
"dexter-clon-backend-v83"→"dexter-clon-backend-v84",
"Sexagésima octava"→"Sexagésima novena"). Detalle en
`feed-clerk-v85/informe-feed-clerk-v85.md` y `k07-efimero-v85.md`.

## 5. Bloque 4 — verificación en vivo de `/health`: release sigue `fc04fdd`

2026-12-07 17:46:44 UTC: kortex-backend `/health` → 200,
`{"status":"ok","api_version":"v1","uptime_s":117854,"release":"fc04fdd"}`,
72 B.
`/widgets/health` sin clave → 401,
`{"ok":false,"error":"MISSING_API_KEY"}`, 38 B (cuerpo verificado
en v41). **Release sigue `fc04fdd`; sin parche en este punto.**
El clon sirve 72 B por diseño (uptime propio de 6 dígitos); el
real con uptime de 6 dígitos mide también 72 B — ver el comentario
de `health_body()` en server.py. (También verificado durante
v85, 17:34:50 UTC: uptime 117,142 s, mismo release.)

## 6. Bloque 1 (continuación) — claves de terceros (OpenAI/xAI/Clerk)

### OpenAI / xAI — cableadas en v76 y medidas en vivo (bloqueo por créditos + hallazgo 404); sin novedad en v85

**OpenAI y xAI llegaron durante v75** (OpenAI 12:38:24 UTC, xAI
12:47:12 UTC) y se cablearon en v76 (Bloque 1, ver §1). Medición
en vivo contra el clon v76 el 2026-12-07 13:25–13:26 UTC
(evidencia en `keys-check-v76/NOTA-cableado-v76.md`; los valores
NUNCA se reproducen). **Sin novedad en v85: sin créditos nuevos,
no se re-midió** (BLOQUE 1 de ENTRADA-v85.md):

- **OpenAI: clave VÁLIDA, cuenta SIN CRÉDITOS.** `GET /v1/models`
  → 200, 100 modelos, `gpt-4o-transcribe` presente, 10 modelos
  realtime (medido en v75). `POST /v1/audio/transcriptions`
  (`gpt-4o-transcribe`) → **429** `insufficient_quota` /
  `credit_balance_exhausted` ("You have no credits remaining") —
  y el clon v76 lo propaga como **502** en B108 y B111 (medido en
  vivo en v76, ver §1). B108 (STT real) y B111 (visión real) NO
  llegan a 200 hasta que javier añada créditos en
  platform.openai.com (billing). Sin créditos nuevos en v85, no
  se re-midió.
- **xAI: team recién creado SIN CRÉDITOS NI LICENCIAS.** `GET
  /v1/models` → **403** `permission-denied` ("Your newly created
  team doesn't have any credits or licenses yet"); `POST
  /v1/realtime/client_secrets` (vía real B109) → 403 mismo error
  (sin `value` acuñado); `POST /v1/chat/completions` (grok-4) →
  403 mismo error; `POST /v1/audio/transcriptions`
  (grok-voice-transcribe-2.0) → **404** texto plano ("The
  requested resource was not found" — la ruta no existe en
  api.x.ai) — todo medido en v75. El clon v76 propaga el 403 como
  **502** en B109 sin purpose (medido en vivo en v76). La clave
  tiene formato válido (`xai-`, 84 caracteres) — NO es una clave
  inválida de autenticación. El desbloqueo es comprar
  créditos/licencias en la consola de xAI para ese team. Sin
  novedad en v85: sin créditos nuevos, no se re-midió.
- **Hallazgo de v76 (B97/B109-transcri, sigue vigente):** las rutas
  realtime REST devuelven **404 "Invalid URL"** para este equipo
  (probado directo con curl, con y sin headers beta — ver §1). Las
  rutas son las correctas según la referencia oficial; el 404 es
  gating de la cuenta, no una URL equivocada del clon. G-06/G-07
  **CERRADOS** en v65 con el puente Puter (STT/visión medidos en
  vivo contra api.puter.com — STT OpenAI + xAI
  grok-voice-transcribe-2.0, transcripciones exactas; TTS MP3
  real; OCR real). B97 sigue solo-OpenAI y B109 solo-xAI (purpose
  `transcri`: OpenAI); el realtime por Puter sigue NO APTO por el
  plan de pago (medido en vivo en v66: el WS beta cierra con 1008
  `subscription_required`; el SDK 2.6.5 no tiene módulo realtime;
  `/drivers/call` no tiene driver realtime). test_77 pinna la
  matriz B109 sin token Puter (ver §7 P3 y §9).
- **Rotación recomendada:** como ambas claves pasaron por el chat,
  conviene rotarlas (panel de OpenAI / consola de xAI) cuando
  javier pueda (avisar en el informe, no hacerlo nosotros).

### Puter

Puter sigue presente (`docs-servicios/.env.puter`, modo 600,
381 B, 1 línea; JWT de 3 partes, HS256/kid v2/typ JWT verificado
en v65 — valor NUNCA reproducido). El WS beta **no se re-probó
en v85** (sin cambio de plan de pago, no hay nada nuevo que
medir — veredicto v66). Queda el aviso: como el token pasó por
el chat, conviene **revocarlo/regenerarlo en el dashboard de
Puter** cuando javier pueda (avisar en el informe, no hacerlo
nosotros).

### Clerk

Rotación de la secret key de Clerk **pendiente**; `clerk.txt`
(283 líneas, md5 `fcf3fe6be55bb82100fcb1a3fa62f253`) sigue sin
cambio en v85 (misma clave, **sin rotación en v85; re-verificado
en v85**). Con la rotación, re-verificar la Backend API en v86.
La clave secreta vive en `~/workspace/dexter-clon/docs-servicios/.env.clerk`
(modo 600, 151 B) — valor NUNCA reproducido.

### Frontend API de Kortex

El override a la app de Kortex (`CLERK_PUBLISHABLE_KEY` /
`CLERK_APP_ID`) queda para v86, cuando javier decida.

### Inworld

La clave de Inworld fue verificada en vivo en v42/v43, con TTS
real funcionando contra el clon; la clave NO está en el entorno
del clon (solo en inword.txt; el cableado se activa exportando
`INWORLD_API_KEY`). Gap G-22 CERRADO en v43.

### Discord / Twitch / Kick / Telegram

Los client secrets de Discord/Twitch/Kick/Telegram fueron
verificados en vivo por el analizador, no están en el entorno del
clon (valores solo en `docs-servicios/zip/*.txt`). El canje real
B271/B272 se activa exportando `DISCORD_CLIENT_SECRET` /
`TWITCH_CLIENT_SECRET` (+ IDs y redirect URIs). Sin ellos, el
clon responde 501 `sin_clave_configurada` (test_69/test_70).
Gaps G-08/G-09.

### Railway (trabajo del padre, contexto)

11 claves puestas (9 el 2026-12-07 01:31 CET + OPENAI_API_KEY y
XAI_API_KEY el 2026-12-07 13:54 CET por el padre, redeploy
`cc626e19…` SUCCESS, `/health` 200 verificado por el padre);
`/health` en Railway 200, release `fc04fdd` (verificado 17:46:44
UTC, uptime 117,854 s).

## 7. Parches aplicados (coordinador)

Herramienta: `aplicar-parche-v85.py` (derivado de
`aplicar-parche-v84.py`). **Backups `.v84` verificados**
(md5 idénticos al pre-parche: server.py `2a45a5d1…`,
test_server.py `550e9cad…`, run_tests.py `c61bcf19…`, README.md
`840f1d24…`). El parche se aplicó **limpio al primer intento**
(la ancla del historial se verificó antes de escribir el parche:
línea 610 de `server.py` con `silencio ≥189 s 60a vez
consecutiva`, única, termina en `sin cambio):` — lección v67/v84
aplicada; en v83 el primer intento falló porque la ancla llegó
con el texto v82 MAL, ver §12); la ancla del
historial es el final de la ÚLTIMA entrada (la v84, que termina
en `...sin cambio):`) — lección v67 aplicada).

P1 `server.py` (VERSION v84→v85 + entrada v85 en el comentario de
historial; 3.009 líneas; **versión de verificación, sin cambio de
comportamiento**): sin créditos nuevos, no se re-miden los
endpoints de pago; B97/B109 siguen solo-proveedor y el realtime
Puter NO se cablea (NO APTO por plan de pago, §1). Sin cambio de
comportamiento por defecto (sin claves, los mismos 501; con
claves, el clon propaga el error del upstream como 502 — ver §1).
La entrada v85 del historial registra el gap (a) 17,374 s por debajo de 17,5 s (2ª vez tras v82b; clasificación v19 REABIERTA y re-examinada en §3.3), la 1ª consulta (a) +9,798 s y (b) +10,515 s (nuevo máximo de la serie), el silencio 61ª vez
consecutiva y el `device_id` 15ª/16ª pasada.

P2: sin cambios en `endpoints.json` / `endpoints-estado.json`
(router 308; locales 285, sin_local 23; inferidos 143,
observados 165 — igual que en v42–v84).

P3 `tests/test_server.py` (**sin test nuevo en v85**; bump de
18 literales de cabecera `dexter-clon-backend-v84→v85` + test_71
VERSION v85 + 18 comentarios "ya dice v84."→v85 — **en el MISMO
paso que el parche**, lección v65): test_78 (de v76) pinna OpenAI sin
créditos 429 → 502 `upstream_error` (mock local); test_79 (de v76) pinna
xAI 403 → 502. test_77 (de v67, matriz B109 sin token Puter)
sigue pinnando: suite principal server — sin claves,
`PUTER_AUTH_TOKEN` False en `/__clon/info` — B97 → 501
`OPENAI_API_KEY`; B109 sin purpose → 501 `XAI_API_KEY`; B109 con
purpose "transcri" → 501 `OPENAI_API_KEY`; el detalle nombra
SOLO la clave del proveedor real, nunca `PUTER_AUTH_TOKEN`.

P4 `tests/run_tests.py` (md5 `4c9e06a0…`, prosa
"endpoints-estado.json v84"→v85).

P5 `README.md` (md5 `ccef6677…`, título v84→v85 + sección v85
con las cifras reales).

## 8. Cambios en v85 (ficheros)

- `server.py`: 3.009 líneas (v84: 3.009 — sin cambio de líneas:
  solo VERSION v84→v85 + entrada v85 en el historial), md5
  `6c65397b25fc61f5ab90d41b80e1aaee`, sha256
  `41ea781603c0984165f9ef74d2392cf75730adfda88e680927040b7fa7561736`,
  `VERSION = "dexter-clon-backend-v85"` (línea 84), assert
  `len(ROUTES) == 308` (línea 690).
- `tests/test_server.py`: 3.531 líneas, md5
  `b864a31a976cb244da9f6895b9510f65`, 79 tests (test_01..test_79;
  sin test nuevo en v85; test_78/test_79 de v76).
- `tests/run_tests.py`: md5
  `4c9e06a04dcc1a14d79c097ad20e98ea`, prosa "endpoints-estado.json
  v85".
- `endpoints.json`: md5 `61fee7742ee39bcfd2896fa68baa8139` (308
  endpoints, sin cambio vs v42–v84).
- `endpoints-estado.json`: md5
  `1c19b12602411599d47cf10b63019b2e` (sin cambio vs v42–v84).
- `README.md`: md5 `ccef6677c1894bcaebbc8206c74c87f1` (título v85 +
  sección v85).
- `tests/RESULTADOS.md`: md5
  `c8f3a86924c8eede2cdce48d16648462` (131/131 PASS, ejecución del
  2026-12-07 17:55:04 UTC).
- Docs nuevos: `silencio-189-v85.md`, `k07-efimero-v85.md`,
  `cliente-local/sesion-v85/informe-sesion-v85.md`,
  `feed-clerk-v85/informe-feed-clerk-v85.md`,
  `replay-v11/resultados-replay-v85.json`, `aplicar-parche-v85.py`,
  `ENTRADA-v85.md` (+ `keys-check-v76/NOTA-cableado-v76.md`,
  vigente, del cableado medido en v76).
- (`tools/deriva-package-v85.py` y `tools/package-v85.py` quedan
  en disco, fuera del ZIP — como package-v84.py en v84.)

El ZIP incluye también, sanitizados:
`docs-servicios/INFORME-servicios.md` y `.env.example`
(sanitizados, 0 valores secretos),
`docs-servicios/integracion-kortex-v41.md`,
`verificacion-clerk-v41.md`, `verificacion-tts-inworld-v42.md`.
NO incluidos: `.env.clerk`, `.env.puter`, `.env.openai`,
`.env.xai`, `verifica-clerk-v41.py`,
`prueba-tts-inworld-v42.py`, `prueba-tts-inworld-v43.py`,
`prueba-tts-v42-respuesta.bin`, `prueba-tts-v42.mp3`,
`compara-v43.db` … `compara-v82.db`, `prueba-tts-v43.db` ni los 6
ficheros en bruto de `docs-servicios/zip/` (credenciales de
javier, nunca en un ZIP). Tampoco va `keys-check-v76/` (respuestas
en bruto de las APIs): solo su nota sanitizada
`NOTA-cableado-v76.md`.

## 9. Tests

**131/131 PASS, 0 FAIL** (`python3 tests/run_tests.py`, ejecución
post-parche del 2026-12-07 17:55:04 UTC): 79 servidor
+ 28 realtime + 24 STRICT_AUTH. **Sin test nuevo en v85**
(test_78/test_79 de v76 siguen pinnando: test_78 OpenAI sin
créditos 429 → 502 `upstream_error`, mock local; test_79 xAI
403 → 502). test_77, de v67, matriz B109 sin token Puter — ver
§7 P3.

## 10. Replay clon vs sondeo (post-parche)

`replay-v11/replay.py` (arranca/para el clon en 18081 dev y 18082
strict) contra el servidor v85 post-parche:

- **strict: 273 EXACTO / 5 DIVERGENTE / 18 NO_COMPARABLE** (de
  296 filas; server sha256 v85 `41ea7816…` vs v84 `57d06cab…`).
- **dev: 115 EXACTO / 163 DIVERGENTE / 18 NO_COMPARABLE** (de 296
  filas).
- Frente a v84 (strict 273/5/18, dev 115/163/18): **SIN CAMBIOS
  de clase** (0 filas cambian de clase, comparadas una por una
  por índice (id, modo), 590 claves; 50 filas difieren solo en
  `sha_clon` con mismo status y mismos bytes — contenido dinámico,
  49 en dev + H01 en strict; **H01 en strict tiene sha DISTINTO**
  (`467187cb…` en v85 vs `af33a74d…` en v84 — la petición H01 strict del replay
  cayó en distinto segundo de `uptime_s`);
  1 strict sha-only; en v84 habían sido 49 filas (todas en dev; H01 en strict con el MISMO sha `af33a74d…` que en v83) — la
  lista de ids es la de v84 (49 en dev: B02, B03,
  B107, B109, B113, B114, B115, B116, B120, B125, B127, B132,
  B133, B137, B138, B141, B163, B172, B183, B184, B185, B195,
  B196, B201, B210, B211, B212, B214, B223, B228, B233, B247,
  B252, B31, B53, B56, B57, B62, B63, B64, B78, B80, B83, B84, B88,
  B90, B96, B99, H01; strict: H01)); las 5 divergencias strict
  restantes son todas confirmadas/correctas (H01, H05, H06, T04,
  U01a — §2.3, 0 gaps reales). B90 strict sigue EXACTO (el replay
  normaliza el ticket). B270/B271/B272 no aparecen en el replay
  (sin referencia de sondeo). Las cifras no son forzadas.
- El replay se ejecutó **una vez** en v85, contra el servidor v85
  post-parche (273/5/18) — el bump de versión no cambia ninguna
  clase (sin claves en el replay, los mismos 501/502).

(Nota: B264 duplicado por modo en el JSON — 592 filas = 295 ids ×
2 modos, con B264 ×2 por modo; el conteo de clases es el del
resumen del replay.)

## 11. Qué sigue NO VERIFICADO (acumulado — ver § GAPS A CERO)

### Claves de terceros

- **OPENAI_API_KEY y XAI_API_KEY** — cableadas en v76 y medidas
  en vivo (§1, §6): OpenAI VÁLIDA pero SIN CRÉDITOS (B108/B111 →
  502/429); xAI team SIN CRÉDITOS NI LICENCIAS (B109 → 502/403);
  B97/B109-transcri → 502/404 "Invalid URL" (rutas realtime no
  expuestas a este equipo). Sin créditos no hay realtime real
  B97/B109 en vivo. Re-medir en v86 si javier añade créditos
  (OpenAI) o compra créditos/licencias (xAI). (B97 solo-OpenAI,
  B109 solo-xAI; purpose `transcri`: OpenAI.)
- **Rotación de las claves OpenAI/xAI** — pendiente (pasaron por
  el chat; rotarlas en el panel de OpenAI / consola de xAI cuando
  javier pueda). Sin novedad en v85.
- **Rotación de la secret key de Clerk** — pendiente (clerk.txt
  283 líneas, md5 `fcf3fe6be55bb82100fcb1a3fa62f253`, sin rotación
  en v85; re-verificado en v85). Con la rotación, re-verificar la
  Backend API en v86.
- **Revocación del token de Puter** — pendiente (pasó por el
  chat; revocarlo/regenerarlo en el dashboard de Puter cuando
  javier pueda).
- **Frontend API de Kortex** — queda para v86, cuando javier
  decida.

### Decisiones de javier

- **G-23** — decisión de javier pendiente: ¿exige el clon JWT en
  modo dev? Sin decisión, no cambia el comportamiento.
- **AutoBlur** — G-01–G-05: requiere Pro de pago + horas de blur
  compradas (decisión y gasto de javier). AutoBlur sigue 0 en 3
  capturas. Los endpoints B265–B269/C07 son 404 NestJS en vivo;
  el clon los devuelve igual.
- **G-19** — cuerpo Pro de `/v1/access/status` (el cliente de
  javier tiene trial, sin tarjeta; el cuerpo Pro no se puede
  observar).
- **G-15–G-18/G-20** — tráfico autenticado (login real con Clerk
  de javier; Discord/Twitch/Kick con tokens reales; plantillas
  Pro).

### Sesión

- `device_id` **SE MANTIENE en v85 en `f51f922c…` 15ª/16ª pasada**
  (sin reinicio nuevo de la VM en v85; `/etc/machine-id` mtime 14:13:14, valor `b31d1327…`; uptime 211 min a las 17:44:56 UTC). En v86:
  ¿se mantiene 17ª/18ª pasada? La 2ª absoluta (b) **se mantiene en banda** en v85b (+28,638 s, a 3,298 s del borde inferior).
- **Gap (a) 17,374 s POR DEBAJO de 17,5 s por 0,126 s (2ª vez tras v82b)** —
  clasificación v19 REABIERTA y re-examinada en v85 (§3.3,
  `informe-sesion-v85.md` §3.3): el gap se estrecha porque la 1ª llegó tarde (+10,515 s, nuevo máximo de la serie), no porque el clon respondiera antes — sin parche; el mínimo de
  la serie sigue 17,302 s (v82b). Se vigila en v86: si el gap (a) se mantiene por debajo de 17,5 s, re-examinar con el
  método de v19 §3.6, como en v82b.
- B73, B91, B48, B146, B57, B104, B196, B47/B48: sin evidencia
  nueva en v85. Callbacks OAuth sin novedad en v85.
- Twitch/Discord/Kick: sin novedad en v85 (sin tokens en el
  entorno).
- B264 WS: protocolo sin verificar (no es HTTP; el replay lo
  marca NO_COMPARABLE).
- Deriva U01: preexistente (inferido en `endpoints.json`,
  observado en `endpoints-estado.json`) — documentada, sin tocar
  sin evidencia.
- Docker: bloqueado en esta VM (documentado, no reintentado sin
  cambio de entorno).

### Feed + Clerk

- K07 solo cambia id efímero + timestamps (normalizado
  byte-idéntico, sha `7838f44486fed793`); `X-Clerk-Cell` AUSENTE
  en v85 (0/6 — parpadeo de una ventana en v84). JWKS: 70ª ventana sin rotación en v85 (cuerpo
  `5d8dd15b`); se vigila la 71ª ventana en v86.

## 12. Incidencias

- Parche v85 aplicado **limpio al primer intento**; la ancla del
  historial se verificó antes de escribir el parche (línea 610 de
  `server.py` con `silencio ≥189 s 60a vez consecutiva`, única,
  termina en `sin cambio):` — lección v67/v84 aplicada; en v83 el
  primer intento falló porque la ancla llegó con el texto v82 MAL).
  **Lección v85:** la ancla del historial es el final de la
  ÚLTIMA entrada (la v84, que termina en `...sin cambio):`) —
  verificar el texto REAL de la línea antes de escribir el parche
  (lección v67); backups `.v84` verificados (md5 idénticos al
  pre-parche).
- **Sin novedad de montaje en v85:** `sesion-v85` se montó directa
  desde `sesion-v84`, sin intento abortado ni reinicio de la VM;
  las cifras de v85 son todas medidas en mi ejecución. (El
  `diff` de `find` del montaje necesita el `sed` correcto
  `v84→v85` + `V84→V85`: un `s/v84/V85/g` genera nombres
  `V85` espurios y un diff falso — en v85 no se hizo diff de `find` del montaje; el montaje fue directo.)
- 2ª absoluta (a) **+27,172 s EN BANDA** (a 1,832 s del borde
  inferior). Solo observación (decisión v24; gap (a) 17,374 s).
- 2ª absoluta (b) **+28,638 s EN BANDA** (a 3,298 s del borde
  inferior — y **se mantiene en banda** tras volver en v79b). Solo observación (decisión v24; gap (b) 18,123 s — ver §3.1).
- **Gap (a) 17,374 s POR DEBAJO de 17,5 s por 0,126 s (2ª vez en la serie tras v82b).** Trigger de
  v19 §3.6 CUMPLIDO en (a): la clasificación v19 **se REABRE
  en v85 y se re-examina en §3.3** (método de v19 §3.6, como en v82b): el gap se estrecha porque la 1ª llegó tarde — 1ª consulta (a) +9,798 s y (b) +10,515 s, nuevo máximo de la serie (antes 9,110 s); la 2ª llegó en banda — timing de foco del cliente bajo Xvfb, no del clon; sin parche. El mínimo de la serie sigue 17,302 s (v82b). La 2ª absoluta
  (b) sigue DENTRO de la banda de observación 25,34–30,00 s
  (decisión v24).
- Latencias en rango, sin outlier: (a) ui-updates 591,4 ms /
  access/status 201,0 ms; (b) ui-updates 230,8 ms / access/status
  191,9 ms. El máximo de la serie sigue 753,8 ms de v82b.
- `device_id` **SE MANTIENE en `f51f922c…` 15ª/16ª pasada en v85**:
  sin reinicio nuevo de la VM en v85 (VM sin reiniciar desde
  ~14:12:58 UTC, `/etc/machine-id` mtime 14:13:14, mismo valor
  `b31d1327…`; uptime 211 min a las 17:44:56 UTC). La función
  exacta de derivación sigue sin verificar. G-13 sigue abierto
  (causa verificada por 5ª vez en v78, estabilidad en curso con el
  mismo valor).
- Sondas (b) en **UNA sola ejecución** (lección v66): `python3
  probes-v85b.py` sin redirigir — 13/13, shas idénticos a v84b;
  diff normalizado 0 salvo las etiquetas v84b→v85b (los contadores
  RL coinciden, `remaining` 599, `reset` 60 — bucket fresco).
  El log del clon (b) tiene 28 líneas (2 [key] + 1 arranque + 1 sonda manual `GET /health` previa, 17:40:46.918,
  mía) y la DB tiene 2 filas `sesion_acceso` (no 3).
- Puter realtime: **no re-probado en v85** — el veredicto de v66
  sigue vigente (sin cambio de plan de pago, no hay nada nuevo
  que medir).
- Log del clon (a) con 19 líneas (igual que v84a): una sola sonda
  manual `GET /health` previa (17:36:12.974) + 12 sondas + 5
  sesión + 1 arranque. La (b) 28 líneas (2 [key] + 1 arranque + 1 sonda
  manual `GET /health` 17:40:46.918 + 13 sondas + 5 sesión + 6 AutoBlur post-sesión).
- Clon 18097 arrancado con `&` y redirección directa a fichero
  (`> feed-clerk-v85/logs/logs-compara-v85.log 2>&1`, PID 35527
  del proceso `python3`, parado después por PID exacto; puerto
  libre). Sin `| tee | head` (lección v49 aplicada).
- Texto heredado **CORREGIDO en v85**: la cabecera de
  `run-sesion-v85.sh` / `run-sesion-v85b.sh` y de
  `probes-autoblur-v85b.py` ya dice "(clon v84, …)" — el sed
  adicional `s/clon v83/clon v84/g` se aplicó a los 8 scripts de
  sesión al derivarlos (lección v62/v64 aplicada). El clon real de
  v85 es v84 (`server.py` md5 `2a45a5d150c7fb71ab11618964e6947f`
  verificado al arrancar cada pasada y al final).
- V mayúscula bien desde el montaje: el sed de sesión se aplicó
  en dos pasadas (V84→V85 y v84→v85), así que los directorios
  `logs/V85-passthrough/` y `logs/V85b-passthrough/` nacieron con
  el nombre correcto (lección v46 aplicada, sin renombre manual).
- Comparación clon 18097: el clon se arrancó con `&` en
  `muse.exec`; el proceso `python3` quedó vivo (PID 35527,
  verificado con `ss -ltnp`) y se paró después por PID exacto;
  puerto 18097 libre verificado. La DB del clon de comparación va
  en el workspace (`feed-clerk-v85/logs/compara-v85.db`), nunca
  en /tmp (lección v73: el arranque erróneo con `--db
  /tmp/nonexistent` en v73; /tmp verificado limpio en v85).
- Multiset Electron sin ordenar muestra reordenación de líneas
  (orden asíncrono de Chromium entre ejecuciones); la comparación
  canónica es ordenada (`normaliza-electron.py` + `LC_ALL=C sort`):
  0 diff (a) vs (b) y vs v84 salvo las 4 líneas de ruta.
- Replay v85: 50 filas difieren solo en `sha_clon` vs v84 (49
  en dev + H01 en strict, sha DISTINTO `467187cb…` vs `af33a74d…` en v84; 1 strict sha-only).
  0 cambios de clase.
- K01 LM nueva generación 06:34:01 GMT Dec 7 MIA HIT con Age 107839
  (v84: 11:48:28 GMT Dec 6 ATL HIT con Age 105281) con el mismo
  cuerpo sha `5d8dd15b` (el fichero de cabeceras pasa a 34
  líneas); K02 NUEVA generación 17:45:50 GMT IAD EXPIRED sin `Age`
  (v84: 16:32:09 GMT IAD HIT con `Age: 1862`) (el fichero de
  cabeceras pasa a 34 líneas; el cuerpo redactado tiene diff 0
  contra v84). Sin rotación JWKS (70ª ventana). K03: cabeceras en
  la forma de 24 líneas CON `Expires:` en v85 — `Cache-Control:
  public, max-age=31536000`, sin `s-maxage` ni `immutable`, con
  `Expires: Tue, 07 Dec 2027 17:45:51 GMT`, cuerpo byte-idéntico (sha `905c8681…`) — el fichero
  de cabeceras pasa a 24 líneas (forma oscilante).
- Sondas (b) con `python3`, no con bash: `probes-v85b.py` se
  invocó directamente con `python3` (lección v61 aplicada, sin
  rc=2 de v61) — 13/13 sondas, diff normalizado 0 contra v84b
  (salvo las etiquetas v84b→v85b; los contadores RL coinciden por
  la ejecución única en bucket fresco, §3.13).
- **Sin re-medición en vivo en v85** (sin créditos nuevos; BLOQUE 1
  de ENTRADA-v85.md) — el cableado medido en v76 sigue vigente
  (13:25–13:26 UTC, clon v76 puerto 18098, claves reales): B108 →
  502/429 insufficient_quota; B111 → 502/429; B97 → 502/404
  "Invalid URL (POST /v1/realtime/transcription_sessions)"; B109
  xAI → 502/403 permission-denied; B109 transcri → 502/404 mismo
  "Invalid URL". **Hallazgo:** las rutas realtime REST devuelven
  404 para este equipo (probado directo con curl sin header beta,
  con `realtime=v1` y con `assistants=v2` — siempre 404); las
  rutas son las correctas según la referencia oficial de OpenAI y
  el cliente real no las llama desde `main.js` (0 ocurrencias) —
  el 404 es gating de la cuenta, no una URL equivocada del clon.
  Evidencia en `keys-check-v76/NOTA-cableado-v76.md` (sanitizada;
  la carpeta `keys-check-v76/` no va en el ZIP). La medición
  completa sigue bloqueada por los créditos (OpenAI sin créditos;
  xAI sin créditos ni licencias).
- **Lecciones v85 de deriva (para v86):** el `device_id` SE MANTIENE en v85 (sin reinicio nuevo de la VM en v85; machine-id `b31d1327…` desde 14:13:14 UTC) — el Seguimiento del veredicto, §3.11 y §3.12 llevan el mantenimiento explícito en `deriva-informe-v85.py` (no desplazar "15ª/16ª pasada" a "17ª/18ª" sin el cambio de valor); el log del clon (b) tiene 28 líneas CON sonda manual `GET /health` previa (17:40:46.918, mía — no asumir 27) y el desglose es 2 [key] + 1 arranque + 1 sonda manual + 13 sondas + 5 sesión + 6 AutoBlur; K01 HIT con `Age: 107839` pasa el fichero de cabeceras a 34 líneas (no asumir 35); K02 EXPIRED sin `Age` pasa el fichero de cabeceras a 34 líneas (no asumir 36); K03 en la forma de 24 líneas CON `Expires:` (no asumir 23); la (b) SE MANTIENE EN BANDA en v85b (a 3,298 s del borde inferior) tras volver en v79b — el veredicto Gap y §3.4 llevan el texto explícito; **el gap (a) 17,374 s cae POR DEBAJO de 17,5 s por 0,126 s — 2ª vez en la serie tras v82b; la clasificación v19 se REABRE en v85 y se re-examina en §3.3 de la sesión (no escribir "NO se reabre")**; la 1ª consulta (a) +9,798 s y (b) +10,515 s — nuevo máximo de la serie (antes 9,110 s), sin efecto; las latencias están en rango, sin outlier (el máximo de la serie sigue 753,8 ms de v82b); el multiset (a)/(b) vs v84 difiere en 4 líneas de ruta (no 2); las filas G-13 de §2.1/§2.2 se arreglan con reps de FILA COMPLETA; las cabeceras §2a/§2b del informe de sesión de v84 llevaban las horas y PID reales de v84 (la lección v84 se aplicó — no se repitió el defecto de v75); **corrección v84 (se mantiene en v85):** la entrada v69b de §3.4 del informe de sesión decía "segundo valor (b) más ajustado" — es TERCERO tras v55b +25,360 s y v82b +25,400 s (en informe-v84.md §3.1 ya estaba bien); el `bump()` del generador AST solo maneja v84→v85 y v83→v84 (no v82): produce artefactos `v82→v84` donde debe decir `v83→v84` (cabecera de versión de sondas, §1a diff), la lista de §3.1 pierde v83 (re-insertar `v83`) y el mínimo de 1ª consulta queda atribuido `de v84b` cuando es `de v83b`; "lección v66", "lección v67", "lección v68", "lección v69", "lección v70", "lección v71", "lección v72", "lección v73", "lección v74", "lección v75", "lección v76", "lección v77", "lección v78", "lección v79", "lección v80", "lección v81" y "lección v84" deben protegerse del desplazamiento (siguen siendo v66/v67/v68/v69/v70/v71/v72/v73/v74/v75/v76/v77/v78/v79/v80/v81/v84).
- **CORRECCIONES v85:** la entrada v69b de §3.4 del informe de
  sesión de v84 decía "segundo valor (b) más ajustado de la serie"
  — es TERCERO tras v55b +25,360 s y v82b +25,400 s (en
  informe-v84.md §3.1 ya estaba bien: "tercer valor (b) más
  ajustado"); en v85 queda corregida. **Corrección v85 (norm-v84):** los ficheros `logs/norm-v84a.txt` y `logs/norm-v84b.txt` se crearon retroactivamente en `sesion-v84/logs/` — v84 §5 afirmaba que existían pero no existían; se disclose en informe-v85 §12. Las cabeceras §3.1 y §4 del
  informe v84 ya llevaban los valores reales de v84 (verificado:
  §3.1 "+27,775/+26,559", §4 "sexagésima octava ventana (69ª
  ventana)"); lo único que se actualiza por rango es
  "v42–v83"→"v42–v84" (§7/§8). "lección v66"–"lección v84" deben
  protegerse del desplazamiento (siguen siendo
  v66/v67/v68/v69/v70/v71/v72/v73/v74/v75/v76/v77/v78/v79/v80/v81/v84).
- Docker: bloqueado en esta VM (documentado, no reintentado sin
  cambio de entorno).

## 13. Integridad de v1–v84 (re-verificada en v85)

Re-verificación 2026-12-07 ~17:59 UTC, con `zipfile.testzip()` en
memoria sobre los 84 ZIPs (v1–v41 sufijo 20261206, v42–v84 sufijo
20261207): **84/84 OK, 0 corruptos**. Captura total intacta:
`dexter-captura-total-20261206.zip`, 5.708.831 B, md5
`40be5a21ea2320a7385cd65d7e3f3154`, testzip OK, 1.505 archivos.
v84 intacto: `dexter-clon-backend-v84-20261207.zip`, 7.667.230 B,
md5 `4ba11d9188f8ba1d80610b6293afaa73`. v81 intacto: `dexter-clon-backend-v81-20261207.zip`, 7.342.567 B,
md5 `cd903a93a09587ffeb5ca38f94a756b4`. v80 intacto:
`dexter-clon-backend-v80-20261207.zip`, 7.239.652 B,
md5 `19bbf9ac0d82c6e979701876ae76fb62`. v79 intacto:
`dexter-clon-backend-v79-20261207.zip`, 7.136.278 B,
md5 `8ad17f839bb81522b4d2806264b7446f`. v78 intacto:
`dexter-clon-backend-v78-20261207.zip`, 7.033.478 B,
md5 `52176b3e07a3d53a3cb0f6075e83e577`. v77 intacto:
`dexter-clon-backend-v77-20261207.zip`, 6.930.110 B,
md5 `a4386036a5ea369c6d814879c1a595ba`. v76 intacto:
`dexter-clon-backend-v76-20261207.zip`, 6.828.086 B,
md5 `b72b7f7dbd7abbac091f07b1036f5107`. v75 intacto:
`dexter-clon-backend-v75-20261207.zip`, 6.719.022 B, md5
`f0a38b4ce9071a2d46ded8b974c38479`. Capturas Pro en disco (md5
re-verificados en v85, sin cambios desde v38):
`dexter-captura-pro.mitm` `daf34215…`, `mi-uso-trafico.mitm`
`a51ee93f…`, `dexter-directo.mitm` `5e318030…`.

## 14. Empaquetado

ZIP `~/workspace/your_files/dexter-clon-backend-v85-20261207.zip`,
generado por `tools/package-v85.py` (derivado de
`tools/package-v84.py` con `tools/deriva-package-v85.py`).
Contiene server.py v85 (md5 `6c65397b25fc61f5ab90d41b80e1aaee`,
sha256
`41ea781603c0984165f9ef74d2392cf75730adfda88e680927040b7fa7561736`,
3.009 líneas), tests/ (RESULTADOS.md, 131/131 PASS), informe-v85.md
(este informe, completo, sin placeholders), INDICE.md,
MD5SUMS.txt, endpoints.json (308), endpoints-estado.json, los 7
docs nuevos de v85 (silencio-189-v85, k07-efimero-v85,
informe-sesion-v85, informe-feed-clerk-v85,
resultados-replay-v85.json, aplicar-parche-v85.py,
ENTRADA-v85.md) + `keys-check-v76/NOTA-cableado-v76.md` (vigente,
del cableado medido en v76)
+ `docs-servicios/INFORME-servicios.md` y `.env.example`
(sanitizados) + `docs-servicios/integracion-kortex-v41.md` y
`verificacion-clerk-v41.md`, `verificacion-tts-inworld-v42.md`,
`ENTRADA-v84.md` y **ENTRADA-v86.md DENTRO del ZIP** (lección v40:
en v40 la siguiente ENTRADA faltaba), y la herramienta de parche
v85. Verificación: `unzip -t` limpio (sin errores),
`zipfile.testzip()` OK en memoria, informe dentro del ZIP
completo (sin placeholders — verificado por lectura directa del
contenido del ZIP, byte-idéntico al de disco) y ENTRADA-v85.md
presente dentro del ZIP. No incluye los 364 archivos OTA (52 MB),
los modelos ONNX, la copia parcheada del cliente (62 MB), la BD,
`.env.clerk`, `.env.puter`, `.env.openai`, `.env.xai`,
`verifica-clerk-v41.py`,
`prueba-tts-inworld-v42.py`, `prueba-tts-inworld-v43.py`,
`prueba-tts-v42-respuesta.bin`, `prueba-tts-v42.mp3` ni los 6
ficheros en bruto de `docs-servicios/zip/` (credenciales de
javier, nunca en un ZIP): se referencian por ruta (ver README.md).

Nota de autorreferencia: el tamaño y el md5 del propio ZIP **no**
se escriben en este informe, porque el informe va dentro del ZIP
y su contenido determinaría su propio hash. El tamaño y el md5 del
ZIP entregado van en el informe de entrega del coordinador (fuera
del ZIP) y se verifican con `md5sum` sobre el fichero entregado;
el md5 de cada fichero contenido va en MD5SUMS.txt dentro del
ZIP.
