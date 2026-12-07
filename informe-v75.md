# Informe v75 — clon Dexter backend

## Resumen

v75 es una versión de **verificación, sin cambio de comportamiento**
(orden de javier 2026-12-06 10:22 CET, BLOQUE 1 de ENTRADA-v75.md):
**§ GAPS A CERO delta v75: cerrados 0, nuevos 0, quedan 18 de 25**.
Router **308/308**, tests **129/129 PASS** (sin test nuevo en v75;
test_77 de v67 sigue pinnando la matriz B109 sin token Puter).
**OPENAI_API_KEY y XAI_API_KEY LLEGARON durante v75** (OpenAI
12:38:24 UTC, xAI 12:47:12 UTC — con el parche ya cerrado a las
12:45, así que el cableado queda para v76 Bloque 1): OpenAI
**VÁLIDA** (GET /v1/models → 200, 100 modelos, gpt-4o-transcribe
presente, 10 modelos realtime) pero **SIN CRÉDITOS** (POST
/v1/audio/transcriptions → 429 insufficient_quota /
credit_balance_exhausted); xAI con team recién creado **SIN
CRÉDITOS NI LICENCIAS** (403 permission-denied en /v1/models,
/v1/realtime/client_secrets y /v1/chat/completions grok-4). El
realtime B97/B109 sigue solo con clave de proveedor y sin medición
en vivo (bloqueado por los créditos, no por falta de claves); el WS
beta de Puter **no se re-probó** (NO APTO por plan de pago, medido
en v66 — sin cambio de plan no hay nada nuevo que medir). Sesión
3.5.4 vs clon v74, DUR=195: **sin regresión, silencio ≥189 s en
ambas pasadas (51ª vez consecutiva)**; gaps 19,047/18,568 s (en
rango; mínimo de la serie sigue 17,539 s de v24a). El
`device_id`/`install_id` **SE MANTIENE en `e4c16dfd…` 11ª/12ª pasada**
(sin reinicio nuevo en v75; causa VERIFICADA por 4ª vez en v70; la
derivación exacta sigue sin verificar, G-13 sigue abierto). La 2ª
consulta absoluta (a) **+27,331 s, en banda** (a 1,991 s del borde
inferior) y la (b) **+25,287 s, POR DEBAJO de la banda por 0,053 s**
(4ª vez tras v39b, v52b y v72b). Las sondas (b) se ejecutaron
**una sola vez** (lección v66 aplicada: sin redirigir; RL
`remaining` 599, `reset` 60, bucket fresco).
Feed + Clerk, 59ª ventana: **sin cambios reales de cuerpo**
(3.5.4; JWKS 60ª ventana sin rotación), pero **`X-Clerk-Cell`
sigue AUSENTE** (38ª ventana consecutiva); K01 LM nueva generación
16:25:11 GMT Dec 6 (PoP DEN, HIT, con Age 81023 — 34
líneas), K02 nueva generación 12:17:32 GMT (PoP MIA, HIT, sin
Age — 34 líneas, cuerpo redactado con diff 0 contra v74).
`/health` en vivo sigue `fc04fdd` (12:09:33 UTC, uptime 141.905 s,
72 B; re-chequeado 12:19:38 UTC, uptime 142.511 s, 72 B).
**OpenAI y xAI llegaron, pero sin créditos para medir el realtime
en vivo.** El replay strict se mantiene en **273/5/18** (las 5
divergencias restantes son todas confirmadas/correctas, 0 gaps
reales; 0 cambios de clase vs v74; 50 filas difieren solo en
`sha_clon` — 49 en dev + H01 en strict, sha DISTINTO `2fd81a3d…`
vs `28008f48…` en v74). **Texto heredado "(clon v73, …)" de los
scripts de sesión CORREGIDO a "(clon v74, …)"** (lección v62/v64).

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

**Actualizaciones de javier durante v75:** las dos claves
(13:38 CET OpenAI, 13:47 CET xAI) y su verificación en vivo
(§6, §11); Railway con 11 claves (redeploy cc626e19… SUCCESS
13:54 CET). Sigue vigente la orden de 2026-12-07 08:23 CET
(cubrir OpenAI/xAI con Puter.js gratuito o un puente
OpenAI-compatible con modelos gratuitos, y cerrar los 20 gaps) y
la de 2026-12-06 10:22 CET ("nunca te pares hasta tener el clon
idéntico"). Railway sigue EN VIVO (kortex-backend, release
`fc04fdd`; 11 claves — **OPENAI_API_KEY y XAI_API_KEY ya puestas**
13:54 CET por el padre).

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

## 1. Bloque 1 — realtime y canje: claves llegaron durante v75, sin cableado (parche cerrado); sin test nuevo en v75

v75 no cambia el comportamiento del realtime ni del canje OAuth:
las claves llegaron con el parche ya cerrado (12:45) y el cableado
queda para v76 Bloque 1 (ver §6). Tampoco añade tests: test_77 de
v67 sigue pinnando la matriz B109 sin token Puter (ver §7 P3 y §9),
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

**Puter no se re-probó en v75:** el veredicto de v66 (WS beta con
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
Queda para v76, cuando llegue la evidencia.

## 2. GAPS A CERO — delta v75 (sección permanente desde v42)

Medido 2026-12-07 ~13:00 UTC sobre el estado v75
(`endpoints.json` md5 `61fee774…`, `endpoints-estado.json` md5
`1c19b126…`, `replay-v11/resultados-replay-v75.json`, 592 filas,
`server.py` sha256 `423a65b3…`). Delta en v75: **cerrados 0**;
**nuevos 0**. Quedan **18 gaps itemizados abiertos** de 25.
Sin claves nuevas no se puede cerrar nada de lo bloqueado por
cuenta/claves; la sesión, el feed y el replay confirman que nada
regresó.

### 2.1 Resumen medido

| Categoría | Medida v75 | Fuente |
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
| Gaps cerrados en v75 | **0** | §2.6 |
| Endpoints observados sin implementar (backend) | **0** | §2.2 |
| `device_id` sin verificar (derivación exacta) | **1** (G-13, SE MANTIENE en `e4c16dfd…` 11ª/12ª pasada en v75, sin reinicio nuevo; derivación exacta pendiente) | §2.2 |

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
| G-13 | `device_id`/`install_id` `e4c16dfd…` | **SE MANTIENE 11ª/12ª pasada en v75** (antes `e4c16dfd…` 9ª/10ª pasada en v74; antes `e4c16dfd…` 7ª/8ª pasada en v73; antes `5154008e…` en v65b–v69b, 9 pasadas; antes `b95bed3a…` en v61–v65a, 9 pasadas; antes `5ed50dbd…` en v55–v60, 12 pasadas; antes `987207e7…` en v39–v54, 32 pasadas; causa del cambio verificada por 4ª vez en v70: reinicio VM 09:35:59 UTC → `/etc/machine-id` regenerado, nuevo valor `6d09508d…`; **sin reinicio nuevo en v75** — `/etc/machine-id` con mtime 09:35:59, mismo valor `6d09508d…`; `uptime` 2 h 43 min a las 12:18:56 UTC); **función exacta de derivación NO VERIFICADA** (sha256/md5/sha1 y uuid5 del machine-id no reproducen el valor; `main.js` no contiene la generación) | Derivación exacta (renderer del cliente) o tráfico que la discrimine |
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

**5 DIVERGENTE en strict** (de 296 filas; `resultados-replay-v75.json`).
Las 5 son **confirmadas/correctas — 0 gaps reales** (idénticas a v74):

| Fila | Real | Clon | Veredicto |
|---|---|---|---|
| H01 `GET /health` | 200, 72 B, release `8effdc3` | 200, 72 B, release `fc04fdd` | **Confirmada/correcta: referencia del replay desactualizada** (el sondeo es anterior al redespliegue; el vivo actual es `fc04fdd`, verificado en v75) — no es gap del clon |
| H05 `GET /widgets/health` | 200, 81 B | 401, 38 B | **Confirmada/correcta: otro host** (`dexter.up.railway.app`, hoy dado de baja); en el host backend el 401 es correcto |
| H06 `GET /widgets/health` | 200, 81 B | 401, 38 B | **Confirmada/correcta: otro host** (`widgets.up.railway.app`, hoy dado de baja) |
| T04 `GET /cdn-cgi/trace` | 200, 266 B | 401, 38 B | **Confirmada/correcta: fuera del backend** (endpoint de diagnóstico Cloudflare, no del backend Dexter) |
| U01a `GET /updater/latest.yml` | 200, 357 B, sha `b02433fc…` | 200, 357 B, sha `dcee3111…` | **Confirmada/correcta: referencia desactualizada** (el vivo actual es `dcee3111…`, byte-idéntico al clon — feed v75) |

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

**0 cambios de clase vs v74** (590 claves comparadas una por una,
por índice (id, modo); 592 filas con B264 duplicado por modo).
50 filas difieren solo en `sha_clon` con mismo status y mismos
bytes (contenido dinámico: timestamps/UUIDs generados en cada ejecución; 49 en modo dev + H01 en strict;
**H01 en strict tiene sha DISTINTO** (`2fd81a3d…` en v75 vs
`28008f48…` en v74 — la petición H01 strict del replay cayó en distinto segundo
de `uptime_s` en las dos ejecuciones;
**1 strict sha-only (H01, DIVERGENTE por release, no entre las filas EXACTO**). En
v73→v74 habían sido 49 filas (48 en dev + H01 en strict, sha DISTINTO
`28008f48…` vs `f7b2d78f…` en v73);
la lista de ids es la de v74 más H01 en dev (49 en dev: B02, B03, B107, B109, B113, B114, B115, B116, B120, B125,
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

### 2.6 Cerrados en v75 (0)

Ningún gap se cierra en v75. Sin claves nuevas no se puede cerrar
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

## 3. Bloque 2 — sesión packed 3.5.4 vs clon v74 (dos pasadas, DUR=195)

Setup: `cliente-local/sesion-v75/` copiado de sesion-v74 con
`rsync -a` (excl. `logs/` y `*.db`). Scripts renombrados con
`sed` en dos pasadas (`V74→V75` y `v74→v75`), así que los
directorios `logs/V75-passthrough/` y `logs/V75b-passthrough/`
nacieron con el nombre correcto (lección v46 aplicada, sin
renombre manual). El texto heredado "(clon v73, …)" se CORRIGIÓ a
"(clon v74, …)" con el sed adicional `s/clon v73/clon v74/g`
aplicado a los 8 scripts de sesión (lección v62/v64 aplicada; el
segundo sed "Clon v73 propio" → "Clon v74 propio" es aparte porque
el primero es case-sensitive). `logs/` se creó en el montaje ANTES
de arrancar el clon (lección v43). `app-update.yml` se cambió a
`http://127.0.0.1:18087/prod` antes de la pasada (a) y se restauró
a `.../updater` después de la pasada (b); `diff` limpio contra
`app-update.yml.v75-backup` y la copia usada en /prod guardada
como `app-update.yml.v75-prod-used`. `sesion-v74/` quedó intacto
(solo se leyeron `logs/tmp/norm-v74a.txt` y `norm-v74b.txt`).
Asar md5 `a33e5397c9acb2d3104e779c8694d2d7` y binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a` (idénticos a v74).

**Pasada (a) 12:11:09–12:14:42 UTC** (clon v74 PID 26724, sin
clave): `proxy_start` 12:11:09.417. 1er manifiesto +8,284 s
(12:11:17.701), 2º +27,331 s (12:11:36.748), gap 19,047 s.
Silencio **[203,644, 204,644] s** (fin.txt 12:14:42 − último POST
12:11:18.356); última línea Chromium 12:14:38.772 (+200,416 s
tras el último POST). `device_id`/`install_id` **SE MANTIENE en
`e4c16dfd…`, 11ª pasada**. Sondas (a) 12/12 (12:10:58.129–58.426)
con los valores de v74a (diff normalizado 0). Latencias por el
proxy: ui-updates 179,8 ms, access/status 154,6 ms. Log del clon
(a): 19 líneas (igual que v74a: 1 arranque + 1 sonda manual GET
/health 12:10:56.171 + 12 sondas + 5 sesión). DB:
`sesion_acceso` 2 filas, `evento_telemetria` 1,
`eventos_telemetria` 0 (deliberado v43, G-12).

**Pasada (b) 12:15:18–12:18:51 UTC** (clon v74 PID 27413, CON
clave fallback real, sha256[:8] `933ad702`, longitud 14, valor
nunca mostrado): `proxy_start` 12:15:18.531. 1er manifiesto
+6,719 s (12:15:25.250), 2º +25,287 s (12:15:43.818), gap
18,568 s. Silencio **[204,956, 205,956] s**; última línea
Chromium 12:18:48.105 (+202,061 s). `device_id` **`e4c16dfd…`
12ª pasada**. Sondas (b) 13/13 con los shas de v74b
(diff normalizado 0 salvo los contadores RL — `remaining` 599,
`reset` 60, bucket fresco por ejecución única, §3.13). Latencias
por el proxy: ui-updates 218,9 ms, access/status 162,6 ms. Log
del clon (b): 27 líneas (2 inicio/clave + 13 sondas + 5 sesión +
6 AutoBlur post-sesión — sin sonda manual GET /health previa,
como en v74b). DB: 2/1/0 (como en (a)).

**Ambas pasadas:** manifiesto OTA ×2 (65.621 B, md5
`236079a2…`), ui-updates 200 con `app_version` 3.5.4, channel
"prod", reason `main_mismatch`, 364 ficheros, 52.408.703 bytes;
access/status 200, 48 B exactos; `electron.log` 94 líneas (92 no
vacías), `proxy.ndjson` 7 eventos; 26 líneas ERROR, 0 sentry,
`music warmup skipped` 1; AutoBlur en frío 0 intentos. `state.json`
final: `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`.
Multiset Electron (a) vs (b): **0 diff** (normaliza-electron.py +
`LC_ALL=C sort`); vs v74a/v74b idéntico salvo las 4 líneas de
ruta (sesion-v74→sesion-v75). El manifiesto va fuera del proxy
(0 manifiestos en `proxy.ndjson`, conocido desde v34); los
tiempos de manifiesto salen del log del clon. **Silencio ≥189 s
establecido en ambas pasadas — 51ª vez consecutiva.** Gap mínimo
de la serie sigue 17,539 s (v24a). Ambos gaps en rango;
clasificación v19 CONFIRMADA, no reabierta. Probes post-sesión
AutoBlur 6/6 (12:18:54.497–54.508, shas idénticos a v20–v74:
B265 `49f86dea`, B266 `99284e92`, B267 `939e19a6`, B268
`49cc7f60`, B269 `00c4992f`, C07 `5f82b1bb`). Ambos clones parados
por PID exacto; puertos 18084/18087 libres; `server.py` md5
intacto al final de las sesiones (`4111d6bc…`, pre-parche).
Uptime 2 h 43 min a las 12:18:56 UTC.

### 3.1 2ª absoluta — (a) +27,331 s en banda; (b) +25,287 s POR DEBAJO por 0,053 s (4ª vez)

- **(a) +27,331 s: EN BANDA 25,34–30,00 s** (a 1,991 s del borde
  inferior). Solo observación (decisión v24: el gap es el único
  criterio; gap (a) 19,047 s en rango). No es una regresión.
- **(b) +25,287 s: POR DEBAJO de la banda 25,34–30,00 s** (por
  0,053 s — **4ª vez en la serie tras v39b, v52b y v72b**). Solo observación (decisión v24: el gap es el único
  criterio; gap (b) 18,568 s en rango). No es una regresión.
- Precedentes (b): v74b +26,074 s (EN BANDA, a 0,734 s del borde inferior —
  se mantiene en banda tras volver en v73b), v73b +26,051 s (EN BANDA, a 0,711 s del borde inferior —
  vuelve a la banda tras caer por debajo por 0,232 s en v72b), v72b +25,108 s (POR DEBAJO de la banda por
  0,232 s — 3ª vez en la serie tras v39b y v52b), v71b +25,813 s (a 0,473 s del borde inferior),
  v70b +25,799 s (a 0,459 s del borde inferior),
  v69b +25,410 s (a 0,070 s del borde inferior —
  segundo valor (b) más ajustado de la serie tras v55b +25,360 s,
  a 0,020 s del borde), v68b +26,318 s (a 0,978 s del borde inferior),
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

**SE MANTIENE 11ª/12ª pasada en v75** — (antes `e4c16dfd…` 9ª/10ª
pasada en v74; antes `e4c16dfd…` 7ª/8ª pasada en v73; antes
`e4c16dfd…` 5ª/6ª pasada en v72; antes `5154008e…` en v65b–v69b,
9 pasadas; antes `b95bed3a…` en v61–v65a, 9 pasadas; antes
`5ed50dbd…` en v55–v60, 12 pasadas; antes `987207e7…` en v39–v54,
32 pasadas). **Sin reinicio nuevo en v75**: `/etc/machine-id`
con mtime 09:35:59, mismo valor `6d09508d…` (el del reinicio de
las 09:35:59 UTC); uptime 2 h 43 min a las 12:18:56 UTC. La causa
del cambio (reinicio VM 09:35:59 UTC) queda **VERIFICADA por 4ª
vez** (v55, v61, v65, v70). La función exacta de derivación sigue
**NO VERIFICADA**. Gap G-13: causa identificada y verificada
(cuarta vez); derivación exacta pendiente; estabilidad en curso
(11ª/12ª pasada). Se vigila en v76 (¿se mantiene `e4c16dfd…`
13ª/14ª pasada?).

### 3.13 Sondas (b) en una sola ejecución (lección v66)

Las sondas (b) se ejecutaron **una sola vez** — con `python3
probes-v75b.py` **sin redirigir** (lección v66 aplicada: el script
escribe él mismo `logs/probes-v75b.txt` vía OUT; redirigir
duplicaría la cabecera, como en v66). 13/13, shas idénticos a
v74b; diff normalizado 0 salvo los contadores RL (`remaining`
599, `reset` 60 — bucket fresco por ejecución única; en v74 la
repetición no existió y también dio 599/60). El log del clon (b)
suma 27 líneas (no 28 — sin sonda manual `GET /health` previa) y
la DB tiene 2 filas `sesion_acceso` (no 3). Sin efecto en el
veredicto. Detalle en
`informe-sesion-v75.md` §3.13. Lección v66 confirmada: nunca
redirigir la salida de `probes-v75b.py` (ni de sus sucesores).

**Sin incidencia de fecha en v75:** analiza-sesion.py ya fija
`datetime(2026, 12, 7, …)` desde v44 (lección v44 aplicada) y la
sesión v75 corre el mismo día — los silencios salieron correctos
al primer análisis.

Detalle completo en
`cliente-local/sesion-v75/informe-sesion-v75.md` y
`silencio-189-v75.md`.

## 4. Bloque 3 — feed R2 + Clerk, quincuagésima novena ventana: sin cambios reales de cuerpo; `X-Clerk-Cell` sigue ausente (38ª ventana)

Ventana 2026-12-07 12:17:22–12:17:40 UTC. 11/11 sondas ejecutadas
(sin cambios reales de cuerpo — byte-idéntico en 9/9 cuerpos,
cmp contra v74, redactados o no): sigue **3.5.4** (sin 3.5.5);
JWKS sigue sin rotar (60ª ventana, cuerpo `5d8dd15b`).

- **K01 JWKS** 450 B, sha `5d8dd15b` — LM Sun, 06 Dec 2026
  16:25:11 GMT (NUEVA generación que v74: 14:31:04 GMT Dec 6 ORD
  — es la generación 16:25:11 GMT DEN que ya sirvió en v67), PoP
  DEN, HIT, **`Age: 81023`** (34 líneas); cuerpo
  byte-idéntico. **60ª ventana sin rotación.**
- **K02 environment** 9.510 B, sha raw `17a4a508` — LM Mon, 07 Dec
  2026 12:17:32 GMT (NUEVA generación que v74: 11:50:54 GMT SEA),
  PoP MIA, **`CF-Cache-Status: HIT`** (vuelve a HIT tras EXPIRED
  en v74), sin `Age` (34 líneas; cuerpo redactado con diff 0
  contra v74).
- **K03 bundle** 5.125.12, 320.433 B, sha `905c8681`, mismo ETag
  `W/"1218d-47c6c05ddc6d9c4e"`, 23 líneas, `Cache-Control: public,
  max-age=31536000, s-maxage=31536000, immutable`, sin `Expires:`
  (verificado en v72), PoP EWR.
- **K08** `/sign-in` 404, 19 B, sha `b16e1576`, 26 líneas;
  **K09** `/oauth/authorize` 302, 74 B, sha `15591e66`, misma
  `Location`, 25 líneas.
- **K07** `/v1/client` 300 B, raw sha `54017d67ac3c…` — solo cambia
  el id efímero (`client_3N911vEMWePadeJnjq4HxYC9aIH` →
  `client_3N94GsfndFkFdSCwq7QW8RGTvXy`) + timestamps
  (1796644257293 → 1796645856436). Normalizado (id→`client_<ID>`,
  `created_at`/`updated_at`→0, `sort_keys=True`) byte-idéntico
  (sha `7838f44486fed793` — mismo sha normalizado que en v49–v74),
  35 líneas, PoP SJC, `CF-Cache-Status: DYNAMIC`. Detalle en
  `k07-efimero-v75.md`.
- **`X-Clerk-Cell` sigue AUSENTE en v75** (38ª ventana consecutiva
  sin él — aparece en 0 de los 9 ficheros de cabeceras).
- Redacción: NEL + set-cookie redactados en 6/6 ficheros Clerk
  (líneas 34/34/23/35/26/25: K01 34; K02 34 — HIT sin `Age`;
  K03 23 con `Cache-Control` con s-maxage=31536000,
  immutable, sin `Expires:`; la forma de v74 se mantiene, ver
  `feed-clerk-v75/informe-feed-clerk-v75.md` §4); solo K07 tiene
  una línea `Authorization:` real redactada (1). **Redacción
  `Authorization:` aplicada por 42ª vez.**
- Comparación vs clon v74 (puerto 18097, PID 28178 del proceso
  `python3`, parado después por PID exacto; puerto libre):
  **16/16 idéntica a la comparación de v74**
  (`clon-comparacion-v75.json` vs `clon-comparacion-v74.json`, 0
  rutas distintas; solo cambia la etiqueta clon v73→v74). Las
  rutas del feed son byte-idénticas al real; las rutas Clerk dan
  el mismo 404 NestJS / 401 que en v74. Sin incidencia de
  ejecución en v75.

Trabajo en `feed-clerk-v75/` (scripts copiados de v74 con `sed`;
etiquetas actualizadas "clon v73"→"clon v74",
"dexter-clon-backend-v73"→"dexter-clon-backend-v74",
"Quincuagésima octava"→"Quincuagésima novena"). Detalle en
`feed-clerk-v75/informe-feed-clerk-v75.md` y `k07-efimero-v75.md`.

## 5. Bloque 4 — verificación en vivo de `/health`: release sigue `fc04fdd`

2026-12-07 ~12:09 UTC: kortex-backend `/health` → 200,
`{"status":"ok","api_version":"v1","uptime_s":141905,"release":"fc04fdd"}`,
72 B. Re-chequeado 12:19:38 UTC: uptime 142.511 s, 72 B.
`/widgets/health` sin clave → 401,
`{"ok":false,"error":"MISSING_API_KEY"}`, 38 B (cuerpo verificado
en v41). **Release sigue `fc04fdd`; sin parche en este punto.**
El clon sirve 72 B por diseño (uptime propio de 6 dígitos); el
real con uptime de 6 dígitos mide también 72 B — ver el comentario
de `health_body()` en server.py.

## 6. Bloque 1 (continuación) — claves de terceros (OpenAI/xAI/Clerk)

### OpenAI / xAI — LLEGARON durante v75, verificadas en vivo

**OpenAI y xAI llegaron durante v75** (OpenAI 12:38:24 UTC, xAI
12:47:12 UTC — después de arrancar v75 a las 12:09 y con el parche
ya cerrado a las 12:45, así que el cableado queda para v76 Bloque
1). Verificadas en vivo 12:50–12:51 UTC con curl (evidencia en
`keys-check-v75/NOTA-claves-v75.md`; los valores NUNCA se
reproducen):

- **OpenAI: clave VÁLIDA, cuenta SIN CRÉDITOS.** `GET /v1/models`
  → 200, 100 modelos, `gpt-4o-transcribe` presente, 10 modelos
  realtime. Pero `POST /v1/audio/transcriptions`
  (`gpt-4o-transcribe`) → **429** `insufficient_quota` /
  `credit_balance_exhausted` ("You have no credits remaining").
  B108 (STT real), B111 (visión real) y B97 (realtime OpenAI) NO
  se pueden medir en vivo hasta que javier añada créditos en
  platform.openai.com (billing).
- **xAI: team recién creado SIN CRÉDITOS NI LICENCIAS.** `GET
  /v1/models` → **403** `permission-denied` ("Your newly created
  team doesn't have any credits or licenses yet"); `POST
  /v1/realtime/client_secrets` (vía real B109) → 403 mismo error
  (sin `value` acuñado); `POST /v1/chat/completions` (grok-4) →
  403 mismo error; `POST /v1/audio/transcriptions`
  (grok-voice-transcribe-2.0) → **404** texto plano ("The
  requested resource was not found" — la ruta no existe en
  api.x.ai). La clave tiene formato válido (`xai-`, 84 caracteres)
  — NO es una clave inválida de autenticación. B109 sigue en
  `501_sin_clave` con su gap abierto; el desbloqueo es comprar
  créditos/licencias en la consola de xAI para ese team.
- **Cableado en v76 Bloque 1** (B108 STT `gpt-4o-transcribe` real,
  B111 visión real, B97 realtime OpenAI, B109 realtime xAI con
  las claves de proveedor); la medición en vivo sigue bloqueada
  por los créditos. G-06/G-07 **CERRADOS** en v65 con el puente
  Puter (STT/visión medidos en vivo contra api.puter.com — STT
  OpenAI + xAI grok-voice-transcribe-2.0, transcripciones exactas;
  TTS MP3 real; OCR real). B97 sigue solo-OpenAI y B109 solo-xAI
  (purpose `transcri`: OpenAI); el realtime por Puter sigue NO APTO
  por el plan de pago (medido en vivo en v66: el WS beta cierra con
  1008 `subscription_required`; el SDK 2.6.5 no tiene módulo
  realtime; `/drivers/call` no tiene driver realtime). test_77
  pinna la matriz B109 sin token Puter (ver §7 P3 y §9).
- **Rotación recomendada:** como ambas claves pasaron por el chat,
  conviene rotarlas (panel de OpenAI / consola de xAI) cuando
  javier pueda (avisar en el informe, no hacerlo nosotros).

### Puter

Puter sigue presente (`docs-servicios/.env.puter`, modo 600,
381 B, 1 línea; JWT de 3 partes, HS256/kid v2/typ JWT verificado
en v65 — valor NUNCA reproducido). El WS beta **no se re-probó
en v75** (sin cambio de plan de pago, no hay nada nuevo que
medir — veredicto v66). Queda el aviso: como el token pasó por
el chat, conviene **revocarlo/regenerarlo en el dashboard de
Puter** cuando javier pueda (avisar en el informe, no hacerlo
nosotros).

### Clerk

Rotación de la secret key de Clerk **pendiente**; `clerk.txt`
(283 líneas, md5 `fcf3fe6be55bb82100fcb1a3fa62f253`) sigue sin
cambio en v75 (misma clave, **sin rotación en v75; re-verificado
en v75**). Con la rotación, re-verificar la Backend API en v76.
La clave secreta vive en `~/workspace/dexter-clon/docs-servicios/.env.clerk`
(modo 600, 151 B) — valor NUNCA reproducido.

### Frontend API de Kortex

El override a la app de Kortex (`CLERK_PUBLISHABLE_KEY` /
`CLERK_APP_ID`) queda para v76, cuando javier decida.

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
`/health` en Railway 200, release `fc04fdd` (verificado ~12:09
UTC, uptime 141.905 s; re-chequeado 12:19:38 UTC, uptime 142.511 s).

## 7. Parches aplicados (coordinador)

Herramienta: `aplicar-parche-v75.py` (escrita directamente, no
derivada del generador de v38). **Backups `.v74` verificados**
(md5 idénticos al pre-parche: server.py `4111d6bc…`,
test_server.py `d8c64f70…`, run_tests.py `d510dd6c…`, README.md
`e6fe58ae…`). El parche se aplicó **limpio al primer intento**
(la ancla del historial se verificó antes de escribirlo: final de
la ÚLTIMA entrada (la v74, que termina en `...sin cambio):`,
línea 610) — lección v67 aplicada).

P1 `server.py` (VERSION v74→v75 + entrada v75 en el comentario de
historial; 3.001 líneas, **sin cambio de comportamiento**): el
realtime Puter NO se cableó (NO APTO por plan de pago, §1);
B97/B109 sin cambio de gate. Las claves llegaron DURANTE v75 con
el parche ya cerrado (12:45) — el cableado queda para v76 (§6).

P2: sin cambios en `endpoints.json` / `endpoints-estado.json`
(router 308; locales 285, sin_local 23; inferidos 143,
observados 165 — igual que en v42–v74).

P3 `tests/test_server.py` (SIN test nuevo; bump de 19 literales
`dexter-clon-backend-v74→v75` — 18 de cabecera + test_71 VERSION
v75 — **en el MISMO paso que el parche**, lección v65): test_77
(de v67, matriz B109 sin token Puter) sigue pinnando: suite
principal server — sin claves, `PUTER_AUTH_TOKEN` False en
`/__clon/info` — B97 → 501 `OPENAI_API_KEY`; B109 sin purpose →
501 `XAI_API_KEY`; B109 con purpose "transcri" → 501
`OPENAI_API_KEY`; el detalle nombra SOLO la clave del proveedor
real, nunca `PUTER_AUTH_TOKEN`.

P4 `tests/run_tests.py` (prosa "endpoints-estado.json v74"→v75).

P5 `README.md` (título v74→v75 + sección v75 con las cifras
reales).

## 8. Cambios en v75 (ficheros)

- `server.py`: 3.001 líneas (v74: 3.001 — sin cambio de líneas:
  solo VERSION + entrada v75 en el historial), md5
  `9549cd0fe62b13ddfdff89cdc3d0cea0`, sha256
  `423a65b3c13bbcd9ac04cdc0ff0242c0477f992565ffc886b5d00e5d533ec9c7`,
  `VERSION = "dexter-clon-backend-v75"` (línea 84), assert
  `len(ROUTES) == 308` (línea 690).
- `tests/test_server.py`: 3.266 líneas, md5
  `b380a77cabdaca0c825408255016d02a`, 77 tests (test_01..test_77).
- `tests/run_tests.py`: md5
  `213fb96975ab53477f4b7439c5221a6e`, prosa "endpoints-estado.json
  v75".
- `endpoints.json`: md5 `61fee7742ee39bcfd2896fa68baa8139` (308
  endpoints, sin cambio vs v42–v74).
- `endpoints-estado.json`: md5
  `1c19b12602411599d47cf10b63019b2e` (sin cambio vs v42–v74).
- `README.md`: md5 `83fd3d514d81cac53cef754973436d4f` (título v75 +
  sección v75).
- `tests/RESULTADOS.md`: md5
  `09c29d7047d13c1a2535b07457e93a36` (129/129 PASS, ejecución del
  2026-12-07 12:46:29 UTC).
- Docs nuevos: `silencio-189-v75.md`, `k07-efimero-v75.md`,
  `cliente-local/sesion-v75/informe-sesion-v75.md`,
  `feed-clerk-v75/informe-feed-clerk-v75.md`,
  `replay-v11/resultados-replay-v75.json`, `aplicar-parche-v75.py`,
  `keys-check-v75/NOTA-claves-v75.md`.
- (`tools/deriva-package-v75.py` y `tools/package-v75.py` quedan
  en disco, fuera del ZIP — como package-v74.py en v74.)

El ZIP incluye también, sanitizados:
`docs-servicios/INFORME-servicios.md` y `.env.example`
(sanitizados, 0 valores secretos),
`docs-servicios/integracion-kortex-v41.md`,
`verificacion-clerk-v41.md`, `verificacion-tts-inworld-v42.md`.
NO incluidos: `.env.clerk`, `.env.puter`, `.env.openai`,
`.env.xai`, `verifica-clerk-v41.py`,
`prueba-tts-inworld-v42.py`, `prueba-tts-inworld-v43.py`,
`prueba-tts-v42-respuesta.bin`, `prueba-tts-v42.mp3`,
`compara-v43.db` … `compara-v74.db`, `prueba-tts-v43.db` ni los 6
ficheros en bruto de `docs-servicios/zip/` (credenciales de
javier, nunca en un ZIP). Tampoco va `keys-check-v75/` (respuestas
en bruto de las APIs con el identificador de team de xAI): solo
su nota sanitizada `NOTA-claves-v75.md`.

## 9. Tests

**129/129 PASS, 0 FAIL** (`python3 tests/run_tests.py`, ejecución
post-parche del 2026-12-07 12:46:29 UTC): 77 servidor + 28
realtime + 24 STRICT_AUTH. Sin test nuevo en v75 (test_77, de
v67, matriz B109 sin token Puter — ver §7 P3).

## 10. Replay clon vs sondeo (post-parche)

`replay-v11/replay.py` (arranca/para el clon en 18081 dev y 18082
strict) contra el servidor v75 post-parche:

- **strict: 273 EXACTO / 5 DIVERGENTE / 18 NO_COMPARABLE** (de
  296 filas; server sha256 v75 `423a65b3…` vs v74 `0d5fbfd1…`).
- **dev: 115 EXACTO / 163 DIVERGENTE / 18 NO_COMPARABLE** (de 296
  filas).
- Frente a v74 (strict 273/5/18, dev 115/163/18): **SIN CAMBIOS
  de clase** (0 filas cambian de clase, comparadas una por una
  por índice (id, modo), 590 claves; 50 filas difieren solo en
  `sha_clon` con mismo status y mismos bytes — contenido dinámico,
  49 en dev + H01 en strict; **H01 en strict tiene sha DISTINTO**
  (`2fd81a3d…` en v75 vs `28008f48…` en v74 — la petición H01
  strict del replay cayó en distinto segundo de `uptime_s`);
  1 strict sha-only (H01, DIVERGENTE por release, no entre las
  filas EXACTO); en v73→v74 habían sido 49 filas (48 en dev + H01
  en strict, sha DISTINTO `28008f48…` vs `f7b2d78f…` en v73) — la
  lista de ids es la de v74 más H01 en dev (49 en dev: B02, B03,
  B107, B109, B113, B114, B115, B116, B120, B125, B127, B132,
  B133, B137, B138, B141, B163, B172, B183, B184, B185, B195,
  B196, B201, B210, B211, B212, B214, B223, B228, B233, B247,
  B252, B31, B53, B56, B57, B62, B63, B64, B78, B80, B83, B84, B88,
  B90, B96, B99, H01; strict: H01)); las 5 divergencias strict
  restantes son todas confirmadas/correctas (H01, H05, H06, T04,
  U01a — §2.3, 0 gaps reales). B90 strict sigue EXACTO (el replay
  normaliza el ticket). B270/B271/B272 no aparecen en el replay
  (sin referencia de sondeo). Las cifras no son forzadas.
- El replay se ejecutó **una vez** en v75, contra el servidor v75
  post-parche (273/5/18) — el bump de versión no cambia ninguna
  clase.

(Nota: B264 duplicado por modo en el JSON — 592 filas = 295 ids ×
2 modos, con B264 ×2 por modo; el conteo de clases es el del
resumen del replay.)

## 11. Qué sigue NO VERIFICADO (acumulado — ver § GAPS A CERO)

### Claves de terceros

- **OPENAI_API_KEY y XAI_API_KEY** — LLEGARON durante v75
  (12:38/12:47 UTC) y se verificaron en vivo (§6): OpenAI VÁLIDA
  pero SIN CRÉDITOS (429 en /v1/audio/transcriptions); xAI team
  SIN CRÉDITOS NI LICENCIAS (403 en /v1/models,
  /v1/realtime/client_secrets y /v1/chat/completions). Sin
  créditos no hay realtime real B97/B109 en vivo. Cableado en
  v76 Bloque 1. (B97 solo-OpenAI, B109 solo-xAI; purpose
  `transcri`: OpenAI.)
- **Rotación de las claves OpenAI/xAI** — pendiente (pasaron por
  el chat; rotarlas en el panel de OpenAI / consola de xAI cuando
  javier pueda).
- **Rotación de la secret key de Clerk** — pendiente (clerk.txt
  283 líneas, md5 `fcf3fe6be55bb82100fcb1a3fa62f253`, sin rotación
  en v75; re-verificado en v75). Con la rotación, re-verificar la
  Backend API en v76.
- **Revocación del token de Puter** — pendiente (pasó por el
  chat; revocarlo/regenerarlo en el dashboard de Puter cuando
  javier pueda).
- **Frontend API de Kortex** — queda para v76, cuando javier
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

- `device_id` **SE MANTIENE en `e4c16dfd…` 11ª/12ª pasada en v75**
  (sin reinicio nuevo; `/etc/machine-id` mtime 09:35:59, mismo
  valor `6d09508d…`; uptime 2 h 43 min a las 12:18:56 UTC). En v76:
  ¿se mantiene 13ª/14ª pasada? ¿la 2ª absoluta (b) vuelve a la
  banda tras caer por debajo por 0,053 s en v75b?
- B73, B91, B48, B146, B57, B104, B196, B47/B48: sin evidencia
  nueva en v75. Callbacks OAuth sin novedad en v75.
- Twitch/Discord/Kick: sin novedad en v75 (sin tokens en el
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
  38ª ventana. JWKS: 60ª ventana sin rotación en v75 (cuerpo
  `5d8dd15b`); se vigila la 61ª ventana en v76.

## 12. Incidencias

- Parche v75 aplicado **limpio al primer intento**; la ancla del
  historial usó el final de la ÚLTIMA entrada (la v74, que
  termina en `...sin cambio):`, línea 610) — lección v67 aplicada,
  ancla verificada antes de escribir el parche); backups `.v74`
  verificados (md5 idénticos al pre-parche).
- 2ª absoluta (a) **+27,331 s EN BANDA** (a 1,991 s del borde
  inferior). Solo observación (decisión v24; gap (a) 19,047 s en
  rango).
- 2ª absoluta (b) **+25,287 s POR DEBAJO de la banda por 0,053 s
  (4ª vez tras v39b, v52b y v72b)**. Solo observación (decisión
  v24; gap (b) 18,568 s en rango).
- Gap (a) 19,047 s / (b) 18,568 s, ambos en rango — mínimo
  histórico sigue 17,539 s (v24a). Sin re-apertura de v19.
- `device_id` **SE MANTIENE `e4c16dfd…` 11ª/12ª pasada en v75**:
  sin reinicio nuevo en v75 (VM sin reiniciar desde 09:35:59
  UTC, `/etc/machine-id` mtime 09:35:59, mismo valor
  `6d09508d…`; uptime 2 h 43 min a las 12:18:56 UTC). La función
  exacta de derivación sigue sin verificar. G-13 sigue abierto
  (causa verificada por 4ª vez en v70, estabilidad en curso).
- Sondas (b) en **UNA sola ejecución** (lección v66): `python3
  probes-v75b.py` sin redirigir — 13/13, shas idénticos a v74b;
  diff normalizado 0 salvo los contadores RL (`remaining` 599,
  `reset` 60 — bucket fresco). El log del clon (b) tiene 27
  líneas (no 28) y la DB tiene 2 filas `sesion_acceso` (no 3).
- Puter realtime: **no re-probado en v75** — el veredicto de v66
  sigue vigente (sin cambio de plan de pago, no hay nada nuevo
  que medir).
- Log del clon (a) con 19 líneas (igual que v74a): una sola sonda
  manual `GET /health` previa (12:10:56.171) + 12 sondas + 5
  sesión + 1 arranque. La (b) 27 líneas (2 inicio/clave + 13
  sondas + 5 sesión + 6 AutoBlur post-sesión — sin sonda manual
  `GET /health` previa, como en v74b).
- Clon 18097 arrancado con `&` y redirección directa a fichero
  (`> feed-clerk-v75/logs/logs-compara-v75.log 2>&1`, PID 28178
  del proceso `python3`, parado después por PID exacto; puerto
  libre). Sin `| tee | head` (lección v49 aplicada).
- Texto heredado **CORREGIDO en v75**: la cabecera de
  `run-sesion-v75.sh` / `run-sesion-v75b.sh` y de
  `probes-autoblur-v75b.py` ya dice "(clon v74, …)" — el sed
  adicional `s/clon v73/clon v74/g` se aplicó a los 8 scripts de
  sesión al derivarlos (lección v62/v64 aplicada). El clon real de
  v75 es v74 (`server.py` md5 `4111d6bcea18635f999a20b4c3c4da80`
  verificado al arrancar cada pasada y al final).
- V mayúscula bien desde el montaje: el sed de sesión se aplicó
  en dos pasadas (V74→V75 y v74→v75), así que los directorios
  `logs/V75-passthrough/` y `logs/V75b-passthrough/` nacieron con
  el nombre correcto (lección v46 aplicada, sin renombre manual).
- Comparación clon 18097: el clon se arrancó con `&` en
  `muse.exec`; el proceso `python3` quedó vivo (PID 28178,
  verificado con `ss -ltnp`) y se paró después por PID exacto;
  puerto 18097 libre verificado. La DB del clon de comparación va
  en el workspace (`feed-clerk-v75/logs/compara-v75.db`), nunca
  en /tmp (lección v73: el arranque erróneo con `--db
  /tmp/nonexistent` en v73; /tmp verificado limpio en v75).
- Multiset Electron sin ordenar muestra reordenación de líneas
  (orden asíncrono de Chromium entre ejecuciones); la comparación
  canónica es ordenada (`normaliza-electron.py` + `LC_ALL=C sort`):
  0 diff (a) vs (b) y vs v74 salvo las 4 líneas de ruta.
- Replay v75: 50 filas difieren solo en `sha_clon` vs v74 (49 en
  dev + H01 en strict; H01 en strict con sha DISTINTO
  `2fd81a3d…` vs `28008f48…` — distinto segundo de `uptime_s`;
  1 strict sha-only, H01 DIVERGENTE, no entre las filas EXACTO).
  0 cambios de clase.
- K01 LM nueva generación 16:25:11 GMT Dec 6 DEN HIT con Age 81023
  (v74: 14:31:04 GMT Dec 6 ORD HIT con Age 86543 — es la
  generación 16:25:11 GMT DEN que ya sirvió en v67) con el mismo
  cuerpo sha `5d8dd15b` (el fichero de cabeceras se mantiene en 34
  líneas); K02 NUEVA generación 12:17:32 GMT MIA HIT (v74:
  11:50:54 GMT SEA EXPIRED) sin `Age` (el fichero de cabeceras se
  mantiene en 34 líneas; el cuerpo redactado tiene diff 0 contra
  v74). Sin rotación JWKS (60ª ventana). K03: sin cambio en v75 —
  `Cache-Control` con s-maxage=31536000, immutable, sin
  `Expires:`, cuerpo byte-idéntico (sha `905c8681…`) — el fichero
  de cabeceras se mantiene en 23 líneas.
- Sondas (b) con `python3`, no con bash: `probes-v75b.py` se
  invocó directamente con `python3` (lección v61 aplicada, sin
  rc=2 de v61) — 13/13 sondas, diff normalizado 0 contra v74b
  (salvo los contadores RL por la ejecución única en bucket
  fresco, §3.13).
- **Claves OpenAI/xAI llegaron durante v75** (OpenAI 12:38:24
  UTC, xAI 12:47:12 UTC) con el parche ya cerrado (12:45:00):
  verificadas en vivo 12:50–12:51 UTC con curl (evidencia en
  `keys-check-v75/NOTA-claves-v75.md`): OpenAI VÁLIDA (GET
  /v1/models 200, 100 modelos, gpt-4o-transcribe presente, 10
  realtime) pero SIN CRÉDITOS (POST /v1/audio/transcriptions →
  429 insufficient_quota / credit_balance_exhausted); xAI team SIN
  CRÉDITOS NI LICENCIAS (403 permission-denied en /v1/models,
  /v1/realtime/client_secrets y /v1/chat/completions grok-4;
  /v1/audio/transcriptions → 404 recurso no encontrado). El
  cableado (B108/B111/B97/B109) queda para v76 Bloque 1; la
  medición en vivo sigue bloqueada por los créditos. Railway: 11
  claves (OPENAI/XAI puestas 13:54 CET por el padre, redeploy
  `cc626e19…` SUCCESS, /health 200 verificado).
- **Lecciones v75 de deriva (para v76):** el `device_id` SE
  MANTIENE en v75 (sin reinicio nuevo; machine-id `6d09508d…`
  desde 09:35:59 UTC) — el Seguimiento del veredicto, §3.11 y
  §3.12 llevan el mantenimiento explícito en
  `deriva-informe-v75.py` (no desplazar "11ª/12ª pasada" a "13ª/14ª"
  sin el cambio de valor); el log del clon (b) tiene 27 líneas
  sin sonda manual `GET /health` previa (no asumir 28); K02
  HIT sin `Age` mantiene el fichero de cabeceras en 34 líneas
  (no asumir 35); la (b) CAE POR DEBAJO DE LA BANDA en v75b (por
  0,053 s, 4ª vez tras v39b, v52b y v72b) — el veredicto Gap y
  §3.4 llevan el texto explícito; las filas G-13 de §2.1/§2.2 se
  arreglan con reps de FILA COMPLETA (el valor NO CAMBIÓ en v75:
  no valen los fragmentos "9ª/10ª pasada"→"11ª/12ª pasada" porque
  también cambian la causa, el machine-id y el uptime); "lección
  v66", "lección v67", "lección v68", "lección v69", "lección
  v70", "lección v71", "lección v72", "lección v73" y "lección
  v74" deben protegerse del desplazamiento (siguen siendo
  v66/v67/v68/v69/v70/v71/v72/v73/v74). **CORRECCIONES v75:** la
  cadena §3.4 del informe de sesión corrige "hasta v73"→"hasta
  v74" (el valor (a) más ajustado de la serie sigue siendo v57a
  +25,417 s); el replay trae 50 filas sha-only (49 en dev + H01
  en strict; H01 en strict con sha DISTINTO `2fd81a3d…` vs
  `28008f48…` en v74 — H01 en dev se suma a la lista).
- Docker: bloqueado en esta VM (documentado, no reintentado sin
  cambio de entorno).

## 13. Integridad de v1–v74 (re-verificada en v75)

Re-verificación 2026-12-07 ~12:53 UTC, con `zipfile.testzip()` en
memoria sobre los 74 ZIPs (v1–v41 sufijo 20261206, v42–v74 sufijo
20261207): **74/74 OK, 0 corruptos**. Captura total intacta:
`dexter-captura-total-20261206.zip`, 5.708.831 B, md5
`40be5a21ea2320a7385cd65d7e3f3154`, testzip OK, 1.505 archivos.
v74 intacto: `dexter-clon-backend-v74-20261207.zip`, 6.614.819 B,
md5 `60d385ed859dfcb663bd2208fdd3c754`. v73 intacto:
`dexter-clon-backend-v73-20261207.zip`, 6.516.650 B, md5
`02e5f534c9571e054a72e41849228f13`. v72 intacto:
`dexter-clon-backend-v72-20261207.zip`, 6.418.541 B, md5
`decf5de9d06d091bf357788010008334`. Capturas Pro en disco (md5
re-verificados en v64, sin cambios desde v38):
`dexter-captura-pro.mitm` `daf34215…`, `mi-uso-trafico.mitm`
`a51ee93f…`, `dexter-directo.mitm` `5e318030…`.

## 14. Empaquetado

ZIP `~/workspace/your_files/dexter-clon-backend-v75-20261207.zip`,
generado por `tools/package-v75.py` (derivado de
`tools/package-v74.py` con `tools/deriva-package-v75.py`).
Contiene server.py v75 (md5 `9549cd0fe62b13ddfdff89cdc3d0cea0`,
sha256
`423a65b3c13bbcd9ac04cdc0ff0242c0477f992565ffc886b5d00e5d533ec9c7`,
3.001 líneas), tests/ (RESULTADOS.md, 129/129 PASS), informe-v75.md
(este informe, completo, sin placeholders), INDICE.md,
MD5SUMS.txt, endpoints.json (308), endpoints-estado.json, los 8
docs nuevos de v75 (silencio-189-v75, k07-efimero-v75,
informe-sesion-v75, informe-feed-clerk-v75,
resultados-replay-v75.json, aplicar-parche-v75.py,
NOTA-claves-v75.md, ENTRADA-v76.md)
+ `docs-servicios/INFORME-servicios.md` y `.env.example`
(sanitizados) + `docs-servicios/integracion-kortex-v41.md` y
`verificacion-clerk-v41.md`, `verificacion-tts-inworld-v42.md`,
`ENTRADA-v74.md` y **ENTRADA-v76.md DENTRO del ZIP** (lección v40:
en v40 la siguiente ENTRADA faltaba), y la herramienta de parche
v75. Verificación: `unzip -t` limpio (sin errores),
`zipfile.testzip()` OK en memoria, informe dentro del ZIP
completo (sin placeholders — verificado por lectura directa del
contenido del ZIP, byte-idéntico al de disco) y ENTRADA-v76.md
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

