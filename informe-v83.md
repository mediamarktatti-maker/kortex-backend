# Informe v83 — clon Dexter backend

## Resumen

v83 es una versión de **verificación, sin cambio de comportamiento**
(orden de javier 2026-12-06 10:22 CET, BLOQUE 1 de ENTRADA-v83.md):
**§ GAPS A CERO delta v83: cerrados 0, nuevos 0, quedan 18 de 25**.
Router **308/308**, tests **131/131 PASS** (sin test nuevo en v83).
**Sin créditos nuevos de OpenAI/xAI** — no se re-miden los
endpoints de pago en v83 (el 429 fue de facturación, no de
rate-limit: no es un stop, pero no gastar llamadas de pago sin
necesidad); el cableado realtime hecho y medido en vivo en v76
sigue vigente (B108/B111 → 502/429 `insufficient_quota`; B97/B109-transcri
→ 502/404 "Invalid URL (POST /v1/realtime/transcription_sessions)";
B109-xAI → 502/403 `permission-denied`); el WS beta de
Puter **no se re-probó** (NO APTO por plan de pago, medido en v66
— sin cambio de plan no hay nada nuevo que medir). Sesión 3.5.4
vs clon v82, DUR=195: **sin regresión de comportamiento, silencio
≥189 s en ambas pasadas (59ª vez consecutiva)**; gaps 17,964/19,056 s.
**Novedad de v83: ambos gaps POR ENCIMA de 17,5 s** — sin trigger
de v19 §3.6 en ninguna pasada, así que **la clasificación v19 NO se
reabre en v83** (el mínimo de la serie sigue 17,302 s, v82b); la
1ª consulta (b), +6,764 s, cae por debajo del rango habitual de la
serie (7,339–9,110 s) — nuevo mínimo de 1ª consulta, jitter puro
de arranque, sin efecto. El `device_id`/`install_id` **SE MANTIENE
en v83 en `f51f922c…` 11ª/12ª pasada** (**sin reinicio nuevo de la
VM** en v83; `/etc/machine-id` con mtime 14:13:14, valor
`b31d1327…` — el mismo reinicio de v78; la derivación exacta sigue
sin verificar). La 2ª consulta absoluta (a) **+26,351 s, en banda**
(a 1,011 s del borde inferior) y la (b) **+25,820 s, EN BANDA**
(a 0,480 s del borde inferior — y se mantiene en banda tras volver
en v79b; solo observación, decisión v24). Las sondas (b) se
ejecutaron **una sola vez** (lección v66 aplicada: sin redirigir;
RL `remaining` 599, `reset` 60, bucket fresco). Latencias en
rango, sin outlier ((a) ui-updates 235,0 ms / access/status
140,1 ms; (b) 239,4 ms / 138,3 ms — el máximo de la serie sigue
753,8 ms de v82b).
Feed + Clerk, 67ª ventana: **sin cambios reales de cuerpo**
(3.5.4; JWKS 68ª ventana sin rotación), pero **`X-Clerk-Cell`
sigue AUSENTE** (46ª ventana consecutiva); K01 LM nueva generación
16:25:11 GMT Dec 6 (PoP DEN, HIT, Age 96454 — 34 líneas), K02
misma generación 16:01:26 GMT (PoP SJC, HIT, con Age 1996 — 35
líneas, cuerpo redactado con diff 0 contra v82).
`/health` en vivo sigue `fc04fdd` (16:38:32 UTC, uptime 113.763 s,
72 B).
**La medición completa del realtime sigue bloqueada por los créditos.**
El replay strict se mantiene en **273/5/18** (las 5 divergencias
restantes son todas confirmadas/correctas, 0 gaps reales; 0 cambios
de clase vs v82; 50 filas difieren solo en `sha_clon` — 49 en dev
+ H01 en strict, sha DISTINTO `af33a74d…` vs `467187cb…` en v82).
**Texto heredado "(clon v81, …)" de los scripts de sesión CORREGIDO
a "(clon v82, …)"** (lección v62/v64). **Sin novedad de montaje en
v83:** `sesion-v83` se montó directa desde `sesion-v82`, sin intento
abortado ni reinicio de la VM. **Corrección v83 (lección
v83):** las cabeceras §2a/§2b del informe de sesión de v82
llevaban las horas y PID reales de v82 (la lección v82 se aplicó);
en v83 llevan las horas y PID reales
(16:26:01–16:29:34, PID 23617; 16:30:13–16:33:46, PID 24303).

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

**Actualizaciones de javier durante v83:** ninguna (sin claves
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

Sin créditos nuevos en v83: javier no añadió créditos en OpenAI
(billing) ni compró créditos/licencias xAI para ese equipo antes de
empaquetar v83, así que **no se re-miden los endpoints de pago**
(BLOQUE 1 de ENTRADA-v83.md: el 429 fue de facturación, no de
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
v83:** test_78 (OpenAI 429 → 502 `upstream_error`) y test_79 (xAI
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

**Puter no se re-probó en v83:** el veredicto de v66 (WS beta con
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
Queda para v84, cuando llegue la evidencia.

## 2. GAPS A CERO — delta v83 (sección permanente desde v42)

Medido 2026-12-07 ~16:41 UTC sobre el estado v83
(`endpoints.json` md5 `61fee774…`, `endpoints-estado.json` md5
`1c19b126…`, `replay-v11/resultados-replay-v83.json`, 592 filas,
`server.py` sha256 `26359679…`). Delta en v83: **cerrados 0**;
**nuevos 0**. Quedan **18 gaps itemizados abiertos** de 25.
Sin créditos nuevos, el realtime sigue bloqueado por
los créditos (B97/B109: 404/403 del upstream, medido en v76); la sesión, el feed
y el replay confirman que nada regresó. **Novedad de v83 (no es un
gap del clon):** ambos gaps de sesión quedan por encima de 17,5 s
(17,964/19,056 s) — sin trigger de v19, la clasificación NO se
reabre; la 1ª consulta (b) cae a +6,764 s, nuevo mínimo de 1ª
consulta (jitter de arranque, sin efecto) — ver §3.

### 2.1 Resumen medido

| Categoría | Medida v83 | Fuente |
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
| Gaps cerrados en v83 | **0** | §2.6 |
| Endpoints observados sin implementar (backend) | **0** | §2.2 |
| `device_id` sin verificar (derivación exacta) | **1** (G-13, **SE MANTIENE en v83 en `f51f922c…` 11ª/12ª pasada** — sin reinicio nuevo de la VM en v83; derivación exacta pendiente) | §2.2 |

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
| G-13 | `device_id`/`install_id` `f51f922c…` | **SE MANTIENE en v83 en `f51f922c…` 11ª/12ª pasada** (9ª/10ª pasada en v82; antes `e4c16dfd…` 15ª/16ª pasada en v77; antes `e4c16dfd…` 13ª/14ª pasada en v76; antes `e4c16dfd…` 11ª/12ª pasada en v75; antes `e4c16dfd…` 9ª/10ª pasada en v74; antes `e4c16dfd…` 7ª/8ª pasada en v73; antes `5154008e…` en v65b–v69b, 9 pasadas; antes `b95bed3a…` en v61–v65a, 9 pasadas; antes `5ed50dbd…` en v55–v60, 12 pasadas; antes `987207e7…` en v39–v54, 32 pasadas; causa del cambio verificada por 5ª vez en v78: reinicio VM ~14:12:58 UTC → `/etc/machine-id` regenerado, nuevo valor `b31d1327…`; sin reinicio nuevo en v83, `uptime` 141 min a las 16:33:58 UTC); **función exacta de derivación NO VERIFICADA** (sha256/md5/sha1 y uuid5 del machine-id no reproducen el valor; `main.js` no contiene la generación) | Derivación exacta (renderer del cliente) o tráfico que la discrimine |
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

**5 DIVERGENTE en strict** (de 296 filas; `resultados-replay-v83.json`).
Las 5 son **confirmadas/correctas — 0 gaps reales** (idénticas a v82):

| Fila | Real | Clon | Veredicto |
|---|---|---|---|
| H01 `GET /health` | 200, 72 B, release `8effdc3` | 200, 72 B, release `fc04fdd` | **Confirmada/correcta: referencia del replay desactualizada** (el sondeo es anterior al redespliegue; el vivo actual es `fc04fdd`, verificado en v83) — no es gap del clon |
| H05 `GET /widgets/health` | 200, 81 B | 401, 38 B | **Confirmada/correcta: otro host** (`dexter.up.railway.app`, hoy dado de baja); en el host backend el 401 es correcto |
| H06 `GET /widgets/health` | 200, 81 B | 401, 38 B | **Confirmada/correcta: otro host** (`widgets.up.railway.app`, hoy dado de baja) |
| T04 `GET /cdn-cgi/trace` | 200, 266 B | 401, 38 B | **Confirmada/correcta: fuera del backend** (endpoint de diagnóstico Cloudflare, no del backend Dexter) |
| U01a `GET /updater/latest.yml` | 200, 357 B, sha `b02433fc…` | 200, 357 B, sha `dcee3111…` | **Confirmada/correcta: referencia desactualizada** (el vivo actual es `dcee3111…`, byte-idéntico al clon — feed v83) |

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

**0 cambios de clase vs v82** (590 claves comparadas una por una,
por índice (id, modo); 592 filas con B264 duplicado por modo).
50 filas difieren solo en `sha_clon` con mismo status y mismos
bytes (contenido dinámico: timestamps/UUIDs generados en cada ejecución; 49 en modo dev + H01 en strict;
**H01 en strict tiene sha DISTINTO** (`af33a74d…` en v83 vs
`467187cb…` en v82 — la petición H01 strict del replay cayó en distinto segundo
de `uptime_s`);
**1 strict sha-only (H01, DIVERGENTE por release, no entre las filas EXACTO**). En
v81→v82 habían sido 50 filas (49 en dev + H01 en strict, sha DISTINTO
`467187cb…` vs `af33a74d…` en v81);
la lista de ids es la de v82 (49 en dev: B02, B03, B107, B109, B113, B114, B115, B116, B120, B125,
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

### 2.6 Cerrados en v83 (0)

Ningún gap se cierra en v83. Sin créditos nuevos, el realtime sigue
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

## 3. Bloque 2 — sesión packed 3.5.4 vs clon v82 (dos pasadas, DUR=195)

Setup: `cliente-local/sesion-v83/` copiado de sesion-v82 con
`rsync -a --no-owner --no-group` (excl. `logs/`, `*.db` e
`informe-sesion-v82.md`). Scripts renombrados con `sed`
en dos pasadas (`V82→V83` y `v82→v83`), así que los directorios
`logs/V83-passthrough/` y `logs/V83b-passthrough/` nacieron con el
nombre correcto (lección v46 aplicada, sin renombre manual). El
texto heredado "(clon v81, …)" se CORRIGIÓ a "(clon v82, …)" con el
sed adicional `s/clon v81/clon v82/g` aplicado a los 8 scripts de
sesión (lección v62/v64 aplicada; el segundo sed "Clon v81 propio"
→ "Clon v82 propio" es aparte porque el primero es case-sensitive).
Sin intento abortado en v83 (montaje directo, sin `restart drain`
ni reinicio de la VM).
`logs/` se creó en el montaje ANTES de arrancar el clon (lección v43). `app-update.yml` se cambió a
`http://127.0.0.1:18087/prod` antes de la pasada (a) y se restauró
a `.../updater` después de la pasada (b); `diff` limpio contra
`app-update.yml.v83-backup` y la copia usada en /prod guardada
como `app-update.yml.v83-prod-used`. `sesion-v82/` quedó intacto
(solo se regeneraron sus multisets desde sus `electron.log`).
Asar md5 `a33e5397c9acb2d3104e779c8694d2d7` y binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a` (idénticos a v82).
**Corrección v83 (lección v83):** las cabeceras §2a/§2b del
informe de sesión de v82 llevaban las horas y PID reales de v82
(la lección v82 se aplicó) — en v83 llevan las horas y PID reales
(ver
`cliente-local/sesion-v83/informe-sesion-v83.md` §0.3).

**Pasada (a) 16:26:01–16:29:34 UTC** (clon v82 PID 23617, sin
clave): `proxy_start` 16:26:01.616. 1er manifiesto +8,387 s
(16:26:10.003), 2º +26,351 s (16:26:27.967), gap 17,964 s.
Silencio **[203,469, 204,469] s** (fin.txt 16:29:34 − último POST
16:26:10.531); última línea Chromium 16:29:30.820 (+200,289 s
tras el último POST). `device_id`/`install_id` **SE MANTIENE en
`f51f922c…`, 11ª pasada**. Sondas (a) 12/12 (16:25:58.606–16:25:58.922)
con los valores de v82 (diff normalizado 0 salvo los timestamps).
Latencias por el proxy: ui-updates 235,0 ms, access/status 140,1 ms. Log del clon
(a): 19 líneas (igual que v82a: 1 arranque + 1 sonda manual GET
/health 16:25:47.289 + 12 sondas + 5 sesión). DB:
`sesion_acceso` 2 filas, `evento_telemetria` 1,
`eventos_telemetria` 0 (deliberado v43, G-12).

**Pasada (b) 16:30:13–16:33:46 UTC** (clon v82 PID 24303, CON
clave fallback real, sha256[:8] `933ad702`, longitud 14, valor
nunca mostrado): `proxy_start` 16:30:13.284. 1er manifiesto
+6,764 s (16:30:20.048), 2º +25,820 s (16:30:39.104), gap
19,056 s. Silencio **[205,160, 206,160] s**; última línea
Chromium 16:33:42.783 (+201,943 s). `device_id` **`f51f922c…`
12ª pasada**. Sondas (b) 13/13 con los shas de v82b
(diff normalizado 0 salvo las etiquetas v82b→v83b — los contadores
RL coinciden, `remaining` 599, `reset` 60, bucket fresco por ejecución única, §3.13). Latencias
por el proxy: ui-updates 239,4 ms, access/status 138,3 ms. Log
del clon (b): 28 líneas (2 [key] + 1 arranque + 1 sonda manual GET
/health 16:30:07.232, mía, antes de las sondas + 13 sondas + 5
sesión + 6 AutoBlur post-sesión — igual que en v82b). DB: 2/1/0 (como en (a)).

**Ambas pasadas:** manifiesto OTA ×2 (65.621 B, md5
`236079a2…`), ui-updates 200 con `app_version` 3.5.4, channel
"prod", reason `main_mismatch`, 364 ficheros, 52.408.703 bytes;
access/status 200, 48 B exactos; `electron.log` 94 líneas (92 no
vacías), `proxy.ndjson` 7 eventos; 26 líneas ERROR, 0 sentry,
`music warmup skipped` 1; AutoBlur en frío 0 intentos. `state.json`
final: `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`.
Multiset Electron (a) vs (b): **0 diff** (normaliza-electron.py +
`LC_ALL=C sort`); vs v82a idéntico salvo 4 líneas de ruta y vs
v82b salvo 4 líneas de ruta (sesion-v82→sesion-v83). El manifiesto va fuera del proxy
(0 manifiestos en `proxy.ndjson`, conocido desde v34); los
tiempos de manifiesto salen del log del clon. **Silencio ≥189 s
establecido en ambas pasadas — 59ª vez consecutiva.** Ambos gaps
por encima de 17,5 s: **sin trigger de v19 en v83** (el mínimo de
la serie sigue 17,302 s, v82b). La 2ª absoluta (b) sigue en banda; clasificación v19
NO reabierta (ver §3.1). Probes post-sesión
AutoBlur 6/6 (16:33:48.638–48.646, shas idénticos a v20–v82:
B265 `49f86dea`, B266 `99284e92`, B267 `939e19a6`, B268
`49cc7f60`, B269 `00c4992f`, C07 `5f82b1bb`). Ambos clones parados
por PID exacto; puertos 18084/18087 libres; `server.py` md5
intacto al final de las sesiones (`eaf47449…`, pre-parche).
Uptime 141 min a las 16:33:58 UTC.

### 3.1 2ª absoluta — (a) +26,351 s en banda; (b) +25,820 s EN BANDA (se mantiene tras v79b); gaps por encima de 17,5 s — clasificación v19 NO se reabre

- **(a) +26,351 s: EN BANDA 25,34–30,00 s** (a 1,011 s del borde
  inferior). Solo observación (decisión v24: el gap es el único
  criterio; gap (a) 17,964 s).
- **(b) +25,820 s: EN BANDA 25,34–30,00 s** (a 0,480 s del borde
  inferior — **se mantiene en banda** tras volver en v79b). Solo observación (decisión v24; gap (b) 19,056 s).
- **Gaps (a) 17,964 s / (b) 19,056 s: ambos POR ENCIMA de 17,5 s.**
  El trigger de v19 §3.6 (gap < 17,5 s con la 2ª absoluta fuera de
  25,5–26,7 s) NO se cumple en ninguna pasada: la clasificación v19
  **NO se reabre en v83**. El mínimo de la serie sigue 17,302 s
  (v82b). La 1ª consulta (b), +6,764 s, cae por debajo del rango
  habitual de la serie (7,339–9,110 s) — nuevo mínimo de 1ª
  consulta, jitter puro de arranque, sin efecto (la 2ª es la
  observación; ver `informe-sesion-v83.md` §3.3). Las latencias
  están en rango, sin outlier: (a) ui-updates 235,0 ms /
  access/status 140,1 ms; (b) ui-updates 239,4 ms / access/status
  138,3 ms (el máximo de la serie sigue 753,8 ms de v82b).
- Precedentes (b): v82b +25,400 s (EN BANDA, a 0,060 s del borde inferior —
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

**SE MANTIENE 11ª/12ª pasada en v83** — (9ª/10ª pasada en v82; antes
1ª/2ª pasada en v78; antes `e4c16dfd…` 15ª/16ª pasada en v77;
antes `e4c16dfd…` 13ª/14ª pasada en v76; antes `e4c16dfd…`
11ª/12ª pasada en v75; antes `e4c16dfd…` 9ª/10ª pasada en v74;
antes `e4c16dfd…` 7ª/8ª pasada en v73; antes `5154008e…` en v65b–v69b, 9 pasadas; antes
`b95bed3a…` en v61–v65a, 9 pasadas; antes `5ed50dbd…` en v55–v60,
12 pasadas; antes `987207e7…` en v39–v54, 32 pasadas). **Sin
reinicio nuevo en v83**: `/etc/machine-id` con mtime 14:13:14,
mismo valor `b31d1327…` (el del reinicio de las ~14:12:58 UTC de
v78); uptime 141 min a las 16:33:58 UTC. La causa del cambio
(reinicio VM ~14:12:58 UTC) queda **VERIFICADA por 5ª vez** (v55,
v61, v65, v70, v78). La función exacta de derivación sigue **NO
VERIFICADA**. Gap G-13: causa identificada y verificada (quinta
vez); derivación exacta pendiente; estabilidad en curso (11ª/12ª
pasada). Se vigila en v84 (¿se mantiene `f51f922c…` 13ª/14ª
pasada?).

### 3.13 Sondas (b) en una sola ejecución (lección v66)

Las sondas (b) se ejecutaron **una sola vez** — con `python3
probes-v83b.py` **sin redirigir** (lección v66 aplicada: el script
escribe él mismo `logs/probes-v83b.txt` vía OUT; redirigir
duplicaría la cabecera, como en v66). 13/13, shas idénticos a
v82b; diff normalizado 0 salvo las etiquetas v82b→v83b (los
contadores RL coinciden — `remaining` 599, `reset` 60, bucket
fresco por ejecución única; en v82 la repetición no existió y
también dio 599/60). El log del clon (b)
suma 28 líneas (2 [key] + 1 arranque + 1 sonda manual `GET /health` previa,
16:30:07.232, mía, antes de las sondas + 13 sondas + 5 sesión + 6
AutoBlur post-sesión) y la DB tiene 2 filas
`sesion_acceso` (no 3). Sin efecto en el veredicto. Detalle en
`informe-sesion-v83.md` §3.13. Lección v66 confirmada: nunca
redirigir la salida de `probes-v83b.py` (ni de sus sucesores).

**Sin incidencia de fecha en v83:** analiza-sesion.py ya fija
`datetime(2026, 12, 7, …)` desde v44 (lección v44 aplicada) y la
sesión v83 corre el mismo día — los silencios salieron correctos
al primer análisis.

Detalle completo en
`cliente-local/sesion-v83/informe-sesion-v83.md` y
`silencio-189-v83.md`.

## 4. Bloque 3 — feed R2 + Clerk, sexagésima séptima ventana: sin cambios reales de cuerpo; `X-Clerk-Cell` sigue ausente (46ª ventana)

Ventana 2026-12-07 16:34:33–16:34:51 UTC. 11/11 sondas ejecutadas
(sin cambios reales de cuerpo — byte-idéntico en 9/9 cuerpos,
cmp contra v82, redactados o no): sigue **3.5.4** (sin 3.5.5);
JWKS sigue sin rotar (68ª ventana, cuerpo `5d8dd15b`).

- **K01 JWKS** 450 B, sha `5d8dd15b` — LM Sun, 06 Dec 2026
  16:25:11 GMT (NUEVA generación que v82: 14:31:04 GMT Dec 6 ORD),
  PoP DEN, HIT, **`Age: 96454`** (34 líneas); cuerpo
  byte-idéntico. **68ª ventana sin rotación.**
- **K02 environment** 9.510 B, sha raw `17a4a508` — LM Mon, 07 Dec
  2026 16:01:26 GMT (MISMA generación que v82: 16:01:26 GMT SJC),
  PoP SJC, **`CF-Cache-Status: HIT`** (era EXPIRED), con `Age: 1996`
  (35 líneas; cuerpo redactado con diff 0
  contra v82).
- **K03 bundle** 5.125.12, 320.433 B, sha `905c8681`, mismo ETag
  `W/"1218d-47c6c05ddc6d9c4e"`, 23 líneas, `Cache-Control: public,
  max-age=31536000, s-maxage=31536000, immutable` (sin `Expires:`,
  forma oscilante, ver §4 de
  `informe-feed-clerk-v83.md`), PoP MIA.
- **K08** `/sign-in` 404, 19 B, sha `b16e1576`, 26 líneas;
  **K09** `/oauth/authorize` 302, 74 B, sha `15591e66`, misma
  `Location`, 25 líneas.
- **K07** `/v1/client` 300 B, raw sha `952f01c2adca…` — solo cambia
  el id efímero (`client_3N9VVApJ8px8cTJNjGUbVjUyhdG` →
  `client_3N9ZXvulepaiAorSH5V3kufunzd`) + timestamps
  (1796659290072 → 1796661286962). Normalizado (id→`client_<ID>`,
  `created_at`/`updated_at`→0, `sort_keys=True`) byte-idéntico
  (sha `7838f44486fed793` — mismo sha normalizado que en v49–v82),
  35 líneas, `CF-Cache-Status: DYNAMIC` (PoP SJC esta ventana).
  Detalle en
  `k07-efimero-v83.md`.
- **`X-Clerk-Cell` sigue AUSENTE en v83** (46ª ventana consecutiva
  sin él — aparece en 0 de los 9 ficheros de cabeceras).
- Redacción: NEL + set-cookie redactados en 6/6 ficheros Clerk
  (líneas 34/35/23/35/26/25: K01 34; K02 35 — HIT con `Age: 1996`;
  K03 23 sin `Expires:` (la forma oscila, ver
  `feed-clerk-v83/informe-feed-clerk-v83.md` §4); solo K07 tiene
  una línea `Authorization:` real redactada (1). **Redacción
  `Authorization:` aplicada por 50ª vez.**
- Comparación vs clon v82 (puerto 18097, PID 25159 del proceso
  `python3`, parado después por PID exacto; puerto libre):
  **16/16 idéntica a la comparación de v82**
  (`clon-comparacion-v83.json` vs `clon-comparacion-v82.json`, 0
  rutas distintas; solo cambia la etiqueta clon v81→v82). Las
  rutas del feed son byte-idénticas al real; las rutas Clerk dan
  el mismo 404 NestJS / 401 que en v82. Sin incidencia de
  ejecución en v83.

Trabajo en `feed-clerk-v83/` (scripts copiados de v82 con `sed`;
etiquetas actualizadas "clon v81"→"clon v82",
"dexter-clon-backend-v81"→"dexter-clon-backend-v82",
"Sexagésima sexta"→"Sexagésima séptima"). Detalle en
`feed-clerk-v83/informe-feed-clerk-v83.md` y `k07-efimero-v83.md`.

## 5. Bloque 4 — verificación en vivo de `/health`: release sigue `fc04fdd`

2026-12-07 16:38:32 UTC: kortex-backend `/health` → 200,
`{"status":"ok","api_version":"v1","uptime_s":113763,"release":"fc04fdd"}`,
72 B.
`/widgets/health` sin clave → 401,
`{"ok":false,"error":"MISSING_API_KEY"}`, 38 B (cuerpo verificado
en v41). **Release sigue `fc04fdd`; sin parche en este punto.**
El clon sirve 72 B por diseño (uptime propio de 6 dígitos); el
real con uptime de 6 dígitos mide también 72 B — ver el comentario
de `health_body()` en server.py. (También verificado al inicio de
v83, 16:24 UTC: uptime 112.912 s, mismo release.)

## 6. Bloque 1 (continuación) — claves de terceros (OpenAI/xAI/Clerk)

### OpenAI / xAI — cableadas en v76 y medidas en vivo (bloqueo por créditos + hallazgo 404); sin novedad en v83

**OpenAI y xAI llegaron durante v75** (OpenAI 12:38:24 UTC, xAI
12:47:12 UTC) y se cablearon en v76 (Bloque 1, ver §1). Medición
en vivo contra el clon v76 el 2026-12-07 13:25–13:26 UTC
(evidencia en `keys-check-v76/NOTA-cableado-v76.md`; los valores
NUNCA se reproducen). **Sin novedad en v83: sin créditos nuevos,
no se re-midió** (BLOQUE 1 de ENTRADA-v82.md):

- **OpenAI: clave VÁLIDA, cuenta SIN CRÉDITOS.** `GET /v1/models`
  → 200, 100 modelos, `gpt-4o-transcribe` presente, 10 modelos
  realtime (medido en v75). `POST /v1/audio/transcriptions`
  (`gpt-4o-transcribe`) → **429** `insufficient_quota` /
  `credit_balance_exhausted` ("You have no credits remaining") —
  y el clon v76 lo propaga como **502** en B108 y B111 (medido en
  vivo en v76, ver §1). B108 (STT real) y B111 (visión real) NO
  llegan a 200 hasta que javier añada créditos en
  platform.openai.com (billing). Sin créditos nuevos en v82, no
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
  novedad en v83: sin créditos nuevos, no se re-midió.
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
en v82** (sin cambio de plan de pago, no hay nada nuevo que
medir — veredicto v66). Queda el aviso: como el token pasó por
el chat, conviene **revocarlo/regenerarlo en el dashboard de
Puter** cuando javier pueda (avisar en el informe, no hacerlo
nosotros).

### Clerk

Rotación de la secret key de Clerk **pendiente**; `clerk.txt`
(283 líneas, md5 `fcf3fe6be55bb82100fcb1a3fa62f253`) sigue sin
cambio en v83 (misma clave, **sin rotación en v83; re-verificado
en v83**). Con la rotación, re-verificar la Backend API en v84.
La clave secreta vive en `~/workspace/dexter-clon/docs-servicios/.env.clerk`
(modo 600, 151 B) — valor NUNCA reproducido.

### Frontend API de Kortex

El override a la app de Kortex (`CLERK_PUBLISHABLE_KEY` /
`CLERK_APP_ID`) queda para v84, cuando javier decida.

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
`/health` en Railway 200, release `fc04fdd` (verificado 16:38:32
UTC, uptime 113.763 s).

## 7. Parches aplicados (coordinador)

Herramienta: `aplicar-parche-v83.py` (derivado de
`aplicar-parche-v82.py`). **Backups `.v82` verificados**
(md5 idénticos al pre-parche: server.py `eaf47449…`,
test_server.py `51554b5b…`, run_tests.py `91fb5894…`, README.md
`c5ce27c8…`). El parche se aplicó **limpio al segundo intento**
(primer intento fallido: la ancla del historial llegó con el
texto v82 MAL — `gaps 17,511/17,302 s, silencio ≥189 s 58a vez
consecutiva` — el texto real lleva `— (b) POR DEBAJO de 17,5 s
por primera vez (nuevo mínimo de la serie; clasificación v19
reabierta y re-examinada: timing del cliente, sin parche),` entre
ambos; ancla corregida a `silencio ≥189 s 58a vez consecutiva`
(única) y aplicado limpio — lección v83, ver §12; la ancla del
historial es el final de la ÚLTIMA entrada (la v82, que termina
en `...sin cambio):`) — lección v67 aplicada).

P1 `server.py` (VERSION v82→v83 + entrada v83 en el comentario de
historial; 3.009 líneas; **versión de verificación, sin cambio de
comportamiento**): sin créditos nuevos, no se re-miden los
endpoints de pago; B97/B109 siguen solo-proveedor y el realtime
Puter NO se cablea (NO APTO por plan de pago, §1). Sin cambio de
comportamiento por defecto (sin claves, los mismos 501; con
claves, el clon propaga el error del upstream como 502 — ver §1).
La entrada v83 del historial registra los gaps 17,964/19,056 s
por encima de 17,5 s (sin trigger de v19, la clasificación NO se
reabre) y la 1ª consulta (b) +6,764 s, nuevo mínimo de 1ª
consulta.

P2: sin cambios en `endpoints.json` / `endpoints-estado.json`
(router 308; locales 285, sin_local 23; inferidos 143,
observados 165 — igual que en v42–v82).

P3 `tests/test_server.py` (**sin test nuevo en v83**; bump de
18 literales de cabecera `dexter-clon-backend-v82→v83` + test_71
VERSION v83 + 18 comentarios "ya dice v82."→v83 — **en el MISMO
paso que el parche**, lección v65): test_78 (de v76) pinna OpenAI sin
créditos 429 → 502 `upstream_error` (mock local); test_79 (de v76) pinna
xAI 403 → 502. test_77 (de v67, matriz B109 sin token Puter)
sigue pinnando: suite principal server — sin claves,
`PUTER_AUTH_TOKEN` False en `/__clon/info` — B97 → 501
`OPENAI_API_KEY`; B109 sin purpose → 501 `XAI_API_KEY`; B109 con
purpose "transcri" → 501 `OPENAI_API_KEY`; el detalle nombra
SOLO la clave del proveedor real, nunca `PUTER_AUTH_TOKEN`.

P4 `tests/run_tests.py` (md5 `c5c9b40a…`, prosa
"endpoints-estado.json v82"→v83).

P5 `README.md` (md5 `ee15457b…`, título v82→v83 + sección v83
con las cifras reales).

## 8. Cambios en v83 (ficheros)

- `server.py`: 3.009 líneas (v82: 3.009 — sin cambio de líneas:
  solo VERSION v82→v83 + entrada v83 en el historial), md5
  `2782b5e94fe639f50ccd767a194d7a42`, sha256
  `2635967925db8bad1aeae1e0415fdadd7f49c926f0eeb7d82ecd794f8a9ad8b3`,
  `VERSION = "dexter-clon-backend-v83"` (línea 84), assert
  `len(ROUTES) == 308` (línea 690).
- `tests/test_server.py`: 3.531 líneas, md5
  `c0adcbea9e3d24f1ca7746fd91186e53`, 79 tests (test_01..test_79;
  sin test nuevo en v83; test_78/test_79 de v76).
- `tests/run_tests.py`: md5
  `c5c9b40a92d443c81f6971d24a3c2bca`, prosa "endpoints-estado.json
  v83".
- `endpoints.json`: md5 `61fee7742ee39bcfd2896fa68baa8139` (308
  endpoints, sin cambio vs v42–v82).
- `endpoints-estado.json`: md5
  `1c19b12602411599d47cf10b63019b2e` (sin cambio vs v42–v82).
- `README.md`: md5 `ee15457bec00ead656fff82205b6566e` (título v83 +
  sección v83).
- `tests/RESULTADOS.md`: md5
  `26c9cf104910e6ca24b0a4e411f2cc00` (131/131 PASS, ejecución del
  2026-12-07 16:40:52 UTC).
- Docs nuevos: `silencio-189-v83.md`, `k07-efimero-v83.md`,
  `cliente-local/sesion-v83/informe-sesion-v83.md`,
  `feed-clerk-v83/informe-feed-clerk-v83.md`,
  `replay-v11/resultados-replay-v83.json`, `aplicar-parche-v83.py`,
  `ENTRADA-v84.md` (+ `keys-check-v76/NOTA-cableado-v76.md`,
  vigente, del cableado medido en v76).
- (`tools/deriva-package-v83.py` y `tools/package-v83.py` quedan
  en disco, fuera del ZIP — como package-v82.py en v82.)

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
post-parche del 2026-12-07 16:40:52 UTC): 79 servidor
+ 28 realtime + 24 STRICT_AUTH. **Sin test nuevo en v83**
(test_78/test_79 de v76 siguen pinnando: test_78 OpenAI sin
créditos 429 → 502 `upstream_error`, mock local; test_79 xAI
403 → 502). test_77, de v67, matriz B109 sin token Puter — ver
§7 P3.

## 10. Replay clon vs sondeo (post-parche)

`replay-v11/replay.py` (arranca/para el clon en 18081 dev y 18082
strict) contra el servidor v83 post-parche:

- **strict: 273 EXACTO / 5 DIVERGENTE / 18 NO_COMPARABLE** (de
  296 filas; server sha256 v83 `26359679…` vs v82 `e41c956c…`).
- **dev: 115 EXACTO / 163 DIVERGENTE / 18 NO_COMPARABLE** (de 296
  filas).
- Frente a v82 (strict 273/5/18, dev 115/163/18): **SIN CAMBIOS
  de clase** (0 filas cambian de clase, comparadas una por una
  por índice (id, modo), 590 claves; 50 filas difieren solo en
  `sha_clon` con mismo status y mismos bytes — contenido dinámico,
  49 en dev + H01 en strict; **H01 en strict tiene sha DISTINTO**
  (`af33a74d…` en v83 vs `467187cb…` en v82 — la petición H01
  strict del replay cayó en distinto segundo de `uptime_s`);
  1 strict sha-only (H01, DIVERGENTE por release, no entre las
  filas EXACTO); en v81→v82 habían sido 50 filas (49 en dev + H01
  en strict, sha DISTINTO `467187cb…` vs `af33a74d…` en v81) — la
  lista de ids es la de v82 (49 en dev: B02, B03,
  B107, B109, B113, B114, B115, B116, B120, B125, B127, B132,
  B133, B137, B138, B141, B163, B172, B183, B184, B185, B195,
  B196, B201, B210, B211, B212, B214, B223, B228, B233, B247,
  B252, B31, B53, B56, B57, B62, B63, B64, B78, B80, B83, B84, B88,
  B90, B96, B99, H01; strict: H01)); las 5 divergencias strict
  restantes son todas confirmadas/correctas (H01, H05, H06, T04,
  U01a — §2.3, 0 gaps reales). B90 strict sigue EXACTO (el replay
  normaliza el ticket). B270/B271/B272 no aparecen en el replay
  (sin referencia de sondeo). Las cifras no son forzadas.
- El replay se ejecutó **una vez** en v83, contra el servidor v83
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
  B97/B109 en vivo. Re-medir en v84 si javier añade créditos
  (OpenAI) o compra créditos/licencias (xAI). (B97 solo-OpenAI,
  B109 solo-xAI; purpose `transcri`: OpenAI.)
- **Rotación de las claves OpenAI/xAI** — pendiente (pasaron por
  el chat; rotarlas en el panel de OpenAI / consola de xAI cuando
  javier pueda). Sin novedad en v83.
- **Rotación de la secret key de Clerk** — pendiente (clerk.txt
  283 líneas, md5 `fcf3fe6be55bb82100fcb1a3fa62f253`, sin rotación
  en v83; re-verificado en v83). Con la rotación, re-verificar la
  Backend API en v84.
- **Revocación del token de Puter** — pendiente (pasó por el
  chat; revocarlo/regenerarlo en el dashboard de Puter cuando
  javier pueda).
- **Frontend API de Kortex** — queda para v83, cuando javier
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

- `device_id` **SE MANTIENE en v83 en `f51f922c…` 11ª/12ª pasada**
  (sin reinicio nuevo de la VM en v83; `/etc/machine-id` mtime 14:13:14, valor `b31d1327…`; uptime 141 min a las 16:33:58 UTC). En v84:
  ¿se mantiene 13ª/14ª pasada? La 2ª absoluta (b) **se mantiene en banda** en v83b (+25,820 s, a 0,480 s del borde inferior).
- **Gaps 17,964/19,056 s POR ENCIMA de 17,5 s** —
  clasificación v19 NO reabierta en v83 (§3.1,
  `informe-sesion-v83.md` §3.3): en rango, sin aviso; el mínimo de
  la serie sigue 17,302 s (v82b). Se vigila en v84: si un gap
  futuro vuelve a caer por debajo de 17,5 s, re-examinar con el
  método de v19 §3.6, como en v82b.
- B73, B91, B48, B146, B57, B104, B196, B47/B48: sin evidencia
  nueva en v83. Callbacks OAuth sin novedad en v83.
- Twitch/Discord/Kick: sin novedad en v83 (sin tokens en el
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
  byte-idéntico, sha `7838f44486fed793`); `X-Clerk-Cell` ausente
  46ª ventana. JWKS: 68ª ventana sin rotación en v83 (cuerpo
  `5d8dd15b`); se vigila la 69ª ventana en v84.

## 12. Incidencias

- Parche v83 aplicado **limpio al segundo intento**; el primer
  intento falló porque la ancla del historial llegó con el texto
  v82 MAL (`gaps 17,511/17,302 s, silencio ≥189 s 58a vez
  consecutiva` — el texto real lleva `— (b) POR DEBAJO de 17,5 s
  por primera vez (nuevo mínimo de la serie; clasificación v19
  reabierta y re-examinada: timing del cliente, sin parche),`
  entre ambos); ancla corregida a `silencio ≥189 s 58a vez
  consecutiva` (única en `server.py`) y parche aplicado limpio.
  **Lección v83:** la ancla del historial es el final de la
  ÚLTIMA entrada (la v82, que termina en `...sin cambio):`) —
  verificar el texto REAL de la línea antes de escribir el parche
  (lección v67); backups `.v82` verificados (md5 idénticos al
  pre-parche).
- **Sin novedad de montaje en v83:** `sesion-v83` se montó directa
  desde `sesion-v82`, sin intento abortado ni reinicio de la VM;
  las cifras de v83 son todas medidas en mi ejecución. (El
  `diff` de `find` del montaje necesita el `sed` correcto
  `v82→v83` + `V82→V83`: un `s/v82/V83/g` genera nombres
  `V83` espurios y un diff falso — en v83 el diff salió con los
  renombres esperados más `logs/` y `*.db` regenerados,
  `informe-sesion-v83.md` y `deriva-informe-v83.py` propios de
  v83, y `app-update.yml.v83-backup`/`v83-prod-used` nuevos.)
- 2ª absoluta (a) **+26,351 s EN BANDA** (a 1,011 s del borde
  inferior). Solo observación (decisión v24; gap (a) 17,964 s).
- 2ª absoluta (b) **+25,820 s EN BANDA** (a 0,480 s del borde
  inferior — y **se mantiene en banda** tras volver en v79b). Solo observación (decisión v24; gap (b) 19,056 s — ver §3.1).
- **Gaps 17,964/19,056 s POR ENCIMA de 17,5 s.** Sin trigger de
  v19 §3.6 en ninguna pasada: la clasificación v19 **NO se reabre
  en v83**. El mínimo de la serie sigue 17,302 s (v82b). La 1ª
  consulta (b), +6,764 s, es nuevo mínimo de 1ª consulta (era
  7,339 s) — jitter puro de arranque, sin efecto. La 2ª absoluta
  (b) sigue DENTRO de la banda de observación 25,34–30,00 s
  (decisión v24).
- Latencias en rango, sin outlier: (a) ui-updates 235,0 ms /
  access/status 140,1 ms; (b) ui-updates 239,4 ms / access/status
  138,3 ms. El máximo de la serie sigue 753,8 ms de v82b.
- `device_id` **SE MANTIENE en `f51f922c…` 11ª/12ª pasada en v83**:
  sin reinicio nuevo de la VM en v83 (VM sin reiniciar desde
  ~14:12:58 UTC, `/etc/machine-id` mtime 14:13:14, mismo valor
  `b31d1327…`; uptime 141 min a las 16:33:58 UTC). La función
  exacta de derivación sigue sin verificar. G-13 sigue abierto
  (causa verificada por 5ª vez en v78, estabilidad en curso con el
  mismo valor).
- Sondas (b) en **UNA sola ejecución** (lección v66): `python3
  probes-v83b.py` sin redirigir — 13/13, shas idénticos a v82b;
  diff normalizado 0 salvo las etiquetas v82b→v83b (los contadores
  RL coinciden, `remaining` 599, `reset` 60 — bucket fresco).
  El log del clon (b) tiene 28 líneas (2 [key] + 1 arranque + 1 sonda manual `GET /health` previa, 16:30:07.232,
  mía) y la DB tiene 2 filas `sesion_acceso` (no 3).
- Puter realtime: **no re-probado en v83** — el veredicto de v66
  sigue vigente (sin cambio de plan de pago, no hay nada nuevo
  que medir).
- Log del clon (a) con 19 líneas (igual que v82a): una sola sonda
  manual `GET /health` previa (16:25:47.289) + 12 sondas + 5
  sesión + 1 arranque. La (b) 28 líneas (2 [key] + 1 arranque + 1 sonda
  manual `GET /health` 16:30:07.232 + 13 sondas + 5 sesión + 6 AutoBlur post-sesión).
- Clon 18097 arrancado con `&` y redirección directa a fichero
  (`> feed-clerk-v83/logs/logs-compara-v83.log 2>&1`, PID 25159
  del proceso `python3`, parado después por PID exacto; puerto
  libre). Sin `| tee | head` (lección v49 aplicada).
- Texto heredado **CORREGIDO en v83**: la cabecera de
  `run-sesion-v83.sh` / `run-sesion-v83b.sh` y de
  `probes-autoblur-v83b.py` ya dice "(clon v82, …)" — el sed
  adicional `s/clon v81/clon v82/g` se aplicó a los 8 scripts de
  sesión al derivarlos (lección v62/v64 aplicada). El clon real de
  v83 es v82 (`server.py` md5 `eaf47449cd92928499f1dcd84fdd20f4`
  verificado al arrancar cada pasada y al final).
- V mayúscula bien desde el montaje: el sed de sesión se aplicó
  en dos pasadas (V81→V82 y v81→v82), así que los directorios
  `logs/V82-passthrough/` y `logs/V82b-passthrough/` nacieron con
  el nombre correcto (lección v46 aplicada, sin renombre manual).
- Comparación clon 18097: el clon se arrancó con `&` en
  `muse.exec`; el proceso `python3` quedó vivo (PID 25159,
  verificado con `ss -ltnp`) y se paró después por PID exacto;
  puerto 18097 libre verificado. La DB del clon de comparación va
  en el workspace (`feed-clerk-v83/logs/compara-v83.db`), nunca
  en /tmp (lección v73: el arranque erróneo con `--db
  /tmp/nonexistent` en v73; /tmp verificado limpio en v83).
- Multiset Electron sin ordenar muestra reordenación de líneas
  (orden asíncrono de Chromium entre ejecuciones); la comparación
  canónica es ordenada (`normaliza-electron.py` + `LC_ALL=C sort`):
  0 diff (a) vs (b) y vs v82 salvo las 4 líneas de ruta.
- Replay v83: 50 filas difieren solo en `sha_clon` vs v82 (49 en
  dev + H01 en strict; H01 en strict con sha DISTINTO
  `af33a74d…` vs `467187cb…` — distinto segundo de `uptime_s`;
  1 strict sha-only, H01 DIVERGENTE, no entre las filas EXACTO).
  0 cambios de clase.
- K01 LM nueva generación 16:25:11 GMT Dec 6 DEN HIT con Age 96454
  (v82: 14:31:04 GMT Dec 6 ORD HIT con Age 101576) con el mismo
  cuerpo sha `5d8dd15b` (el fichero de cabeceras se mantiene en 34
  líneas); K02 MISMA generación 16:01:26 GMT SJC HIT con `Age: 1996`
  (v82: 16:01:26 GMT SJC EXPIRED sin `Age`) (el fichero de
  cabeceras pasa a 35 líneas; el cuerpo redactado tiene diff 0
  contra v82). Sin rotación JWKS (68ª ventana). K03: cabeceras en
  la forma de 23 líneas sin `Expires:` en v83 — `Cache-Control:
  public, max-age=31536000, s-maxage=31536000, immutable`, sin
  `Expires:`, cuerpo byte-idéntico (sha `905c8681…`) — el fichero
  de cabeceras se mantiene en 23 líneas (forma oscilante).
- Sondas (b) con `python3`, no con bash: `probes-v83b.py` se
  invocó directamente con `python3` (lección v61 aplicada, sin
  rc=2 de v61) — 13/13 sondas, diff normalizado 0 contra v82b
  (salvo las etiquetas v82b→v83b; los contadores RL coinciden por
  la ejecución única en bucket fresco, §3.13).
- **Sin re-medición en vivo en v83** (sin créditos nuevos; BLOQUE 1
  de ENTRADA-v83.md) — el cableado medido en v76 sigue vigente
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
- **Lecciones v83 de deriva (para v84):** el `device_id` SE MANTIENE en v83 (sin reinicio nuevo de la VM en v83; machine-id `b31d1327…` desde 14:13:14 UTC) — el Seguimiento del veredicto, §3.11 y §3.12 llevan el mantenimiento explícito en `deriva-informe-v83.py` (no desplazar "11ª/12ª pasada" a "13ª/14ª" sin el cambio de valor); el log del clon (b) tiene 28 líneas CON sonda manual `GET /health` previa (16:30:07.232, mía — no asumir 27) y el desglose es 2 [key] + 1 arranque + 1 sonda manual + 13 sondas + 5 sesión + 6 AutoBlur; K02 HIT con `Age: 1996` pasa el fichero de cabeceras a 35 líneas (no asumir 34); K03 en la forma de 23 líneas sin `Expires:` (no asumir 24); la (b) SE MANTIENE EN BANDA en v83b (a 0,480 s del borde inferior) tras volver en v79b — el veredicto Gap y §3.4 llevan el texto explícito; **los gaps 17,964/19,056 s quedan POR ENCIMA de 17,5 s — la clasificación v19 NO se reabre en v83 (no escribir "REABIERTA")**; la 1ª consulta (b) +6,764 s es nuevo mínimo de 1ª consulta (jitter de arranque, sin efecto); las latencias están en rango, sin outlier (el máximo de la serie sigue 753,8 ms de v82b); el multiset (a)/(b) vs v82 difiere en 4 líneas de ruta (no 2); las filas G-13 de §2.1/§2.2 se arreglan con reps de FILA COMPLETA; las cabeceras §2a/§2b del informe de sesión de v82 llevaban las horas y PID reales de v82 (la lección v82 se aplicó — no se repitió el defecto de v75); **corrección v83:** la entrada v69b de §3.4 del informe de sesión decía "segundo valor (b) más ajustado" — es TERCERO tras v55b +25,360 s y v82b +25,400 s (en informe-v82.md §3.1 ya estaba bien); "lección v66", "lección v67", "lección v68", "lección v69", "lección v70", "lección v71", "lección v72", "lección v73", "lección v74", "lección v75", "lección v76", "lección v77", "lección v78", "lección v79", "lección v80", "lección v81" y "lección v82" deben protegerse del desplazamiento (siguen siendo v66/v67/v68/v69/v70/v71/v72/v73/v74/v75/v76/v77/v78/v79/v80/v81/v82).
- **CORRECCIONES v83:** la entrada v69b de §3.4 del informe de
  sesión de v82 decía "segundo valor (b) más ajustado de la serie"
  — es TERCERO tras v55b +25,360 s y v82b +25,400 s (en
  informe-v82.md §3.1 ya estaba bien: "tercer valor (b) más
  ajustado"); en v83 queda corregida. Las cabeceras §3.1 y §4 del
  informe v82 ya llevaban los valores reales de v82 (verificado:
  §3.1 "+25,901/+25,400", §4 "sexagésima sexta ventana (45ª
  ventana)"); lo único que se actualiza por rango es
  "v42–v81"→"v42–v82" (§7/§8). "lección v66"–"lección v82" deben
  protegerse del desplazamiento (siguen siendo
  v66/v67/v68/v69/v70/v71/v72/v73/v74/v75/v76/v77/v78/v79/v80/v81/v82).
- Docker: bloqueado en esta VM (documentado, no reintentado sin
  cambio de entorno).

## 13. Integridad de v1–v82 (re-verificada en v83)

Re-verificación 2026-12-07 ~16:42 UTC, con `zipfile.testzip()` en
memoria sobre los 82 ZIPs (v1–v41 sufijo 20261206, v42–v82 sufijo
20261207): **82/82 OK, 0 corruptos**. Captura total intacta:
`dexter-captura-total-20261206.zip`, 5.708.831 B, md5
`40be5a21ea2320a7385cd65d7e3f3154`, testzip OK, 1.505 archivos.
v82 intacto: `dexter-clon-backend-v82-20261207.zip`, 7.450.356 B,
md5 `27a44404f385924fcb0094d94eebcffb`. v81 intacto: `dexter-clon-backend-v81-20261207.zip`, 7.342.567 B,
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
re-verificados en v83, sin cambios desde v38):
`dexter-captura-pro.mitm` `daf34215…`, `mi-uso-trafico.mitm`
`a51ee93f…`, `dexter-directo.mitm` `5e318030…`.

## 14. Empaquetado

ZIP `~/workspace/your_files/dexter-clon-backend-v83-20261207.zip`,
generado por `tools/package-v83.py` (derivado de
`tools/package-v82.py` con `tools/deriva-package-v83.py`).
Contiene server.py v83 (md5 `2782b5e94fe639f50ccd767a194d7a42`,
sha256
`2635967925db8bad1aeae1e0415fdadd7f49c926f0eeb7d82ecd794f8a9ad8b3`,
3.009 líneas), tests/ (RESULTADOS.md, 131/131 PASS), informe-v83.md
(este informe, completo, sin placeholders), INDICE.md,
MD5SUMS.txt, endpoints.json (308), endpoints-estado.json, los 7
docs nuevos de v83 (silencio-189-v83, k07-efimero-v83,
informe-sesion-v83, informe-feed-clerk-v83,
resultados-replay-v83.json, aplicar-parche-v83.py,
ENTRADA-v84.md) + `keys-check-v76/NOTA-cableado-v76.md` (vigente,
del cableado medido en v76)
+ `docs-servicios/INFORME-servicios.md` y `.env.example`
(sanitizados) + `docs-servicios/integracion-kortex-v41.md` y
`verificacion-clerk-v41.md`, `verificacion-tts-inworld-v42.md`,
`ENTRADA-v82.md` y **ENTRADA-v84.md DENTRO del ZIP** (lección v40:
en v40 la siguiente ENTRADA faltaba), y la herramienta de parche
v83. Verificación: `unzip -t` limpio (sin errores),
`zipfile.testzip()` OK en memoria, informe dentro del ZIP
completo (sin placeholders — verificado por lectura directa del
contenido del ZIP, byte-idéntico al de disco) y ENTRADA-v84.md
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
