# Informe v88 — clon Dexter backend

## Resumen

v88 es una versión de **implementación OAuth (B86/B78) + verificación**
(orden de javier 2026-12-06 10:22 CET, BLOQUE 1 de ENTRADA-v88.md):
**§ GAPS A CERO delta v88: cerrados 0, nuevos 0, quedan 18 de 25**.
Router **308/308**, tests **133/133 PASS** (test_80/test_81 NUEVOS en v88: B86/B78).
**Sin créditos nuevos de OpenAI/xAI** — no se re-miden los
endpoints de pago en v88 (el 429 fue de facturación, no de
rate-limit: no es un stop, pero no gastar llamadas de pago sin
necesidad); el cableado realtime hecho y medido en vivo en v76
sigue vigente (B108/B111 → 502/429 `insufficient_quota`; B97/B109-transcri
→ 502/404 "Invalid URL (POST /v1/realtime/transcription_sessions)";
B109-xAI → 502/403 `permission-denied`); el WS beta de
Puter **no se re-probó** (NO APTO por plan de pago, medido en v66
— sin cambio de plan no hay nada nuevo que medir). Sesión 3.5.4
vs clon v87, DUR=195: **sin regresión de comportamiento, silencio
≥189 s en ambas pasadas (64ª vez consecutiva)**; gaps 18,788/18,378 s.
**Novedad de v88: los gaps 18,788/18,378 s quedan AMBOS POR ENCIMA de 17,5 s** — la clasificación v19 NO se reabre en v88 (no se re-examina en §3.3: el trigger de v19 §3.6 no se cumple en ninguna pasada); la 1ª consulta (a) +8,370 s y la (b) +8,259 s quedan en el rango habitual (6,203–14,843 s) — el mínimo de 1ª consulta sigue +6,203 s (v87b), sin nuevo mínimo ni máximo; jitter de arranque, sin efecto. El `device_id`/`install_id` **SE MANTIENE
en v88: `ceb68954…` 4ª/5ª pasada** (sin reinicio nuevo de la VM en v88; `/etc/machine-id` sigue `5082a588…` con mtime 18:17:28; uptime 1:33 a las 19:50:26 UTC; causa verificada por 6ª vez en v86; la derivación exacta sigue
sin verificar). La 2ª consulta absoluta (a) **+27,158 s, en banda**
(a 1,818 s del borde inferior) y la (b) **+26,637 s, EN BANDA**
(a 1,297 s del borde inferior — **VUELVE A LA BANDA** tras caer por debajo por 0,110 s en v87b). Las sondas (b) se
ejecutaron **una sola vez** (lección v66 aplicada: sin redirigir;
RL `remaining` 599, `reset` 60, bucket fresco). Latencias en
rango, sin outlier ((a) ui-updates 405,0 ms / access/status
156,6 ms; (b) 320,5 ms / 285,6 ms — el máximo de la serie sigue
753,8 ms de v82b).
Feed + Clerk, 72ª ventana: **sin cambios reales de cuerpo**
(3.5.4; JWKS 73ª ventana sin rotación), pero **`X-Clerk-Cell`
AUSENTE en 6/6** (parpadeo de una ventana en v84 — presente en 5/6 en v84, valor `cell_01`; ausente en v85, v86, v87 y v88, 4ª ventana consecutiva ausente); K01 NUEVA generación
Sun, 06 Dec 2026 16:25:11 GMT (PoP DEN, HIT, Age 107882 — 34 líneas), K02
nueva generación 19:45:11 GMT (PoP LAX, EXPIRED, sin Age — 34
líneas, cuerpo redactado con diff 0 contra v87); K03 23 líneas SIN `Expires:` (forma oscilante).
`/health` en vivo sigue `fc04fdd` (19:38:40 UTC, uptime 124,580 s,
72 B).
**La medición completa del realtime sigue bloqueada por los créditos.**
El replay strict se mantiene en **273/5/18** (las 5 divergencias
restantes son todas confirmadas/correctas, 0 gaps reales; 0 cambios
de clase vs v87; 51 filas difieren solo en `sha_clon` — 50 en dev + H01 en strict (sha DISTINTO `70c92308…` vs `28008f48…` en v87).
**Novedad de v88 (implementación, no cierre):** javier registró las redirect URIs de Discord y Twitch (LISTO) y el padre verificó en vivo que los start endpoints de Railway devuelven placeholder reconstruido — **B86/B78 estaban sin implementar**; v88 los implementa (authorize URL real con state guardado/validado, §1). G-08/G-09 siguen abiertos: falta la autorización de javier para el canje real.
**Texto heredado "(clon v86, …)" de los scripts de sesión CORREGIDO
a "(clon v87, …)"** (lección v62/v64). **Montaje en v88:** `sesion-v88` se montó directa desde `sesion-v87`; **sin incidencia de harness en v88** (sin reinicio de la VM, sin pasada abortada; las dos pasadas completaron al primer intento). **Corrección v88 (lección
v88):** las cabeceras §2a/§2b del informe de sesión de v87
llevaban las horas y PID reales de v87 (la lección v87 se aplicó);
en v88 llevan las horas y PID reales
(19:40:27–19:44:00, PID 18565; 19:46:24–19:49:57, PID 19691).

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

**Actualizaciones de javier durante v88:** javier registró las redirect URIs de Discord y Twitch en sus portales (LISTO, 2026-12-07): Discord `https://kortex-backend-production-28fa32fb.up.railway.app/discord/oauth/callback`, Twitch `https://kortex-backend-production-28fa32fb.up.railway.app/auth/twitch/callback`. El padre verificó en vivo contra Railway que los start endpoints devuelven placeholder reconstruido (GET `/v1/discord/oauth/start` → 200 sin URL; POST `/v1/auth/twitch/login-url` → 201 sin URL): **B86/B78 estaban sin implementar** — v88 los implementa (§1, §7). Sin claves nuevas, sin créditos nuevos, sin más decisiones. Sigue vigente la orden de 2026-12-07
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

## 1. Bloque 1 — realtime: sin créditos nuevos, sin re-medición; B86/B78 implementados (G-08/G-09, falta autorización); tests 133/133

Sin créditos nuevos en v88: javier no añadió créditos en OpenAI
(billing) ni compró créditos/licencias xAI para ese equipo antes de
empaquetar v88, así que **no se re-miden los endpoints de pago**
(BLOQUE 1 de ENTRADA-v88.md: el 429 fue de facturación, no de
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
Sin créditos no hay realtime real en vivo. **Test_80/test_81 NUEVOS en
v88:** test_80 (B86 Discord) y test_81 (B78 Twitch) pinan la authorize URL real con IDs falsos (ver §7 P3 y §9). test_78 (OpenAI 429 → 502 `upstream_error`) y test_79 (xAI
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

**Puter no se re-probó en v88:** el veredicto de v66 (WS beta con
`subscription_required`, cierre 1008; SDK 2.6.5 sin módulo realtime;
`/drivers/call` sin driver realtime) sigue vigente sin cambio de
plan de pago — no hay nada nuevo que medir. Solo se re-verificaría
si javier contrata el plan de pago. B97 sigue solo-OpenAI y B109
solo-xAI (purpose `transcri`: OpenAI). G-06/G-07 siguen cerrados
por el puente Puter (STT y visión).

**Canje real B271/B272 (G-08/G-09):** javier registró las redirect URIs (LISTO, v88) y el padre verificó en vivo que los start endpoints de Railway devuelven placeholder reconstruido — **B86/B78 estaban sin implementar**. v88 los implementa: el clon construye la authorize URL real desde `DISCORD_CLIENT_ID` / `TWITCH_CLIENT_ID` (Discord `https://discord.com/oauth2/authorize`, redirect URI del clon, `response_type=code`, scopes `identify guilds bot`; Twitch `https://id.twitch.tv/oauth2/authorize`, los 32 scopes de Dexter) con un `state` aleatorio de 48 hex guardado en la tabla `oauth_state` (TTL 600 s, un solo uso) y validado en el callback (sin state / state desconocido o caducado → 400 `bad_state`; sin CLIENT_ID → 501 `sin_clave_configurada`). Verificado en local con IDs falsos (test_80/test_81): start → 200 con `url` válida; el flujo completo (javier autoriza → callback con `code` real → canje 200 con tokens) sigue pendiente de su autorización — G-08/G-09 NO se cierran en v88. El canje B271/B272 existe desde v41 y responde 501 sin clave (test_69/test_70). Queda para v89, cuando javier autorice.

## 2. GAPS A CERO — delta v88 (sección permanente desde v42)

Medido 2026-12-07 ~20:09 UTC sobre el estado v88
(`endpoints.json` md5 `61fee774…`, `endpoints-estado.json` md5
`be796012…`, `replay-v11/resultados-replay-v88.json`, 592 filas,
`server.py` sha256 `9346a236…`). Delta en v88: **cerrados 0**;
**nuevos 0**. Quedan **18 gaps itemizados abiertos** de 25.
Sin créditos nuevos, el realtime sigue bloqueado por
los créditos (B97/B109: 404/403 del upstream, medido en v76); la sesión, el feed
y el replay confirman que nada regresó. **Novedad de v88 (no es un
gap del clon):** los gaps de sesión quedan POR ENCIMA de 17,5 s
(18,788/18,378 s) — la clasificación v19 NO se reabre; la 1ª consulta (a) +8,370 s y la (b) +8,259 s quedan en rango — el mínimo de 1ª consulta sigue +6,203 s (v87b) — ver §3. **Novedad de v88 (implementación, no cierre):** B86/B78 implementados (authorize URL real de Discord/Twitch con state guardado/validado); G-08/G-09 siguen abiertos: falta la autorización de javier para el canje real — ver §1. **Novedad de
feed (no es un gap del clon):** `X-Clerk-Cell` AUSENTE en 6/6
(parpadeo de una ventana en v84; 4ª ventana consecutiva ausente) — ver §4.

### 2.1 Resumen medido

| Categoría | Medida v88 | Fuente |
|---|---|---|
| Router | 308/308 (locales 285, sin_local 23) | `endpoints-estado.json` |
| `sin_implementar` | **5** (B265–B269) | §2.2 G-01–G-05 |
| `501_sin_clave` | **6** (B78, B86, B108, B111, B271, B272) | §2.2 G-08–G-09 |
| `externo_501` | 14 (hosts de terceros, fuera del backend) | §2.5 |
| `no_http` | 4 (B264 WS, R01/R02 WSS, C05 IPC) | §2.2 G-24 + §2.5 |
| Inferido / observado | **143 / 165** de 308 | `endpoints.json` |
| Respuestas reconstruidas (grupo) | **116** (107 `persistido` + 9 `real_local` inferidos) | §2.4 |
| Replay strict | 273 EXACTO / **5 DIVERGENTE** / 18 NO_COMPARABLE (de 296) | §2.3 |
| Replay dev | 115 EXACTO / 163 DIVERGENTE / 18 NO_COMPARABLE (de 296) | §2.3 |
| Gaps itemizados abiertos | **18** (G-01–G-05, G-08/G-09, G-13–G-20, G-23–G-25) | §2.2 |
| Gaps cerrados en v88 | **0** | §2.6 |
| Endpoints observados sin implementar (backend) | **0** | §2.2 |
| `device_id` sin verificar (derivación exacta) | **1** (G-13, **SE MANTIENE en v88: `ceb68954…` 4ª/5ª pasada** — sin reinicio nuevo de la VM en v88; derivación exacta pendiente) | §2.2 |

### 2.2 Gaps itemizados abiertos (18)

| ID | Gap | Estado medido | Bloqueo / vía de cierre |
|---|---|---|---|
| G-01 | B265 `POST /auto-blur/session/start` | `sin_implementar`, inferido; 0 llamadas en las 3 capturas | Cuenta: Pro de pago + horas compradas (decisión y gasto de javier) |
| G-02 | B266 `POST /auto-blur/session/end` | `sin_implementar`, inferido; 0 llamadas en las 3 capturas | Cuenta: Pro de pago + horas compradas |
| G-03 | B267 `GET /auto-blur/status` | `sin_implementar`, inferido; 0 llamadas en las 3 capturas | Cuenta: Pro de pago + horas compradas |
| G-04 | B268 `POST /auto-blur/notice` | `sin_implementar`, inferido; 0 llamadas en las 3 capturas | Cuenta: Pro de pago + horas compradas |
| G-05 | B269 `POST /billing/blur-hours` | `sin_implementar`, inferido; respuesta real NUNCA observada (exige compra real) | Cuenta: compra real de horas |
| G-08 | B271 `GET /discord/oauth/callback` + B86 `GET /v1/discord/oauth/start` | B86 **implementado en v88** (authorize URL real con state guardado/validado; scopes `identify guilds bot`); canje B271 implementado en v41, NO ejercitado | Redirect URI registrada por javier en v88 (LISTO); falta su autorización + `code` real (un solo uso) + `DISCORD_CLIENT_SECRET` |
| G-09 | B272 `GET /auth/twitch/callback` + B78 `POST /v1/auth/twitch/login-url` | B78 **implementado en v88** (authorize URL real con state guardado/validado; 32 scopes de Dexter); canje B272 implementado en v41, NO ejercitado | Redirect URI registrada por javier en v88 (LISTO); falta su autorización + `code` real (un solo uso) + `TWITCH_CLIENT_SECRET` |
| G-13 | `device_id`/`install_id` `ceb68954…` (se mantiene) | **SE MANTIENE en v88: `ceb68954…` 4ª/5ª pasada** (CAMBIA en v86: (a) `f51f922c…` 17ª pasada, (b) `ceb68954…` 1ª pasada; antes `e4c16dfd…` 15ª/16ª pasada en v77; antes `e4c16dfd…` 13ª/14ª pasada en v76; antes `e4c16dfd…` 11ª/12ª pasada en v75; antes `e4c16dfd…` 9ª/10ª pasada en v74; antes `e4c16dfd…` 7ª/8ª pasada en v73; antes `5154008e…` en v65b–v69b, 9 pasadas; antes `b95bed3a…` en v61–v65a, 9 pasadas; antes `5ed50dbd…` en v55–v60, 12 pasadas; antes `987207e7…` en v39–v54, 32 pasadas; causa del cambio verificada por 6ª vez en v86: reinicio VM ~18:17:28 UTC → `/etc/machine-id` regenerado, nuevo valor `5082a588…` con mtime 18:17:28; `uptime` 5 min a las 18:23:06 UTC; sin reinicio nuevo en v88, `uptime` 1:33 a las 19:50:26 UTC); **función exacta de derivación NO VERIFICADA** (sha256/md5/sha1 y uuid5 del machine-id no reproducen el valor; `main.js` no contiene la generación) | Derivación exacta (renderer del cliente) o tráfico que la discrimine |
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

**5 DIVERGENTE en strict** (de 296 filas; `resultados-replay-v88.json`).
Las 5 son **confirmadas/correctas — 0 gaps reales** (idénticas a v87):

| Fila | Real | Clon | Veredicto |
|---|---|---|---|
| H01 `GET /health` | 200, 72 B, release `8effdc3` | 200, 72 B, release `fc04fdd` | **Confirmada/correcta: referencia del replay desactualizada** (el sondeo es anterior al redespliegue; el vivo actual es `fc04fdd`, verificado en v88) — no es gap del clon |
| H05 `GET /widgets/health` | 200, 81 B | 401, 38 B | **Confirmada/correcta: otro host** (`dexter.up.railway.app`, hoy dado de baja); en el host backend el 401 es correcto |
| H06 `GET /widgets/health` | 200, 81 B | 401, 38 B | **Confirmada/correcta: otro host** (`widgets.up.railway.app`, hoy dado de baja) |
| T04 `GET /cdn-cgi/trace` | 200, 266 B | 401, 38 B | **Confirmada/correcta: fuera del backend** (endpoint de diagnóstico Cloudflare, no del backend Dexter) |
| U01a `GET /updater/latest.yml` | 200, 357 B, sha `b02433fc…` | 200, 357 B, sha `dcee3111…` | **Confirmada/correcta: referencia desactualizada** (el vivo actual es `dcee3111…`, byte-idéntico al clon — feed v88) |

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

**0 cambios de clase vs v87** (590 claves comparadas una por una,
por índice (id, modo); 592 filas con B264 duplicado por modo).
51 filas difieren solo en `sha_clon` con mismo status y mismos
bytes (contenido dinámico: timestamps/UUIDs generados en cada ejecución; 50 en modo dev + H01 en strict;
**H01 en strict tiene sha DISTINTO** (`70c92308…` en v88 vs `28008f48…` en v87 — la petición H01 strict del replay cayó en distinto segundo
de `uptime_s`);
**1 strict sha-only**). En
v87 habían sido 49 filas (48 en dev + H01 en strict, sha DISTINTO `28008f48…` vs `70c92308…` en v86);
la lista de ids es la de v87 más B86 y H01 en dev (50 en dev: B02, B03, B107, B109, B113, B114, B115, B116, B120, B125,
B127, B132, B133, B137, B138, B141, B163, B172, B183, B184, B185,
B195, B196, B201, B210, B211, B212, B214, B223, B228, B233, B247,
B252, B31, B53, B56, B57, B62, B63, B64, B78, B80, B83, B84, B86,
B88, B90, B96, B99, H01; strict: H01). Sin regresión.

### 2.4 Grupo no itemizado: 118 respuestas reconstruidas

**116 endpoints con implementación local y cuerpo reconstruido
(107 `persistido` + 9 `real_local` inferidos)** — el clon los
sirve desde lo inferido del cliente JS, sin observación en
tráfico real. Solo se cierran con tráfico autenticado (cuenta de
javier): cada uno que se observe en una captura pasa a
`observado`/`real_local` con cuerpo real (como ocurrió con ~30
endpoints en v37 y 19 en v38). No se itemizan uno por uno aquí
(serían 116 filas); el conteo se re-mide en cada versión.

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

### 2.6 Cerrados en v88 (0)

Ningún gap se cierra en v88. Sin créditos nuevos, el realtime sigue
bloqueado por los créditos (B108/B111: 429; B97/B109-transcri: 404
"Invalid URL" — rutas no expuestas a este equipo; B109-xAI: 403,
todo medido en vivo en v76) y el canje real sigue sin evidencia
(B86/B78 implementados en v88, pero G-08/G-09 NO se cierran:
falta la autorización de javier para el canje — ver §1);
el bump de versión y la re-verificación de sesión, feed y replay
confirman que nada regresó. G-06/G-07 siguen cerrados desde v65
con el puente Puter (STT y visión).

### 2.7 Bloqueados por cuenta/claves de javier (resumen)

G-01–G-05 (AutoBlur, Pro de pago + horas),
G-08/G-09 (redirect URIs registradas por javier en v88; falta su autorización + client secrets Discord/Twitch +
`code` real), G-19 (Pro de pago), G-15–G-18/G-20 (tráfico
autenticado), grupo de 116 (tráfico autenticado), realtime
B97/B109 (créditos OpenAI / créditos-licencias xAI, o plan de pago
de Puter para el WS beta — ver §1), rotación de la secret key de
Clerk (pasó por el chat — ver §6) y revocación/regeneración del
token de Puter (pasó por el chat — ver §1).
Todos quedan en la lista hasta que llegue la evidencia; **ninguno
se da por cerrado sin ella**.

## 3. Bloque 2 — sesión packed 3.5.4 vs clon v87 (dos pasadas, DUR=195)

Setup: `cliente-local/sesion-v88/` copiado de sesion-v87 con
`rsync -a --no-owner --no-group` (excl. `logs/`, `*.db` e
`informe-sesion-v87.md`). Scripts renombrados con `sed`
en dos pasadas (`V87→V88` y `v87→v88`), así que los directorios
`logs/V88-passthrough/` y `logs/V88b-passthrough/` nacieron con el
nombre correcto (lección v46 aplicada, sin renombre manual). El
texto heredado "(clon v86, …)" se CORRIGIÓ a "(clon v87, …)" con el
sed adicional `s/clon v86/clon v87/g` aplicado a los 8 scripts de
sesión (lección v62/v64 aplicada; el segundo sed "Clon v86 propio"
→ "Clon v87 propio" es aparte porque el primero es case-sensitive).
El renombre en bloque con `for f in *v87*` también renombró
`app-update.yml.v87-backup`/`v87-prod-used` y
`deriva/fix/gen-deriva-informe-v87.py` — se renombraron de vuelta a
v87; solo los 8 scripts conservan nombres v88.
`logs/` se creó en el montaje ANTES de arrancar el clon (lección v43). `app-update.yml` se cambió a
`http://127.0.0.1:18087/prod` antes de la pasada (a) y se restauró
a `.../updater` después de la pasada (b); `diff` limpio contra
`app-update.yml.v88-backup` y la copia usada en /prod guardada
como `app-update.yml.v88-prod-used`. `sesion-v87/` quedó intacto
(sus multisets `logs/norm-v87a.txt` y `logs/norm-v87b.txt` ya
existían, creados en v87 a las 18:58 y 19:03 — verificados en v88, ver §12).
Asar md5 `a33e5397c9acb2d3104e779c8694d2d7` y binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a` (idénticos a v87).
**Corrección v88 (lección v88):** las cabeceras §2a/§2b del
informe de sesión de v87 llevaban las horas y PID reales de v87
(la lección v87 se aplicó) — en v88 llevan las horas y PID reales
(ver
`cliente-local/sesion-v88/informe-sesion-v88.md` §0.3).

**Pasada (a) 19:40:26–19:44:00 UTC** (clon v87 PID 18565, sin
clave): `proxy_start` 19:40:27.232. 1er manifiesto +8,370 s
(19:40:35.602), 2º +27,158 s (19:40:54.390), gap 18,788 s.
Silencio **[203,478, 204,478] s** (fin.txt 19:44:00 − último POST);
última línea Chromium 19:43:57.286 (+200,764 s
tras el último POST). `device_id`/`install_id` **SE MANTIENE en
`ceb68954…`, 4ª pasada**. Sondas (a) 12/12
con los valores de v87 (diff normalizado 0 salvo la cabecera de
versión v86→v87, los `x-request-id` efímeros y los timestamps).
Latencias por el proxy: ui-updates 405,0 ms, access/status 156,6 ms. Log del clon
(a): 19 líneas (igual que v87a: 1 arranque + 1 sonda manual GET
/health 19:40:22.999 + 12 sondas + 5 sesión). DB:
`sesion_acceso` 2 filas, `evento_telemetria` 1,
`eventos_telemetria` 0 (deliberado v43, G-12).

**Pasada (b) 19:46:24–19:49:57 UTC** (clon v87 PID 19691, CON
clave fallback real, sha256[:8] `933ad702`, longitud 14, valor
nunca mostrado): `proxy_start` 19:46:24.230. 1er manifiesto
+8,259 s (19:46:32.489), 2º +26,637 s (19:46:50.867), gap
18,378 s. Silencio **[203,877, 204,877] s**; última línea
Chromium 19:49:53.554 (+200,431 s). `device_id` **`ceb68954…`
5ª pasada**. Sondas (b) 13/13 con los shas de v87b
(diff normalizado 0 salvo las etiquetas v87b→v88b — los contadores
RL coinciden, `remaining` 599, `reset` 60, bucket fresco por ejecución única, §3.13). Latencias
por el proxy: ui-updates 320,5 ms, access/status 285,6 ms. Log
del clon (b): 28 líneas (2 [key] + 1 arranque + 1 sonda manual GET
/health 19:46:21.756, mía, antes de las sondas + 13 sondas + 5
sesión + 6 AutoBlur post-sesión — igual que en v87b). DB: 2/1/0 (como en (a)).

**Ambas pasadas:** manifiesto OTA ×2 (65.621 B, md5
`236079a2…`), ui-updates 200 con `app_version` 3.5.4, channel
"prod", reason `main_mismatch`, 364 ficheros, 52.408.703 bytes;
access/status 200, 48 B exactos; `electron.log` 94 líneas (92 no
vacías), `proxy.ndjson` 7 eventos; 26 líneas ERROR, 0 sentry,
`music warmup skipped` 1; AutoBlur en frío 0 intentos. `state.json`
final: `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`.
Multiset Electron (a) vs (b): **0 diff** (normaliza-electron.py +
`LC_ALL=C sort`); vs v87a idéntico salvo 4 líneas de ruta y vs
v87b salvo 4 líneas de ruta (sesion-v87→sesion-v88). El manifiesto va fuera del proxy
(0 manifiestos en `proxy.ndjson`, conocido desde v34); los
tiempos de manifiesto salen del log del clon. **Silencio ≥189 s
establecido en ambas pasadas — 64ª vez consecutiva.** Gaps
18,788/18,378 s POR ENCIMA de 17,5 s: **la clasificación v19 NO se
reabre en v88** (ver §3.1). La 2ª absoluta (a) en banda; la (b) VUELVE A LA BANDA (a 1,297 s del borde inferior). Probes post-sesión
AutoBlur 6/6 (19:50:10.172–10.181, shas idénticos a v20–v87:
B267 `939e19a6`, B265 `49f86dea`, B266 `99284e92`, B268
`49cc7f60`, B269 `00c4992f`, C07 `5f82b1bb`). Ambos clones parados
por PID exacto; puertos 18084/18087 libres; `server.py` md5
intacto al final de las sesiones (`27f4400f…`, pre-parche).
Sin reinicio nuevo de la VM en v88 (uptime 1:33 a las 19:50:26 UTC).

### 3.1 2ª absoluta — (a) +27,158 s en banda; (b) +26,637 s EN BANDA — VUELVE A LA BANDA; gaps 18,788/18,378 s POR ENCIMA de 17,5 s — clasificación v19 NO se reabre

- **(a) +27,158 s: EN BANDA 25,34–30,00 s** (a 1,818 s del borde
  inferior). Solo observación (decisión v24: el gap es el único
  criterio; gap (a) 18,788 s).
- **(b) +26,637 s: EN BANDA 25,34–30,00 s** (a 1,297 s del borde inferior — **VUELVE A LA BANDA** tras caer por debajo por 0,110 s en v87b). Solo observación (decisión v24; gap (b) 18,378 s).
- **Gaps 18,788/18,378 s: AMBOS POR ENCIMA de 17,5 s — la clasificación v19 NO se reabre en v88.** El trigger
  de v19 §3.6 (gap < 17,5 s con la 2ª absoluta fuera de
  25,5–26,7 s) NO se cumple en ninguna pasada: la clasificación v19
  **no se re-examina en §3.3 de la sesión** (como en v83, v84 y v87).
  Modelo del disparador (v4, confirmado), solo como referencia:
  `INe` = 2ª − 20,000 s; foco − `INe`: (a) 1,212 s (`INe` 7,158 s; foco +8,370 s), (b) 1,622 s
  (`INe` 6,637 s; foco +8,259 s) — ambas dentro del rango observado en
  v3/v4 [0,85 s, 1,73 s]. La 1ª consulta (a), +8,370 s, y la (b),
  +8,259 s, quedan en el rango habitual (6,203–14,843 s); el mínimo de 1ª consulta sigue +6,203 s (v87b) — sin nuevo mínimo ni máximo. **Sin parche; sin regresión.** Detalle en
  `informe-sesion-v88.md` §3.3. Las latencias están en rango, sin
  outlier: (a) ui-updates 405,0 ms / access/status 156,6 ms; (b)
  ui-updates 320,5 ms / access/status 285,6 ms (el máximo de la
  serie sigue 753,8 ms de v82b).
- Precedentes (b): v87b +25,230 s (POR DEBAJO de la banda por 0,110 s — 6ª vez en la serie tras v39b, v52b, v72b, v75b y v78b),
  v86b +30,516 s (POR ENCIMA de la banda por 0,516 s — 1ª vez que una (b) sale por arriba),
  v85b +28,638 s (EN BANDA, a 3,298 s del borde inferior —
  se mantiene en banda tras volver en v79b),
  v84b +26,559 s (EN BANDA, a 1,219 s del borde inferior —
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

**SE MANTIENE en v88 — `ceb68954…` 4ª/5ª pasada** (CAMBIA en v86: (a) `f51f922c…` 17ª pasada, (b) `ceb68954…` 1ª pasada; antes
`e4c16dfd…` 15ª/16ª pasada en v77;
antes `e4c16dfd…` 13ª/14ª pasada en v76; antes `e4c16dfd…`
11ª/12ª pasada en v75; antes `e4c16dfd…` 9ª/10ª pasada en v74;
antes `e4c16dfd…` 7ª/8ª pasada en v73; antes `5154008e…` en v65b–v69b, 9 pasadas; antes
`b95bed3a…` en v61–v65a, 9 pasadas; antes `5ed50dbd…` en v55–v60,
12 pasadas; antes `987207e7…` en v39–v54, 32 pasadas). **Sin reinicio
de la VM en v88**: `/etc/machine-id` sigue `5082a588…` con mtime 18:17:28; `uptime` 1:33 a las 19:50:26 UTC. La causa del cambio
(reinicio VM) queda **VERIFICADA por 6ª vez** (v55,
v61, v65, v70, v78, v86). La función exacta de derivación sigue **NO
VERIFICADA**. Gap G-13: causa identificada y verificada (sexta
vez); derivación exacta pendiente; estabilidad en curso con el valor actual (4ª/5ª pasada). Se
vigila en v89 (¿se mantiene `ceb68954…` 6ª/7ª pasada?).

### 3.13 Sondas (b) en una sola ejecución (lección v66)

Las sondas (b) se ejecutaron **una sola vez** — con `python3
probes-v88b.py` **sin redirigir** (lección v66 aplicada: el script
escribe él mismo `logs/probes-v88b.txt` vía OUT; redirigir
duplicaría la cabecera, como en v66). 13/13, shas idénticos a
v87b; diff normalizado 0 salvo las etiquetas v87b→v88b (los
contadores RL coinciden — `remaining` 599, `reset` 60, bucket
fresco por ejecución única; en v87 la repetición no existió y
también dio 599/60). El log del clon (b)
suma 28 líneas (2 [key] + 1 arranque + 1 sonda manual `GET /health` previa,
19:46:21.756, mía, antes de las sondas + 13 sondas + 5 sesión + 6
AutoBlur post-sesión) y la DB tiene 2 filas
`sesion_acceso` (no 3). Sin efecto en el veredicto. Detalle en
`informe-sesion-v88.md` §3.13. Lección v66 confirmada: nunca
redirigir la salida de `probes-v88b.py` (ni de sus sucesores).

**Sin incidencia de harness en v88:** sin reinicio de la VM, sin
pasada abortada; las dos pasadas completaron al primer intento
(`fin.txt` 19:44:00 y 19:49:57).

**Sin incidencia de fecha en v88:** analiza-sesion.py ya fija
`datetime(2026, 12, 7, …)` desde v44 (lección v44 aplicada) y la
sesión v88 corre el mismo día — los silencios salieron correctos
al primer análisis.

Detalle completo en
`cliente-local/sesion-v88/informe-sesion-v88.md` y
`silencio-189-v88.md`.
## 4. Bloque 3 — feed R2 + Clerk, septuagésima segunda ventana: sin cambios reales de cuerpo; `X-Clerk-Cell` AUSENTE en 6/6 (parpadeo de una ventana en v84)

Ventana 2026-12-07 19:45:01–19:45:18 UTC. 11/11 sondas ejecutadas
(sin cambios reales de cuerpo — byte-idéntico en 9/9 cuerpos,
cmp contra v88, redactados o no): sigue **3.5.4** (sin 3.5.5);
JWKS sigue sin rotar (73ª ventana, cuerpo `5d8dd15b`).

- **K01 JWKS** 450 B, sha `5d8dd15b` — LM Sun, 06 Dec 2026
  16:25:11 GMT (NUEVA generación que v87: Sun, 06 Dec 2026 15:18:50 GMT SEA),
  PoP DEN, HIT, **`Age: 107882`** (34 líneas); cuerpo
  byte-idéntico. **73ª ventana sin rotación.**
- **K02 environment** 9.510 B, sha raw `17a4a508` — LM Mon, 07 Dec
  2026 19:45:11 GMT (NUEVA generación que v87: 18:57:15 GMT SEA),
  PoP LAX, **`CF-Cache-Status: EXPIRED`**, sin `Age`
  (34 líneas; cuerpo redactado con diff 0
  contra v87).
- **K03 bundle** 5.125.12, 320.433 B, sha `905c8681`, mismo ETag
  `W/"1218d-47c6c05ddc6d9c4e"`, 23 líneas, `Cache-Control: public,
  max-age=31536000, s-maxage=31536000, immutable` (SIN `Expires:`,
  forma oscilante, ver §4 de
  `informe-feed-clerk-v88.md`), PoP DFW.
- **K08** `/sign-in` 404, 19 B, sha `b16e1576`, 26 líneas;
  **K09** `/oauth/authorize` 302, 74 B, sha `15591e66`, misma
  `Location`, 25 líneas.
- **K07** `/v1/client` 300 B, raw sha `56b2124b…` — solo cambia
  el id efímero (`client_3N9qsoDNYeJNh9nZfpCKypHgp9M` →
  `client_3N9wi5mSrG8ZzzONks9wyQMgjuc`) + timestamps
  (1796669839723 → 1796672714324). Normalizado (id→`client_<ID>`,
  `created_at`/`updated_at`→0, `sort_keys=True`) byte-idéntico
  (sha `7838f44486fed793` — mismo sha normalizado que en v49–v87),
  35 líneas, `CF-Cache-Status: DYNAMIC` (PoP DFW esta ventana — verificado en `K07-client.curl-headers`, no SJC).
  Detalle en
  `k07-efimero-v88.md`.
- **`X-Clerk-Cell` AUSENTE en v88** (0/6 respuestas Clerk),
  tras volver en v84 en 5/6 (valor `cell_01`) — fue un parpadeo de
  una sola ventana (ausente v38–v83, presente v84, ausente v85, ausente v86, ausente v87, ausente v88 — 4ª ventana consecutiva ausente).
  Se vigila en v89 si reaparece.
- Redacción: NEL + set-cookie redactados en 6/6 ficheros Clerk
  (líneas 34/34/23/35/26/25: K01 34 — HIT con `Age: 107882`;
  K02 34 — EXPIRED sin `Age`;
  K03 23 SIN `Expires:` (la forma oscila, ver
  `feed-clerk-v88/informe-feed-clerk-v88.md` §4); solo K07 tiene
  una línea `Authorization:` real redactada (1). **Redacción
  `Authorization:` aplicada por 55ª vez.**
- Comparación vs clon v87 (puerto 18097, PID 19604 del proceso
  `python3`, parado después por PID exacto; puerto libre):
  **16/16 idéntica a la comparación de v87**
  (`clon-comparacion-v88.json` vs `clon-comparacion-v87.json`, 0
  rutas distintas; solo cambia la etiqueta clon v86→v87). Las
  rutas del feed son byte-idénticas al real; las rutas Clerk dan
  el mismo 404 NestJS / 401 que en v87. Sin incidencia de
  ejecución en v88.

Trabajo en `feed-clerk-v88/` (scripts copiados de v87 con `sed`;
etiquetas actualizadas "clon v86"→"clon v87",
"dexter-clon-backend-v86"→"dexter-clon-backend-v87",
"Septuagésima primera"→"Septuagésima segunda"). Detalle en
`feed-clerk-v88/informe-feed-clerk-v88.md` y `k07-efimero-v88.md`.

## 5. Bloque 4 — verificación en vivo de `/health`: release sigue `fc04fdd`

2026-12-07 19:38:40 UTC: kortex-backend `/health` → 200,
`{"status":"ok","api_version":"v1","uptime_s":124580,"release":"fc04fdd"}`,
72 B.
`/widgets/health` sin clave → 401,
`{"ok":false,"error":"MISSING_API_KEY"}`, 38 B (cuerpo verificado
en v41). **Release sigue `fc04fdd`; sin parche en este punto.**
El clon sirve 72 B por diseño (uptime propio de 6 dígitos); el
real con uptime de 6 dígitos mide también 72 B — ver el comentario
de `health_body()` en server.py. (También verificado durante
v87, 18:52:36 UTC: uptime 121,807 s, mismo release.)

## 6. Bloque 1 (continuación) — claves de terceros (OpenAI/xAI/Clerk)

### OpenAI / xAI — cableadas en v76 y medidas en vivo (bloqueo por créditos + hallazgo 404); sin novedad en v88

**OpenAI y xAI llegaron durante v75** (OpenAI 12:38:24 UTC, xAI
12:47:12 UTC) y se cablearon en v76 (Bloque 1, ver §1). Medición
en vivo contra el clon v76 el 2026-12-07 13:25–13:26 UTC
(evidencia en `keys-check-v76/NOTA-cableado-v76.md`; los valores
NUNCA se reproducen). **Sin novedad en v88: sin créditos nuevos,
no se re-midió** (BLOQUE 1 de ENTRADA-v88.md):

- **OpenAI: clave VÁLIDA, cuenta SIN CRÉDITOS.** `GET /v1/models`
  → 200, 100 modelos, `gpt-4o-transcribe` presente, 10 modelos
  realtime (medido en v75). `POST /v1/audio/transcriptions`
  (`gpt-4o-transcribe`) → **429** `insufficient_quota` /
  `credit_balance_exhausted` ("You have no credits remaining") —
  y el clon v76 lo propaga como **502** en B108 y B111 (medido en
  vivo en v76, ver §1). B108 (STT real) y B111 (visión real) NO
  llegan a 200 hasta que javier añada créditos en
  platform.openai.com (billing). Sin créditos nuevos en v88, no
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
  novedad en v88: sin créditos nuevos, no se re-midió.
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
en v88** (sin cambio de plan de pago, no hay nada nuevo que
medir — veredicto v66). Queda el aviso: como el token pasó por
el chat, conviene **revocarlo/regenerarlo en el dashboard de
Puter** cuando javier pueda (avisar en el informe, no hacerlo
nosotros).

### Clerk

Rotación de la secret key de Clerk **pendiente**; `clerk.txt`
(283 líneas, md5 `fcf3fe6be55bb82100fcb1a3fa62f253`) sigue sin
cambio en v88 (misma clave, **sin rotación en v88; re-verificado
en v88**). Con la rotación, re-verificar la Backend API en v88.
La clave secreta vive en `~/workspace/dexter-clon/docs-servicios/.env.clerk`
(modo 600, 151 B) — valor NUNCA reproducido.

### Frontend API de Kortex

El override a la app de Kortex (`CLERK_PUBLISHABLE_KEY` /
`CLERK_APP_ID`) queda para v89, cuando javier decida.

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
B86/B78 implementados en v88: con `DISCORD_CLIENT_ID` /
`TWITCH_CLIENT_ID` el clon genera la authorize URL real (Discord
`identify guilds bot`; Twitch 32 scopes Dexter; state guardado y
validado en el callback — test_80/test_81 con IDs falsos). Las
redirect URIs del clon están registradas por javier en Discord y
Twitch (LISTO, v88); Kick sigue pendiente. Gaps G-08/G-09.

### Railway (trabajo del padre, contexto)

11 claves puestas (9 el 2026-12-07 01:31 CET + OPENAI_API_KEY y
XAI_API_KEY el 2026-12-07 13:54 CET por el padre, redeploy
`cc626e19…` SUCCESS, `/health` 200 verificado por el padre);
`/health` en Railway 200, release `fc04fdd` (verificado 19:38:40
UTC, uptime 124,580 s).

## 7. Parches aplicados (coordinador)

Herramienta: `aplicar-parche-v88.py` (derivado de
`aplicar-parche-v87.py`). **Backups `.v87` verificados**
(md5 idénticos al pre-parche: server.py `27f4400f…`,
test_server.py `df49aa4f…`, run_tests.py `6015ca1e…`, README.md
`1bf49603…`). El parche **NO se aplicó limpio al primer intento**:
el primer intento escribió `server.py`/`schema.sql`/`endpoints-estado.json` y FALLÓ en la inserción de test_80/test_81 (ancla `\nif __name__ == "__main__":\n unittest.main(verbosity=2)\n`, count=0 — el fichero tiene ~25 líneas en blanco entre `if __name__` y `unittest.main`); se restauraron los tres ficheros desde los backups `.v87` verificados por md5, se corrigió el ancla a `'\nif __name__ == "__main__":\n'` y el segundo intento fue LIMPIO (lección v88, ver §12). La ancla del historial se verificó antes de escribir el parche:
línea 610 de `server.py` con `silencio ≥189 s 63a vez
consecutiva`, única, termina en `sin cambio):` — lección v67/v87
aplicada; en v83 el primer intento falló porque la ancla llegó
con el texto v82 MAL, ver §12); la ancla del
historial es el final de la ÚLTIMA entrada (la v87, que termina
en `...sin cambio):`) — lección v67 aplicada).

P1 `server.py` (VERSION v87→v88 + entrada v88 en el comentario de
historial; 3.163 líneas; **versión con cambio: B86/B78 implementados**): B86 `GET /v1/discord/oauth/start` y B78 `POST /v1/auth/twitch/login-url` construyen la authorize URL real desde `DISCORD_CLIENT_ID` / `TWITCH_CLIENT_ID` (Discord `identify guilds bot`; Twitch los 32 scopes de Dexter; redirect URIs por defecto Railway con override por env; `state` aleatorio de 48 hex guardado en la tabla nueva `oauth_state`, TTL 600 s, un solo uso, validado en el callback con 400 `bad_state`; sin CLIENT_ID → 501 `sin_clave_configurada`); `schema.sql` pasa a 7 tablas del clon; `endpoints-estado.json` B78/B86 `persistido`→`501_sin_clave` (resumen `persistido` 158, `501_sin_clave` 6); `/__clon/info` expone `twitch_scopes_dexter` y `discord_scopes`. Sin créditos nuevos, no se re-miden los
endpoints de pago; B97/B109 siguen solo-proveedor y el realtime
Puter NO se cablea (NO APTO por plan de pago, §1). Sin cambio de
comportamiento por defecto salvo B78/B86 (sin claves, los mismos 501; con
claves, URL real en el start — ver §1).
La entrada v88 del historial registra B86/B78, los gaps 18,788/18,378 s AMBOS POR ENCIMA de 17,5 s (la clasificación v19 NO se reabre), la 2ª absoluta (b) +26,637 s VUELVE A LA BANDA tras caer por debajo por 0,110 s en v87b, el silencio 64ª vez
consecutiva y el `device_id` SE MANTIENE (`ceb68954…` 4ª/5ª pasada; sin reinicio nuevo de la VM).

P2: `endpoints.json` sin cambio (md5 `61fee774…`, 308 endpoints); `endpoints-estado.json` CAMBIA en v88 (md5 `be796012…`: B78/B86 `persistido`→`501_sin_clave`; resumen `persistido` 158, `501_sin_clave` 6, `real_local` 121, `no_http` 4, `externo_501` 14, `sin_implementar` 5)
(router 308; locales 285, sin_local 23; inferidos 143,
observados 165 — igual que en v42–v87).

P3 `tests/test_server.py` (**test_80/test_81 NUEVOS en v88**; bump de
18 literales de cabecera `dexter-clon-backend-v87→v88` + test_71
VERSION v88 + 18 comentarios "ya dice v87."→v88 — **en el MISMO
paso que el parche**, lección v65): test_80 (B86 Discord) y test_81 (B78 Twitch) con un segundo servidor con IDs/secrets FALSOS (nunca reales, patrón de test_74): start/login-url → 200 con `url` (host/path, client_id, redirect_uri Railway por defecto, `response_type=code`, scope, state de 48 hex); segunda llamada → state distinto; callback sin state → 400 `bad_state`; state desconocido → 400; callback con state bueno → 502 `upstream_error` (código falso rechazado por el proveedor; secreto nunca en la respuesta); reutilización del state → 400 `bad_state`; test_81 verifica además en `/__clon/info` los 32 scopes Dexter (primero/último) y que unión−Dexter son los 3 scopes solo-Kortex. test_78 (de v76) pinna OpenAI sin
créditos 429 → 502 `upstream_error` (mock local); test_79 (de v76) pinna
xAI 403 → 502. test_77 (de v67, matriz B109 sin token Puter)
sigue pinnando: suite principal server — sin claves,
`PUTER_AUTH_TOKEN` False en `/__clon/info` — B97 → 501
`OPENAI_API_KEY`; B109 sin purpose → 501 `XAI_API_KEY`; B109 con
purpose "transcri" → 501 `OPENAI_API_KEY`; el detalle nombra
SOLO la clave del proveedor real, nunca `PUTER_AUTH_TOKEN`.

P4 `tests/run_tests.py` (md5 `b58f5327…`, prosa
"endpoints-estado.json v87"→v88).

P5 `README.md` (md5 `790cb4c7…`, título v87→v88 + sección v88
con las cifras reales).

## 8. Cambios en v88 (ficheros)

- `server.py`: 3.163 líneas (v87: 3.009 — +154 líneas: B86/B78 + `oauth_state` + historial), md5
  `c1f6946a7b1634ea24bc717fa969228f`, sha256
  `9346a23674a2fb8140d8232242034667d4170854ad46296f006761c67a9e1c79`,
  `VERSION = "dexter-clon-backend-v88"` (línea 84), assert
  `len(ROUTES) == 308` (línea 690).
- `tests/test_server.py`: 3.774 líneas, md5
  `221468645e3221de22361b96a6458a3b`, 81 tests (test_01..test_81;
  test_80/test_81 nuevos en v88; test_78/test_79 de v76).
- `tests/run_tests.py`: md5
  `b58f532784509929b9b2f1cc6fd354b7`, prosa "endpoints-estado.json
  v88".
- `endpoints.json`: md5 `61fee7742ee39bcfd2896fa68baa8139` (308
  endpoints, sin cambio vs v42–v87).
- `endpoints-estado.json`: md5
  `be796012b9cc8efe5d7bfacdcfe25728` (B78/B86 `persistido`→`501_sin_clave` en v88).
- `README.md`: md5 `790cb4c721198670d800d0675653aadf` (título v88 +
  sección v88).
- `tests/RESULTADOS.md`: md5
  `b637c8a4701cf220b826e2b98f6deb4d` (133/133 PASS, ejecución del
  2026-12-07 20:08:29 UTC).
- Docs nuevos: `silencio-189-v88.md`, `k07-efimero-v88.md`,
  `cliente-local/sesion-v88/informe-sesion-v88.md`,
  `feed-clerk-v88/informe-feed-clerk-v88.md`,
  `replay-v11/resultados-replay-v88.json`, `aplicar-parche-v88.py`,
  `ENTRADA-v88.md` (+ `keys-check-v76/NOTA-cableado-v76.md`,
  vigente, del cableado medido en v76).
- (`tools/deriva-package-v88.py` y `tools/package-v88.py` quedan
  en disco, fuera del ZIP — como package-v87.py en v87.)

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

**133/133 PASS, 0 FAIL** (`python3 tests/run_tests.py`, ejecución
post-parche del 2026-12-07 20:08:29 UTC): 81 servidor
+ 28 realtime + 24 STRICT_AUTH. **test_80/test_81 NUEVOS en v88**
(B86 Discord / B78 Twitch: authorize URL real con IDs falsos, state guardado/validado, callback 400 `bad_state` / 502 `upstream_error` — ver §7 P3).
(test_78/test_79 de v76 siguen pinnando: test_78 OpenAI sin
créditos 429 → 502 `upstream_error`, mock local; test_79 xAI
403 → 502). test_77, de v67, matriz B109 sin token Puter — ver
§7 P3.

## 10. Replay clon vs sondeo (post-parche)

`replay-v11/replay.py` (arranca/para el clon en 18081 dev y 18082
strict) contra el servidor v88 post-parche:

- **strict: 273 EXACTO / 5 DIVERGENTE / 18 NO_COMPARABLE** (de
  296 filas; server sha256 v88 `9346a236…` vs v87 `a18f8435…`).
- **dev: 115 EXACTO / 163 DIVERGENTE / 18 NO_COMPARABLE** (de 296
  filas).
- Frente a v87 (strict 273/5/18, dev 115/163/18): **SIN CAMBIOS
  de clase** (0 filas cambian de clase, comparadas una por una
  por índice (id, modo), 590 claves; 51 filas difieren solo en
  `sha_clon` con mismo status y mismos bytes — contenido dinámico,
  50 en dev + H01 en strict; **H01 en strict tiene sha DISTINTO**
  (`70c92308…` en v88 vs `28008f48…` en v87 — la petición H01 strict del replay
  cayó en distinto segundo de `uptime_s`);
  1 strict sha-only; en v87 habían sido 49 filas (48 en dev + H01 en strict, sha DISTINTO `28008f48…` vs `70c92308…` en v86) — la
  lista de ids es la de v87 más B86 y H01 en dev (50 en dev: B02, B03,
  B107, B109, B113, B114, B115, B116, B120, B125, B127, B132,
  B133, B137, B138, B141, B163, B172, B183, B184, B185, B195,
  B196, B201, B210, B211, B212, B214, B223, B228, B233, B247,
  B252, B31, B53, B56, B57, B62, B63, B64, B78, B80, B83, B84, B86,
  B88, B90, B96, B99, H01; strict: H01)); las 5 divergencias strict
  restantes son todas confirmadas/correctas (H01, H05, H06, T04,
  U01a — §2.3, 0 gaps reales). B90 strict sigue EXACTO (el replay
  normaliza el ticket). B270/B271/B272 no aparecen en el replay
  (sin referencia de sondeo). Las cifras no son forzadas.
- El replay se ejecutó **una vez** en v88, contra el servidor v88
  post-parche (273/5/18) — el bump de versión no cambia ninguna
  clase (sin claves en el replay, los mismos 501/502; B78/B86 cambian solo su `sha_clon` en dev: placeholder → URL real con state efímero).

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
  B97/B109 en vivo. Re-medir en v89 si javier añade créditos
  (OpenAI) o compra créditos/licencias (xAI). (B97 solo-OpenAI,
  B109 solo-xAI; purpose `transcri`: OpenAI.)
- **Rotación de las claves OpenAI/xAI** — pendiente (pasaron por
  el chat; rotarlas en el panel de OpenAI / consola de xAI cuando
  javier pueda). Sin novedad en v88.
- **Rotación de la secret key de Clerk** — pendiente (clerk.txt
  283 líneas, md5 `fcf3fe6be55bb82100fcb1a3fa62f253`, sin rotación
  en v88; re-verificado en v88). Con la rotación, re-verificar la
  Backend API en v88.
- **Revocación del token de Puter** — pendiente (pasó por el
  chat; revocarlo/regenerarlo en el dashboard de Puter cuando
  javier pueda).
- **Frontend API de Kortex** — queda para v89, cuando javier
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

- `device_id` **SE MANTIENE en v88: `ceb68954…` 4ª/5ª pasada**
  (CAMBIA en v86: (a) `f51f922c…` 17ª pasada, (b) `ceb68954…` 1ª pasada; reinicio de la VM ~18:17:28 UTC en v86; `/etc/machine-id` regenerado, nuevo valor `5082a588…` con mtime 18:17:28; uptime 5 min a las 18:23:06 UTC; causa verificada por 6ª vez en v86; sin reinicio nuevo en v88, uptime 1:33 a las 19:50:26 UTC). En v89:
  ¿se mantiene `ceb68954…` 6ª/7ª pasada? La 2ª absoluta (b) **VUELVE A LA BANDA** en v88b (+26,637 s, a 1,297 s del borde inferior) tras caer por debajo por 0,110 s en v87b.
- **Gaps 18,788/18,378 s POR ENCIMA de 17,5 s** — la
  clasificación v19 NO se reabre en v88; la 1ª consulta (a) +8,370 s y la (b) +8,259 s quedan en rango; el mínimo de 1ª consulta sigue +6,203 s (v87b); el mínimo de
  gap de la serie sigue 15,673 s (v86b). Se vigila en v89: si un gap futuro vuelve a caer por debajo de 17,5 s, re-examinar con el
  método de v19 §3.6, como en v82b, v85a y v86b.
- B73, B91, B48, B146, B57, B104, B196, B47/B48: sin evidencia
  nueva en v88. Callbacks OAuth: B86/B78 implementados en v88 (URL real); canje real pendiente de la autorización de javier.
- Twitch/Discord: redirect URIs registradas por javier en v88 (LISTO); Kick: redirect URI pendiente de registro. Sin tokens en el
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
  en v88 (0/6 — parpadeo de una ventana en v84; 4ª ventana consecutiva ausente). JWKS: 73ª ventana sin rotación en v88 (cuerpo
  `5d8dd15b`); se vigila la 74ª ventana en v89.

## 12. Incidencias

- Parche v88 **NO aplicado limpio al primer intento**; la ancla del
  historial se verificó antes de escribir el parche (línea 610 de
  `server.py` con `silencio ≥189 s 63a vez consecutiva`, única,
  termina en `sin cambio):` — lección v67/v87 aplicada; en v83 el
  primer intento falló porque la ancla llegó con el texto v82 MAL).
  El primer intento escribió `server.py`/`schema.sql`/`endpoints-estado.json` y FALLÓ en la inserción de test_80/test_81 (ancla `\nif __name__ == "__main__":\n unittest.main(verbosity=2)\n`, count=0 — el fichero tiene ~25 líneas en blanco entre `if __name__` y `unittest.main`); se restauraron los tres ficheros desde los backups `.v87` verificados por md5 y se corrigió el ancla a `'\nif __name__ == "__main__":\n'`; el segundo intento fue LIMPIO.
  **Lección v88:** la ancla del historial es el final de la
  ÚLTIMA entrada (la v87, que termina en `...sin cambio):`) —
  verificar el texto REAL de la línea antes de escribir el parche
  (lección v67); backups `.v87` verificados (md5 idénticos al
  pre-parche: server.py `27f4400f…`, test_server.py `df49aa4f…`, run_tests.py `6015ca1e…`, README.md `1bf49603…`). El script de parche se escribió a mano (espejo de v87) con reps de un solo paso v87→v88 (lección v87: el intercambio en dos pasos colisiona en `VERSION`) — el parche se aplicó limpio al segundo intento. **Lección v88 (generador principal):** `gen-deriva-informe-v88.py` se escribió a mano (espejo de v87) con placeholders `@@N88@@`/`@@U88@@` propios, para evitar la colisión de la lección v87. Para derivar el generador de v89 hay que renombrar primero los placeholders existentes `@@N88@@`→`@@N89@@` y `@@U88@@`→`@@U89@@` antes del paso v88→`@@N88@@`.
- **Montaje en v88:** `sesion-v88` se montó directa
  desde `sesion-v87` (rsync excl. `logs/`, `*.db`, `informe-sesion-v87.md`); el renombre en bloque con `for f in *v87*` también renombró `app-update.yml.v87-backup`/`v87-prod-used` y `deriva/fix/gen-deriva-informe-v87.py` — se renombraron de vuelta a v87; solo los 8 scripts conservan nombres v88. **Sin incidencia de harness en v88:** sin reinicio de la VM, sin pasada abortada; las dos pasadas completaron al primer intento (`fin.txt` 19:44:00 y 19:49:57). Las cifras de v88 son las de esas pasadas, todas medidas en mi ejecución. (El
  `diff` de `find` del montaje se verificó: solo los renombres esperados + los ficheros históricos renombrados de vuelta; el `sed` correcto es
  `v87→v88` + `V87→V88`: un `s/v87/V88/g` genera nombres
  `V88` espurios y un diff falso.)
- 2ª absoluta (a) **+27,158 s EN BANDA** (a 1,818 s del borde
  inferior). Solo observación (decisión v24; gap (a) 18,788 s).
- 2ª absoluta (b) **+26,637 s EN BANDA** (a 1,297 s del borde inferior) — **VUELVE A LA BANDA** tras caer por debajo por 0,110 s en v87b (6ª vez tras v39b, v52b, v72b, v75b y v78b). Solo observación (decisión v24; gap (b) 18,378 s — ver §3.1).
- **Gaps 18,788/18,378 s POR ENCIMA de 17,5 s — la clasificación v19 NO se reabre
  en v88** (no se re-examina en §3.3): el trigger de
  v19 §3.6 no se cumple en ninguna pasada; 1ª consulta (a) +8,370 s y (b) +8,259 s en rango (6,203–14,843 s) — el mínimo de 1ª consulta sigue +6,203 s (v87b), sin nuevo mínimo ni máximo; jitter de arranque, sin efecto; sin parche. El mínimo de gap de la serie sigue 15,673 s (v86b). La 2ª absoluta
  (b) VUELVE A LA BANDA de observación 25,34–30,00 s
  (a 1,297 s del borde inferior) tras caer por debajo en v87b (decisión v24).
- Latencias en rango, sin outlier: (a) ui-updates 405,0 ms /
  access/status 156,6 ms; (b) ui-updates 320,5 ms / access/status
  285,6 ms. El máximo de la serie sigue 753,8 ms de v82b.
- `device_id` **SE MANTIENE en v88: `ceb68954…` 4ª/5ª pasada**:
  sin reinicio nuevo de la VM en v88 (`/etc/machine-id` sigue
  `5082a588…` con mtime 18:17:28; uptime 1:33 a las 19:50:26 UTC). La función
  exacta de derivación sigue sin verificar. G-13 sigue abierto
  (causa verificada por 6ª vez en v86, estabilidad en curso con el
  valor actual, 4ª/5ª pasada).
- Sondas (b) en **UNA sola ejecución** (lección v66): `python3
  probes-v88b.py` sin redirigir — 13/13, shas idénticos a v87b;
  diff normalizado 0 salvo las etiquetas v87b→v88b (los contadores
  RL coinciden, `remaining` 599, `reset` 60 — bucket fresco).
  El log del clon (b) tiene 28 líneas (2 [key] + 1 arranque + 1 sonda manual `GET /health` previa, 19:46:21.756,
  mía) y la DB tiene 2 filas `sesion_acceso` (no 3).
- Puter realtime: **no re-probado en v88** — el veredicto de v66
  sigue vigente (sin cambio de plan de pago, no hay nada nuevo
  que medir).
- Log del clon (a) con 19 líneas (igual que v87a): una sola sonda
  manual `GET /health` previa (19:40:22.999) + 12 sondas + 5
  sesión + 1 arranque. La (b) 28 líneas (2 [key] + 1 arranque + 1 sonda
  manual `GET /health` 19:46:21.756 + 13 sondas + 5 sesión + 6 AutoBlur post-sesión).
- Clon 18097 arrancado con `&` y redirección directa a fichero
  (`> feed-clerk-v88/logs/logs-compara-v88.log 2>&1`, PID 19604
  del proceso `python3`, parado después por PID exacto; puerto
  libre). Sin `| tee | head` (lección v49 aplicada).
- Texto heredado **CORREGIDO en v88**: la cabecera de
  `run-sesion-v88.sh` / `run-sesion-v88b.sh` y de
  `probes-autoblur-v88b.py` ya dice "(clon v87, …)" — el sed
  adicional `s/clon v86/clon v87/g` se aplicó a los 8 scripts de
  sesión al derivarlos (lección v62/v64 aplicada). El clon real de
  v88 es v87 (`server.py` md5 `27f4400f3416aaf2b29f4c9b822bb594`
  verificado al arrancar cada pasada y al final).
- V mayúscula bien desde el montaje: el sed de sesión se aplicó
  en dos pasadas (V87→V88 y v87→v88), así que los directorios
  `logs/V88-passthrough/` y `logs/V88b-passthrough/` nacieron con
  el nombre correcto (lección v46 aplicada, sin renombre manual).
- Comparación clon 18097: el clon se arrancó con `&` en
  `muse.exec`; el proceso `python3` quedó vivo (PID 19604,
  verificado con `ss -ltnp`) y se paró después por PID exacto;
  puerto 18097 libre verificado. La DB del clon de comparación va
  en el workspace (`feed-clerk-v88/logs/compara-v88.db`), nunca
  en /tmp (lección v73: el arranque erróneo con `--db
  /tmp/nonexistent` en v73; sin stages vNNN ni rojo en /tmp, verificado en v88).
- Multiset Electron sin ordenar muestra reordenación de líneas
  (orden asíncrono de Chromium entre ejecuciones); la comparación
  canónica es ordenada (`normaliza-electron.py` + `LC_ALL=C sort`):
  0 diff (a) vs (b) y vs v87 salvo las 4 líneas de ruta.
- Replay v88: 51 filas difieren solo en `sha_clon` vs v87 (50
  en dev + H01 en strict, sha DISTINTO `70c92308…` vs `28008f48…` en v87; 1 strict sha-only).
  0 cambios de clase.
- K01 NUEVA generación Sun, 06 Dec 2026 16:25:11 GMT DEN HIT con Age 107882
  (v87: Sun, 06 Dec 2026 15:18:50 GMT SEA HIT con Age 105006) con el mismo
  cuerpo sha `5d8dd15b` (el fichero de cabeceras sigue en 34
  líneas); K02 NUEVA generación 19:45:11 GMT LAX EXPIRED sin `Age`
  (v87: 18:57:15 GMT SEA HIT sin `Age`) (el fichero de
  cabeceras sigue en 34 líneas; el cuerpo redactado tiene diff 0
  contra v87). Sin rotación JWKS (73ª ventana). K03: cabeceras en
  la forma de 23 líneas SIN `Expires:` en v88 — `Cache-Control:
  public, max-age=31536000, s-maxage=31536000, immutable`, sin
  `Expires:`, cuerpo byte-idéntico (sha `905c8681…`) — el fichero
  de cabeceras sigue en 23 líneas (forma oscilante).
- Sondas (b) con `python3`, no con bash: `probes-v88b.py` se
  invocó directamente con `python3` (lección v61 aplicada, sin
  rc=2 de v61) — 13/13 sondas, diff normalizado 0 contra v87b
  (salvo las etiquetas v87b→v88b; los contadores RL coinciden por
  la ejecución única en bucket fresco, §3.13).
- **Sin re-medición en vivo en v88** (sin créditos nuevos; BLOQUE 1
  de ENTRADA-v88.md) — el cableado medido en v76 sigue vigente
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
- **Lecciones v88 de deriva (para v89):** el `device_id` SE MANTIENE en v88 (`ceb68954…` 4ª/5ª pasada; sin reinicio nuevo de la VM; machine-id `5082a588…` con mtime 18:17:28) — el Seguimiento del veredicto, §3.11 y §3.12 llevan el mantenimiento explícito en `deriva-informe-v88.py` (no desplazar "2ª/3ª pasada" sin el cambio de valor; en v89 vigilar la 6ª/7ª pasada); el log del clon (b) tiene 28 líneas CON sonda manual `GET /health` previa (19:46:21.756, mía — no asumir 27) y el desglose es 2 [key] + 1 arranque + 1 sonda manual + 13 sondas + 5 sesión + 6 AutoBlur; K01 HIT con `Age: 107882` mantiene el fichero de cabeceras en 34 líneas (no asumir 35); K02 EXPIRED sin `Age` mantiene el fichero de cabeceras en 34 líneas (no asumir 36); K03 en la forma de 23 líneas SIN `Expires:` (no asumir 24); la (b) VUELVE A LA BANDA en v88b (a 1,297 s del borde inferior) tras caer POR DEBAJO en v87b (por 0,110 s, 6ª vez tras v39b, v52b, v72b, v75b y v78b) — el veredicto Gap y §3.4 llevan el texto explícito; **los gaps 18,788/18,378 s quedan POR ENCIMA de 17,5 s — la clasificación v19 NO se reabre en v88 (no escribir "REABIERTA")**; la 1ª consulta (a) +8,370 s y (b) +8,259 s quedan en rango; el mínimo de 1ª consulta sigue +6,203 s (v87b), sin nuevo mínimo ni máximo; las latencias están en rango, sin outlier (el máximo de la serie sigue 753,8 ms de v82b); el multiset (a)/(b) vs v87 difiere en 4 líneas de ruta (no 2); las filas G-13 de §2.1/§2.2 se arreglan con reps de FILA COMPLETA; las cabeceras §2a/§2b del informe de sesión de v87 llevaban las horas y PID reales de v87 (la lección v87 se aplicó — no se repitió el defecto de v75); **corrección v87 (se mantiene en v88):** la entrada v69b de §3.4 del informe de sesión decía "segundo valor (b) más ajustado" — es TERCERO tras v55b +25,360 s y v82b +25,400 s (en informe-v87.md §3.1 ya estaba bien); el `bump()` del generador AST solo maneja v87→v88 y v86→v87 (no v85): produce artefactos `v85→v87` donde debe decir `v86→v87` (cabecera de versión de sondas, §1a diff), la lista de §3.1 pierde v86 (re-insertar `v86`) y el mínimo de 1ª consulta queda atribuido `de v86b` cuando es `de v87b`; **LECCIÓN v88 (nueva):** el parche NO se aplicó limpio al primer intento — el primer intento escribió `server.py`/`schema.sql`/`endpoints-estado.json` y falló en la inserción de test_80/test_81 (ancla con count=0: ~25 líneas en blanco entre `if __name__` y `unittest.main`); se restauraron los tres ficheros desde los backups `.v87` verificados por md5 y se corrigió el ancla; el segundo intento fue limpio. Verificar la ancla de inserción de tests ANTES de escribir el parche (grep del texto real); **LECCIÓN v88 (generador principal):** `gen-deriva-informe-v88.py` se escribió a mano (espejo de v87) con placeholders `@@N88@@`/`@@U88@@` propios para evitar la colisión de la lección v87. Para derivar el generador de v89 hay que renombrar primero los placeholders existentes `@@N88@@`→`@@N89@@` y `@@U88@@`→`@@U89@@` antes del paso v88→`@@N88@@`. (El generador de sesión usaba `@@N84@@` y no tuvo este problema.); "lección v66", "lección v67", "lección v68", "lección v69", "lección v70", "lección v71", "lección v72", "lección v73", "lección v74", "lección v75", "lección v76", "lección v77", "lección v78", "lección v79", "lección v80", "lección v81", "lección v82", "lección v83", "lección v84", "lección v85", "lección v86" y "lección v87" deben protegerse del desplazamiento (siguen siendo v66/v67/v68/v69/v70/v71/v72/v73/v74/v75/v76/v77/v78/v79/v80/v81/v82/v83/v84/v85/v86/v87).
- **CORRECCIONES v88:** la entrada v69b de §3.4 del informe de
  sesión de v85 decía "segundo valor (b) más ajustado de la serie"
  — es TERCERO tras v55b +25,360 s y v82b +25,400 s (en
  informe-v85.md §3.1 ya estaba bien: "tercer valor (b) más
  ajustado"); en v86 quedó corregida. **Verificación v88 (norm-v87):** los ficheros `logs/norm-v87a.txt` y `logs/norm-v87b.txt` YA existían en `sesion-v87/logs/` (creados en v87 a las 18:58 y 19:03, 7.070 B cada uno) — v87 §5 no afirmaba nada falso sobre ellos; no hubo creación retroactiva en v88. Las cabeceras §3.1 y §4 del
  informe v87 ya llevaban los valores reales de v87 (verificado:
  §3.1 "+28,137/+25,230", §4 "septuagésima primera ventana (71ª
  ventana)"); lo único que se actualiza por rango es
  "v42–v86"→"v42–v87" (§7/§8). "lección v66"–"lección v87" deben
  protegerse del desplazamiento (siguen siendo
  v66/v67/v68/v69/v70/v71/v72/v73/v74/v75/v76/v77/v78/v79/v80/v81/v82/v83/v84/v85/v86/v87).
- Docker: bloqueado en esta VM (documentado, no reintentado sin
  cambio de entorno).

## 13. Integridad de v1–v87 (re-verificada en v88)

Re-verificación 2026-12-07 ~20:13 UTC, con `zipfile.testzip()` en
memoria sobre los 87 ZIPs (v1–v41 sufijo 20261206, v42–v87 sufijo
20261207): **87/87 OK, 0 corruptos**. Captura total intacta:
`dexter-captura-total-20261206.zip`, 5.708.831 B, md5
`40be5a21ea2320a7385cd65d7e3f3154`, testzip OK, 1.505 archivos.
v87 intacto: `dexter-clon-backend-v87-20261207.zip`, 8.011.833 B,
md5 `bda42c357278b27785c8d68eb08b008b`. v81 intacto: `dexter-clon-backend-v81-20261207.zip`, 7.342.567 B,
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
re-verificados en v88, sin cambios desde v38):
`dexter-captura-pro.mitm` `daf34215…`, `mi-uso-trafico.mitm`
`a51ee93f…`, `dexter-directo.mitm` `5e318030…`.

## 14. Empaquetado

ZIP `~/workspace/your_files/dexter-clon-backend-v88-20261207.zip`,
generado por `tools/package-v88.py` (derivado de
`tools/package-v87.py` con `tools/deriva-package-v88.py`).
Contiene server.py v88 (md5 `c1f6946a7b1634ea24bc717fa969228f`,
sha256
`9346a23674a2fb8140d8232242034667d4170854ad46296f006761c67a9e1c79`,
3.163 líneas), tests/ (RESULTADOS.md, 133/133 PASS), informe-v88.md
(este informe, completo, sin placeholders), INDICE.md,
MD5SUMS.txt, endpoints.json (308), endpoints-estado.json, los 7
docs nuevos de v88 (silencio-189-v88, k07-efimero-v88,
informe-sesion-v88, informe-feed-clerk-v88,
resultados-replay-v88.json, aplicar-parche-v88.py,
ENTRADA-v88.md) + `keys-check-v76/NOTA-cableado-v76.md` (vigente,
del cableado medido en v76)
+ `docs-servicios/INFORME-servicios.md` y `.env.example`
(sanitizados) + `docs-servicios/integracion-kortex-v41.md` y
`verificacion-clerk-v41.md`, `verificacion-tts-inworld-v42.md`,
`ENTRADA-v88.md` y **ENTRADA-v89.md DENTRO del ZIP** (lección v40:
en v40 la siguiente ENTRADA faltaba), y la herramienta de parche
v88. Verificación: `unzip -t` limpio (sin errores),
`zipfile.testzip()` OK en memoria, informe dentro del ZIP
completo (sin placeholders — verificado por lectura directa del
contenido del ZIP, byte-idéntico al de disco) y ENTRADA-v89.md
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
