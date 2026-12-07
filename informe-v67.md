# Informe v67 — clon Dexter backend

## Resumen

v67 es una versión de **verificación, sin cambio de comportamiento**
(orden de javier 2026-12-06 10:22 CET, BLOQUE 1 de ENTRADA-v67.md):
**§ GAPS A CERO delta v67: cerrados 0, nuevos 0, quedan 18 de 25**.
Router **308/308**, tests **129/129 PASS** (test_77 nuevo pinna la
matriz B109 sin token Puter, verificada en vivo contra v66).
**OPENAI_API_KEY y XAI_API_KEY siguen sin llegar** (re-comprobado al
arrancar v67): el realtime B97/B109 sigue solo con clave de
proveedor; el WS beta de Puter **no se re-probó** (NO APTO por plan
de pago, medido en v66 — sin cambio de plan no hay nada nuevo que
medir). Sesión 3.5.4 vs clon v66, DUR=195: **sin regresión, silencio
≥189 s en ambas pasadas (43ª vez consecutiva)**; gaps 18,597/19,232 s
(en rango; mínimo de la serie sigue 17,539 s de v24a). El
`device_id`/`install_id` **SE MANTIENE en `5154008e…` 4ª/5ª pasada**
(sin reinicio nuevo en v67; la derivación exacta sigue sin verificar,
G-13 sigue abierto). La 2ª consulta absoluta (a) **+28,323 s, en
banda** (a 1,677 s del borde SUPERIOR — segunda (a) más cercana al
borde superior tras v61a +29,326 s) y la (b) **+25,895 s, en banda**
(a 0,555 s del borde inferior — se aleja tras los 0,319 s de v66b).
Las sondas (b) se ejecutaron **una sola vez** (lección v66 aplicada:
sin redirigir; RL `remaining` 599, `reset` 60, bucket fresco).
Feed + Clerk, 51ª ventana: **sin cambios reales de cuerpo**
(3.5.4; JWKS 52ª ventana sin rotación), pero **`X-Clerk-Cell`
sigue AUSENTE** (30ª ventana consecutiva); K01 LM nueva generación
16:25:11 GMT Dec 6 (PoP DEN, HIT, Age 67744 — 34 líneas), K02 nueva
generación 08:23:13 GMT (PoP ORD, HIT, con `Age: 780` — 35 líneas,
antes 34). `/health` en vivo sigue `fc04fdd` (~08:48 UTC, uptime
67.972 s, 71 B; Railway uptime 129.846 s, 72 B). **OpenAI y xAI
siguen sin llegar.** El replay strict se mantiene en **273/5/18**
(las 5 divergencias restantes son todas confirmadas/correctas, 0
gaps reales; 0 cambios de clase vs v66; 50 filas difieren solo en
`sha_clon` — 49 ids únicos, 49 en modo dev + H01 en strict, que es
una divergencia conocida). **Texto heredado "(clon v65, …)" de los
scripts de sesión CORREGIDO a "(clon v66, …)"** (lección v62).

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

**Actualizaciones de javier durante v67:** ninguna nueva orden en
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

## 1. Bloque 1 — realtime y canje: sin claves, sin cambio; test_77 pinna la matriz B109

v67 no trae claves nuevas y no cambia el comportamiento del
realtime ni del canje OAuth. Lo que sí hace es **cerrar en código
el hueco que quedaba en la matriz de tests del realtime**: test_73
pinnaba B97 sin token Puter y test_76 pinnaba B97/B109 con token
Puter, pero **B109 sin token Puter no estaba pinnado**. test_77 lo
pinna, con el comportamiento **verificado en vivo contra el clon
v66** (servidor limpio, sin ninguna clave en el entorno, puerto
18099, antes de parchear):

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

**Puter no se re-probó en v67:** el veredicto de v66 (WS beta con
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
Queda para v68, cuando llegue la evidencia.

## 2. GAPS A CERO — delta v67 (sección permanente desde v42)

Medido 2026-12-07 08:48 UTC sobre el estado v67
(`endpoints.json` md5 `61fee774…`, `endpoints-estado.json` md5
`1c19b126…`, `replay-v11/resultados-replay-v67.json`, 592 filas,
`server.py` sha256 `07943d20…`). Delta en v67: **cerrados 0**;
**nuevos 0**. Quedan **18 gaps itemizados abiertos** de 25.
Sin claves nuevas no se puede cerrar nada de lo bloqueado por
cuenta/claves; la sesión, el feed y el replay confirman que nada
regresó.

### 2.1 Resumen medido

| Categoría | Medida v67 | Fuente |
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
| Gaps cerrados en v67 | **0** | §2.6 |
| Endpoints observados sin implementar (backend) | **0** | §2.2 |
| `device_id` sin verificar (derivación exacta) | **1** (G-13, SE MANTIENE en `5154008e…` 4ª/5ª pasada en v67, sin reinicio nuevo; derivación exacta pendiente) | §2.2 |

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
| G-13 | `device_id`/`install_id` `5154008e…` | **SE MANTIENE 4ª/5ª pasada en v67** (antes `b95bed3a…` en v61–v65a, 9 pasadas; antes `5ed50dbd…` en v55–v60, 12 pasadas; antes `987207e7…` en v39–v54, 32 pasadas; causa del cambio verificada por 3ª vez en v65: reinicio VM 07:42:14 UTC → `/etc/machine-id` regenerado, nuevo valor `aac9ff14…`; **sin reinicio nuevo en v67** — `/etc/machine-id` con mtime 07:42:14, mismo valor `aac9ff14…`; `uptime` 1 h 00 min a las 08:41:59 UTC); **función exacta de derivación NO VERIFICADA** (sha256/md5/sha1 y uuid5 del machine-id no reproducen el valor; `main.js` no contiene la generación) | Derivación exacta (renderer del cliente) o tráfico que la discrimine |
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

**5 DIVERGENTE en strict** (de 296 filas; `resultados-replay-v67.json`).
Las 5 son **confirmadas/correctas — 0 gaps reales** (idénticas a v66):

| Fila | Real | Clon | Veredicto |
|---|---|---|---|
| H01 `GET /health` | 200, 72 B, release `8effdc3` | 200, 72 B, release `fc04fdd` | **Confirmada/correcta: referencia del replay desactualizada** (el sondeo es anterior al redespliegue; el vivo actual es `fc04fdd`, verificado en v67) — no es gap del clon |
| H05 `GET /widgets/health` | 200, 81 B | 401, 38 B | **Confirmada/correcta: otro host** (`dexter.up.railway.app`, hoy dado de baja); en el host backend el 401 es correcto |
| H06 `GET /widgets/health` | 200, 81 B | 401, 38 B | **Confirmada/correcta: otro host** (`widgets.up.railway.app`, hoy dado de baja) |
| T04 `GET /cdn-cgi/trace` | 200, 266 B | 401, 38 B | **Confirmada/correcta: fuera del backend** (endpoint de diagnóstico Cloudflare, no del backend Dexter) |
| U01a `GET /updater/latest.yml` | 200, 357 B, sha `b02433fc…` | 200, 357 B, sha `dcee3111…` | **Confirmada/correcta: referencia desactualizada** (el vivo actual es `dcee3111…`, byte-idéntico al clon — feed v67) |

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

**0 cambios de clase vs v66** (590 claves comparadas una por una,
por índice (id, modo); 592 filas con B264 duplicado por modo).
50 filas difieren solo en `sha_clon` con mismo status y mismos
bytes (contenido dinámico: timestamps/UUIDs generados en cada ejecución; 49 en modo dev, 49 ids únicos,
**más H01 en strict — que ya es una de las 5 divergencias
confirmadas, cuyo sha se mueve con el `uptime_s`**; **0 strict
sha-only entre las filas EXACTO**, como en v66). En v65→v66 eran
50 filas (mismo conteo, mismos 49 ids únicos en dev + H01);
la lista de ids es idéntica a v66 (B02, B03, B107, B109, B113,
B114, B115, B116, B120, B125, B127, B132, B133, B137, B138, B141,
B163, B172, B183, B184, B185, B195, B196, B201, B210, B211, B212,
B214, B223, B228, B233, B247, B252, B31, B53, B56, B57, B62, B63,
B64, B78, B80, B83, B84, B88, B90, B96, B99, H01). Sin regresión.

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

### 2.6 Cerrados en v67 (0)

Ningún gap se cierra en v67. Sin claves nuevas no se puede cerrar
nada de lo bloqueado por cuenta/claves; test_77 pinna en código la
matriz B109 sin token Puter (ver §1) — es un pin de comportamiento
ya existente, no un cierre de gap: B97/B109 siguen abiertos por
las claves de proveedor (OPENAI_API_KEY / XAI_API_KEY). G-06/G-07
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

## 3. Bloque 2 — sesión packed 3.5.4 vs clon v66 (dos pasadas, DUR=195)

Setup: `cliente-local/sesion-v67/` copiado de sesion-v66 con
`rsync -a --no-owner --no-group` (lección v38 aplicada desde el
montaje: `diff` de `find` idéntico salvo los renombres v66→v67 y
`deriva-informe-v67.py`, propio de v67 — se
escribe fresco en v67, asar md5
`a33e5397c9acb2d3104e779c8694d2d7`, binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a`). Scripts renombrados con
`sed -i` (sin `sed > mismo-fichero`; esta vez en DOS pasadas,
`V66→V67` y `v66→v67`, así que la `V` mayúscula de
`V67-passthrough` quedó bien desde el montaje — lección v46
aplicada, sin renombre manual). **Texto heredado "(clon v65, …)"
CORREGIDO a "(clon v66, …)"** con `sed s/clon v65/clon v66/g`
sobre los 8 scripts de sesión (lección v62 aplicada; también el
comentario "Clon v65 propio" → "Clon v66 propio" en
`start-clon-v67.sh` / `start-clon-v67b.sh`). `logs/` creado en el montaje
ANTES de arrancar el clon (lección v43 aplicada: el `tee` funcionó
a la primera). `app-update.yml` cambiado a
`http://127.0.0.1:18087/prod` antes de la pasada (a) y restaurado a
`/updater` después de la (b) (`diff` limpio contra
`app-update.yml.v67-backup`; copia de la versión `/prod` usada
guardada en `app-update.yml.v67-prod-used`). `sesion-v66/` intacto (solo
`logs/tmp/norm-v66a.txt` y `norm-v66b.txt` leídos para la
comparación de multisets).

- **Pasada (a) 08:33:43–08:37:16 UTC** (clon v66 PID 11350, sin clave):
  1er manifiesto +9,726 s, 2º +28,323 s, **gap 18,597 s**; silencio
  **[201,844, 202,844] s**; última línea Chromium +199,036 s tras el último
  POST; Electron vivo en los 14 muestreos; `device_id`/`install_id`
  **5154008e… (SE MANTIENE, 4ª pasada con el nuevo valor)**. Sondas (a) 12/12 con los valores de v66
  (diff normalizado 0 salvo la cabecera de versión v65→v66 y los
  `x-request-id` efímeros; 188 líneas).
- **Pasada (b) 08:37:51–08:41:24 UTC** (clon v66 PID 12147, CON la clave
  fallback real extraída de main.js solo en memoria, sha256[:8] `933ad702`,
  longitud 14, valor nunca mostrado — mismo método que el sondeo
  `get_api_key()`): 1er manifiesto +6,663 s, 2º +25,895 s,
  **gap 19,232 s**; silencio **[205,240, 206,240] s**; última línea Chromium
  +201,866 s; Electron vivo en los 14 muestreos; `device_id`
  **5154008e… (SE MANTIENE, 5ª pasada con el nuevo valor)**. Sondas (b) 13/13 (shas idénticos a v66b;
  diff normalizado 0 salvo los contadores RL — `remaining` 599,
  `reset` 60, bucket fresco por ejecución única, §3.13).
- Ambas: manifiesto OTA ×2 (65.621 B, md5 `236079a2…`), `ui-updates` 200 con
  `app_version` 3.5.4, `channel: "prod"`, `reason: 'main_mismatch'`,
  364 ficheros, 52.408.703 bytes; `access/status` 200, 48 B exactos;
  `electron.log` 94 líneas, `proxy.ndjson` 7 eventos; 26 líneas ERROR,
  0 sentry, `music warmup skipped` 1; AutoBlur en frío 0 intentos.
  `state.json` final:
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`.
  Multiset Electron (a) vs (b) 0 líneas (ordenado); vs v66a/v66b idéntico salvo las 4
  líneas de ruta (sesion-v66→sesion-v67) — comparado con
  `normaliza-electron.py` + `LC_ALL=C sort`. Eventos proxy idénticos (7 en ambas, normalizados).
  Gap mínimo de la serie sigue 17,539 s (v24a). **Silencio ≥189 s
  establecido en ambas pasadas — 43ª vez consecutiva.** Probes post-sesión
  AutoBlur/B269/C07 6/6 con los shas de v20–v66 (B265 49f86dea, B266
  99284e92, B267 939e19a6, B268 49cc7f60, B269 00c4992f, C07 5f82b1bb).
  Clones parados por PID exacto (11350, 12147); puertos 18084/18087 libres;
  server.py md5 intacto (v66, pre-parche).
- Latencias por el proxy (a): ui-updates 176,7 ms, access/status 157,1 ms.
  Latencias (b): ui-updates 187,6 ms, access/status 106,5 ms. En línea con
  la serie (máximo ui-updates 551,8 ms de v38b); sin outlier con efecto.
  Líneas de log del clon: (a) 19, (b) 28 — la (a) igual que v66a (19) por
  UNA sonda manual `GET /health` previa contra el clon (08:33:37.163);
  la (b) tiene 28 (3 inicio/clave + 1 health + 13 sondas + 5 sesión
  + 6 AutoBlur post-sesión; ejecución única de sondas, §3.13).
  Las líneas extra son esas sondas, no tráfico
  del cliente. Sin efecto en el veredicto.
  electron.log 92 líneas no vacías en ambas.
  BD del clon: `sesion_acceso` 2 filas en ambas, `evento_telemetria` 1,
  `eventos_telemetria` **0** en cada DB — **cambio deliberado v43
  (G-12)**: el clon v66 rechaza los envelopes sin DSN con 401 Sentry exacto
  y NO los almacena. 0 filas es el comportamiento correcto, no una regresión.
  Las 2 filas `sesion_acceso` de cada DB son 1 CHUNKED `07d4b22b…` (sondas)
  + 1 de la sesión (`5154008e…`).
- **Seguimiento (§3.12 del informe de sesión): el `device_id` /
  `install_id` SE MANTIENE en `5154008e…` 4ª/5ª pasada en v67** —
  (antes `b95bed3a…` en v61–v65a, 9 pasadas; antes `5ed50dbd…` en
  v55–v60, 12 pasadas; antes `987207e7…` en v39–v54, 32 pasadas).
  **Sin reinicio nuevo en v67**: `/etc/machine-id` con mtime
  07:42:14, mismo valor `aac9ff14…` (el del reinicio de v65);
  `uptime` 1 h 00 min a las 08:41:59 UTC. La causa del cambio (reinicio
  VM 07:42:14 UTC) sigue VERIFICADA por 3ª vez (v55, v61, v65).
  La función exacta de derivación sigue NO VERIFICADA
  (sha256/md5/sha1 del machine-id en texto o bytes crudos y
  uuid5 con los 4 namespaces estándar no reproducen el valor —
  verificado en v61 con el par anterior; `main.js` no contiene la
  generación). **Gap G-13: causa identificada y verificada (tercera
  vez); derivación exacta pendiente; estabilidad en curso (4ª/5ª
  pasada). Se vigila en v68 (¿se mantiene `5154008e…` 6ª/7ª pasada?).**
- **2ª absoluta (a) +28,323 s: EN BANDA** 25,34–30,00 s
  (a 1,677 s del borde SUPERIOR — segunda (a) más cercana al borde
  superior tras v61a +29,326 s, a 0,674 s del borde).
  **2ª absoluta (b) +25,895 s: EN BANDA** (a 0,555 s del borde
  inferior — se aleja tras los 0,319 s de v66b).
  Solo observación (decisión v24: el gap es el único criterio;
  gaps 18,597/19,232 s en rango). Se vigila en v68.
  Precedentes (b): v66b +25,659 s (a 0,319 s del borde inferior), v65b +27,421 s (a 2,081 s del borde inferior), v64b +25,968 s (a 0,628 s del borde), v63b +26,584 s (a 1,244 s del borde), v62b +26,426 s (a 1,086 s del borde), v61b +25,800 s (a 0,460 s del borde), v60b +26,133 s (a 0,793 s del borde), v59b +26,312 s (a 0,972 s del borde), v58b +25,646 s (a 0,306 s del borde), v57b +25,896 s (a 0,556 s del borde), v56b +26,266 s (a 0,926 s del borde), v55b +25,360 s (a 0,020 s del borde — el valor
  más ajustado de la serie), v54b +25,908 s (a 0,568 s), v53b
  +25,740 s (a 0,400 s), v52b +24,903 s (por debajo por 0,437 s,
  2ª vez en la serie tras v39b), v51b +26,037 s (a 0,697 s),
  v50b +27,543 s (a 2,203 s), v49b +25,469 s (a 0,129 s), v48b
  +25,390 s (a 0,050 s), v47b +25,499 s (a 0,159 s), v46b
  +26,037 s (a 0,697 s), v45b +25,795 s (a 0,455 s), v43b
  +25,562 s (a 0,222 s del borde), v44b +27,278 s, v42b +27,020 s, v41b
  +26,766 s, v40b +26,179 s.
- **Sin incidencia de harness en v67:** las sondas (b) se ejecutaron
  **una sola vez** — con `python3 probes-v67b.py` sin redirigir
  (lección v66 aplicada: el script escribe él mismo
  `logs/probes-v67b.txt` vía `OUT`; redirigir duplicaría la
  cabecera, como en v66). 13/13, shas idénticos a v66b; diff
  normalizado 0 salvo los contadores RL (`remaining` 599,
  `reset` 60 — bucket fresco por ejecución única; en v66 la
  repetición dejó 598/597 y `reset` 43). El log del clon (b) suma
  28 líneas (no 41) y la DB tiene 2 filas `sesion_acceso` (no 3).
  Sin efecto en el veredicto. Detalle en
  `informe-sesion-v67.md` §3.13. **Lección v66 confirmada: nunca
  redirigir la salida de `probes-v67b.py` (ni de sus sucesores).**
- Sin incidencia de fecha en v67: `analiza-sesion.py` ya fija
  `datetime(2026, 12, 7, …)` desde v44 (lección v44 aplicada) y la
  sesión v67 corre el mismo día — los silencios salieron correctos
  al primer análisis.
- Detalle completo en `cliente-local/sesion-v67/informe-sesion-v67.md` y
  `silencio-189-v67.md`.

## 4. Bloque 3 — feed R2 + Clerk, quincuagésima primera ventana: sin cambios reales de cuerpo; `X-Clerk-Cell` sigue ausente (30ª ventana)

Ventana 2026-12-07 08:36:04–08:36:20 UTC. 11/11 sondas, sin cambio de cuerpo.
Feed sigue 3.5.4 (no hay 3.5.5): latest.yml 357 B `dcee3111`,
latest-mac.yml 864 B `a7fb4f23`, manifiesto 65.621 B `8015aa08`,
latest-linux.yml 404 27.150 B `62c1c0b2`, HEAD instalador
`Content-Length: 115048880`, mismo ETag/LM (PoP SEA esta ventana).

- K01 JWKS 450 B `5d8dd15b` — **52ª ventana sin rotación**; LM
  `Sun, 06 Dec 2026 16:25:11 GMT` (nueva generación; v66: 11:48:28 GMT,
  ATL, HIT, `Age: 73469`), PoP DEN, HIT, **con cabecera `Age: 67744`**
  esta ventana (el fichero de cabeceras se mantiene en 34 líneas);
  el cuerpo es byte-idéntico.
  K02 environment 9.510 B raw `17a4a508` — LM
  `Mon, 07 Dec 2026 08:23:13 GMT` (nueva generación; v66: 08:12:59 GMT),
  PoP ORD, `CF-Cache-Status: HIT` (v66: SJC, HIT), **con cabecera
  `Age: 780`** esta ventana (el fichero de cabeceras pasa de 34 a
  35 líneas por la `Age:`; el cuerpo guardado redactado tiene diff 0 contra v66).
  K03 bundle 5.125.12 320.433 B `905c8681`, mismo ETag.
  K08 404 19 B `b16e1576`, K09 302 74 B `15591e66` (misma Location).
- K07 `/v1/client` 300 B, raw sha `c8038016…` (v66 `003412b4…`) —
  solo el id efímero (`client_3N8aX0peYFyPbot9V5UCDPSUKYU` →
  `client_3N8dLzKKUwmvbyy5QG8prRBMU1v`) + timestamps (1796631183043 →
  1796632576529); **normalizado byte-idéntico a v66** (JSON
  `sort_keys=True`, sha `7838f44486fed793` — mismo sha normalizado que
  en v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60/v61/v62/v63/v64/v65/v66).
- **`X-Clerk-Cell` sigue AUSENTE en v67: 0 ocurrencias en las 6
  respuestas Clerk** (30ª ventana consecutiva sin ella; v37 la tenía
  en 5; K03 nunca). Cuerpos sin cambio; el clon nunca sirvió
  `X-Clerk-Cell`, así que sin parche. Se confirma la tendencia a
  retirada.
- Redacción: NEL + set-cookie redactados en 6/6 ficheros Clerk; líneas
  preservadas 34/35/23/35/26/25 (K01 se mantiene en 34; K02 pasa de
  34 a 35 por la `Age:`; sin pérdida de líneas; K03 se mantiene
  en 23 con `Cache-Control` con `s-maxage=31536000, immutable`
  y sin `Expires:` — la forma de v66 se mantiene, ver
  `feed-clerk-v67/informe-feed-clerk-v67.md` §4); solo K07 tiene una línea real
  `Authorization:` redactada (1, el JWT anónimo efímero del cliente);
  0 `Authorization:` con valor en ningún fichero (los `eyJ` del
  árbol son base64 dentro del cuerpo del manifiesto OTA U03, igual
  que en v66). `pk_live` en K03: 1 línea con el prefijo literal, sin valor.
  Redacción `Authorization:` aplicada por 34ª vez.
- Comparación vs clon v66 (puerto 18097, PID 11992 del proceso
  `python3`, parado después por PID exacto; puerto libre):
  **16/16 rutas idénticas a la comparación de v66**
  (`clon-comparacion-v67.json` vs `clon-comparacion-v66.json`, 0 rutas
  distintas; solo cambia la etiqueta `clon` v66→v67). Las 8 rutas de feed/manifiesto son byte-idénticas al real; las 8 rutas
  Clerk dan el mismo 404 NestJS / 401 que en v66 (el clon no sirve
  la Frontend API de Clerk por diseño; sin decisión de javier no
  cambia).
- Sin incidencia de ejecución en v67: la sonda completó 11/11 al
  primer intento.
- Detalle en `feed-clerk-v67/informe-feed-clerk-v67.md` y
  `k07-efimero-v67.md` (raíz del clon, lección v40). Trabajo en
  `feed-clerk-v67/` (scripts copiados de v66 con sed; etiquetas
  actualizadas "clon v65"→"clon v66",
  "dexter-clon-backend-v65"→"dexter-clon-backend-v66",
  "Quincuagésima"→"Quincuagésima primera").

## 5. Bloque 4 — verificación en vivo de `/health`: release sigue `fc04fdd`

2026-12-07 ~08:48 UTC: raíz `/health` → 200,
`{"status":"ok","api_version":"v1","uptime_s":67972,"release":"fc04fdd"}`,
71 B. (Railway, ~08:48 UTC: uptime 129.846 s, release `fc04fdd`,
72 B.) `/v1/health` → 401; `/widgets/health` sin clave → 401,
`{"ok":false,"error":"MISSING_API_KEY"}`, 38 B (cuerpo verificado
en v41). Release sigue `fc04fdd`; sin parche en este punto.
El clon sirve 72 B por diseño (uptime propio de 6 dígitos, como el
real antes del redespliegue; el real con uptime de 5 dígitos mide
71 B — ver el comentario de `health_body()` en server.py).
Railway kortex-backend ~08:48 UTC: `/health` → 200, release
`fc04fdd`, uptime 129.846 s.

## 6. Bloque 1 (continuación) — claves de terceros (OpenAI/xAI/Clerk)

- **OpenAI (`OPENAI_API_KEY` — realtime) y
  xAI (`XAI_API_KEY` — realtime): siguen sin llegar**
  (re-comprobado al arrancar v67, antes de empaquetar y en el
  entorno por nombre de variable: ninguna variable OPENAI/XAI; solo el falso
  positivo `JARVIS_TRACE_CONTEXT`). Sin ellas no hay pruebas reales de
  realtime OpenAI/xAI contra el clon. Quedan para v68, cuando javier
  las dé por variables de entorno / Secure Vault (nunca por chat).
  **STT y visión ya no dependen de ellas: G-06/G-07 CERRADOS en
  v65 con el puente Puter (§1, §2.6).** B97 sigue solo-OpenAI y
  B109 solo-xAI (purpose `transcri`: OpenAI); el realtime por Puter
  queda NO APTO por plan de pago, medido en vivo en v66 (§1).
  test_77 pinna la matriz B109 sin token Puter (ver §1 y §7 P3).
- **Puter (`PUTER_AUTH_TOKEN`): sigue presente** (guardado en
  `docs-servicios/.env.puter`, modo 600, 381 B, 1 línea; JWT 3 partes,
  HS256/kid v2/typ JWT verificado en v65 — el valor NUNCA se reproduce).
  No se re-probó el WS beta en v67 (ver §1: sin cambio de plan no hay
  nada nuevo que medir). Como pasó por el chat, conviene
  revocarlo/regenerarlo en el dashboard de Puter cuando
  javier pueda (aviso, no se hace aquí).
- **Clerk: rotación de la secret key pendiente** (pasó por el chat;
  javier debe rotarla en el Dashboard y enviar la nueva como
  archivo). `clerk.txt` sigue en 283 líneas, md5 `fcf3fe6be55bb82100fcb1a3fa62f253`
  (misma clave, sin rotación en v67). Con la rotación, re-verificar
  la Backend API en v68. La secret key vive en
  `~/workspace/dexter-clon/docs-servicios/.env.clerk` (modo 600) —
  su valor NUNCA se reproduce.
- **Frontend API de Kortex**: el clon sigue sirviendo el Clerk
  capturado de Dexter; el override a la app de Kortex
  (`CLERK_PUBLISHABLE_KEY`/`CLERK_APP_ID`) queda para v68, cuando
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
  `/health` en Railway 200, release `fc04fdd` (verificado ~08:48
  UTC). **Faltan solo OPENAI_API_KEY y XAI_API_KEY.**

## 7. Parches aplicados (coordinador)

`aplicar-parche-v67.py` (escrito directamente, no derivado del
generador de v38: el alcance es el bump de versión + test_77, pero
el script es reproducible y autónomo, con backups `.v66` y asserts
de verificación por `count()`; aplicado limpio al primer intento
salvo un assert del historial — ver §12). Backups `.v66`
verificados (md5 idénticos a los pre-parche:
server.py `b9849bfa…`, test_server.py `d95b4093…`, run_tests.py
`33f4cb80…`, README.md `38d25d96…`).

- P1 server.py (VERSION v66→v67 + entrada v67 en el comentario de
  historial; 3.001 líneas, sin cambio de comportamiento): el
  realtime Puter NO se cablea (NO APTO por plan de pago, §1);
  B97/B109 sin cambio de puerta.
- P2: sin cambios en endpoints.json / endpoints-estado.json
  (router 308; locales 285, sin_local 23; inferido 143, observado
  165 — iguales a v42/v43/v44/v45/v46/v47/v48/v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60/v61/v62/v63/v64/v65/v66).
- P3 tests/test_server.py (1 test nuevo 77 + bump de 18
  literales de cabecera `dexter-clon-backend-v66`→v67 y 18
  comentarios "ya dice v66."→v67 — paso P4c2, en el MISMO paso que
  el parche, lección v65): test_77 (matriz B109 sin token Puter:
  servidor principal de la suite — sin claves, `PUTER_AUTH_TOKEN`
  False en `/__clon/info` — B97 → 501 `OPENAI_API_KEY`; B109 sin
  purpose → 501 `XAI_API_KEY`; B109 con `purpose: "transcri"` → 501
  `OPENAI_API_KEY`; el detalle nombra SOLO la clave del proveedor
  real, nunca `PUTER_AUTH_TOKEN`). Comportamiento verificado en
  vivo contra v66 antes de parchear (§1).
- P4 tests/run_tests.py (prosa "endpoints-estado.json v66"→v67).
- P5 README.md (título v66→v67 + sección v67 con las cifras reales
  de esta versión).

## 8. Cambios en v67 (ficheros)

- `server.py`: 3.001 líneas (v66: 3.001 — sin cambio de líneas:
  solo VERSION + entrada v67 del historial), md5
  `eb9796d376f17dd173eca008395e0139`, sha256 `07943d20590ca8fd14de5be9a60c2ea0d946897497f65848ab5653edb9312e1d`,
  VERSION = "dexter-clon-backend-v67" (línea 84),
  `assert len(ROUTES) == 308` (línea 690).
- `tests/test_server.py`: 3.266 líneas, md5
  `a88611f4efbcc759070b76f9839bd60e`, 77 tests (test_01..test_77).
- `tests/run_tests.py`: md5 `5ac9ada706e21f1eafae5a4a9ce9ffa5`,
  prosa con "endpoints-estado.json v67".
- `endpoints.json`: md5 `61fee7742ee39bcfd2896fa68baa8139` (308 endpoints,
  sin cambio vs v42/v43/v44/v45/v46/v47/v48/v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60/v61/v62/v63/v64/v65/v66).
- `endpoints-estado.json`: md5 `1c19b12602411599d47cf10b63019b2e`
  (sin cambio vs v42/v43/v44/v45/v46/v47/v48/v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60/v61/v62/v63/v64/v65/v66).
- `README.md`: md5 `01fc0769e074a5de4830425feaec1434`
  (título v67 + sección v67).
- `tests/RESULTADOS.md`: md5 `e2b97a43f829dcd4e128d85295b33c1a`,
  129/129 PASS.
- Docs nuevos: `silencio-189-v67.md`, `k07-efimero-v67.md`,
  `cliente-local/sesion-v67/informe-sesion-v67.md`,
  `feed-clerk-v67/informe-feed-clerk-v67.md`,
  `replay-v11/resultados-replay-v67.json`,
  `aplicar-parche-v67.py`. (`tools/deriva-package-v67.py` y
  `tools/package-v67.py` quedan en disco, fuera del ZIP — como
  `package-v66.py` en v66.)
- En el ZIP van además, sanitizados: `docs-servicios/INFORME-servicios.md`
  y `docs-servicios/.env.example` (sanitizados, 0 valores secretos),
  `docs-servicios/integracion-kortex-v41.md`,
  `docs-servicios/verificacion-clerk-v41.md` y
  `docs-servicios/verificacion-tts-inworld-v42.md`.
  NO van: `.env.clerk`, `.env.puter`, `verifica-clerk-v41.py`,
  `prueba-tts-inworld-v42.py`, `prueba-tts-inworld-v43.py`,
  `prueba-tts-v42-respuesta.bin`, `prueba-tts-v42.mp3`,
  `compara-v43.db`, `compara-v44.db`, `compara-v45.db`, `compara-v46.db`, `compara-v48.db`, `compara-v49.db`, `compara-v50.db`, `compara-v51.db`, `compara-v52.db`, `compara-v53.db`, `compara-v54.db`, `compara-v55.db`, `compara-v56.db`, `compara-v57.db`, `compara-v58.db`, `compara-v59.db`, `compara-v60.db`, `compara-v61.db`, `compara-v62.db`, `compara-v63.db`, `compara-v64.db`, `compara-v65.db`, `compara-v66.db`, `compara-v67.db`, `prueba-tts-v43.db` ni los 6 ficheros en bruto de
  `docs-servicios/zip/` (credenciales de javier, nunca en un ZIP).

## 9. Tests

**129/129 PASS, 0 FAIL** (`python3 tests/run_tests.py`):
77 servidor + 28 realtime + 24 STRICT_AUTH. 1 test nuevo en
v67 (77, matriz B109 sin token Puter — ver §7 P3). El parche se
aplicó limpio al primer intento (tras corregir un assert del
historial antes de aplicar — ver §12) y el primer run post-parche
fue **129/129 PASS** (sin FAILs de cabecera: el bump de 18
literales + 18 comentarios se aplicó en el mismo paso que el
parche — lección v65 aplicada).

## 10. Replay clon vs sondeo (post-parche)

`replay-v11/replay.py` (arranca/para el clon en 18081 dev y 18082 strict):
**strict 273/5/18, dev 115/163/18** (592 filas; server sha256 v67
`07943d20…` vs v66 `8d7e1424…`). Frente a v66
(strict 273/5/18, dev 115/163/18): **SIN CAMBIOS de clase** (0
filas cambian de clase, comparadas por índice (id, modo) una por
una, 590 claves; 50 filas difieren solo en `sha_clon` con mismo status y mismos
bytes — contenido dinámico, 49 en modo dev, 49 ids únicos, **más
H01 en strict (divergencia confirmada, sha movido por el
`uptime_s`); 0 strict sha-only entre las filas EXACTO, como en
v66**; en v65→v66 habían sido 50 filas con los mismos 49 ids
únicos en dev + H01 — la lista es idéntica);
las 5 divergencias strict restantes son
todas confirmadas/correctas (H01, H05, H06, T04, U01a — §2.3, 0
gaps reales). B90 strict sigue EXACTO (el replay normaliza el ticket).
B270/B271/B272 no aparecen en el replay (sin referencia de sondeo).
**No se fuerzan los números.** Detalle y enumeración completa de
las 5 divergencias strict en §2.3. El replay se ejecutó una vez
en v67, contra el server v67 post-parche (273/5/18) — el bump de
versión no cambia ninguna clase. (Nota: B264 aparece duplicado por
modo en el JSON — 592 filas = 295 ids × 2 modos, con B264 ×2 por
modo; el conteo por clase es el del resumen del replay.)

## 11. Qué sigue NO VERIFICADO (acumulado — ver § GAPS A CERO)

La lista completa y medida está en **§2 GAPS A CERO** (18 gaps
itemizados abiertos + grupo de 118 respuestas reconstruidas +
fuera del backend). Resumen de lo que sigue pendiente:

- **OpenAI / xAI: siguen sin llegar** (re-comprobado al arrancar
  v67 y antes de empaquetar: ninguna variable OPENAI/XAI en el
  entorno por nombre; solo el falso positivo `JARVIS_TRACE_CONTEXT`). Sin
  ellas no hay pruebas reales de realtime OpenAI/xAI ni login Clerk
  real contra el clon. Quedan para v68.
  **STT y visión ya no dependen de ellas: G-06/G-07 CERRADOS en v65
  con el puente Puter (§1).** B97 sigue solo-OpenAI, B109 solo-xAI
  (purpose `transcri`: OpenAI); el realtime por Puter queda
  NO APTO por plan de pago, medido en vivo en v66 (§1) — no es un
  gap nuevo, es la confirmación medida de que esa vía no existe
  sin plan de pago. test_77 pinna la matriz B109 sin token (ver §1).
- **Canje real B271/B272 sin probar en vivo**: el código del canje
  existe y responde 501 sin clave, pero el intercambio real contra
  Discord/Twitch no se ha ejecutado (faltan los client secrets en
  el entorno del clon + las redirect URIs propias registradas +
  un `code` real). **Gaps G-08/G-09.**
- **Clerk: rotación de la secret key pendiente** (pasó por el chat;
  javier debe rotarla en el Dashboard y enviar la nueva como
  archivo). Con la rotación, re-verificar la Backend API en v68.
- **Puter: revocación/regeneración del token pendiente** (pasó por
  el chat; javier debe hacerlo en el dashboard de Puter cuando
  pueda). El token actual sigue funcionando; el WS beta exige plan
  de pago además del token.
- **Frontend API de Kortex**: el clon sigue sirviendo el Clerk
  capturado de Dexter; el override a la app de Kortex
  (`CLERK_PUBLISHABLE_KEY`/`CLERK_APP_ID`) queda para v68, cuando
  javier decida. **Gap G-23** (JWT en modo dev) también espera
  decisión.
- **AutoBlur B265–B269: 0 llamadas en las 3 capturas** (Pro, mi-uso,
  directo con OBS en vivo). La vía ya no es el directo: es cuenta/backend
  (trial sin créditos comprables); siguiente prueba sería Pro de pago +
  horas compradas, decisión y gasto de javier. Siguen `sin_implementar`.
  **Gaps G-01–G-05.**
- **`device_id`/`install_id`: SE MANTIENE en `5154008e…` 4ª/5ª pasada
  en v67** (sin reinicio nuevo; `/etc/machine-id` con mtime
  07:42:14, mismo valor `aac9ff14…`; `uptime` 1 h 00 min a las 08:41:59 UTC);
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
  vuelve (ausente 30ª ventana consecutiva).
- **JWKS 53ª ventana** en v68; sesión vs v67 (¿se mantiene
  `5154008e…` 6ª/7ª pasada? ¿la 2ª absoluta (a) sigue en banda
  tras acercarse a 1,677 s del borde SUPERIOR en v67a?).
- **B264 WS local** (`ws://127.0.0.1:4455`): protocolo sin evidencia.
  **Gap G-24.**
- Deriva U01 preexistente: `inferido` en `endpoints.json`, `observado` en
  `endpoints-estado.json` (no introducida por v42, no tocada).
  **Gap G-25.**
- **Docker**: bloqueado en esta VM (documentado, no reintentado sin
  cambio de entorno).

## 12. Incidencias

- **Parche v67: assert del historial corregido antes de aplicar.**
  El primer intento de `aplicar-parche-v67.py` falló en el assert
  de la entrada v66 del historial: la línea 610 termina en
  `...sin cambio):` (la entrada v66), no en `...con cambio):`
  (la entrada v65, que era la ancla de v66). Se corrigió el assert
  a `endswith("sin cambio):")` y se re-aplicó: **parche limpio al
  primer intento efectivo, tests 129/129 al primer run**. Los
  backups `.v66` se crearon antes del fallo y se re-verificaron
  (md5 idénticos a los pre-parche). Sin efecto en el veredicto.
  **Lección v67: la ancla del historial es el final de la ÚLTIMA
  entrada (v66), no el de la anterior.**
- **2ª absoluta (a) +28,323 s EN BANDA** (a 1,677 s del borde
  SUPERIOR — segunda (a) más cercana al borde superior tras v61a
  +29,326 s). Solo observación (decisión v24: el gap es el único
  criterio; gap (a) 18,597 s en rango). No es una regresión.
- **2ª absoluta (b) +25,895 s EN BANDA** (a 0,555 s del borde
  inferior — se aleja tras los 0,319 s de v66b).
  Solo observación (decisión v24: el gap es el único criterio; gap (b) 19,232 s en rango). No es una regresión.
- **Gap (a) 18,597 s / (b) 19,232 s, ambos en rango** — el mínimo
  histórico sigue 17,539 s (v24a). Sin re-apertura de v19.
- **`device_id` SE MANTIENE en `5154008e…` 4ª/5ª pasada en v67**:
  sin reinicio nuevo en v67 (`/etc/machine-id` con mtime 07:42:14,
  mismo valor `aac9ff14…`; `uptime` 1 h 00 min a las 08:41:59 UTC).
  La función exacta de derivación sigue sin verificar (los hashes
  simples del machine-id no reproducen el valor). G-13 sigue
  abierto (causa verificada 3ª vez en v65, estabilidad en curso).
- **Sondas (b) en UNA sola ejecución (lección v66 aplicada):**
  `python3 probes-v67b.py` sin redirigir — 13/13, shas idénticos a
  v66b; diff normalizado 0 salvo los contadores RL (`remaining`
  599, `reset` 60 — bucket fresco). El log del clon (b) suma 28
  líneas (no 41) y la DB tiene 2 filas `sesion_acceso` (no 3).
  Sin efecto en el veredicto.
- **Puter realtime: no re-probado en v67** — el veredicto de v66
  (WS beta con plan de pago, `subscription_required`, cierre 1008;
  SDK 2.6.5 sin módulo realtime; `/drivers/call` sin driver
  realtime) sigue vigente sin cambio de plan. Solo se re-verifica
  si javier contrata el plan de pago. Sin efecto en el clon (sin
  parche de comportamiento).
- **Log del clon (a) con 19 líneas (igual que v66a)**: una sola sonda
  manual `GET /health` previa contra el clon (08:33:37.163).
  La (b) tiene 28 líneas (3 inicio/clave + 1 health + 13 sondas
  + 5 sesión + 6 AutoBlur post-sesión). Sin efecto en el veredicto.
- **Clon 18097 arrancado limpio con redirección directa a fichero**
  (`> feed-clerk-v67/logs/logs-compara-v67.log 2>&1`, PID 11992 del proceso `python3`,
  parado después por PID exacto; puerto libre). Sin `| tee | head`
  (lección v49 aplicada). Sin efecto en los datos. (El exec en
  segundo plano de ese clon termina con exit 143 SIGTERM al
  pararlo — es el kill esperado, no un fallo.)
- **Texto heredado CORREGIDO en v67**: la cabecera de
  `run-sesion-v67.sh` / `run-sesion-v67b.sh` y de
  `probes-autoblur-v67b.py` ya dice "(clon v66, …)" — el `sed`
  adicional `s/clon v65/clon v66/g` se aplicó a los 8 scripts de
  sesión al derivarlos (lección v62 aplicada). El clon real de v67
  es v66 (`server.py` md5 `b9849bfa387f2cf6cb54c62943df6c6d` verificado al arrancar cada
  pasada y al final).
- **`V` mayúscula bien desde el montaje**: el `sed` de sesión se
  aplicó en dos pasadas (`V66→V67` y `v66→v67`), así que los
  directorios `logs/V67-passthrough/` y `logs/V67b-passthrough/`
  nacieron con el nombre correcto (lección v46 aplicada, sin
  renombre manual).
- **Comparación clon 18097:** el clon se arrancó en primer plano
  de `muse.exec` (sin `&`, lección v47 aplicada); el proceso
  `python3` quedó vivo (PID 11992, verificado con `ss -ltnp`)
  y se paró después por PID exacto; puerto 18097 libre verificado.
- **Multiset Electron sin ordenar muestra reordenación** de líneas
  (orden asíncrono de Chromium entre ejecuciones); la comparación canónica
  es la ordenada (`normaliza-electron.py` + `LC_ALL=C sort`): 0 diff
  (a) vs (b) y vs v66 salvo las 4 líneas de ruta. Sin efecto en el veredicto.
- **Replay v67: 50 filas difieren solo en `sha_clon` vs v66**
  (49 en modo dev, 49 ids únicos, más H01 en strict — divergencia
  confirmada, sha movido por el `uptime_s`; **0 strict sha-only
  entre las filas EXACTO**, como en v66; la lista de ids es
  idéntica a v66→v65). 0 cambios de clase.
- **K01 LM NUEVA generación 16:25:11 GMT Dec 6 DEN HIT** (v66: 11:48:28 GMT
  ATL HIT, con `Age: 73469`) con el mismo cuerpo sha `5d8dd15b` y **con
  cabecera `Age: 67744`** esta ventana (el fichero de cabeceras se
  mantiene en 34 líneas); K02 NUEVA generación 08:23:13 GMT ORD HIT
  (v66: 08:12:59 GMT SJC HIT) **con cabecera `Age: 780`**
  (el fichero de cabeceras pasa de 34 a 35 líneas por la `Age:`).
  Sin rotación JWKS (52ª ventana).
- **K03: sin cambio en v67** — `Cache-Control` con
  `s-maxage=31536000, immutable`, sin `Expires:`, cuerpo byte-idéntico
  (sha `905c8681…`) — el fichero de cabeceras se mantiene en 23 líneas.
  Sin efecto en el clon.
- **Sondas (b) con `python3`, no con `bash`:** `probes-v67b.py` se
  invocó directamente con `python3` (lección v61 aplicada, sin el
  rc=2 de v61) — 13/13 sondas, diff normalizado 0 contra v66b
  (salvo los contadores RL por la ejecución única en bucket fresco, §3.13).
  Sin efecto en los datos.
- **Docker:** bloqueado en esta VM (documentado, no reintentado sin
  cambio de entorno).

## 13. Integridad de v1–v66 (re-verificada en v67)

Re-verificación 2026-12-07 ~08:36 UTC, con `zipfile.testzip()` en memoria
(sin extraer en /tmp) sobre los 66 ZIPs de `~/workspace/your_files/`
(v1–v41 con sufijo 20261206, v42–v66 con sufijo 20261207): **66/66 OK, 0 corruptos**. Captura total intacta:
`dexter-captura-total-20261206.zip`, 5.708.831 B,
md5 `40be5a21ea2320a7385cd65d7e3f3154`, testzip OK, 1.505 archivos.
v66 intacto: `dexter-clon-backend-v66-20261207.zip`, 5.832.344 B,
md5 `c459405d97674a392583b55ac4642867`.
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

`~/workspace/your_files/dexter-clon-backend-v67-20261207.zip`, generado por
`tools/package-v67.py` (derivado de `tools/package-v66.py` con
`tools/deriva-package-v67.py`). Contiene server.py v67 (md5
`eb9796d376f17dd173eca008395e0139`, sha256 `07943d20590ca8fd14de5be9a60c2ea0d946897497f65848ab5653edb9312e1d`, 3.001 líneas),
tests/ (RESULTADOS.md, 129/129 PASS), informe-v67.md (este informe,
completo, sin placeholders), INDICE.md, MD5SUMS.txt, endpoints.json (308),
endpoints-estado.json, los 7 docs nuevos de v67
(silencio-189-v67, k07-efimero-v67, informe-sesion-v67,
informe-feed-clerk-v67, resultados-replay-v67.json,
aplicar-parche-v67.py, ENTRADA-v68.md) +
`docs-servicios/INFORME-servicios.md` y
`.env.example` (sanitizados) + `docs-servicios/integracion-kortex-v41.md`
y `verificacion-clerk-v41.md`, `verificacion-tts-inworld-v42.md`,
`ENTRADA-v66.md` y **`ENTRADA-v68.md` DENTRO del ZIP** (lección v40: en v40 faltó la ENTRADA siguiente),
y la herramienta de parche v67. Verificación:
`unzip -t` limpio (sin errores), `zipfile.testzip()` OK en memoria,
informe dentro del ZIP completo (sin placeholders — verificado por
lectura directa del contenido del ZIP, byte-idéntico al de disco) y
`ENTRADA-v68.md` presente dentro del ZIP. No incluye los 364 archivos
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
