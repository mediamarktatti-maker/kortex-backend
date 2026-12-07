# Informe v60 — clon Dexter backend

## Resumen

v60 es una versión **de verificación, SIN cambio de comportamiento**
(router **308/308**, tests **124/124 PASS**): **§ GAPS A CERO delta
v60: cerrados 0, nuevos 0, quedan 20 de 25** — todos los restantes
están bloqueados por cuenta/claves/decisión de javier, y ninguno
puede cerrarse sin esa evidencia. Sesión 3.5.4 vs clon v59,
DUR=195: **sin regresión, silencio ≥189 s en ambas pasadas (36ª
vez consecutiva)**; gaps 18,635/18,905 s (en rango; mínimo de la
serie sigue 17,539 s de v24a). El `device_id`/`install_id` **SE
MANTIENE en `5ed50dbd036fef0b03a9568c2b93cb87`** (11ª/12ª pasada
consecutiva con el nuevo valor; causa del cambio verificada en
v55, derivación exacta pendiente — **G-13 sigue abierto**). La 2ª
consulta absoluta (a) **SIGUE EN BANDA** (+27,663 s, a 2,323 s
del borde inferior; v59a +25,998 s, a 0,658 s) y la (b)
**sigue en banda** (+26,133 s, a 0,793 s del
borde inferior) — solo observación,
decisión v24.
Feed + Clerk, 44ª ventana: **sin cambios reales de cuerpo**
(3.5.4; JWKS 45ª ventana sin rotación), pero **`X-Clerk-Cell`
sigue AUSENTE** (23ª ventana consecutiva); K03 se mantiene en 24
líneas (el reordenamiento de v59 persiste).
`/health` en vivo sigue `fc04fdd` (05:42 UTC, uptime 56.788 s, 71 B; re-chequeado 05:53 UTC,
uptime 57.487 s). **OpenAI y xAI siguen
sin llegar.** El replay strict se mantiene en **273/5/18** (las 5
divergencias restantes son todas confirmadas/correctas, 0 gaps
reales; 0 cambios de clase vs v59; 50 filas difieren solo en
`sha_clon`, mismos 49 ids + 1 strict sha-only, H01 por el
`uptime_s` del clon, como en v54/v55/v58/v59). **Texto heredado "(clon v58,
…)" de los scripts de sesión CORREGIDO a "(clon v59, …)"**
(lección v59).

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

**Actualizaciones de javier durante v60 (fuera del backend, trabajo
del padre, se recogen como contexto):** ninguna nueva en v60.
Railway sigue EN VIVO (kortex-backend, release `fc04fdd`,
despliegue 01:22 CET; 9 claves puestas 01:31 CET — **faltan solo
OPENAI_API_KEY y XAI_API_KEY**); el builder del .exe sigue
corriendo en paralelo. Ninguna cambia el backend v60.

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

## 1. Bloque 1 — versión de verificación (SIN cambio)

v60 no cierra ningún gap: los 20 restantes están todos bloqueados
por evidencia que solo javier puede dar (cuenta Pro de pago +
horas compradas, `OPENAI_API_KEY`/`XAI_API_KEY`, client secrets +
redirect URIs + `code` real, tráfico autenticado, decisión G-23)
— G-13 avanza en estabilidad (el `device_id` se mantiene en
`5ed50dbd…` 11ª/12ª pasada, §3.12) pero NO se cierra: la derivación
exacta sigue sin verificar. El único cambio de código es el bump de versión
(VERSION v59→v60 + entrada v60 en el historial de `server.py` +
19 literales y 18 comentarios en `tests/test_server.py` + prosa en
`tests/run_tests.py` + título y sección v60 en `README.md`),
aplicado limpio al primer intento con `aplicar-parche-v60.py`
(backups `.v59` verificados por md5). Ningún handler, ninguna
ruta, ningún cuerpo cambia: `endpoints.json` y
`endpoints-estado.json` sin cambio (md5 `61fee774…` / `1c19b126…`,
iguales a v42/v43/v44/v45/v46/v47/v48/v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59).

## 2. GAPS A CERO — delta v60 (sección permanente desde v42)

Medido 2026-12-07 05:57 UTC sobre el estado v60
(`endpoints.json` md5 `61fee774…`, `endpoints-estado.json` md5
`1c19b126…`, `replay-v11/resultados-replay-v60.json`, 592 filas,
`server.py` sha256 `a55830ff…`). Delta en v60: **cerrados 0**;
**nuevos 0**. Quedan **20 gaps itemizados abiertos** de 25.

### 2.1 Resumen medido

| Categoría | Medida v60 | Fuente |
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
| Gaps cerrados en v60 | **0** | §2.6 |
| Endpoints observados sin implementar (backend) | **0** | §2.2 |
| `device_id` sin verificar (derivación exacta) | **1** (G-13, causa verificada, valor estable 11ª/12ª pasada) | §2.2 |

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
| G-13 | `device_id`/`install_id` `5ed50dbd…` | **Valor ESTABLE 11ª/12ª pasada en v60** (causa del cambio verificada en v55: reinicio VM 04:10:11 UTC regeneró `/etc/machine-id`; el cliente re-deriva el id en cada arranque); **función exacta de derivación NO VERIFICADA** (sha256/md5/sha1 y uuid5 no reproducen el valor; `main.js` no contiene la generación) | Derivación exacta (renderer del cliente) o tráfico que la discrimine |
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

**5 DIVERGENTE en strict** (de 296 filas; `resultados-replay-v60.json`).
Las 5 son **confirmadas/correctas — 0 gaps reales** (idénticas a v59):

| Fila | Real | Clon | Veredicto |
|---|---|---|---|
| H01 `GET /health` | 200, 72 B, release `8effdc3` | 200, 72 B, release `fc04fdd` | **Confirmada/correcta: referencia del replay desactualizada** (el sondeo es anterior al redespliegue; el vivo actual es `fc04fdd`, verificado en v60) — no es gap del clon |
| H05 `GET /widgets/health` | 200, 81 B | 401, 38 B | **Confirmada/correcta: otro host** (`dexter.up.railway.app`, hoy dado de baja); en el host backend el 401 es correcto |
| H06 `GET /widgets/health` | 200, 81 B | 401, 38 B | **Confirmada/correcta: otro host** (`widgets.up.railway.app`, hoy dado de baja) |
| T04 `GET /cdn-cgi/trace` | 200, 266 B | 401, 38 B | **Confirmada/correcta: fuera del backend** (endpoint de diagnóstico Cloudflare, no del backend Dexter) |
| U01a `GET /updater/latest.yml` | 200, 357 B, sha `b02433fc…` | 200, 357 B, sha `dcee3111…` | **Confirmada/correcta: referencia desactualizada** (el vivo actual es `dcee3111…`, byte-idéntico al clon — feed v60) |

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

**0 cambios de clase vs v59** (590 claves comparadas una por una,
por índice (id, modo); 592 filas con B264 duplicado por modo).
50 filas difieren solo en `sha_clon` con mismo status y mismos
bytes (contenido dinámico: timestamps/UUIDs generados en cada ejecución; v59: 50 filas, 49 ids — en v60 los mismos 49 ids, 49 filas, **más 1 strict
sha-only, H01** — el `uptime_s` del clon no coincidió en esta ejecución en
ambos modos, como en v54/v55/v58/v59; en v57 había 0 strict sha-only, H01).
Sin regresión.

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

### 2.6 Cerrados en v60 (0)

Ninguno. Los 20 gaps restantes están todos bloqueados por
evidencia que solo javier puede dar (ver §2.2), salvo G-13, que
**avanza en estabilidad** (el `device_id` se mantiene en
`5ed50dbd…` 11ª/12ª pasada en v60, tras el cambio verificado en
v55; la derivación exacta sigue sin verificar, así que el gap
sigue abierto). La lista no encoge esta versión por falta de
evidencia nueva para el resto, no por falta de trabajo: sesión,
feed, replay y tests se re-verificaron completos y sin regresión.

### 2.7 Bloqueados por cuenta/claves de javier (resumen)

G-01–G-05 (AutoBlur, Pro de pago + horas), G-06/G-07 (OpenAI),
G-08/G-09 (client secrets Discord/Twitch + redirect URIs +
`code` real), G-19 (Pro de pago), G-15–G-18/G-20 (tráfico
autenticado), grupo de 118 (tráfico autenticado), rotación de la
secret key de Clerk (pasó por el chat — ver §6). Todos quedan en
la lista hasta que llegue la evidencia; **ninguno se da por
cerrado sin ella**.

## 3. Bloque 2 — sesión packed 3.5.4 vs clon v59 (dos pasadas, DUR=195)

Setup: `cliente-local/sesion-v60/` copiado de sesion-v59 con
`rsync -a --no-owner --no-group` (lección v38 aplicada desde el
montaje: `diff` de `find` idéntico salvo los renombres v59→v60 — se
escribe fresco en v60, asar md5
`a33e5397c9acb2d3104e779c8694d2d7`, binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a`). Scripts renombrados con
`sed -i` (sin `sed > mismo-fichero`; esta vez en DOS pasadas,
`V59→V60` y `v59→v60`, así que la `V` mayúscula de
`V60-passthrough` quedó bien desde el montaje — lección v46
aplicada, sin renombre manual). **Texto heredado "(clon v58, …)"
CORREGIDO a "(clon v59, …)"** con `sed s/clon v58/clon v59/g`
sobre los 8 scripts de sesión (lección v59 aplicada; también el
comentario "Clon v58 propio" → "Clon v59 propio" en
`start-clon-v60.sh` / `start-clon-v60b.sh`). `logs/` creado en el montaje
ANTES de arrancar el clon (lección v43 aplicada: el `tee` funcionó
a la primera). `app-update.yml` cambiado a
`http://127.0.0.1:18087/prod` antes de la pasada (a) y restaurado a
`/updater` después de la (b) (`diff` limpio contra
`app-update.yml.v60-backup`). `sesion-v59/` intacto (solo
`logs/tmp/norm-v59a.txt` y `norm-v59b.txt` leídos para la
comparación de multisets).

- **Pasada (a) 05:43:17–05:46:50 UTC** (clon v59 PID 20238, sin clave):
  1er manifiesto +9,028 s, 2º +27,663 s, **gap 18,635 s**; silencio
  **[203,187, 204,187] s**; última línea Chromium +200,165 s tras el último
  POST; Electron vivo en los 14 muestreos; `device_id`/`install_id`
  **5ed50dbd… (SE MANTIENE, 11ª pasada)**. Sondas (a) 12/12 con los valores de v59
  (diff normalizado 0 salvo la cabecera de versión v59→v60 y los
  `x-request-id` efímeros).
- **Pasada (b) 05:47:48–05:51:22 UTC** (clon v59 PID 20955, CON la clave
  fallback real extraída de main.js solo en memoria, sha256[:8] `933ad702`,
  longitud 14, valor nunca mostrado — mismo método que el sondeo
  `get_api_key()`): 1er manifiesto +7,228 s, 2º +26,133 s,
  **gap 18,905 s**; silencio **[205,237, 206,237] s**; última línea Chromium
  +202,689 s; Electron vivo en los 14 muestreos; `device_id`
  **5ed50dbd… (12ª pasada consecutiva)**. Sondas (b) 13/13 (shas idénticos a v59b;
  diff normalizado 0).
- Ambas: manifiesto OTA ×2 (65.621 B, md5 `236079a2…`), `ui-updates` 200 con
  `app_version` 3.5.4, `channel: "prod"`, `reason: 'main_mismatch'`,
  364 ficheros, 52.408.703 bytes; `access/status` 200, 48 B exactos;
  `electron.log` 94 líneas, `proxy.ndjson` 7 eventos; 26 líneas ERROR,
  0 sentry, `music warmup skipped` 1; AutoBlur en frío 0 intentos.
  `state.json` final:
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`.
  Multiset Electron (a) vs (b) 0 líneas (ordenado); vs v59a/v59b idéntico salvo las 3
  líneas de ruta (sesion-v59→sesion-v60) — comparado con
  `normaliza-electron.py` + `LC_ALL=C sort`. Eventos proxy idénticos (7 en ambas, normalizados).
  Gap mínimo de la serie sigue 17,539 s (v24a). **Silencio ≥189 s
  establecido en ambas pasadas — 36ª vez consecutiva.** Probes post-sesión
  AutoBlur/B269/C07 6/6 con los shas de v20–v59 (B265 49f86dea, B266
  99284e92, B267 939e19a6, B268 49cc7f60, B269 00c4992f, C07 5f82b1bb).
  Clones parados por PID exacto (20238, 20955); puertos 18084/18087 libres;
  server.py md5 intacto (v59, pre-parche).
- Latencias por el proxy (a): ui-updates 135,3 ms, access/status 102,0 ms.
  Latencias (b): ui-updates 203,9 ms, access/status 147,7 ms. En línea con
  la serie (máximo ui-updates 551,8 ms de v38b); sin outlier con efecto.
  Líneas de log del clon: (a) 19, (b) 28 — la (a) igual que v59a (19) por
  UNA sonda manual `GET /health` previa contra el clon (05:43:10.648);
  la (b) tiene 28, igual que v59b, por la sonda manual
  `GET /health` previa contra el clon (05:47:42.827) más las 6 sondas
  AutoBlur post-sesión. Las líneas extra son esas sondas, no tráfico
  del cliente. Sin efecto en el veredicto.
  electron.log 92 líneas no vacías en ambas.
  BD del clon: `sesion_acceso` 2 filas, `evento_telemetria` 1,
  `eventos_telemetria` **0** en cada DB — **cambio deliberado v43
  (G-12)**: el clon v59 rechaza los envelopes sin DSN con 401 Sentry exacto
  y NO los almacena. 0 filas es el comportamiento correcto, no una regresión.
- **Seguimiento (§3.12 del informe de sesión): el `device_id` /
  `install_id` SE MANTIENE en v60 en `5ed50dbd036fef0b03a9568c2b93cb87`** —
  11ª/12ª pasada consecutiva con el nuevo valor (antes
  `987207e7f69fd061bd1a01e929f990ea` en v39–v54, 32 pasadas; cambio
  en v55 con causa verificada: reinicio VM 04:10:11 UTC →
  `/etc/machine-id` regenerado). El `userdata-prev` de la (a) —
  estado dejado por v59b — ya contiene `5ed50dbd…`, coherente con
  la re-derivación en cada arranque desde la identidad de la
  máquina. La función exacta de derivación sigue NO
  VERIFICADA (sha256/md5/sha1 del machine-id en texto o bytes
  crudos y uuid5 con los 4 namespaces estándar no reproducen el
  valor; `main.js` 3.5.4 no contiene la generación). **Gap G-13:
  causa identificada y verificada en v55; derivación exacta
  pendiente; estabilidad confirmada en v60.**
- **2ª absoluta (a) +27,663 s: SIGUE EN BANDA** 25,34–30,00 s
  (a 2,323 s del borde inferior; en v59a +25,998 s, a 0,658 s —
  la (a) se aleja del borde tras acercarse en v59a). **2ª absoluta (b)
  +26,133 s: SIGUE EN BANDA** (a 0,793 s del borde inferior).
  Solo observación (decisión v24: el gap es el único criterio;
  gaps 18,635/18,905 s en rango). Se vigila en v61.
  Precedentes (b): v59b +26,312 s (a 0,972 s del borde), v58b +25,646 s (a 0,306 s del borde), v57b +25,896 s (a 0,556 s del borde), v56b +26,266 s (a 0,926 s del borde), v55b +25,360 s (a 0,020 s del borde — el valor
  más ajustado de la serie), v54b +25,908 s (a 0,568 s), v53b
  +25,740 s (a 0,400 s), v52b +24,903 s (por debajo por 0,437 s,
  2ª vez en la serie tras v39b), v51b +26,037 s (a 0,697 s),
  v50b +27,543 s (a 2,203 s), v49b +25,469 s (a 0,129 s), v48b
  +25,390 s (a 0,050 s), v47b +25,499 s (a 0,159 s), v46b
  +26,037 s (a 0,697 s), v45b +25,795 s (a 0,455 s), v43b
  +25,562 s (a 0,222 s del borde), v44b +27,278 s, v42b +27,020 s, v41b
  +26,766 s, v40b +26,179 s.
- Sin incidencia de harness en v60: `analiza-sesion.py` ya fija
  `datetime(2026, 12, 7, …)` desde v44 (lección v44 aplicada) y la
  sesión v60 corre el mismo día — los silencios salieron correctos
  al primer análisis.
- Detalle completo en `cliente-local/sesion-v60/informe-sesion-v60.md` y
  `silencio-189-v60.md`.

## 4. Bloque 3 — feed R2 + Clerk, cuadragésima cuarta ventana: sin cambios reales de cuerpo; `X-Clerk-Cell` sigue ausente (23ª ventana)

Ventana 2026-12-07 05:52:26–05:52:45 UTC. 11/11 sondas, sin cambio de cuerpo.
Feed sigue 3.5.4 (no hay 3.5.5): latest.yml 357 B `dcee3111`,
latest-mac.yml 864 B `a7fb4f23`, manifiesto 65.621 B `8015aa08`,
latest-linux.yml 404 27.150 B `62c1c0b2`, HEAD instalador
`Content-Length: 115048880`, mismo ETag/LM.

- K01 JWKS 450 B `5d8dd15b` — **45ª ventana sin rotación**; LM
  `Sun, 06 Dec 2026 16:25:11 GMT` (misma generación que v59; v59:
  16:25:11 GMT, DEN, HIT), PoP DEN, HIT, `Age: 57929`; el cuerpo es byte-idéntico.
  K02 environment 9.510 B raw `17a4a508` — LM
  `Mon, 07 Dec 2026 05:52:38 GMT` (nueva generación; v59:
  05:34:11 GMT, SJC, HIT), PoP MIA, `CF-Cache-Status: EXPIRED`.
  K03 bundle 5.125.12 320.433 B `905c8681`, mismo ETag.
  K08 404 19 B `b16e1576`, K09 302 74 B `15591e66` (misma Location).
- K07 `/v1/client` 300 B, raw sha `9bee04c5…` (v59 `e1fa6d75…`) —
  solo el id efímero (`client_3N8HDTWTLaIEUgLHDiMRoLHdUIC` →
  `client_3N8JSdsPzV3rl2Vtgirr5D2VlNk`) + timestamps (1796621654136 →
  1796622761663); **normalizado byte-idéntico a v59** (JSON
  `sort_keys=True`, sha `7838f44486fed793` — mismo sha normalizado que
  en v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59).
- **`X-Clerk-Cell` sigue AUSENTE en v60: 0 ocurrencias en las 6
  respuestas Clerk** (23ª ventana consecutiva sin ella; v37 la tenía
  en 5; K03 nunca). Cuerpos sin cambio; el clon nunca sirvió
  `X-Clerk-Cell`, así que sin parche. Se confirma la tendencia a
  retirada.
- Redacción: NEL + set-cookie redactados en 6/6 ficheros Clerk; líneas
  preservadas 34/34/24/35/26/25 (idénticas a v59, sin pérdida de líneas esta ventana; K03 se mantiene en 24
  con `Expires:` presente — el reordenamiento de v59 persiste, ver
  `feed-clerk-v60/informe-feed-clerk-v60.md` §4); solo K07 tiene una línea real
  `Authorization:` redactada (1, el JWT anónimo efímero del cliente);
  0 `Authorization:` con valor en ningún fichero (los `eyJ` del
  árbol son base64 dentro del cuerpo del manifiesto OTA U03, igual
  que en v59). `pk_live` en K03: 1 línea con el prefijo literal, sin valor.
  Redacción `Authorization:` aplicada por 27ª vez.
- Comparación vs clon v59 (puerto 18097, PID 1902 del proceso
  `python3`, parado después por PID exacto; puerto libre):
  **16/16 rutas idénticas a la comparación de v59**
  (`clon-comparacion-v60.json` vs `clon-comparacion-v59.json`, 0 rutas
  distintas; solo cambia la etiqueta `clon` v59→v60). Las 8 rutas de feed/manifiesto son byte-idénticas al real; las 8 rutas
  Clerk dan el mismo 404 NestJS / 401 que en v59 (el clon no sirve
  la Frontend API de Clerk por diseño; sin decisión de javier no
  cambia).
- Incidencia de ejecución (sin efecto en los datos): la primera
  invocación de `sonda-feed-clerk-v60.py` se interrumpió por un
  reinicio del servicio tras completar solo U01 + K01 (sin
  `resultados-v60.json`); la sonda es idempotente y se re-ejecutó
  completa al momento — 11/11 sondas en la segunda ejecución, con
  los mismos valores en U01/K01.
- Detalle en `feed-clerk-v60/informe-feed-clerk-v60.md` y
  `k07-efimero-v60.md` (raíz del clon, lección v40). Trabajo en
  `feed-clerk-v60/` (scripts copiados de v59 con sed; etiquetas
  actualizadas "clon v59"→"clon v60",
  "dexter-clon-backend-v59"→"dexter-clon-backend-v60",
  "Cuadragésima tercera"→"Cuadragésima cuarta").

## 5. Bloque 4 — verificación en vivo de `/health`: release sigue `fc04fdd`

2026-12-07 05:42 UTC: raíz `/health` → 200,
`{"status":"ok","api_version":"v1","uptime_s":56788,"release":"fc04fdd"}`,
71 B. (También verificado al arrancar v60, 05:53 UTC:
uptime 57.487 s, release `fc04fdd`, 71 B; y Railway, 05:53 UTC:
uptime 119.360 s, release `fc04fdd`, 72 B.) `/widgets/health` sin clave → 401,
`{"ok":false,"error":"MISSING_API_KEY"}`, 38 B (cuerpo verificado
en v41). Release sigue `fc04fdd`; sin parche en este punto.
El clon sirve 72 B por diseño (uptime propio de 6 dígitos, como el
real antes del redespliegue; el real con uptime de 5 dígitos mide
71 B — ver el comentario de `health_body()` en server.py).
Railway kortex-backend 05:42 UTC: `/health` → 200, release
`fc04fdd`, uptime 118.662 s.

## 6. Bloque 1 (continuación) — claves de terceros (OpenAI/xAI/Clerk)

- **OpenAI (`OPENAI_API_KEY` — STT `gpt-4o-transcribe` + realtime) y
  xAI (`XAI_API_KEY` — realtime): siguen sin llegar**
  (re-comprobado al arrancar v60, antes de empaquetar y en el
  entorno por nombre de variable: ninguna variable OPENAI/XAI; solo el falso
  positivo `JARVIS_TRACE_CONTEXT`). Sin ellas no hay pruebas reales de STT
  ni realtime xAI contra el clon. Quedan para v61, cuando javier
  las dé por variables de entorno / Secure Vault (nunca por chat).
  El clon sigue en modo local con mocks documentados.
  **Gaps G-06/G-07.**
- **Clerk: rotación de la secret key pendiente** (pasó por el chat;
  javier debe rotarla en el Dashboard y enviar la nueva como
  archivo). `clerk.txt` sigue en 283 líneas, md5 `fcf3fe6b…`
  (misma clave, sin rotación en v60). Con la rotación, re-verificar
  la Backend API en v61. La secret key vive en
  `~/workspace/dexter-clon/docs-servicios/.env.clerk` (modo 600) —
  su valor NUNCA se reproduce.
- **Frontend API de Kortex**: el clon sigue sirviendo el Clerk
  capturado de Dexter; el override a la app de Kortex
  (`CLERK_PUBLISHABLE_KEY`/`CLERK_APP_ID`) queda para v61, cuando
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
  `/health` en Railway 200, release `fc04fdd` (verificado 05:53
  UTC). **Faltan solo OPENAI_API_KEY y XAI_API_KEY.**

## 7. Parches aplicados (coordinador)

`aplicar-parche-v60.py` (escrito directamente, no derivado del
generador de v38: el alcance es solo bump de versión pero el script
es reproducible y autónomo, con backups `.v59` y asserts de
verificación por `count()`; aplicado limpio al primer intento).
Backups `.v59` verificados (md5 idénticos a los pre-parche:
server.py `a6ed32dc…`, test_server.py `0a0ab58f…`, run_tests.py
`d143e93b…`, README.md `d7e35080…`).

- P1 server.py (VERSION v59→v60 + entrada v60 en el comentario de
  historial; sin cambio de handler, ruta ni cuerpo).
- P2: sin cambios en endpoints.json / endpoints-estado.json
  (router 308; locales 285, sin_local 23; inferido 143, observado
  165 — iguales a v42/v43/v44/v45/v46/v47/v48/v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59).
- P3 tests/test_server.py (19 literales de cabecera
  `dexter-clon-backend-v59`→v60 + 18 comentarios "ya dice v59."→v60;
  los demás `v59` son documentación histórica de G-22/Sentry y NO
  se tocan).
- P4 tests/run_tests.py (prosa "endpoints-estado.json v59"→v60).
- P5 README.md (título v59→v60 + sección v60 con las cifras reales
  de esta versión).

## 8. Cambios en v60 (ficheros)

- `server.py`: 2.892 líneas (v59: 2.892 — solo cambia la línea de
  VERSION y la entrada v60 del historial), md5
  `c628ba676161af28d034f39f3b4e5c68`, sha256 `a55830ffb198756121d23dfe1d84b79be8da3c0f69b26c6339d17f4040b57865`,
  VERSION = "dexter-clon-backend-v60" (línea 84),
  `assert len(ROUTES) == 308` (línea 690).
- `tests/test_server.py`: 2.976 líneas, md5
  `5d1306bd1f96`, 72 tests (test_01..test_72).
- `tests/run_tests.py`: md5 `2c562d2b00b1`,
  prosa con "endpoints-estado.json v60" y 284/284 requests.
- `endpoints.json`: md5 `61fee7742ee39bcfd2896fa68baa8139` (308 endpoints,
  sin cambio vs v42/v43/v44/v45/v46/v47/v48/v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59).
- `endpoints-estado.json`: md5 `1c19b12602411599d47cf10b63019b2e`
  (sin cambio vs v42/v43/v44/v45/v46/v47/v48/v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59).
- `README.md`: md5 `943db45e987b`
  (título v60 + sección v60).
- `tests/RESULTADOS.md`: md5 `697263be7098`,
  124/124 PASS.
- Docs nuevos: `silencio-189-v60.md`, `k07-efimero-v60.md`,
  `cliente-local/sesion-v60/informe-sesion-v60.md`,
  `feed-clerk-v60/informe-feed-clerk-v60.md`,
  `replay-v11/resultados-replay-v60.json`,
  `aplicar-parche-v60.py`. (`tools/deriva-package-v60.py` y
  `tools/package-v60.py` quedan en disco, fuera del ZIP — como
  `package-v59.py` en v59.)
- En el ZIP van además, sanitizados: `docs-servicios/INFORME-servicios.md`
  y `docs-servicios/.env.example` (sanitizados, 0 valores secretos),
  `docs-servicios/integracion-kortex-v41.md`,
  `docs-servicios/verificacion-clerk-v41.md` y
  `docs-servicios/verificacion-tts-inworld-v42.md`.
  NO van: `.env.clerk`, `verifica-clerk-v41.py`,
  `prueba-tts-inworld-v42.py`, `prueba-tts-inworld-v43.py`,
  `prueba-tts-v42-respuesta.bin`, `prueba-tts-v42.mp3`,
  `compara-v43.db`, `compara-v43.pid`, `compara-v44.db`, `compara-v45.db`, `compara-v46.db`, `compara-v48.db`, `compara-v49.db`, `compara-v50.db`, `compara-v51.db`, `compara-v52.db`, `compara-v53.db`, `compara-v54.db`, `compara-v55.db`, `compara-v56.db`, `compara-v57.db`, `compara-v58.db`, `compara-v59.db`, `compara-v60.db`, `prueba-tts-v43.db` ni los 6 ficheros en bruto de
  `docs-servicios/zip/` (credenciales de javier, nunca en un ZIP).

## 9. Tests

**124/124 PASS, 0 FAIL** (`python3 tests/run_tests.py`):
72 servidor + 28 realtime + 24 STRICT_AUTH. Sin tests nuevos en
v60 (solo bump de literales v59→v60). La suite pasó al primer
intento tras el parche (el parche se aplicó limpio al primer
intento, sin el 122/124 de v43).

## 10. Replay clon vs sondeo (post-parche)

`replay-v11/replay.py` (arranca/para el clon en 18081 dev y 18082 strict):
**strict 273/5/18, dev 115/163/18** (592 filas; server sha256 v60
`a55830ff…` vs v59 `5f3a844e…`). Frente a v59
(strict 273/5/18, dev 115/163/18): **SIN CAMBIOS de clase** (0
filas cambian de clase, comparadas por índice (id, modo) una por
una, 590 claves; 50 filas difieren solo en `sha_clon` con mismo status y mismos
bytes — contenido dinámico, mismos 49 ids que en v59, **más 1 strict
sha-only, H01** (el `uptime_s` del clon no coincidió en esta ejecución en
ambos modos, como en v54/v55/v58/v59; en v57 había 0 strict sha-only, H01);
las 5 divergencias strict restantes son
todas confirmadas/correctas (H01, H05, H06, T04, U01a — §2.3, 0
gaps reales). B90 strict sigue EXACTO (el replay normaliza el ticket).
B270/B271/B272 no aparecen en el replay (sin referencia de sondeo).
**No se fuerzan los números.** Detalle y enumeración completa de
las 5 divergencias strict en §2.3. El replay se ejecutó una vez
en v60, contra el server v60 post-parche (273/5/18) — el bump de
versión no cambia ninguna clase. (Nota: B264 aparece duplicado por
modo en el JSON — 592 filas = 295 ids × 2 modos, con B264 ×2 por
modo; el conteo por clase es el del resumen del replay.)

## 11. Qué sigue NO VERIFICADO (acumulado — ver § GAPS A CERO)

La lista completa y medida está en **§2 GAPS A CERO** (20 gaps
itemizados abiertos + grupo de 118 respuestas reconstruidas +
fuera del backend). Resumen de lo que sigue pendiente:

- **OpenAI / xAI: siguen sin llegar** (re-comprobado al arrancar
  v60 y antes de empaquetar: ninguna variable OPENAI/XAI en el
  entorno por nombre; solo el falso positivo `JARVIS_TRACE_CONTEXT`). Sin
  ellas no hay pruebas reales de STT (gpt-4o-transcribe),
  realtime xAI ni login Clerk real contra el clon. Quedan para v61.
  **Gaps G-06/G-07.**
- **Canje real B271/B272 sin probar en vivo**: el código del canje
  existe y responde 501 sin clave, pero el intercambio real contra
  Discord/Twitch no se ha ejecutado (faltan los client secrets en
  el entorno del clon + las redirect URIs propias registradas +
  un `code` real). **Gaps G-08/G-09.**
- **Clerk: rotación de la secret key pendiente** (pasó por el chat;
  javier debe rotarla en el Dashboard y enviar la nueva como
  archivo). Con la rotación, re-verificar la Backend API en v61.
- **Frontend API de Kortex**: el clon sigue sirviendo el Clerk
  capturado de Dexter; el override a la app de Kortex
  (`CLERK_PUBLISHABLE_KEY`/`CLERK_APP_ID`) queda para v61, cuando
  javier decida. **Gap G-23** (JWT en modo dev) también espera
  decisión.
- **AutoBlur B265–B269: 0 llamadas en las 3 capturas** (Pro, mi-uso,
  directo con OBS en vivo). La vía ya no es el directo: es cuenta/backend
  (trial sin créditos comprables); siguiente prueba sería Pro de pago +
  horas compradas, decisión y gasto de javier. Siguen `sin_implementar`.
  **Gaps G-01–G-05.**
- **`device_id`/`install_id`: SE MANTIENE en `5ed50dbd…` 11ª/12ª pasada
  en v60** (causa del cambio verificada en v55: reinicio VM
  04:10:11 UTC → `/etc/machine-id` regenerado → nuevo valor);
  **la función exacta de derivación sigue sin verificar**
  (sha256/md5/sha1 y uuid5 no reproducen el valor; `main.js` no
  contiene la generación). **Gap G-13 (avance en estabilidad,
  sigue abierto).**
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
  vuelve (ausente 23ª ventana consecutiva).
- **JWKS 46ª ventana** en v61; sesión vs v60 (¿se mantiene
  `5ed50dbd…` 13ª/14ª pasada? ¿la 2ª absoluta (a) sigue en banda,
  a 2,323 s del borde en v60? ¿la (b) sigue en banda, a 0,793 s del borde?).
- **B264 WS local** (`ws://127.0.0.1:4455`): protocolo sin evidencia.
  **Gap G-24.**
- Deriva U01 preexistente: `inferido` en `endpoints.json`, `observado` en
  `endpoints-estado.json` (no introducida por v42, no tocada).
  **Gap G-25.**
- **Docker**: bloqueado en esta VM (dockerd arranca, `docker run` falla
  setns — documentado, no reintentado sin cambio de entorno).

## 12. Incidencias

- **Sin incidencia de harness en v60:** `analiza-sesion.py` ya fija
  `datetime(2026, 12, 7, …)` desde v44 (lección v44 aplicada) y la
  sesión corre el mismo día — los silencios salieron correctos
  al primer análisis: (a) [203,187, 204,187] s, (b) [205,237, 206,237] s.
- **Parche v60 limpio al primer intento** (como v59): anclas
  verificadas con `count()` en Python contra el texto original
  antes de escribir el script; solo sustituciones dirigidas
  (los demás `v59` son documentación histórica y NO se tocan).
- **Tests 124/124 al primer run post-parche** (sin el 122/124 de v43).
- **2ª absoluta (a) +27,663 s SIGUE EN BANDA** (a 2,323 s del
  borde inferior; en v59a +25,998 s, a 0,658 s — la (a) se aleja
  del borde tras acercarse en v59a). Solo observación (decisión v24: el gap es el único criterio; gap (a) 18,635 s en rango). No es una regresión.
- **2ª absoluta (b) +26,133 s SIGUE EN BANDA** (a 0,793 s del
  borde inferior — en v59b +26,312 s, a 0,972 s). Solo observación (decisión v24: el gap es el único criterio; gap (b) 18,905 s en rango). No es una regresión.
- **Gap (a) 18,635 s / (b) 18,905 s, ambos en rango** — el mínimo
  histórico sigue 17,539 s (v24a). Sin re-apertura de v19.
- **`device_id` SE MANTIENE en `5ed50dbd…` 11ª/12ª pasada**: el
  `userdata-prev` de (a) — estado dejado por v59b — ya contiene
  `5ed50dbd…`, coherente con la re-derivación en cada arranque
  desde la identidad de la máquina (causa verificada en v55).
  La función exacta de derivación sigue sin verificar.
  G-13 sigue abierto (avance en estabilidad, no cierre).
- **Log del clon (a) con 19 líneas (igual que v59a)**: una sola sonda
  manual `GET /health` previa contra el clon (05:43:10.648).
  La (b) tiene 28 líneas, igual que v59b, por la sonda manual
  `GET /health` previa (05:47:42.827) más las 6 sondas AutoBlur
  post-sesión. Sin efecto en el veredicto.
- **Clon 18097 arrancado limpio con redirección directa a fichero**
  (`> feed-clerk-v60/logs/logs-compara-v60.log 2>&1`, PID 1902 del proceso `python3`,
  parado después por PID exacto; puerto libre). Sin `| tee | head`
  (lección v49 aplicada). Sin efecto en los datos. (El exec en
  segundo plano de ese clon termina con exit 143 SIGTERM al
  pararlo — es el kill esperado, no un fallo.)
- **Texto heredado CORREGIDO en v60**: la cabecera de
  `run-sesion-v60.sh` / `run-sesion-v60b.sh` y de
  `probes-autoblur-v60b.py` ya dice "(clon v59, …)" — el `sed`
  adicional `s/clon v58/clon v59/g` se aplicó a los 8 scripts de
  sesión al derivarlos (lección v59 aplicada). El clon real de v60
  es v59 (`server.py` md5 `a6ed32dc…` verificado al arrancar cada
  pasada y al final).
- **`V` mayúscula bien desde el montaje**: el `sed` de sesión se
  aplicó en dos pasadas (`V59→V60` y `v59→v60`), así que los
  directorios `logs/V60-passthrough/` y `logs/V60b-passthrough/`
  nacieron con el nombre correcto (lección v46 aplicada, sin
  renombre manual).
- **Comparación clon 18097:** el clon se arrancó en primer plano
  de `muse.exec` (sin `&`, lección v47 aplicada); el proceso
  `python3` quedó vivo (PID 1902, verificado con `ss -ltnp`) y se
  paró después por PID exacto; puerto 18097 libre verificado.
- **Multiset Electron sin ordenar muestra reordenación** de líneas
  (orden asíncrono de Chromium entre ejecuciones); la comparación canónica
  es la ordenada (`normaliza-electron.py` + `LC_ALL=C sort`): 0 diff
  (a) vs (b) y vs v59 salvo las 3 líneas de ruta. Sin efecto en el veredicto.
- **Replay v60: 50 filas difieren solo en `sha_clon` vs v59**
  (mismos 49 ids que v59, verificado por comparación de listas;
  **1 strict sha-only, H01** — el `uptime_s` del clon no coincidió en esta ejecución en
  ambos modos, como en v54/v55/v58/v59; en v57 había 0 strict sha-only, H01). 0 cambios de clase.
- **K01 LM misma generación 16:25:11 GMT DEN HIT** (igual que v59)
  con el mismo cuerpo sha `5d8dd15b`; K02 nueva generación
  05:52:38 GMT MIA EXPIRED (v59: 05:34:11 GMT SJC HIT).
  Sin rotación JWKS (45ª ventana).
- **K03: el reordenamiento de v59 persiste** —
  `Cache-Control` sin `s-maxage=31536000, immutable` y `Expires:`
  presente; el cuerpo es byte-idéntico (sha `905c8681…`) y el
  fichero de cabeceras se mantiene en 24 líneas. Sin efecto en el clon.
- **Interrupción del servicio durante la sonda del feed:** la
  primera invocación de `sonda-feed-clerk-v60.py` se cortó por un
  reinicio del servicio tras completar solo U01 + K01; la sonda es
  idempotente y se re-ejecutó completa al momento (11/11, mismos
  valores en U01/K01). Sin efecto en los datos.
- **Docker:** bloqueado en esta VM (documentado, no reintentado sin
  cambio de entorno).

## 13. Integridad de v1–v59 (re-verificada en v60)

Re-verificación 2026-12-07 05:57 UTC, con `zipfile.testzip()` en memoria
(sin extraer en /tmp) sobre los 59 ZIPs de `~/workspace/your_files/`
(v1–v41 con sufijo 20261206, v42–v59 con sufijo 20261207): **59/59 OK, 0 corruptos**. Captura total intacta:
`dexter-captura-total-20261206.zip`, 5.708.831 B,
md5 `40be5a21ea2320a7385cd65d7e3f3154`, testzip OK, 1.505 archivos.
v59 intacto: `dexter-clon-backend-v59-20261207.zip`, 4.935.364 B,
md5 `21fcf7e5ac135a628c5d0446297f3f77`.
v58 intacto: `dexter-clon-backend-v58-20261207.zip`, 4.836.834 B,
md5 `71addeb51f8ec16741cae2f555c65ffb`.
v57 intacto: `dexter-clon-backend-v57-20261207.zip`, 4.738.590 B,
md5 `beb462de94203b17ee00662b14fe0362`.
v56 intacto: `dexter-clon-backend-v56-20261207.zip`, 4.640.698 B,
md5 `8454ecef4ae2b279ae76b9e594429307`.
v55 intacto: `dexter-clon-backend-v55-20261207.zip`, 4.543.377 B,
md5 `31cfbaeb4ec90db36c78e902fc334ca2`.
v54 intacto: `dexter-clon-backend-v54-20261207.zip`, 4.445.885 B,
md5 `719eaf1fffef25297f529e3d12af6865`.
v53 intacto: `dexter-clon-backend-v53-20261207.zip`, 4.351.834 B,
md5 `1469ce692d3f7fab6d75d5b54265f02e`.
v52 intacto: `dexter-clon-backend-v52-20261207.zip`, 4.258.145 B,
md5 `7526c77b6dc038a9dda88b1bd9686bd1`.
v51 intacto: `dexter-clon-backend-v51-20261207.zip`, 4.164.735 B,
md5 `c6f47e42a82999ec45fb6f47c3ae56bd`.
Capturas Pro en disco (md5 re-verificados en v60, sin cambios desde
v38): `captura-pro/dexter-captura-pro.mitm` 10.575.847 B md5
`daf342157f90e7a12e9ff7e4622a7249`; `captura-pro/mi-uso-trafico.mitm`
13.886.835 B md5 `a51ee93f81fa4525b56a6c71f2f2bd17`;
`captura-pro/dexter-directo.mitm` 14.592.912 B md5
`5e31803045f875eb0abe706846e1f71f`.

## 14. Empaquetado

`~/workspace/your_files/dexter-clon-backend-v60-20261207.zip`, generado por
`tools/package-v60.py` (derivado de `tools/package-v59.py` con
`tools/deriva-package-v60.py`). Contiene server.py v60 (md5
`c628ba676161af28d034f39f3b4e5c68`, sha256 `a55830ffb198756121d23dfe1d84b79be8da3c0f69b26c6339d17f4040b57865`, 2.892 líneas),
tests/ (RESULTADOS.md, 124/124 PASS), informe-v60.md (este informe,
completo, sin placeholders), INDICE.md, MD5SUMS.txt, endpoints.json (308),
endpoints-estado.json, los 6 docs nuevos de v60
(silencio-189-v60, k07-efimero-v60, informe-sesion-v60,
informe-feed-clerk-v60, resultados-replay-v60.json,
aplicar-parche-v60.py) + `docs-servicios/INFORME-servicios.md` y
`.env.example` (sanitizados) + `docs-servicios/integracion-kortex-v41.md`
y `verificacion-clerk-v41.md`, `verificacion-tts-inworld-v42.md`,
`ENTRADA-v60.md` y **`ENTRADA-v61.md` DENTRO del ZIP** (lección v40: en v40 faltó la ENTRADA siguiente),
y la herramienta de parche v60. Verificación:
`unzip -t` limpio (sin errores), `zipfile.testzip()` OK en memoria,
informe dentro del ZIP completo (sin placeholders — verificado por
lectura directa del contenido del ZIP, byte-idéntico al de disco) y
`ENTRADA-v61.md` presente dentro del ZIP. No incluye los 364 archivos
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
