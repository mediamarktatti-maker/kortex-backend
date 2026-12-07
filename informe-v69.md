# Informe v69 — clon Dexter backend

## Resumen

v69 es una versión de **verificación, sin cambio de comportamiento**
(orden de javier 2026-12-06 10:22 CET, BLOQUE 1 de ENTRADA-v69.md):
**§ GAPS A CERO delta v69: cerrados 0, nuevos 0, quedan 18 de 25**.
Router **308/308**, tests **129/129 PASS** (sin test nuevo en v69;
test_77 de v67 sigue pinnando la matriz B109 sin token Puter).
**OPENAI_API_KEY y XAI_API_KEY siguen sin llegar** (re-comprobado al
arrancar v69): el realtime B97/B109 sigue solo con clave de
proveedor; el WS beta de Puter **no se re-probó** (NO APTO por plan
de pago, medido en v66 — sin cambio de plan no hay nada nuevo que
medir). Sesión 3.5.4 vs clon v68, DUR=195: **sin regresión, silencio
≥189 s en ambas pasadas (45ª vez consecutiva)**; gaps 18,833/18,724 s
(en rango; mínimo de la serie sigue 17,539 s de v24a). El
`device_id`/`install_id` **SE MANTIENE en `5154008e…` 8ª/9ª pasada**
(sin reinicio nuevo en v69; la derivación exacta sigue sin verificar,
G-13 sigue abierto). La 2ª consulta absoluta (a) **+25,767 s, en
banda** (a 0,427 s del borde INFERIOR) y la (b) **+25,410 s, en
banda** (a 0,070 s del borde inferior — segundo valor (b) más
ajustado de la serie tras v55b +25,360 s, a 0,020 s del borde).
Las sondas (b) se ejecutaron **una sola vez** (lección v66 aplicada:
sin redirigir; RL `remaining` 599, `reset` 60, bucket fresco).
Feed + Clerk, 53ª ventana: **sin cambios reales de cuerpo**
(3.5.4; JWKS 54ª ventana sin rotación), pero **`X-Clerk-Cell`
sigue AUSENTE** (32ª ventana consecutiva); K01 LM cambia a una
nueva generación 06:34:01 GMT Dec 7 (PoP MIA, HIT, Age 77483 — 34
líneas), K02 misma generación 08:23:13 GMT (PoP ORD, HIT, con
`Age: 3401` — 35 líneas, cuerpo redactado con diff 0 contra v68).
`/health` en vivo sigue `fc04fdd` (09:19:28 UTC, uptime 131.698 s,
72 B; re-chequeado 09:39:37 UTC, uptime 132.907 s, 72 B).
**OpenAI y xAI siguen sin llegar.** El replay strict se mantiene
en **273/5/18** (las 5 divergencias restantes son todas
confirmadas/correctas, 0 gaps reales; 0 cambios de clase vs v68;
49 filas difieren solo en `sha_clon` — todas en modo dev, mismos
49 ids únicos que en v68; H01 en strict coincide en `sha_clon`
otra vez). **Texto heredado "(clon v67, …)" de los scripts de
sesión CORREGIDO a "(clon v68, …)"** (lección v62/v64).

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

**Actualizaciones de javier durante v69:** ninguna nueva orden en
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

## 1. Bloque 1 — realtime y canje: sin claves, sin cambio; sin test nuevo en v69

v69 no trae claves nuevas y no cambia el comportamiento del
realtime ni del canje OAuth. Tampoco añade tests: test_77 de v67
sigue pinnando la matriz B109 sin token Puter (ver §7 P3 y §9),
con el comportamiento verificado en vivo contra el clon v67 en
v68:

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

**Puter no se re-probó en v69:** el veredicto de v66 (WS beta con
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
Queda para v70, cuando llegue la evidencia.

## 2. GAPS A CERO — delta v69 (sección permanente desde v42)

Medido 2026-12-07 ~09:39 UTC sobre el estado v69
(`endpoints.json` md5 `61fee774…`, `endpoints-estado.json` md5
`1c19b126…`, `replay-v11/resultados-replay-v69.json`, 592 filas,
`server.py` sha256 `6e4ae933…`). Delta en v69: **cerrados 0**;
**nuevos 0**. Quedan **18 gaps itemizados abiertos** de 25.
Sin claves nuevas no se puede cerrar nada de lo bloqueado por
cuenta/claves; la sesión, el feed y el replay confirman que nada
regresó.

### 2.1 Resumen medido

| Categoría | Medida v69 | Fuente |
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
| Gaps cerrados en v69 | **0** | §2.6 |
| Endpoints observados sin implementar (backend) | **0** | §2.2 |
| `device_id` sin verificar (derivación exacta) | **1** (G-13, SE MANTIENE en `5154008e…` 8ª/9ª pasada en v69, sin reinicio nuevo; derivación exacta pendiente) | §2.2 |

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
| G-13 | `device_id`/`install_id` `5154008e…` | **SE MANTIENE 8ª/9ª pasada en v69** (antes `b95bed3a…` en v61–v65a, 9 pasadas; antes `5ed50dbd…` en v55–v60, 12 pasadas; antes `987207e7…` en v39–v54, 32 pasadas; causa del cambio verificada por 3ª vez en v65: reinicio VM 07:42:14 UTC → `/etc/machine-id` regenerado, nuevo valor `aac9ff14…`; **sin reinicio nuevo en v69** — `/etc/machine-id` con mtime 07:42:14, mismo valor `aac9ff14…`; `uptime` 1 h 48 min a las 09:29:58 UTC); **función exacta de derivación NO VERIFICADA** (sha256/md5/sha1 y uuid5 del machine-id no reproducen el valor; `main.js` no contiene la generación) | Derivación exacta (renderer del cliente) o tráfico que la discrimine |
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

**5 DIVERGENTE en strict** (de 296 filas; `resultados-replay-v69.json`).
Las 5 son **confirmadas/correctas — 0 gaps reales** (idénticas a v68):

| Fila | Real | Clon | Veredicto |
|---|---|---|---|
| H01 `GET /health` | 200, 72 B, release `8effdc3` | 200, 72 B, release `fc04fdd` | **Confirmada/correcta: referencia del replay desactualizada** (el sondeo es anterior al redespliegue; el vivo actual es `fc04fdd`, verificado en v69) — no es gap del clon |
| H05 `GET /widgets/health` | 200, 81 B | 401, 38 B | **Confirmada/correcta: otro host** (`dexter.up.railway.app`, hoy dado de baja); en el host backend el 401 es correcto |
| H06 `GET /widgets/health` | 200, 81 B | 401, 38 B | **Confirmada/correcta: otro host** (`widgets.up.railway.app`, hoy dado de baja) |
| T04 `GET /cdn-cgi/trace` | 200, 266 B | 401, 38 B | **Confirmada/correcta: fuera del backend** (endpoint de diagnóstico Cloudflare, no del backend Dexter) |
| U01a `GET /updater/latest.yml` | 200, 357 B, sha `b02433fc…` | 200, 357 B, sha `dcee3111…` | **Confirmada/correcta: referencia desactualizada** (el vivo actual es `dcee3111…`, byte-idéntico al clon — feed v69) |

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

**0 cambios de clase vs v68** (590 claves comparadas una por una,
por índice (id, modo); 592 filas con B264 duplicado por modo).
49 filas difieren solo en `sha_clon` con mismo status y mismos
bytes (contenido dinámico: timestamps/UUIDs generados en cada ejecución; todas en modo dev, mismos 49 ids únicos que en v68;
**H01 en strict coincide en `sha_clon` otra vez** (`70c92308…` en
ambas — la petición H01 strict del replay cayó en el mismo segundo
de `uptime_s` en las dos ejecuciones; **0 strict sha-only entre
las filas EXACTO**, como en v68). En v67→v68 habían sido 49 filas
(49 en dev; H01 en strict coincidió); la lista de ids es idéntica
a v68 (B02, B03, B107, B109, B113, B114, B115, B116, B120, B125,
B127, B132, B133, B137, B138, B141, B163, B172, B183, B184, B185,
B195, B196, B201, B210, B211, B212, B214, B223, B228, B233, B247,
B252, B31, B53, B56, B57, B62, B63, B64, B78, B80, B83, B84, B88,
B90, B96, B99, H01). Sin regresión.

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

### 2.6 Cerrados en v69 (0)

Ningún gap se cierra en v69. Sin claves nuevas no se puede cerrar
nada de lo bloqueado por cuenta/claves; el bump de versión y la
re-verificación de sesión, feed y replay confirman que nada
regresó. G-06/G-07 siguen cerrados desde v65 con el puente Puter
(STT y visión).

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

## 3. Bloque 2 — sesión packed 3.5.4 vs clon v68 (dos pasadas, DUR=195)

Setup: `cliente-local/sesion-v69/` copiado de sesion-v68 con
`rsync -a` (excl. `logs/` y `*.db`). Scripts renombrados con
`sed` en dos pasadas (`V68→V69` y `v68→v69`), así que los
directorios `logs/V69-passthrough/` y `logs/V69b-passthrough/`
nacieron con el nombre correcto (lección v46 aplicada, sin
renombre manual). El texto heredado "(clon v67, …)" se CORRIGIÓ a
"(clon v68, …)" con el sed adicional `s/clon v67/clon v68/g`
aplicado a los 8 scripts de sesión (lección v62/v64 aplicada; el
segundo sed "Clon v67 propio" → "Clon v68 propio" es aparte porque
el primero es case-sensitive). `logs/` se creó en el montaje ANTES
de arrancar el clon (lección v43). `app-update.yml` se cambió a
`http://127.0.0.1:18087/prod` antes de la pasada (a) y se restauró
a `.../updater` después de la pasada (b); `diff` limpio contra
`app-update.yml.v69-backup` y la copia usada en /prod guardada
como `app-update.yml.v69-prod-used`. `sesion-v68/` quedó intacto
(solo se leyeron `logs/tmp/norm-v68a.txt` y `norm-v68b.txt`).
Asar md5 `a33e5397c9acb2d3104e779c8694d2d7` y binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a` (idénticos a v68).

**Pasada (a) 09:21:50–09:25:23 UTC** (clon v68 PID 20326, sin
clave): `proxy_start` 09:21:50.547. 1er manifiesto +6,934 s
(09:21:57.481), 2º +25,767 s (09:22:16.314), gap 18,833 s.
Silencio **[205,123, 206,123] s** (fin.txt 09:25:23 − último POST
09:21:57.877); última línea Chromium 09:25:20.117 (+202,240 s
tras el último POST). `device_id`/`install_id` **`5154008e…`
SE MANTIENE, 8ª pasada**. Sondas (a) 12/12 (09:21:42.705–42.964)
con los valores de v68a (diff normalizado 0 salvo la etiqueta de
versión v67→v68). Latencias por el proxy: ui-updates 139,4 ms,
access/status 182,0 ms. Log del clon (a): 19 líneas (igual que
v68a: 1 arranque + 1 sonda manual GET /health 09:21:41.040 + 12
sondas + 5 sesión). DB: `sesion_acceso` 2 filas,
`evento_telemetria` 1, `eventos_telemetria` 0 (deliberado v43,
G-12).

**Pasada (b) 09:26:13–09:29:47 UTC** (clon v68 PID 21013, CON
clave fallback real, sha256[:8] `933ad702`, longitud 14, valor
nunca mostrado): `proxy_start` 09:26:14.117. 1er manifiesto
+6,686 s (09:26:20.803), 2º +25,410 s (09:26:39.527), gap
18,724 s. Silencio **[205,631, 206,631] s**; última línea
Chromium 09:29:43.690 (+202,321 s). `device_id` **`5154008e…`
SE MANTIENE, 9ª pasada**. Sondas (b) 13/13 con los shas de v68b
(diff normalizado 0 salvo los contadores RL — `remaining` 599,
`reset` 60, bucket fresco por ejecución única, §3.13). Latencias
por el proxy: ui-updates 177,6 ms, access/status 129,1 ms. Log
del clon (b): 28 líneas (3 inicio/clave + 1 health 09:26:07.885
+ 13 sondas + 5 sesión + 6 AutoBlur post-sesión). DB: 2/1/0
(como en (a)).

**Ambas pasadas:** manifiesto OTA ×2 (65.621 B, md5
`236079a2…`), ui-updates 200 con `app_version` 3.5.4, channel
"prod", reason `main_mismatch`, 364 ficheros, 52.408.703 bytes;
access/status 200, 48 B exactos; `electron.log` 94 líneas (92 no
vacías), `proxy.ndjson` 7 eventos; 26 líneas ERROR, 0 sentry,
`music warmup skipped` 1; AutoBlur en frío 0 intentos. `state.json`
final: `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`.
Multiset Electron (a) vs (b): **0 diff** (normaliza-electron.py +
`LC_ALL=C sort`); vs v68a/v68b idéntico salvo las 4 líneas de
ruta (sesion-v68→sesion-v69). El manifiesto va fuera del proxy
(0 manifiestos en `proxy.ndjson`, conocido desde v34); los
tiempos de manifiesto salen del log del clon. **Silencio ≥189 s
establecido en ambas pasadas — 45ª vez consecutiva.** Gap mínimo
de la serie sigue 17,539 s (v24a). Ambos gaps en rango;
clasificación v19 CONFIRMADA, no reabierta. Probes post-sesión
AutoBlur 6/6 (09:29:53.427–53.435, shas idénticos a v20–v68:
B265 `49f86dea`, B266 `99284e92`, B267 `939e19a6`, B268
`49cc7f60`, B269 `00c4992f`, C07 `5f82b1bb`). Ambos clones parados
por PID exacto; puertos 18084/18087 libres; `server.py` md5
intacto al final de las sesiones (`982f61e1…`, pre-parche).
Uptime 1 h 48 min a las 09:29:58 UTC.

### 3.1 2ª absoluta — (a) +25,767 s en banda; (b) +25,410 s en banda

- **(a) +25,767 s: EN BANDA 25,34–30,00 s** (a 0,427 s del borde
  INFERIOR). Solo observación (decisión v24: el gap es el único
  criterio; gap (a) 18,833 s en rango). No es una regresión.
- **(b) +25,410 s: EN BANDA** (a 0,070 s del borde inferior —
  **segundo valor (b) más ajustado de la serie tras v55b +25,360 s,
  a 0,020 s del borde**). Solo observación (decisión v24: el gap
  es el único criterio; gap (b) 18,724 s en rango). No es una
  regresión.
- Precedentes (b): v68b +26,318 s (a 0,978 s del borde inferior),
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
  (a 0,697 s), v50b +27,543 s (a 2,203 s), v49b +25,469 s (a
  0,129 s), v48b +25,390 s (a 0,050 s), v47b +25,499 s (a 0,159 s),
  v46b +26,037 s (a 0,697 s), v45b +25,795 s (a 0,455 s), v43b
  +25,562 s (a 0,222 s del borde), v44b +27,278 s, v42b +27,020 s,
  v41b +26,766 s, v40b +26,179 s.

### 3.12 Seguimiento device_id

**SE MANTIENE 8ª/9ª pasada en v69** — (antes `b95bed3a…` en
v61–v65a, 9 pasadas; antes `5ed50dbd…` en v55–v60, 12 pasadas;
antes `987207e7…` en v39–v54, 32 pasadas). **Sin reinicio nuevo en
v69**: `/etc/machine-id` con mtime 07:42:14, mismo valor
`aac9ff14…` (el del reinicio de v65); uptime 1 h 48 min a las
09:29:58 UTC. La causa del cambio (reinicio VM 07:42:14 UTC)
sigue **VERIFICADA por 3ª vez** (v55, v61, v65). La función exacta
de derivación sigue **NO VERIFICADA**. Gap G-13: causa
identificada y verificada (tercera vez); derivación exacta
pendiente; estabilidad en curso (8ª/9ª pasada). Se vigila en v70
(¿se mantiene `5154008e…` 10ª/11ª pasada?).

### 3.13 Sondas (b) en una sola ejecución (lección v66)

Las sondas (b) se ejecutaron **una sola vez** — con `python3
probes-v69b.py` **sin redirigir** (lección v66 aplicada: el script
escribe él mismo `logs/probes-v69b.txt` vía OUT; redirigir
duplicaría la cabecera, como en v66). 13/13, shas idénticos a
v68b; diff normalizado 0 salvo los contadores RL (`remaining`
599, `reset` 60 — bucket fresco por ejecución única; en v68 la
repetición no existió y también dio 599/60). El log del clon (b)
suma 28 líneas (no 41) y la DB tiene 2 filas `sesion_acceso`
(no 3). Sin efecto en el veredicto. Detalle en
`informe-sesion-v69.md` §3.13. Lección v66 confirmada: nunca
redirigir la salida de `probes-v69b.py` (ni de sus sucesores).

**Sin incidencia de fecha en v69:** analiza-sesion.py ya fija
`datetime(2026, 12, 7, …)` desde v44 (lección v44 aplicada) y la
sesión v69 corre el mismo día — los silencios salieron correctos
al primer análisis.

Detalle completo en
`cliente-local/sesion-v69/informe-sesion-v69.md` y
`silencio-189-v69.md`.

## 4. Bloque 3 — feed R2 + Clerk, quincuagésima tercera ventana: sin cambios reales de cuerpo; `X-Clerk-Cell` sigue ausente (32ª ventana)

Ventana 2026-12-07 09:19:52–09:20:00 UTC. **11/11 sondas, sin
cambio de cuerpo.** Feed sigue **3.5.4** (no hay 3.5.5):
`latest.yml` 357 B `dcee3111`, `latest-mac.yml` 864 B `a7fb4f23`,
manifiesto 65.621 B `8015aa08`, `latest-linux.yml` 404, 27.150 B
`62c1c0b2`; HEAD instalador `Content-Length: 115048880`, mismo
ETag/LM (Sun, 06 Dec 2026 12:30:04 GMT), PoP SEA esta ventana
(antes MIA).

- **K01 JWKS 450 B `5d8dd15b` — 54ª ventana sin rotación; LM Mon,
  07 Dec 2026 06:34:01 GMT (NUEVA generación; v68: 13:47:07 GMT
  Dec 6, SJC — la misma generación que sirvió v40), PoP MIA, HIT,
  con cabecera `Age: 77483` esta ventana (el fichero de cabeceras
  se mantiene en 34 líneas); el cuerpo es byte-idéntico.**
- **K02 environment 9.510 B raw `17a4a508` — LM Mon, 07 Dec 2026
  08:23:13 GMT (MISMA generación que v68), PoP ORD,
  CF-Cache-Status: HIT, con cabecera `Age: 3401` esta ventana (el
  fichero de cabeceras se mantiene en 35 líneas; el cuerpo
  guardado redactado tiene diff 0 contra v68).**
- K03 bundle 5.125.12, 320.433 B `905c8681`, mismo ETag, 23
  líneas, `Cache-Control: public, max-age=31536000,
  s-maxage=31536000, immutable`, sin `Expires:`.
- K08 `/sign-in` 404, 19 B `b16e1576`; K09 `/oauth/authorize`
  302, 74 B `15591e66` (misma Location).
- K07 `/v1/client` 300 B, raw sha `1b41707a…` — solo el id
  efímero (`client_3N8g2xy3gOcpH138ZkIe2ToQYSM` →
  `client_3N8ifRKKLyJp61FAFwGricVWI1Y`) + timestamps
  (1796633904279 → 1796635197026). **Normalizado byte-idéntico**
  (JSON `sort_keys=True`, sha `7838f44486fed793` — mismo sha
  normalizado que en v49–v68).

**`X-Clerk-Cell` sigue AUSENTE en v69: 0 ocurrencias en las 6
respuestas Clerk (32ª ventana consecutiva sin ella; v37 la tenía
en 5; K03 nunca).** Cuerpos sin cambio; el clon nunca sirvió
`X-Clerk-Cell`, así que sin parche. Se confirma la tendencia a
retirada.

**Redacción:** NEL + set-cookie redactados en 6/6 ficheros
Clerk; líneas preservadas 34/35/23/35/26/25 (K01 se mantiene en
34; K02 se mantiene en 35; sin pérdida de líneas; K03 se mantiene
en 23 con Cache-Control con s-maxage=31536000, immutable y sin
Expires: — la forma de v68 se mantiene, ver
`feed-clerk-v69/informe-feed-clerk-v69.md` §4); solo K07 tiene
una línea real `Authorization:` redactada (1, el JWT anónimo
efímero del cliente); 0 `Authorization:` con valor en ningún
fichero (los eyJ del árbol son base64 dentro del cuerpo del
manifiesto OTA U03, igual que en v68). `pk_live` en K03: 1 línea
con el prefijo literal, sin valor. **Redacción `Authorization:`
aplicada por 36ª vez.**

**Comparación vs clon v68** (puerto 18097, PID 20151 del proceso
python3, parado después por PID exacto; puerto libre): **16/16
rutas idénticas a la comparación de v68**
(`clon-comparacion-v69.json` vs `clon-comparacion-v68.json`, 0
rutas distintas; solo cambia la etiqueta clon v67→v68). Las 8
rutas de feed/manifiesto son byte-idénticas al real; las 8 rutas
Clerk dan el mismo 404 NestJS / 401 que en v68 (el clon no sirve
la Frontend API de Clerk por diseño; sin decisión de javier no
cambia).

Sin incidencia de ejecución en v69: la sonda completó 11/11 al
primer intento. Detalle en
`feed-clerk-v69/informe-feed-clerk-v69.md` y `k07-efimero-v69.md`
(raíz del clon, lección v40). Trabajo en `feed-clerk-v69/`
(scripts copiados de v68 con sed; etiquetas actualizadas "clon
v67"→"clon v68", "dexter-clon-backend-v67"→
"dexter-clon-backend-v68", "Quincuagésima segunda"→
"Quincuagésima tercera").

## 5. Bloque 4 — verificación en vivo de `/health`: release sigue `fc04fdd`

2026-12-07 ~09:19 UTC: kortex-backend `/health` → 200,
`{"status":"ok","api_version":"v1","uptime_s":131698,"release":"fc04fdd"}`,
72 B. Re-chequeado 09:39:37 UTC: uptime 132.907 s, 72 B.
`/widgets/health` sin clave → 401,
`{"ok":false,"error":"MISSING_API_KEY"}`, 38 B (cuerpo verificado
en v41). **Release sigue `fc04fdd`; sin parche en este punto.**
El clon sirve 72 B por diseño (uptime propio de 6 dígitos); el
real con uptime de 6 dígitos mide también 72 B — ver el comentario
de `health_body()` en server.py.

## 6. Bloque 1 (continuación) — claves de terceros (OpenAI/xAI/Clerk)

**OpenAI/xAI siguen sin llegar** (re-comprobado al arrancar v69,
antes de empaquetar y en el entorno por nombre de variable:
ninguna variable OPENAI/XAI; solo el falso positivo
`JARVIS_TRACE_CONTEXT`). Sin ellas no hay pruebas reales de
realtime OpenAI/xAI contra el clon. Quedan para v70. STT y visión
ya no dependen de ellas: G-06/G-07 **CERRADOS** en v65 con el
puente Puter (§1, §2.6). B97 sigue solo-OpenAI y B109 solo-xAI
(purpose `transcri`: OpenAI); el realtime por Puter queda NO APTO
por plan de pago, medido en vivo en v66 (§1). test_77 pinna la
matriz B109 sin token Puter (ver §1 y §7 P3).

**Puter:** sigue presente (`docs-servicios/.env.puter`, modo 600,
381 B, 1 línea; JWT 3 partes, HS256/kid v2/typ JWT verificado en
v65 — el valor NUNCA se reproduce). No se re-probó el WS beta en
v69 (ver §1: sin cambio de plan no hay nada nuevo que medir).
Como pasó por el chat, conviene revocarlo/regenerarlo en el
dashboard de Puter cuando javier pueda (aviso, no se hace aquí).

**Clerk:** rotación de la secret key pendiente (pasó por el chat;
javier debe rotarla en el Dashboard y enviar la nueva como
archivo). `clerk.txt` sigue en 283 líneas, md5
`fcf3fe6be55bb82100fcb1a3fa62f253` (misma clave, sin rotación en
v69; re-verificado en v69). Con la rotación, re-verificar la
Backend API en v70. La secret key vive en
`~/workspace/dexter-clon/docs-servicios/.env.clerk` (modo 600,
151 B) — su valor NUNCA se reproduce.

**Frontend API de Kortex:** el clon sigue sirviendo el Clerk
capturado de Dexter; el override a la app de Kortex
(`CLERK_PUBLISHABLE_KEY`/`CLERK_APP_ID`) queda para v70, cuando
javier decida.

**Inworld:** clave verificada en vivo en v42/v43 (§1.4 de v43) y
TTS real funcionando contra el clon (WAV con audioConfig); la
clave NO queda en el entorno del clon (solo en inword.txt; el
cableado se activa exportando `INWORLD_API_KEY`). Gap G-22
CERRADO en v43.

**Discord/Twitch/Kick/Telegram:** client secrets verificados en
vivo por el analizador, pero no puestos en el entorno del clon
(los valores viven solo en `docs-servicios/zip/*.txt`). El canje
real B271/B272 se activa exportando `DISCORD_CLIENT_SECRET` /
`TWITCH_CLIENT_SECRET` (+ IDs y redirect URIs). Sin ellos, el clon
responde 501 `sin_clave_configurada` (test_69/test_70). Gaps
G-08/G-09.

**Railway** (trabajo del padre, contexto): 9 claves puestas en
Railway 2026-12-07 01:31 CET (CLERK_SECRET_KEY,
TELEGRAM_BOT_TOKEN, DISCORD_CLIENT_ID/SECRET,
TWITCH_CLIENT_ID/SECRET, KICK_CLIENT_ID/SECRET, INWORLD_API_KEY);
`/health` en Railway 200, release `fc04fdd` (verificado ~09:19
UTC, uptime 131.698 s; re-chequeado 09:39:37 UTC, uptime 132.907
s). Faltan solo OPENAI_API_KEY y XAI_API_KEY.

## 7. Parches aplicados (coordinador)

`aplicar-parche-v69.py` (escrito directamente, no derivado del
generador de v38). Backups `.v68` verificados (md5 idénticos a los
pre-parche: server.py `982f61e1…`, test_server.py `c9a96cb9…`,
run_tests.py `ac969c43…`, README.md `adf999e7…`). **Aplicado
limpio al primer intento.**

- **P1 `server.py`** (VERSION v68→v69 + entrada v69 en el
  comentario de historial; 3.001 líneas, **sin cambio de
  comportamiento**): el realtime Puter NO se cablea (NO APTO por
  plan de pago, §1); B97/B109 sin cambio de puerta.
- **P2:** sin cambios en `endpoints.json` /
  `endpoints-estado.json` (router 308; locales 285, sin_local 23;
  inferido 143, observado 165 — iguales a v42–v68).
- **P3 `tests/test_server.py`** (SIN test nuevo; bump de 18
  literales de cabecera `dexter-clon-backend-v68→v69` y 18
  comentarios "ya dice v68."→v69 + test_71 VERSION v69 — en el
  MISMO paso que el parche, lección v65): test_77 (de v67, matriz
  B109 sin token Puter) sigue pinnando: servidor principal de la
  suite — sin claves, `PUTER_AUTH_TOKEN` False en `/__clon/info`
  — B97 → 501 `OPENAI_API_KEY`; B109 sin purpose → 501
  `XAI_API_KEY`; B109 con purpose: "transcri" → 501
  `OPENAI_API_KEY`; el detalle nombra SOLO la clave del proveedor
  real, nunca `PUTER_AUTH_TOKEN`.
- **P4 `tests/run_tests.py`** (prosa "endpoints-estado.json
  v68"→v69).
- **P5 `README.md`** (título v68→v69 + sección v69 con las cifras
  reales de esta versión).

## 8. Cambios en v69 (ficheros)

- **server.py:** 3.001 líneas (v68: 3.001 — sin cambio de líneas:
  solo VERSION + entrada v69 del historial), md5
  `d3f715dc04f418eedd9e7afbec811993`, sha256
  `6e4ae933674bdaf85402c2ca34718f69bf153bdf82bb0116d5d6d358c1932a59`,
  `VERSION = "dexter-clon-backend-v69"` (línea 84), assert
  `len(ROUTES) == 308` (línea 690).
- **tests/test_server.py:** 3.266 líneas, md5
  `b775f7426228d675f45abaed998d1d2a`, 77 tests
  (test_01..test_77).
- **tests/run_tests.py:** md5
  `810060965007f870585bfc5cb2e6e95c`, prosa con
  "endpoints-estado.json v69".
- **endpoints.json:** md5 `61fee7742ee39bcfd2896fa68baa8139` (308
  endpoints, sin cambio vs v42–v68).
- **endpoints-estado.json:** md5 `1c19b12602411599d47cf10b63019b2e`
  (sin cambio vs v42–v68).
- **README.md:** md5 `c6096b9b32f6747d074e9759fb0b4375` (título v69
  + sección v69).
- **tests/RESULTADOS.md:** md5
  `098855126a137e8b0951e0c772e8752f`, 129/129 PASS.
- **Docs nuevos:** `silencio-189-v69.md`, `k07-efimero-v69.md`,
  `cliente-local/sesion-v69/informe-sesion-v69.md`,
  `feed-clerk-v69/informe-feed-clerk-v69.md`,
  `replay-v11/resultados-replay-v69.json`,
  `aplicar-parche-v69.py`. (`tools/deriva-package-v69.py` y
  `tools/package-v69.py` quedan en disco, fuera del ZIP — como
  package-v68.py en v68.)
- En el ZIP van además, sanitizados:
  `docs-servicios/INFORME-servicios.md` y
  `docs-servicios/.env.example` (sanitizados, 0 valores secretos),
  `docs-servicios/integracion-kortex-v41.md`,
  `docs-servicios/verificacion-clerk-v41.md` y
  `docs-servicios/verificacion-tts-inworld-v42.md`. **NO van:**
  `.env.clerk`, `.env.puter`, `verifica-clerk-v41.py`,
  `prueba-tts-inworld-v42.py`, `prueba-tts-inworld-v43.py`,
  `prueba-tts-v42-respuesta.bin`, `prueba-tts-v42.mp3`,
  `compara-v43.db` … `compara-v68.db`, `prueba-tts-v43.db` ni los
  6 ficheros en bruto de `docs-servicios/zip/` (credenciales de
  javier, nunca en un ZIP).

## 9. Tests

**129/129 PASS, 0 FAIL** (`python3 tests/run_tests.py`): 77
servidor + 28 realtime + 24 STRICT_AUTH. **Sin test nuevo en v69**
(test_77, de v67, matriz B109 sin token Puter — ver §7 P3). El
parche se aplicó limpio al primer intento; el run post-parche se
interrumpió por un reinicio del servicio (ver §12) y el re-run
limpio fue 129/129 PASS (sin FAILs de cabecera: el bump de 18
literales + 18 comentarios se aplicó en el mismo paso que el
parche — lección v65 aplicada).

## 10. Replay clon vs sondeo (post-parche)

`replay-v11/replay.py` (arranca/para el clon en 18081 dev y 18082
strict): **strict 273/5/18, dev 115/163/18** (592 filas; server
sha256 v69 `6e4ae933…` vs v68 `6a4ff593…`). Frente a v68 (strict
273/5/18, dev 115/163/18): **SIN CAMBIOS de clase** (0 filas
cambian de clase, comparadas por índice (id, modo) una por una,
590 claves; 49 filas difieren solo en `sha_clon` con mismo status
y mismos bytes — contenido dinámico, todas en modo dev, mismos 49
ids únicos que en v68; H01 en strict coincide en `sha_clon` otra
vez (`70c92308…` en ambas ejecuciones — la petición H01 strict
del replay cayó en el mismo segundo de `uptime_s`); **0 strict
sha-only entre las filas EXACTO**, como en v68; en v67→v68 habían
sido 49 filas con los mismos 49 ids únicos en dev + H01 en strict
— la lista es idéntica); las 5 divergencias strict restantes son
todas confirmadas/correctas (H01, H05, H06, T04, U01a — §2.3, 0
gaps reales). B90 strict sigue EXACTO (el replay normaliza el
ticket). B270/B271/B272 no aparecen en el replay (sin referencia
de sondeo). No se fuerzan los números. Detalle y enumeración
completa de las 5 divergencias strict en §2.3. El replay se
ejecutó una vez en v69, contra el server v69 post-parche
(273/5/18) — el bump de versión no cambia ninguna clase. (Nota:
B264 aparece duplicado por modo en el JSON — 592 filas = 295 ids
× 2 modos, con B264 ×2 por modo; el conteo por clase es el del
resumen del replay.)

## 11. Qué sigue NO VERIFICADO (acumulado — ver § GAPS A CERO)

- **OpenAI/xAI (realtime B97/B109):** re-comprobado al arrancar
  v69 y antes de empaquetar — siguen sin llegar. Sin ellas no hay
  pruebas reales de realtime OpenAI/xAI contra el clon. Quedan
  para v70. STT y visión ya no dependen de ellas: G-06/G-07
  CERRADOS en v65 con el puente Puter. B97 sigue solo-OpenAI y
  B109 solo-xAI (purpose `transcri`: OpenAI); el realtime por
  Puter queda NO APTO por plan de pago, medido en vivo en v66
  (WS beta `subscription_required`, cierre 1008; SDK 2.6.5 sin
  módulo realtime; `/drivers/call` sin driver realtime). Solo se
  re-verifica si javier contrata el plan de pago.
- **Rotación de la secret key de Clerk:** pendiente (pasó por el
  chat; javier debe rotarla en el Dashboard y enviar la nueva como
  archivo). `clerk.txt` sigue en 283 líneas, md5
  `fcf3fe6be55bb82100fcb1a3fa62f253` (misma clave, sin rotación en
  v69; re-verificado en v69). Con la rotación, re-verificar la
  Backend API en v70.
- **Revocación/regeneración del token de Puter:** pendiente
  (pasó por el chat; aviso, no se hace aquí).
- **Frontend API de Kortex:** el clon sigue sirviendo el Clerk
  capturado de Dexter; el override a la app de Kortex
  (`CLERK_PUBLISHABLE_KEY`/`CLERK_APP_ID`) queda para v70, cuando
  javier decida.
- **G-23 (JWT en modo dev):** espera decisión de javier — ¿el
  clon por defecto debe exigir Bearer como el real? Sin decisión,
  no cambia el comportamiento.
- **AutoBlur (G-01–G-05):** 0 en las 3 capturas; Pro de pago +
  horas compradas (decisión y gasto de javier).
- **`device_id` (G-13):** SE MANTIENE en `5154008e…` 8ª/9ª pasada
  en v69 (sin reinicio nuevo; `/etc/machine-id` con mtime
  07:42:14, mismo valor `aac9ff14…`; uptime 1 h 48 min a las
  09:29:58 UTC); función exacta de derivación sin verificar (los
  hashes simples del machine-id no reproducen el valor).
- **B73, B91, B48, B146, B57, B104, B196, B47/B48:** sin evidencia
  nueva en v69; documentados en §2.2 (G-14–G-20).
- **Callbacks OAuth (B271/B272, G-08/G-09):** sin client secrets,
  redirect URIs propias ni `code` real; el canje real sigue sin
  ejercitarse.
- **Twitch/Discord/Kick:** client secrets verificados en vivo por
  el analizador, pero no puestos en el entorno del clon (los
  valores viven solo en `docs-servicios/zip/*.txt`).
- **K07 / X-Clerk-Cell:** K07 solo cambia el id efímero +
  timestamps (normalizado byte-idéntico, sha
  `7838f44486fed793`); `X-Clerk-Cell` ausente 32ª ventana
  consecutiva.
- **JWKS:** 54ª ventana sin rotación en v69 (cuerpo `5d8dd15b`);
  se vigila la 55ª ventana en v70.
- **Sesión vs v69:** ¿se mantiene `5154008e…` 10ª/11ª pasada? ¿la
  2ª absoluta (b) sigue en banda tras los 0,070 s de v69b?
- **B264 WS (`ws://127.0.0.1:4455`):** protocolo WS local sin
  evidencia observada.
- **Deriva U01:** `inferido` en `endpoints.json`, `observado` en
  `endpoints-estado.json` (preexistente, no introducida por v42);
  documentación, no tocar sin evidencia.
- **Docker:** bloqueado en esta VM (dockerd arranca, `docker run`
  falla setns). No es un gap del clon; no se reintenta sin cambio
  de entorno.

## 12. Incidencias

- **Parche v69: aplicado limpio al primer intento.** El assert del
  historial usó el final de la ÚLTIMA entrada (v68, que termina en
  `...sin cambio):` — lección v67 aplicada, ancla verificada antes
  de escribir el parche). Los backups `.v68` se verificaron (md5
  idénticos a los pre-parche). Sin efecto en el veredicto.
- **2ª absoluta (a) +25,767 s EN BANDA** (a 0,427 s del borde
  INFERIOR). Solo observación (decisión v24: el gap es el único
  criterio; gap (a) 18,833 s en rango). No es una regresión.
- **2ª absoluta (b) +25,410 s EN BANDA** (a 0,070 s del borde
  inferior — segundo valor (b) más ajustado de la serie tras v55b
  +25,360 s, a 0,020 s del borde). Solo observación (decisión v24:
  el gap es el único criterio; gap (b) 18,724 s en rango). No es
  una regresión.
- **Gap (a) 18,833 s / (b) 18,724 s, ambos en rango** — el mínimo
  histórico sigue 17,539 s (v24a). Sin re-apertura de v19.
- **`device_id` SE MANTIENE en `5154008e…` 8ª/9ª pasada en v69:**
  sin reinicio nuevo en v69 (`/etc/machine-id` con mtime
  07:42:14, mismo valor `aac9ff14…`; uptime 1 h 48 min a las
  09:29:58 UTC). La función exacta de derivación sigue sin
  verificar (los hashes simples del machine-id no reproducen el
  valor). G-13 sigue abierto (causa verificada 3ª vez en v65,
  estabilidad en curso).
- **Sondas (b) en UNA sola ejecución** (lección v66 aplicada):
  `python3 probes-v69b.py` sin redirigir — 13/13, shas idénticos a
  v68b; diff normalizado 0 salvo los contadores RL (`remaining`
  599, `reset` 60 — bucket fresco). El log del clon (b) suma 28
  líneas (no 41) y la DB tiene 2 filas `sesion_acceso` (no 3).
  Sin efecto en el veredicto.
- **Puter realtime: no re-probado en v69** — el veredicto de v66
  (WS beta con plan de pago, `subscription_required`, cierre 1008;
  SDK 2.6.5 sin módulo realtime; `/drivers/call` sin driver
  realtime) sigue vigente sin cambio de plan. Solo se re-verifica
  si javier contrata el plan de pago. Sin efecto en el clon (sin
  parche de comportamiento).
- **Log del clon (a) con 19 líneas** (igual que v68a): una sola
  sonda manual GET /health previa contra el clon (09:21:41.040) +
  12 sondas + 5 sesión + 1 arranque. La (b) tiene 28 líneas (3
  inicio/clave + 1 health 09:26:07.885 + 13 sondas + 5 sesión + 6
  AutoBlur post-sesión). Sin efecto en el veredicto.
- **Clon 18097 arrancado limpio con redirección directa a
  fichero** (`> feed-clerk-v69/logs/logs-compara-v69.log 2>&1`,
  PID 20151 del proceso python3, parado después por PID exacto;
  puerto libre). Sin `| tee | head` (lección v49 aplicada). Sin
  efecto en los datos. (El exec en segundo plano de ese clon
  termina con exit 143 SIGTERM al pararlo — es el kill esperado,
  no un fallo.)
- **Texto heredado CORREGIDO en v69:** la cabecera de
  run-sesion-v69.sh / run-sesion-v69b.sh y de
  probes-autoblur-v69b.py ya dice "(clon v68, …)" — el sed
  adicional `s/clon v67/clon v68/g` se aplicó a los 8 scripts de
  sesión al derivarlos (lección v62/v64 aplicada). El clon real de
  v69 es v68 (server.py md5 `982f61e102909cc131c843cee7d2035a`
  verificado al arrancar cada pasada y al final).
- **V mayúscula bien desde el montaje:** el sed de sesión se
  aplicó en dos pasadas (`V68→V69` y `v68→v69`), así que los
  directorios `logs/V69-passthrough/` y `logs/V69b-passthrough/`
  nacieron con el nombre correcto (lección v46 aplicada, sin
  renombre manual).
- **Comparación clon 18097:** el clon se arrancó en primer plano
  de `muse.exec` (sin &, lección v47 aplicada); el proceso python3
  quedó vivo (PID 20151, verificado con `ss -ltnp`) y se paró
  después por PID exacto; puerto 18097 libre verificado.
- **Multiset Electron sin ordenar** muestra reordenación de líneas
  (orden asíncrono de Chromium entre ejecuciones); la comparación
  canónica es la ordenada (normaliza-electron.py + `LC_ALL=C
  sort`): 0 diff (a) vs (b) y vs v68 salvo las 4 líneas de ruta.
  Sin efecto en el veredicto.
- **Replay v69:** 49 filas difieren solo en `sha_clon` vs v68
  (todas en modo dev, mismos 49 ids únicos que en v68; H01 en
  strict coincide en `sha_clon` otra vez — `70c92308…` en ambas
  ejecuciones; 0 strict sha-only entre las filas EXACTO, como en
  v68). 0 cambios de clase.
- **K01 LM NUEVA generación 06:34:01 GMT Dec 7 MIA HIT** (v68:
  13:47:07 GMT Dec 6 SJC HIT) con el mismo cuerpo sha `5d8dd15b`
  y con cabecera `Age: 77483` esta ventana (el fichero de
  cabeceras se mantiene en 34 líneas); **K02 MISMA generación
  08:23:13 GMT ORD HIT** (igual que v68) con cabecera `Age: 3401`
  (el fichero de cabeceras se mantiene en 35 líneas; el cuerpo
  redactado tiene diff 0 contra v68). Sin rotación JWKS (54ª
  ventana).
- **K03: sin cambio en v69** — Cache-Control con
  s-maxage=31536000, immutable, sin Expires:, cuerpo byte-idéntico
  (sha `905c8681…`) — el fichero de cabeceras se mantiene en 23
  líneas. Sin efecto en el clon.
- **Sondas (b) con python3, no con bash:** probes-v69b.py se
  invocó directamente con `python3` (lección v61 aplicada, sin el
  rc=2 de v61) — 13/13 sondas, diff normalizado 0 contra v68b
  (salvo los contadores RL por la ejecución única en bucket fresco,
  §3.13). Sin efecto en los datos.
- **Interrupción del primer run de tests post-parche:** el exec de
  `python3 tests/run_tests.py` se interrumpió por un reinicio del
  servicio (la tool no completó; RESULTADOS.md seguía con fecha
  09:12, la de v68; ningún proceso de test quedó vivo ni puertos
  en escucha). El re-run limpio dio 129/129 PASS a las 09:38:45
  UTC. Sin efecto en el veredicto.
- **Lecciones v69 de deriva de informes (para v70):** el rep del
  Seguimiento del veredicto y el de la lista encadenada de §3.1
  llegan con el texto v68 MAL en deriva-informe-v68.py (v66b/v66a/
  "reinicio de v66" en el Seguimiento; lista colapsada sin v65 en
  §3.1) — el informe v68 en disco se corrigió a mano en v68 pero
  el .py no; en la generación de deriva-informe-v69.py se
  parchearon a mano ambos reps (OLD = texto REAL de
  informe-sesion-v68.md; NEW = texto v69 con los mismos hechos
  fijos). "lección v66" y "lección v67" deben protegerse del
  desplazamiento (siguen siendo v66/v67).
- **Docker:** bloqueado en esta VM (documentado, no reintentado
  sin cambio de entorno).

## 13. Integridad de v1–v68 (re-verificada en v69)

Re-verificación 2026-12-07 ~09:40 UTC, con `zipfile.testzip()` en
memoria (sin extraer en /tmp) sobre los 68 ZIPs de
`~/workspace/your_files/` (v1–v41 con sufijo 20261206, v42–v68 con
sufijo 20261207): **68/68 OK, 0 corruptos.** Captura total
intacta: `dexter-captura-total-20261206.zip`, 5.708.831 B, md5
`40be5a21ea2320a7385cd65d7e3f3154`, testzip OK, 1.505 archivos.
v68 intacto: `dexter-clon-backend-v68-20261207.zip`, 6.028.322 B,
md5 `8aa5b249b6f89b05c9eaca310f7c8e32`. v67 intacto:
`dexter-clon-backend-v67-20261207.zip`, 5.930.824 B, md5
`116e4f27e8bb26ca4ba8965e06d27af1`. Capturas Pro en disco (md5
re-verificados en v64, sin cambios desde v38):
`dexter-captura-pro.mitm` `daf34215…`,
`mi-uso-trafico.mitm` `a51ee93f…`, `dexter-directo.mitm`
`5e318030…`.

## 14. Empaquetado

`~/workspace/your_files/dexter-clon-backend-v69-20261207.zip`, generado por
`tools/package-v69.py` (derivado de `tools/package-v68.py` con
`tools/deriva-package-v69.py`). Contiene server.py v69 (md5
`d3f715dc04f418eedd9e7afbec811993`, sha256 `6e4ae933674bdaf85402c2ca34718f69bf153bdf82bb0116d5d6d358c1932a59`, 3.001 líneas),
tests/ (RESULTADOS.md, 129/129 PASS), informe-v69.md (este informe,
completo, sin placeholders), INDICE.md, MD5SUMS.txt, endpoints.json (308),
endpoints-estado.json, los 7 docs nuevos de v69
(silencio-189-v69, k07-efimero-v69, informe-sesion-v69,
informe-feed-clerk-v69, resultados-replay-v69.json,
aplicar-parche-v69.py, ENTRADA-v70.md) +
`docs-servicios/INFORME-servicios.md` y
`.env.example` (sanitizados) + `docs-servicios/integracion-kortex-v41.md`
y `verificacion-clerk-v41.md`, `verificacion-tts-inworld-v42.md`,
`ENTRADA-v68.md` y **`ENTRADA-v70.md` DENTRO del ZIP** (lección v40: en v40 faltó la ENTRADA siguiente),
y la herramienta de parche v69. Verificación:
`unzip -t` limpio (sin errores), `zipfile.testzip()` OK en memoria,
informe dentro del ZIP completo (sin placeholders — verificado por
lectura directa del contenido del ZIP, byte-idéntico al de disco) y
`ENTRADA-v70.md` presente dentro del ZIP. No incluye los 364 archivos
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
