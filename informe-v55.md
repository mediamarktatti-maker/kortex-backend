# Informe v55 — clon Dexter backend

## Resumen

v55 es una versión **de verificación, SIN cambio de comportamiento**
(router **308/308**, tests **124/124 PASS**): **§ GAPS A CERO delta
v55: cerrados 0, nuevos 0, quedan 20 de 25** — todos los restantes
están bloqueados por cuenta/claves/decisión de javier, y ninguno
puede cerrarse sin esa evidencia. Sesión 3.5.4 vs clon v54,
DUR=195: **sin regresión, silencio ≥189 s en ambas pasadas (31ª
vez consecutiva)**; gaps 17,598/19,065 s (en rango; mínimo de la
serie sigue 17,539 s de v24a — el gap (a) queda a solo 0,059 s del
mínimo). El `device_id`/`install_id` **CAMBIA en v55: `987207e7…`
(estable v39–v54, 32 pasadas) → `5ed50dbd036fef0b03a9568c2b93cb87`**
(1ª/2ª pasada con el nuevo valor) — **causa VERIFICADA: la VM
reinició a las 04:10:11 UTC entre v54b y v55a y `/etc/machine-id`
se regeneró en el arranque**; la función exacta de derivación sigue
sin verificar, así que **G-13 sigue abierto** (avance parcial, no
cierre). La 2ª consulta absoluta (b) **sigue en banda** (+25,360 s, a
0,020 s del borde inferior — el valor más ajustado de la serie;
en v54 +25,908 s, a 0,568 s) — solo observación, decisión v24, el
gap es el único criterio; la (a) sale POR ENCIMA de la banda por
1ª vez (+32,644 s).
Feed + Clerk, 39ª ventana: **sin cambios reales de cuerpo**
(3.5.4; JWKS 40ª ventana sin rotación), pero **`X-Clerk-Cell`
sigue AUSENTE** (18ª ventana consecutiva). `/health` en vivo sigue
`fc04fdd` (04:24 UTC, uptime 52.154 s, 71 B). **OpenAI y xAI siguen
sin llegar.** El replay strict se mantiene en **273/5/18** (las 5
divergencias restantes son todas confirmadas/correctas, 0 gaps
reales; 0 cambios de clase vs v54). **Texto heredado "(clon v53,
…)" de los scripts de sesión CORREGIDO a "(clon v54, …)"**
(lección v54).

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

**Actualizaciones de javier durante v55 (fuera del backend, trabajo
del padre, se recogen como contexto):** ninguna nueva en v55.
Railway sigue EN VIVO (kortex-backend, release `fc04fdd`,
despliegue 01:22 CET; 9 claves puestas 01:31 CET — **faltan solo
OPENAI_API_KEY y XAI_API_KEY**); el builder del .exe sigue
corriendo en paralelo. Ninguna cambia el backend v55.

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

v55 no cierra ningún gap: los 20 restantes están todos bloqueados
por evidencia que solo javier puede dar (cuenta Pro de pago +
horas compradas, `OPENAI_API_KEY`/`XAI_API_KEY`, client secrets +
redirect URIs + `code` real, tráfico autenticado, decisión G-23)
— G-13 avanza parcialmente (causa del cambio de `device_id`
verificada, §3.12) pero NO se cierra: la derivación exacta sigue
sin verificar. El único cambio de código es el bump de versión
(VERSION v54→v55 + entrada v55 en el historial de `server.py` +
19 literales y 18 comentarios en `tests/test_server.py` + prosa en
`tests/run_tests.py` + título y sección v55 en `README.md`),
aplicado limpio al primer intento con `aplicar-parche-v55.py`
(backups `.v54` verificados por md5). Ningún handler, ninguna
ruta, ningún cuerpo cambia: `endpoints.json` y
`endpoints-estado.json` sin cambio (md5 `61fee774…` / `1c19b126…`,
iguales a v42/v43/v44/v45/v46/v47/v48/v49/v50/v51/v52/v53/v54).

## 2. GAPS A CERO — delta v55 (sección permanente desde v42)

Medido 2026-12-07 04:25 UTC sobre el estado v55
(`endpoints.json` md5 `61fee774…`, `endpoints-estado.json` md5
`1c19b126…`, `replay-v11/resultados-replay-v55.json`, 592 filas,
`server.py` sha256 `6e6a6c4c…`). Delta en v55: **cerrados 0**;
**nuevos 0**. Quedan **20 gaps itemizados abiertos** de 25.

### 2.1 Resumen medido

| Categoría | Medida v55 | Fuente |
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
| Gaps cerrados en v55 | **0** | §2.6 |
| Endpoints observados sin implementar (backend) | **0** | §2.2 |
| `device_id` sin verificar (derivación exacta) | **1** (G-13, causa verificada) | §2.2 |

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
| G-13 | `device_id`/`install_id` `5ed50dbd…` | **Causa del cambio VERIFICADA en v55** (reinicio VM 04:10:11 UTC regeneró `/etc/machine-id`; el cliente re-deriva el id en cada arranque, no lo lee del userData); **función exacta de derivación NO VERIFICADA** (sha256/md5/sha1 y uuid5 no reproducen el valor; `main.js` no contiene la generación). Nuevo valor 1ª/2ª pasada en v55 | Derivación exacta (renderer del cliente) o tráfico que la discrimine |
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

**5 DIVERGENTE en strict** (de 296 filas; `resultados-replay-v55.json`).
Las 5 son **confirmadas/correctas — 0 gaps reales** (idénticas a v54):

| Fila | Real | Clon | Veredicto |
|---|---|---|---|
| H01 `GET /health` | 200, 72 B, release `8effdc3` | 200, 72 B, release `fc04fdd` | **Confirmada/correcta: referencia del replay desactualizada** (el sondeo es anterior al redespliegue; el vivo actual es `fc04fdd`, verificado en v55) — no es gap del clon |
| H05 `GET /widgets/health` | 200, 81 B | 401, 38 B | **Confirmada/correcta: otro host** (`dexter.up.railway.app`, hoy dado de baja); en el host backend el 401 es correcto |
| H06 `GET /widgets/health` | 200, 81 B | 401, 38 B | **Confirmada/correcta: otro host** (`widgets.up.railway.app`, hoy dado de baja) |
| T04 `GET /cdn-cgi/trace` | 200, 266 B | 401, 38 B | **Confirmada/correcta: fuera del backend** (endpoint de diagnóstico Cloudflare, no del backend Dexter) |
| U01a `GET /updater/latest.yml` | 200, 357 B, sha `b02433fc…` | 200, 357 B, sha `dcee3111…` | **Confirmada/correcta: referencia desactualizada** (el vivo actual es `dcee3111…`, byte-idéntico al clon — feed v55) |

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

**0 cambios de clase vs v54** (590 claves comparadas una por una,
por índice (id, modo); 592 filas con B264 duplicado por modo).
50 filas difieren solo en `sha_clon` con mismo status y mismos
bytes (contenido dinámico: timestamps/UUIDs generados en cada ejecución; v54: 50 filas, 49 ids — en v55 los mismos 49 ids, 50 filas porque H01 difiere en ambos modos; **1 strict
sha-only** — el sha strict de H01 difiere en v54/v55 porque el `uptime_s` del clon no coincidió en esta
ejecución; en v54 tampoco coincidió). Sin regresión.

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

### 2.6 Cerrados en v55 (0)

Ninguno. Los 20 gaps restantes están todos bloqueados por
evidencia que solo javier puede dar (ver §2.2), salvo G-13, que
**avanza parcialmente** (causa del cambio de `device_id`
verificada en v55: reinicio de la VM 04:10:11 UTC → regeneración
de `/etc/machine-id` → nuevo `device_id`; la derivación exacta
sigue sin verificar, así que el gap sigue abierto). La lista no
encoge esta versión por falta de evidencia nueva para el resto,
no por falta de trabajo: sesión, feed, replay y tests se
re-verificaron completos y sin regresión.

### 2.7 Bloqueados por cuenta/claves de javier (resumen)

G-01–G-05 (AutoBlur, Pro de pago + horas), G-06/G-07 (OpenAI),
G-08/G-09 (client secrets Discord/Twitch + redirect URIs +
`code` real), G-19 (Pro de pago), G-15–G-18/G-20 (tráfico
autenticado), grupo de 118 (tráfico autenticado), rotación de la
secret key de Clerk (pasó por el chat — ver §6). Todos quedan en
la lista hasta que llegue la evidencia; **ninguno se da por
cerrado sin ella**.

## 3. Bloque 2 — sesión packed 3.5.4 vs clon v54 (dos pasadas, DUR=195)

Setup: `cliente-local/sesion-v55/` copiado de sesion-v54 con
`rsync -a --no-owner --no-group` (lección v38 aplicada desde el
montaje: `diff` de `find` idéntico salvo las dos `*.db` — se crean
frescas en v55, asar md5
`a33e5397c9acb2d3104e779c8694d2d7`, binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a`). Scripts renombrados con
`sed -i` (sin `sed > mismo-fichero`; esta vez en DOS pasadas,
`V54→V55` y `v54→v55`, así que la `V` mayúscula de
`V55-passthrough` quedó bien desde el montaje — lección v46
aplicada, sin renombre manual). **Texto heredado "(clon v53, …)"
CORREGIDO a "(clon v54, …)"** con `sed s/clon v53/clon v54/g`
sobre los 8 scripts de sesión (lección v54 aplicada; también el
comentario "Clon v53 propio" → "Clon v54 propio" en
`start-clon-v55.sh` / `start-clon-v55b.sh`). `logs/` creado en el montaje
ANTES de arrancar el clon (lección v43 aplicada: el `tee` funcionó
a la primera). `app-update.yml` cambiado a
`http://127.0.0.1:18087/prod` antes de la pasada (a) y restaurado a
`/updater` después de la (b) (`diff` limpio contra
`app-update.yml.v55-backup`). `sesion-v54/` intacto (solo
`logs/tmp/norm-v54a.txt` y `norm-v54b.txt` regenerados para la
comparación de multisets).

- **Pasada (a) 04:11:46–04:15:19 UTC** (clon v54 PID 1913, sin clave):
  1er manifiesto +15,046 s, 2º +32,644 s, **gap 17,598 s**; silencio
  **[196,649, 197,649] s**; última línea Chromium +193,672 s tras el último
  POST; Electron vivo en los 14 muestreos; `device_id`/`install_id`
  **5ed50dbd… (NUEVO VALOR, 1ª pasada)**. Sondas (a) 12/12 con los valores de v54
  (diff normalizado 0 salvo la cabecera de versión v54→v55 y los
  `x-request-id` efímeros).
- **Pasada (b) 04:17:18–04:20:51 UTC** (clon v54 PID 2871, CON la clave
  fallback real extraída de main.js solo en memoria, sha256[:8] `933ad702`,
  longitud 14, valor nunca mostrado — mismo método que el sondeo
  `get_api_key()`): 1er manifiesto +6,295 s, 2º +25,360 s,
  **gap 19,065 s**; silencio **[205,355, 206,355] s**; última línea Chromium
  +202,359 s; Electron vivo en los 14 muestreos; `device_id`
  **5ed50dbd… (2ª pasada consecutiva)**. Sondas (b) 13/13 (shas idénticos a v54b;
  diff normalizado 0 salvo etiquetas).
- Ambas: manifiesto OTA ×2 (65.621 B, md5 `236079a2…`), `ui-updates` 200 con
  `app_version` 3.5.4, `channel: "prod"`, `reason: 'main_mismatch'`,
  364 ficheros, 52.408.703 bytes; `access/status` 200, 48 B exactos;
  `electron.log` 94 líneas, `proxy.ndjson` 7 eventos; 26 líneas ERROR,
  0 sentry, `music warmup skipped` 1; AutoBlur en frío 0 intentos.
  `state.json` final:
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`.
  Multiset Electron (a) vs (b) 0 líneas (ordenado); vs v54a/v54b idéntico salvo las 4
  líneas de ruta (sesion-v54→sesion-v55) — comparado con
  `normaliza-electron.py` + `LC_ALL=C sort`. Eventos proxy idénticos. Gap
  mínimo de la serie sigue 17,539 s (v24a); el gap (a) 17,598 s queda a
  solo 0,059 s del mínimo — en rango, sin re-apertura
  de la clasificación de v19 (el gap es el único criterio; 2ª consulta
  absoluta (b) en banda 25,34–30,00 s, solo observación). **Silencio ≥189 s
  establecido en ambas pasadas — 31ª vez consecutiva.** Probes post-sesión
  AutoBlur/B269/C07 6/6 con los shas de v20–v54 (B265 49f86dea, B266
  99284e92, B267 939e19a6, B268 49cc7f60, B269 00c4992f, C07 5f82b1bb).
  Clones parados por PID exacto (1913, 2871); puertos 18084/18087 libres;
  server.py md5 intacto (v54, pre-parche).
- Latencias por el proxy (a): ui-updates 299,8 ms, access/status 208,0 ms.
  Latencias (b): ui-updates 164,7 ms, access/status 99,3 ms. En línea con
  la serie (máximo ui-updates 551,8 ms de v38b); sin outlier con efecto.
  Líneas de log del clon: (a) 19, (b) 28 — la (a) igual que v54a (19) por
  UNA sonda manual `GET /health` previa contra el clon (04:11:41.659);
  la (b) tiene 28, igual que v54b, por la sonda manual
  `GET /health` previa contra el clon (04:17:12.539) más las 6 sondas
  AutoBlur post-sesión. Las líneas extra son esas sondas, no tráfico
  del cliente. Sin efecto en el veredicto.
  electron.log 92 líneas no vacías en ambas.
  BD del clon: `sesion_acceso` 2 filas, `evento_telemetria` 1,
  `eventos_telemetria` **0** en cada DB — **cambio deliberado v43
  (G-12)**: el clon v54 rechaza los envelopes sin DSN con 401 Sentry exacto
  y NO los almacena. 0 filas es el comportamiento correcto, no una regresión.
- **Seguimiento (§3.12 del informe de sesión): el `device_id` /
  `install_id` CAMBIA en v55 a `5ed50dbd036fef0b03a9568c2b93cb87`** —
  1ª/2ª pasada consecutiva con el nuevo valor (antes
  `987207e7f69fd061bd1a01e929f990ea` en v39–v54, 32 pasadas).
  **Causa VERIFICADA:** la VM reinició a las 04:10:11 UTC entre
  v54b y v55a (`journalctl --list-boots`, `uptime` 6 min a las
  04:16:19 UTC) y `/etc/machine-id` se regeneró en el arranque
  (mtime 04:10:11, nuevo valor `9f661a6c…`). El `userdata-prev`
  de la (a) — estado dejado por v54b — aún contiene `987207e7…`,
  y el cliente envió `5ed50dbd…`: el id se re-deriva en cada
  arranque desde la identidad de la máquina, no se lee del
  userData preservado (el `userdata-prev` de la (b) ya contiene
  `5ed50dbd…`). La función exacta de derivación sigue NO
  VERIFICADA (sha256/md5/sha1 del machine-id en texto o bytes
  crudos y uuid5 con los 4 namespaces estándar no reproducen el
  valor; `main.js` 3.5.4 no contiene la generación). **Gap G-13:
  causa identificada; derivación exacta pendiente.**
- **2ª absoluta (b) +25,360 s: SIGUE EN BANDA** 25,34–30,00 s
  (a 0,020 s del borde inferior — el valor más ajustado de la
  serie; solo observación, decisión v24, sin re-apertura).
  En v54b +25,908 s (a 0,568 s del borde); en v53b +25,740 s
  (a 0,400 s); en v52b cayó por debajo por 0,437 s (2ª vez en la serie tras v39b);
  precedentes: v51b +26,037 s, a 0,697 s del borde; v50b +27,543 s,
  a 2,203 s; v49b +25,469 s, a 0,129 s; v48b +25,390 s, a 0,050 s;
  v47b +25,499 s, a 0,159 s; v46b +26,037 s, a 0,697 s; v45b +25,795 s,
  a 0,455 s; v43b +25,562 s, a 0,222 s; v44b +27,278 s,
  v42b +27,020 s, v41b +26,766 s, v40b +26,179 s.
  La (a) +32,644 s sale POR ENCIMA de la banda por 1ª vez (por
  2,644 s; el 1er manifiesto llegó tarde, +15,046 s, primer
  arranque tras el reinicio de la VM). El gap (17,598/19,065 s)
  sigue en rango y es el único criterio. Se vigila en v56.
- Sin incidencia de harness en v55: `analiza-sesion.py` ya fija
  `datetime(2026, 12, 7, …)` desde v44 (lección v44 aplicada) y la
  sesión v55 corre el mismo día — los silencios salieron correctos
  al primer análisis.
- Detalle completo en `cliente-local/sesion-v55/informe-sesion-v55.md` y
  `silencio-189-v55.md`.

## 4. Bloque 3 — feed R2 + Clerk, trigesimonovena ventana: sin cambios reales de cuerpo; `X-Clerk-Cell` sigue ausente (18ª ventana)

Ventana 2026-12-07 04:13:58–04:14:16 UTC. 11/11 sondas, sin cambio de cuerpo.
Feed sigue 3.5.4 (no hay 3.5.5): latest.yml 357 B `dcee3111`,
latest-mac.yml 864 B `a7fb4f23`, manifiesto 65.621 B `8015aa08`,
latest-linux.yml 404 27.150 B `62c1c0b2`, HEAD instalador
`Content-Length: 115048880`, mismo ETag/LM.

- K01 JWKS 450 B `5d8dd15b` — **40ª ventana sin rotación**; LM
  `Sun, 06 Dec 2026 14:31:04 GMT` (vuelve a la generación de v53;
  v54: 16:25:11 GMT, DEN, HIT), PoP ORD, HIT; el cuerpo es byte-idéntico.
  K02 environment 9.510 B raw `17a4a508` — LM
  `Mon, 07 Dec 2026 04:14:09 GMT` (nueva generación; v54:
  04:02:28 GMT, ATL, HIT), PoP SJC, `CF-Cache-Status: EXPIRED`.
  K03 bundle 5.125.12 320.433 B `905c8681`, mismo ETag.
  K08 404 19 B `b16e1576`, K09 302 74 B `15591e66` (misma Location).
- K07 `/v1/client` 300 B, raw sha `2320378a…` (v54 `4c891b45…`) —
  solo el id efímero (`client_3N8640B1a1EOTKDWy3rBK9hm884` →
  `client_3N87U39x4AZhAFJh97EfWMJM9Kx`) + timestamps (1796616151958 →
  1796616852663); **normalizado byte-idéntico a v54** (JSON
  `sort_keys=True`, sha `7838f44486fed793` — mismo sha normalizado que
  en v49/v50/v51/v52/v53/v54).
- **`X-Clerk-Cell` sigue AUSENTE en v55: 0 ocurrencias en las 6
  respuestas Clerk** (18ª ventana consecutiva sin ella; v37 la tenía
  en 5; K03 nunca). Cuerpos sin cambio; el clon nunca sirvió
  `X-Clerk-Cell`, así que sin parche. Se confirma la tendencia a
  retirada.
- Redacción: NEL + set-cookie redactados en 6/6 ficheros Clerk; líneas
  preservadas 34/34/23/35/26/25 (idénticas a v54, sin pérdida de
  líneas esta ventana); solo K07 tiene una línea real
  `Authorization:` redactada (1, el JWT anónimo efímero del cliente);
  0 `Authorization:` con valor en ningún fichero (los `eyJ` del
  árbol son base64 dentro del cuerpo del manifiesto OTA U03, igual
  que en v54). `pk_live` en K03: 1 línea con el prefijo literal, sin valor.
  Redacción `Authorization:` aplicada por 22ª vez.
- Comparación vs clon v54 (puerto 18097, PID 2541 del proceso
  `python3`, parado después por PID exacto; puerto libre):
  **16/16 rutas idénticas a la comparación de v54**
  (`clon-comparacion-v55.json` vs `clon-comparacion-v54.json`, 0 rutas
  distintas). Las 8 rutas de feed/manifiesto son byte-idénticas al real; las 8 rutas
  Clerk dan el mismo 404 NestJS / 401 que en v54 (el clon no sirve
  la Frontend API de Clerk por diseño; sin decisión de javier no
  cambia).
- Detalle en `feed-clerk-v55/informe-feed-clerk-v55.md` y
  `k07-efimero-v55.md` (raíz del clon, lección v40). Trabajo en
  `feed-clerk-v55/` (scripts copiados de v54 con sed; etiquetas
  actualizadas "clon v54"→"clon v55",
  "dexter-clon-backend-v54"→"dexter-clon-backend-v55",
  "Trigesimoctava"→"Trigesimonovena").

## 5. Bloque 4 — verificación en vivo de `/health`: release sigue `fc04fdd`

2026-12-07 04:24 UTC: raíz `/health` → 200,
`{"status":"ok","api_version":"v1","uptime_s":52154,"release":"fc04fdd"}`,
71 B. (También verificado 04:09 UTC antes de parchear nada:
uptime 51.258 s, release `fc04fdd`, 71 B.) `/widgets/health` sin clave → 401,
`{"ok":false,"error":"MISSING_API_KEY"}`, 38 B (cuerpo verificado
en v41). Release sigue `fc04fdd`; sin parche en este punto.
El clon sirve 72 B por diseño (uptime propio de 6 dígitos, como el
real antes del redespliegue; el real con uptime de 5 dígitos mide
71 B — ver el comentario de `health_body()` en server.py).
Railway kortex-backend 04:24 UTC: `/health` → 200, release
`fc04fdd`, uptime 114.028 s.

## 6. Bloque 1 (continuación) — claves de terceros (OpenAI/xAI/Clerk)

- **OpenAI (`OPENAI_API_KEY` — STT `gpt-4o-transcribe` + realtime) y
  xAI (`XAI_API_KEY` — realtime): siguen sin llegar**
  (re-comprobado al arrancar v55, antes de empaquetar y en el
  entorno por nombre de variable: ninguna variable OPENAI/XAI; solo el falso
  positivo `JARVIS_TRACE_CONTEXT`). Sin ellas no hay pruebas reales de STT
  ni realtime xAI contra el clon. Quedan para v56, cuando javier
  las dé por variables de entorno / Secure Vault (nunca por chat).
  El clon sigue en modo local con mocks documentados.
  **Gaps G-06/G-07.**
- **Clerk: rotación de la secret key pendiente** (pasó por el chat;
  javier debe rotarla en el Dashboard y enviar la nueva como
  archivo). `clerk.txt` sigue en 283 líneas, md5 `fcf3fe6b…`
  (misma clave, sin rotación en v55). Con la rotación, re-verificar
  la Backend API en v56. La secret key vive en
  `~/workspace/dexter-clon/docs-servicios/.env.clerk` (modo 600) —
  su valor NUNCA se reproduce.
- **Frontend API de Kortex**: el clon sigue sirviendo el Clerk
  capturado de Dexter; el override a la app de Kortex
  (`CLERK_PUBLISHABLE_KEY`/`CLERK_APP_ID`) queda para v56, cuando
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
  `/health` en Railway 200, release `fc04fdd` (verificado 04:24
  UTC). **Faltan solo OPENAI_API_KEY y XAI_API_KEY.**

## 7. Parches aplicados (coordinador)

`aplicar-parche-v55.py` (escrito directamente, no derivado del
generador de v38: el alcance es solo bump de versión pero el script
es reproducible y autónomo, con backups `.v54` y asserts de
verificación por `count()`; aplicado limpio al primer intento).
Backups `.v54` verificados (md5 idénticos a los pre-parche:
server.py `48bb04a4…`, test_server.py `546e423a…`, run_tests.py
`9e131ee0…`, README.md `b1a5c545…`).

- P1 server.py (VERSION v54→v55 + entrada v55 en el comentario de
  historial; sin cambio de handler, ruta ni cuerpo).
- P2: sin cambios en endpoints.json / endpoints-estado.json
  (router 308; locales 285, sin_local 23; inferido 143, observado
  165 — iguales a v42/v43/v44/v45/v46/v47/v48/v49/v50/v51/v52/v53/v54).
- P3 tests/test_server.py (19 literales de cabecera
  `dexter-clon-backend-v54`→v55 + 18 comentarios "ya dice v54."→v55;
  los demás `v54` son documentación histórica de G-22/Sentry y NO
  se tocan).
- P4 tests/run_tests.py (prosa "endpoints-estado.json v54"→v55).
- P5 README.md (título v54→v55 + sección v55 con las cifras reales
  de esta versión).

## 8. Cambios en v55 (ficheros)

- `server.py`: 2.892 líneas (v54: 2.892 — solo cambia la línea de
  VERSION y la entrada v55 del historial), md5
  `725ea567a6c2f3713c5e5186774909a8`, sha256 `6e6a6c4c1a8a2b531c311dfe410fb9798a0ea13bfa08fa148f33bbd87fbe0f9a`,
  VERSION = "dexter-clon-backend-v55" (línea 84),
  `assert len(ROUTES) == 308` (línea 690).
- `tests/test_server.py`: 2.976 líneas, md5
  `9cf75d772175`, 72 tests (test_01..test_72).
- `tests/run_tests.py`: md5 `d6932fe2d6e7`,
  prosa con "endpoints-estado.json v55" y 284/284 requests.
- `endpoints.json`: md5 `61fee7742ee39bcfd2896fa68baa8139` (308 endpoints,
  sin cambio vs v42/v43/v44/v45/v46/v47/v48/v49/v50/v51/v52/v53/v54).
- `endpoints-estado.json`: md5 `1c19b12602411599d47cf10b63019b2e`
  (sin cambio vs v42/v43/v44/v45/v46/v47/v48/v49/v50/v51/v52/v53/v54).
- `README.md`: md5 `4b2970009962`
  (título v55 + sección v55).
- `tests/RESULTADOS.md`: md5 `8023b325e9df`,
  124/124 PASS.
- Docs nuevos: `silencio-189-v55.md`, `k07-efimero-v55.md`,
  `cliente-local/sesion-v55/informe-sesion-v55.md`,
  `feed-clerk-v55/informe-feed-clerk-v55.md`,
  `replay-v11/resultados-replay-v55.json`,
  `aplicar-parche-v55.py`. (`tools/deriva-package-v55.py` y
  `tools/package-v55.py` quedan en disco, fuera del ZIP — como
  `package-v54.py` en v54.)
- En el ZIP van además, sanitizados: `docs-servicios/INFORME-servicios.md`
  y `docs-servicios/.env.example` (sanitizados, 0 valores secretos),
  `docs-servicios/integracion-kortex-v41.md`,
  `docs-servicios/verificacion-clerk-v41.md` y
  `docs-servicios/verificacion-tts-inworld-v42.md`.
  NO van: `.env.clerk`, `verifica-clerk-v41.py`,
  `prueba-tts-inworld-v42.py`, `prueba-tts-inworld-v43.py`,
  `prueba-tts-v42-respuesta.bin`, `prueba-tts-v42.mp3`,
  `compara-v43.db`, `compara-v44.db`, `compara-v45.db`, `compara-v46.db`, `compara-v48.db`, `compara-v49.db`, `compara-v50.db`, `compara-v51.db`, `compara-v52.db`, `compara-v53.db`, `compara-v54.db`, `compara-v55.db`, `prueba-tts-v43.db` ni los 6 ficheros en bruto de
  `docs-servicios/zip/` (credenciales de javier, nunca en un ZIP).

## 9. Tests

**124/124 PASS, 0 FAIL** (`python3 tests/run_tests.py`):
72 servidor + 28 realtime + 24 STRICT_AUTH. Sin tests nuevos en
v55 (solo bump de literales v54→v55). La suite pasó al primer
intento tras el parche (el parche se aplicó limpio al primer
intento, sin el 122/124 de v43).

## 10. Replay clon vs sondeo (post-parche)

`replay-v11/replay.py` (arranca/para el clon en 18081 dev y 18082 strict):
**strict 273/5/18, dev 115/163/18** (592 filas; server sha256 v55
`6e6a6c4c1a8a…` vs v54 `2e72f064ea7a9e…`). Frente a v54
(strict 273/5/18, dev 115/163/18): **SIN CAMBIOS de clase** (0
filas cambian de clase, comparadas por índice (id, modo) una por
una, 590 claves; 50 filas difieren solo en `sha_clon` con mismo status y mismos
bytes — contenido dinámico, mismos 49 ids que en v54 —, **1 strict
sha-only** (H01: el `uptime_s` del clon no coincidió en esta
ejecución; en v54 tampoco coincidió); las 5 divergencias strict restantes son
todas confirmadas/correctas (H01, H05, H06, T04, U01a — §2.3, 0
gaps reales). B90 strict sigue EXACTO (el replay normaliza el ticket).
B270/B271/B272 no aparecen en el replay (sin referencia de sondeo).
**No se fuerzan los números.** Detalle y enumeración completa de
las 5 divergencias strict en §2.3. El replay se ejecutó una vez
en v55, contra el server v55 post-parche (273/5/18) — el bump de
versión no cambia ninguna clase. (Nota: B264 aparece duplicado por
modo en el JSON — 592 filas = 295 ids × 2 modos, con B264 ×2 por
modo; el conteo por clase es el del resumen del replay.)

## 11. Qué sigue NO VERIFICADO (acumulado — ver § GAPS A CERO)

La lista completa y medida está en **§2 GAPS A CERO** (20 gaps
itemizados abiertos + grupo de 118 respuestas reconstruidas +
fuera del backend). Resumen de lo que sigue pendiente:

- **OpenAI / xAI: siguen sin llegar** (re-comprobado al arrancar
  v55 y antes de empaquetar: ninguna variable OPENAI/XAI en el
  entorno por nombre; solo el falso positivo `JARVIS_TRACE_CONTEXT`). Sin
  ellas no hay pruebas reales de STT (gpt-4o-transcribe),
  realtime xAI ni login Clerk real contra el clon. Quedan para v56.
  **Gaps G-06/G-07.**
- **Canje real B271/B272 sin probar en vivo**: el código del canje
  existe y responde 501 sin clave, pero el intercambio real contra
  Discord/Twitch no se ha ejecutado (faltan los client secrets en
  el entorno del clon + las redirect URIs propias registradas +
  un `code` real). **Gaps G-08/G-09.**
- **Clerk: rotación de la secret key pendiente** (pasó por el chat;
  javier debe rotarla en el Dashboard y enviar la nueva como
  archivo). Con la rotación, re-verificar la Backend API en v56.
- **Frontend API de Kortex**: el clon sigue sirviendo el Clerk
  capturado de Dexter; el override a la app de Kortex
  (`CLERK_PUBLISHABLE_KEY`/`CLERK_APP_ID`) queda para v56, cuando
  javier decida. **Gap G-23** (JWT en modo dev) también espera
  decisión.
- **AutoBlur B265–B269: 0 llamadas en las 3 capturas** (Pro, mi-uso,
  directo con OBS en vivo). La vía ya no es el directo: es cuenta/backend
  (trial sin créditos comprables); siguiente prueba sería Pro de pago +
  horas compradas, decisión y gasto de javier. Siguen `sin_implementar`.
  **Gaps G-01–G-05.**
- **`device_id`/`install_id`: causa del cambio VERIFICADA en v55**
  (reinicio VM 04:10:11 UTC → `/etc/machine-id` regenerado →
  nuevo valor `5ed50dbd…`); **la función exacta de derivación
  sigue sin verificar** (sha256/md5/sha1 y uuid5 no reproducen el
  valor; `main.js` no contiene la generación). **Gap G-13
  (parcialmente avanzado, sigue abierto).**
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
  vuelve (ausente 18ª ventana consecutiva).
- **JWKS 41ª ventana** en v56; sesión vs v55 (¿se mantiene
  `5ed50dbd…` 3ª/4ª pasada? ¿la 2ª absoluta (b) sigue en banda,
  a 0,020 s del borde en v55?).
- **B264 WS local** (`ws://127.0.0.1:4455`): protocolo sin evidencia.
  **Gap G-24.**
- Deriva U01 preexistente: `inferido` en `endpoints.json`, `observado` en
  `endpoints-estado.json` (no introducida por v42, no tocada).
  **Gap G-25.**
- **Docker**: bloqueado en esta VM (dockerd arranca, `docker run` falla
  setns — documentado, no reintentado sin cambio de entorno).

## 12. Incidencias

- **Sin incidencia de harness en v55:** `analiza-sesion.py` ya fija
  `datetime(2026, 12, 7, …)` desde v44 (lección v44 aplicada) y la
  sesión corre el mismo día — los silencios salieron correctos
  al primer análisis: (a) [196,649, 197,649] s, (b) [205,355, 206,355] s.
- **Parche v55 limpio al primer intento** (como v54): anclas
  verificadas con `count()` en Python contra el texto original
  antes de escribir el script; solo sustituciones dirigidas
  (los demás `v54` son documentación histórica y NO se tocan).
- **Tests 124/124 al primer run post-parche** (sin el 122/124 de v43).
- **2ª absoluta (b) +25,360 s SIGUE EN BANDA** (a 0,020 s del
  borde inferior — el valor más ajustado de la serie; en v54 +25,908 s, a 0,568 s).
  Solo observación (decisión v24: el gap es el único criterio; gap (b) 19,065 s en rango). No es una regresión.
- **2ª absoluta (a) +32,644 s POR ENCIMA de la banda por 1ª vez**
  (por 2,644 s; el 1er manifiesto llegó tarde, +15,046 s, primer
  arranque tras el reinicio de la VM). Solo observación (decisión
  v24: el gap es el único criterio; gap (a) 17,598 s en rango).
- **Gap (a) 17,598 s, a solo 0,059 s del mínimo histórico 17,539 s
  (v24a)** — el más ajustado desde v24a, sin amenazarlo. Solo
  observación.
- **`device_id` CAMBIA en v55 (`987207e7…` → `5ed50dbd…`): causa
  VERIFICADA** — la VM reinició a las 04:10:11 UTC entre v54b y
  v55a y `/etc/machine-id` se regeneró en el arranque. El
  `userdata-prev` de (a) aún contiene `987207e7…`, así que el
  cliente re-deriva el id en cada arranque desde la identidad de
  la máquina. La función exacta de derivación sigue sin verificar.
  G-13 sigue abierto (avance parcial, no cierre).
- **Log del clon (a) con 19 líneas (igual que v54a)**: una sola sonda
  manual `GET /health` previa contra el clon (04:11:41.659).
  La (b) tiene 28 líneas, igual que v54b, por la sonda manual
  `GET /health` previa (04:17:12.539) más las 6 sondas AutoBlur
  post-sesión. Sin efecto en el veredicto.
- **Clon 18097 arrancado limpio con redirección directa a fichero**
  (`> logs-compara-v55.log 2>&1`, PID 2541 del proceso `python3`,
  parado después por PID exacto; puerto libre). Sin `| tee | head`
  (lección v49 aplicada). Sin efecto en los datos. (El exec en
  segundo plano de ese clon termina con exit 143 SIGTERM al
  pararlo — es el kill esperado, no un fallo.)
- **Texto heredado CORREGIDO en v55**: la cabecera de
  `run-sesion-v55.sh` / `run-sesion-v55b.sh` y de
  `probes-autoblur-v55b.py` ya dice "(clon v54, …)" — el `sed`
  adicional `s/clon v53/clon v54/g` se aplicó a los 8 scripts de
  sesión al derivarlos (lección v54 aplicada). El clon real de v55
  es v54 (`server.py` md5 `48bb04a4…` verificado al arrancar cada
  pasada y al final).
- **`V` mayúscula bien desde el montaje**: el `sed` de sesión se
  aplicó en dos pasadas (`V54→V55` y `v54→v55`), así que los
  directorios `logs/V55-passthrough/` y `logs/V55b-passthrough/`
  nacieron con el nombre correcto (lección v46 aplicada, sin
  renombre manual).
- **Comparación clon 18097:** el clon se arrancó en primer plano
  de `muse.exec` (sin `&`, lección v47 aplicada); el proceso
  `python3` quedó vivo (PID 2541, verificado con `ss -ltnp`) y se
  paró después por PID exacto; puerto 18097 libre verificado.
- **Multiset Electron sin ordenar muestra reordenación** de líneas
  (orden asíncrono de Chromium entre ejecuciones); la comparación canónica
  es la ordenada (`normaliza-electron.py` + `LC_ALL=C sort`): 0 diff
  (a) vs (b) y vs v54 salvo rutas. Sin efecto en el veredicto.
- **Replay v55: 50 filas difieren solo en `sha_clon` vs v54**
  (mismos 49 ids que v54; 1 strict sha-only — H01, el `uptime_s`
  del clon no coincidió en esta ejecución; en v54 tampoco
  coincidió). 0 cambios de clase.
- **K01 LM vuelve a 14:31:04 GMT ORD HIT** (v54: 16:25:11 GMT DEN
  HIT) con el mismo cuerpo sha `5d8dd15b`; K02 nueva generación
  04:14:09 GMT SJC EXPIRED (v54: 04:02:28 GMT ATL HIT).
  Sin rotación JWKS (40ª ventana).
- **Docker:** bloqueado en esta VM (documentado, no reintentado sin
  cambio de entorno).

## 13. Integridad de v1–v54 (re-verificada en v55)

Re-verificación 2026-12-07 04:23 UTC, con `zipfile.testzip()` en memoria
(sin extraer en /tmp) sobre los 54 ZIPs de `~/workspace/your_files/`
(v1–v54): **54/54 OK, 0 corruptos**. Captura total intacta:
`dexter-captura-total-20261206.zip`, 5.708.831 B,
md5 `40be5a21ea2320a7385cd65d7e3f3154`, testzip OK, 1.505 archivos.
v54 intacto: `dexter-clon-backend-v54-20261207.zip`, 4.445.885 B,
md5 `719eaf1fffef25297f529e3d12af6865`.
v53 intacto: `dexter-clon-backend-v53-20261207.zip`, 4.351.834 B,
md5 `1469ce692d3f7fab6d75d5b54265f02e`.
v52 intacto: `dexter-clon-backend-v52-20261207.zip`, 4.258.145 B,
md5 `7526c77b6dc038a9dda88b1bd9686bd1`.
v51 intacto: `dexter-clon-backend-v51-20261207.zip`, 4.164.735 B,
md5 `c6f47e42a82999ec45fb6f47c3ae56bd`.
Capturas Pro en disco (md5 re-verificados en v55, sin cambios desde
v38): `captura-pro/dexter-captura-pro.mitm` 10.575.847 B md5
`daf342157f90e7a12e9ff7e4622a7249`; `captura-pro/mi-uso-trafico.mitm`
13.886.835 B md5 `a51ee93f81fa4525b56a6c71f2f2bd17`;
`captura-pro/dexter-directo.mitm` 14.592.912 B md5
`5e31803045f875eb0abe706846e1f71f`.

## 14. Empaquetado

`~/workspace/your_files/dexter-clon-backend-v55-20261207.zip`, generado por
`tools/package-v55.py` (derivado de `tools/package-v54.py` con
`tools/deriva-package-v55.py`). Contiene server.py v55 (md5
`725ea567a6c2f3713c5e5186774909a8`, sha256 `6e6a6c4c1a8a2b531c311dfe410fb9798a0ea13bfa08fa148f33bbd87fbe0f9a`, 2.892 líneas),
tests/ (RESULTADOS.md, 124/124 PASS), informe-v55.md (este informe,
completo, sin placeholders), INDICE.md, MD5SUMS.txt, endpoints.json (308),
endpoints-estado.json, los 6 docs nuevos de v55
(silencio-189-v55, k07-efimero-v55, informe-sesion-v55,
informe-feed-clerk-v55, resultados-replay-v55.json,
aplicar-parche-v55.py) + `docs-servicios/INFORME-servicios.md` y
`.env.example` (sanitizados) + `docs-servicios/integracion-kortex-v41.md`
y `verificacion-clerk-v41.md`, `verificacion-tts-inworld-v42.md`,
`ENTRADA-v55.md` y **`ENTRADA-v56.md` DENTRO del ZIP** (lección v40: en v40 faltó la ENTRADA siguiente),
y la herramienta de parche v55. Verificación:
`unzip -t` limpio (sin errores), `zipfile.testzip()` OK en memoria,
informe dentro del ZIP completo (sin placeholders — verificado por
lectura directa del contenido del ZIP, byte-idéntico al de disco) y
`ENTRADA-v56.md` presente dentro del ZIP. No incluye los 364 archivos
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
