# Informe v37 — clon Dexter backend

**RECONSTRUIDO, no el backend real.** v37 implementa los cuerpos
autenticados reales de la primera captura mitmproxy Pro (cerrada
2026-12-06 22:14 CET): ~30 endpoints pasan de `inferido` /
`persistido` a `observado` / `real_local`. Sesión 3.5.4 vs v36 sin
regresión (silencio ≥189 s 13ª vez consecutiva, `device_id` se
mantiene en `27af5841…` 5ª/6ª pasada). Feed + Clerk 21ª ventana sin
cambios reales de cuerpo. Release `/health` sigue `fc04fdd`.

**Entregable:** `~/workspace/your_files/dexter-clon-backend-v37-20261206.zip`
(tamaño y md5 en §11). **Tests 118/118 PASS** (66 servidor + 28
realtime + 24 STRICT_AUTH; nuevos `test_65` y `test_66`).
`server.py` md5 `63cfb238a8d29f490ca858a88c2b3e8c`, sha256
`c12c39fe…`, 2.384 líneas (v36: 2.189). Router 305/305.
`VERSION` `dexter-clon-backend-v37`.

## Resumen

- **Bloque 1 (sesión):** cliente packed 3.5.4 contra el clon v36,
  DUR=195, dos pasadas. Silencio ≥189 s establecido en ambas
  ((a) [204,201, 205,201] s, (b) [202,864, 203,864] s),
  **decimotercera vez consecutiva**. Gaps 18,623/18,334 s — en
  rango, sin aviso (mínimo de la serie sigue 17,539 s de v24a).
  **`device_id`/`install_id` se MANTIENE en `27af5841…`** (5ª/6ª
  pasada consecutiva; causa del cambio de v35 NO VERIFICADA).
  Sondas (a) 12/12 y (b) 13/13 byte-idénticas a v18–v36. 0 401s.
  Sin parche desde este bloque.
- **Bloque 2 (feed + Clerk):** 21ª ventana 11/11 sin cambios de
  cuerpo. Feed sigue 3.5.4. JWKS 22ª ventana sin rotación. K07 solo
  id efímero + timestamps (sha `cf71b1a6beb1`), normalizado
  byte-idéntico a v36. **X-Clerk-Cell: cell_01 se mantiene** en las
  5 respuestas Clerk; K03 sigue sin ella. LM K01 14:31:04 GMT (ORD,
  nueva generación), K02 misma LM 20:53:57 GMT (LAX, HIT).
  Redacción `Authorization:` aplicada por 4ª vez (K07, 1 línea; 0
  con valor en ningún fichero). Comparación con el clon v36 16/16
  byte-idénticas.
- **Bloque 3 (`/health` en vivo):** 200, 71 B,
  `{"status":"ok","api_version":"v1","uptime_s":25861,"release":"fc04fdd"}`
  (2026-12-06 21:06:36 UTC). `/widgets/health` sin clave 401 38 B.
  Release sigue `fc04fdd`; sin parche en ese punto.
- **Bloque 4 (captura Pro):** el `.mitm` LLEGÓ durante v37
  (1.196 flujos, ~36 min, trial Pro). **~30 endpoints con cuerpos
  reales autenticados**: puerta por presencia de `Authorization`
  en 8 ids (B01, B07, B08, B37, B142, B152, B217, B221); B47/B48
  con estado persistido; B246 con los 9 previews HTML reales;
  B196 con el cuerpo trial Pro; B90 `expires_in: 60`; B91 401 con
  cuerpo real `INVALID_TICKET` (37 B); B109 sin propósito -> xAI;
  N06 `too_new`. **B265–B269 (AutoBlur), C07 y B178 siguen sin
  evidencia real (0 llamadas en la captura).**
- **Tests:** 118/118 PASS. Dos fallos en la primera pasada
  (test_46 SSE 401 0 B — observación del sondeo corregida por la
  captura — y test_66 B74 — VALIDACION exige `captured_at` +
  `apps`), ambos corregidos en el generador; segunda pasada
  118/118.
- **Replay:** strict 270/8/18 (v36: 272/6/18), dev 112/166/18
  (v36: 114/164/18). Los únicos cambios son B91/B91a en ambos
  modos: EXACTO -> DIVERGENTE porque la referencia del replay es
  el sondeo sin autenticar (401 0 B) y el clon sirve ahora el
  cuerpo real autenticado (37 B) — divergencia CORRECTA y
  documentada, no regresión.

## 1. Bloque 1 — sesión packed 3.5.4 vs clon v36 (dos pasadas, DUR=195)

Setup: `cliente-local/sesion-v37/` copiado de sesion-v36 (`cp -a`
con errores de ownership no fatales; asar md5 `a33e5397…`
idéntico); scripts sed v36→v37; textos "clon v35" corregidos a
"clon v36" ANTES de las sesiones. `app-update.yml` cambiado a
`.../prod` ANTES de la primera pasada y restaurado después (diff
limpio contra `app-update.yml.v37-backup`).

- Pasada (a) 21:08:42–21:12:16 UTC (clon v36 PID 11282, sin clave):
  1ª consulta manifiesto +8,397 s, 2ª +27,020 s, **gap 18,623 s**;
  último POST (clon) 21:08:51.799, fin 21:12:16 → silencio
  **[204,201, 205,201] s**; última línea Chromium +200,679 s tras el
  último POST. Electron vivo en los 14 muestreos.
- Pasada (b) 21:14:24–21:17:57 UTC (clon v36 PID 12260, CON clave
  real, sha `933ad702`): 1ª consulta manifiesto +8,735 s, 2ª
  +27,069 s, **gap 18,334 s**; último POST (clon) 21:14:34.136, fin
  21:17:57 → silencio **[202,864, 203,864] s**; última línea Chromium
  +199,740 s tras el último POST. Electron vivo en los 14 muestreos.
- Ambas: manifiesto OTA ×2 (65.621 B, md5 `236079a2…`), `ui-updates`
  200 con `app_version` 3.5.4 y `reason: 'main_mismatch'`,
  `access/status` 200, 48 B exactos, `electron.log` 94 líneas,
  `proxy.ndjson` 7 eventos, log del clon 1 línea por petición real
  ((a) 18 líneas, (b) 27 líneas), 0 401s en sesión, AutoBlur en frío
  0 intentos. Sondas (a) 12/12 y (b) 13/13 byte-idénticas a v18–v36.
  AutoBlur/B269/C07 post-sesión 6/6 con los shas de v20–v36.
  `state.json` final ambas pasadas:
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`.
  Multiset electron.log (a) vs (b) 0 líneas; vs V36/V36b idéntico
  salvo las 4 líneas de ruta.
- Latencias sin outlier nuevo: ui-updates 176,1/222,4 ms,
  access/status 124,3/193,8 ms, OPTIONS 4,6/2,0 ms (el máximo de la
  serie para OPTIONS sigue 27,0 ms de v36b — no se repite en v37;
  solo latencia de preflight, sin efecto; el máximo de la serie
  access/status sigue 318,9 ms de v32b). 26 ERROR lines ambas,
  `music warmup skipped` 1 línea ambas, 0 sentry lines.
- **Lección v37 (harness):** el diff directo de los
  `electron-*-sorted.txt` de v37 contra los de v36 daba 142 líneas
  porque los ficheros de v36 se ordenaron con otra locale; con
  `LC_ALL=C sort` en ambos lados el multiset difiere solo en las 4
  líneas de ruta. **Ordenar siempre con `LC_ALL=C` al comparar
  multisets entre versiones.**
- Manifiesto fuera del proxy (comportamiento establecido, no un
  cambio): `proxy.ndjson` tiene 7 eventos sin ninguna línea de
  manifiesto en v37 **y en v36/v35/v34** (grep 0 en ambos).
- `sesion-v36/` intacta (0 ficheros modificados). `server.py` md5
  intacto antes del parche v37 (`4dfd4058…`).
- Informe completo en `cliente-local/sesion-v37/informe-sesion-v37.md`;
  doc corto en `silencio-189-v37.md`.

## 2. Bloque 2 — feed R2 + Clerk, vigesimoprimera ventana: sin cambios reales de cuerpo

Ventana 2026-12-06 21:19:53–21:20:08 UTC. 11/11 sondas sin cambio
de cuerpo. Feed sigue 3.5.4 (no 3.5.5): latest.yml 357 B
`dcee3111`, latest-mac.yml 864 B `a7fb4f23`, manifest 65.621 B
`8015aa08`, latest-linux.yml 404 27.150 B `62c1c0b2`, HEAD installer
`Content-Length: 115048880`, mismo ETag/LM.

- K01 JWKS 450 B `5d8dd15b` — **22ª ventana sin rotación**; LM
  `Sun, 06 Dec 2026 14:31:04 GMT`, PoP ORD, `CF-Cache-Status: HIT`
  — nueva generación (v36: 11:48:28 GMT, ATL).
- K02 environment 9.510 B crudo `17a4a508` — **LM MISMA que v36:
  20:53:57 GMT**, PoP LAX, `CF-Cache-Status: HIT` (v36: DFW,
  EXPIRED; cambia el PoP y el estado de caché, no la generación).
  La cabecera `Age:` aparece ahora (HIT); en v36 no estaba
  (EXPIRED) — por eso el fichero de cabeceras de K02 pasa de 35 a
  36 líneas.
- K03 bundle 5.125.12 320.433 B `905c8681`, mismo ETag. K08 404
  19 B `b16e1576`, K09 302 74 B `15591e66` (mismo Location).
- K07 `/v1/client` 300 B, raw sha `cf71b1a6beb1` (v36 `c71c397a`)
  — solo id efímero (`client_3N7J7ZQ…` vs `client_3N7FwvxLInL0n…`)
  + timestamps (1796590440342 → 1796592005181); **normalizado
  byte-idéntico a v36**.
- **`X-Clerk-Cell: cell_01` SE MANTIENE** en K01/K02/K07/K08/K09
  (mismo valor, como en v36); K03 sigue sin ella (23 líneas en v36
  y en v37). Cuerpos sin cambio, sin parche.
- Redacción: NEL + set-cookie redactados en 6/6 ficheros Clerk;
  líneas preservadas 35/36/23/36/27/26. Verificado por `grep -c`
  por fichero (lección v36): solo K07 tiene una `Authorization:`
  redactada real (1 línea, el JWT efímero del cliente anónimo);
  K02 tiene 1 mención del nombre en `access-control-expose-headers`;
  K01/K03/K08/K09 tienen 0 menciones; **0 `Authorization:` con
  valor en ningún fichero** (`grep Bearer`/`eyJ`: 0). `pk_live`
  en K03 = 1 (el prefijo literal, sin valor).
- Comparación con el clon v36 (puerto 18097, PID 13517): **16/16
  rutas byte-idénticas a la comparación v36**. `/prod/latest-linux.yml`:
  clon 404 NestJS 93 B vs R2 404 propia 27.150 B (situación
  conocida, sin parche). C02/C04 siguen bloqueados (aprobación
  expirada desde v17/v18), no reintentados.
- Informe completo en `feed-clerk-v37/informe-feed-clerk-v37.md`;
  doc corto en `k07-efimero-v37.md`.

## 3. Bloque 3 — verificación en vivo de `/health`: release sigue `fc04fdd`

`GET /health` real 2026-12-06 21:06:36 UTC → 200, 71 B,
`{"status":"ok","api_version":"v1","uptime_s":25861,"release":"fc04fdd"}`.
`/widgets/health` sin clave → 401, 38 B. Release sigue `fc04fdd`;
sin parche en ese punto. Post-parche (sondas directas, §7):
`/health` del clon 200, 72 B, release `fc04fdd`;
`/widgets/health` sin clave 401 38 B `MISSING_API_KEY`, con clave
404 86 B sha `f7f72b21`.

## 4. Bloque 4 — captura Pro autenticada: implementada en v37

El `.mitm` con tráfico Pro LLEGÓ durante v37 (cerrado y analizado
por la otra vía 2026-12-06 22:14 CET). Fichero
`captura-pro/dexter-captura-pro.mitm`, 10.575.847 B, md5
`daf342157f90e7a12e9ff7e4622a7249` (re-verificado antes de
empaquetar). PC restaurado (proxy original, CA borrada, mitmdump
parado, Dexter vivo y logueado). **El .mitm en bruto contiene
sesiones en vivo: NUNCA compartir, nunca subir, análisis solo
local.** Detalle completo en `captura-pro-implementacion-v37.md`.

- Captura: ~21:32–22:08 CET (2.156 s), **1.196 flujos HTTP, 0 sin
  respuesta, 0 websockets**: backend 1.097 + Clerk 99. Métodos GET
  510, POST 160, OPTIONS 526 (44% preflights). Status 200 ×676,
  204 ×517, **401 ×3** (solo `GET /v1/events`). Sin tráfico a
  widgets/openai/inworld/x.ai (no hubo voz en esa sesión).
- **102 endpoints distintos (52 no-OPTIONS); 0 genuinamente nuevos**
  — todos los no-OPTIONS casan con el router 305; los 48 "sin
  coincidencia" de la primera pasada eran solo preflights OPTIONS.
- Trial: status `trial`, plan `pro`, 2026-12-06 → 09, subscription
  null, `free_plan` true, `can_buy_credits` false. **Es un TRIAL Pro
  (termina el 9 dic, sin tarjeta, no se cobrará nada)** — no un Pro
  de pago. Todo lo observado es TRIAL; el cuerpo de `billing/me`
  de Pro de pago sigue inferido.

### 4.1 Dualidad de autenticación (evidencia, no suposición)

Los 7 endpoints `S200_NO_AUTH` tienen DOS comportamientos
observados: sin sesión Clerk → 200 `{"ok":false,"error":"Not
authenticated"}` (40 B, captura-total/sondeo); con sesión Clerk →
datos reales (captura Pro). Verificado en el .mitm: **todas** las
peticiones Pro a `/v1/integrations`, `/v1/me`, `/v1/billing/me`,
`/v1/moderation/config`, `/v1/timers/all`, `/v1/commands` y
`/v1/integrations/settings` llevan AMBOS `Authorization` y
`X-API-Key` (16/1/40/10/40/18/20 llamadas).

**Decisión v37: puerta por presencia del header `Authorization`.**
Conjunto con puerta: **B01, B07, B08, B37, B142, B152, B217, B221**.
Sin `Authorization` → comportamiento actual preservado (B01:
`{"ok":false,"user":null}` 24 B; resto: 40 B "Not authenticated") —
test_09 y test_29 siguen pasando. Con `Authorization: Bearer …` →
cuerpo real observado (en modo dev el JWT no se verifica; en
STRICT_AUTH sí). Los demás endpoints sirven el cuerpo real siempre.
B196 sirve el cuerpo trial siempre (no hay forma sin autenticar
observada que preservar).

### 4.2 Qué se implementa en v37 (~30 endpoints)

Con cuerpo real: B01 (con puerta), B07, B08, B37, B142, B152, B217,
B221 (con puerta), B135, B139, B214, B47, B48 (PATCH con estado
persistido), B85, B82, B76, B75, B175, B174, B190, B125, B49, B226,
B74, B122, B126, B253, B254, B172, B33, B34, B162, B164, B169, B231,
B20, B246 (9 previews HTML reales), B196 (cuerpo trial en
`_billing`), B90 (+`expires_in: 60`), B91 (401 con cuerpo real),
B109 (forma real + `session`/`provider`; sin propósito → xAI),
N06 (`too_new`).

- **B244**: ya era byte-idéntico; se marca observado-autenticado,
  sin cambio de cuerpo.
- **B91 stream 200**: se mantiene el stream demo
  (connected/heartbeat/ejemplo/fin). La captura muestra 0 bytes en
  la ventana (no hubo eventos), pero cambiar a stream vacío rompería
  el propósito del test SSE; gap documentado para v38. **El 401
  cambia al cuerpo real** `{"ok":false,"error":"INVALID_TICKET"}`
  (37 B, verificado en el .mitm).
- **B109**: sin propósito (o xai/read_aloud/grok) → `_b109_xai`;
  se añade `session` (generado por llamada) + `provider: "xai"` al
  200 y al mock; sigue 501 sin XAI_API_KEY. La clave real es
  `client_secret` (verificado en el .mitm: claves
  `['ok','client_secret','value','expires_at','session','provider']`,
  provider `xai`, expires_at int). La forma del valor real es
  `xai-realtime-client-secret-max-<random>` (solo el prefijo, nunca
  un valor real).
- **B47 clave real**: `user_id` (verificado en el .mitm). Los
  `user_<redacted>` / `client_<redacted>` de los JSON redactados son
  artefactos del redactor.
- **B48 lógica de status**: enabled=false → status "off";
  enabled=true + twitch desconectado → status "unavailable" (como
  se observó en mi-uso). Persistencia por feature en el store de
  recursos (kind `chat_assist_feature`); B47 aplica los overrides;
  B48 sube revision, pone updated_at a ahora y devuelve el objeto
  completo. Patch vacío/inválido → devuelve el objeto actual 200
  (comportamiento no verificado, documentado).
- **B162/B164**: B162 devuelve la lista con el workflow de
  onboarding (UUID placeholder fijo). B164 lo devuelve cuando el id
  es el placeholder, si no 404 `recurso_no_encontrado`.
- **B246**: sirve los ficheros de preview extraídos como bytes JSON
  cuando el id de plantilla existe; id desconocido → 404
  `recurso_no_encontrado`. Los ficheros SON el cuerpo real
  (JSON compacto con srcdoc + width/height), byte-idéntico al .mitm.
- **Corrección B246 (verificada por mí en el .mitm)**: el INFORME
  decía "gta-scene-starting 48.903 B" — **el .mitm dice 16.301 B**
  (×3 flujos idénticos). Las 9 respuestas reales de preview son de
  13.388 a 20.742 B.
- **B169**: las 26 redacciones de opciones eran sobre-redacción del
  redactor; los valores reales son slugs de enum (left/right/
  primary/next, top_left, on/off, extend_by…) verificados en el
  .mitm y restaurados.

### 4.3 Qué NO se copia (contenido personal de javier)

- B174 `summary` (texto de SU sesión) → `{"ok":true,"summary":""}`.
- B172 `notes: "Call me Media."` → `notes: ""` (`updated_at`
  dinámico).
- B190 `earning.email` → null (el código DEXMEDIA + el enlace +
  el copy de marketing son públicos por diseño, se mantienen
  verbatim).
- B162 workflow: UUID real NO copiado — UUID placeholder fijo
  nuevo; nombre "prep my stream" (del trigger_phrase).
- B01 `moderai_user_id` → UUID placeholder fijo;
  `onboarding_completed_at` se mantiene como observado
  (`2026-12-06T18:58:55.409+00:00`, evidencia, no secreto).
- B47 session_id/user_id → UUIDs placeholder fijos. B109 session →
  generado por llamada; secret/value → falsos con la forma real
  del prefijo.

### 4.4 Campos dinámicos

- B196: periodo/ventana trial = ahora → ahora+3d, usage 0/0,
  chat.used 0, resets_at = próximo lunes 00:00 UTC. Formatos
  observados: period usa Z, trial usa +00:00 (tokens distintos).
- B214 server_now/state_at = ahora; B125 generated_at = ahora;
  B74 captured_at = ahora, app_count 262 (valor del snapshot
  observado, documentado).
- B33 chart from = hoy−6d, to = hoy, points [].
- B47/B48 updated_at = ahora al parchear.

### 4.5 Qué sigue sin implementar (evidencia 0 en la captura)

- **B265–B269 (AutoBlur)**: 0 llamadas. Siguen `sin_implementar`.
- **C07** `GET /v1/commerce/products`: 0 llamadas. Sigue
  `externo_501`.
- **B178** (7 sub-paths `/screen-watch/*`): 0 llamadas. Sigue
  sin evidencia real.
- `access/status`: 0 llamadas (la app ya estaba desbloqueada antes
  de la captura) → **device_id/install_id sigue sin verificar**
  por la captura. `ui-updates`: 0 llamadas. `screen-watch`: 0.

### 4.6 Segunda captura (mi-uso) y directo — para v38, no v37

La segunda captura (uso propio de javier, sin filtro) se cerró y
analizó 2026-12-06 22:24 CET: `mi-uso-trafico.mitm`, 13.886.835 B,
md5 `a51ee93f…` (re-verificado antes de empaquetar), 1.132 flujos,
~336 s. Llegó después de cerrar el alcance de v37; su material es
v38. Hallazgos que se llevan a v38: **PATCH
`/v1/chat-assist/reading` NO es un endpoint nuevo** (casa con B48
PATCH `/v1/chat-assist/{id}` con id="reading"; la muestra da la
petición/respuesta exactas y B48 se implementa en v37); Clerk POST
`/v1/client/sessions/{id}/tokens` (11×) + `/touch` (9×) (Clerk,
no backend). **409s: billing/portal 5× (trial sin suscripción),
workflows PUT 1× 409 + 1× 200** (cuerpo aún no verificado por mí).
Siguen en 0: AutoBlur, C07, ui-updates, screen-watch,
access/status. Su uso real: integrations 269 flujos,
moderation/config, timers, automations, 10 looks añadidos.

**Captura del DIRECTO** lanzada 22:24 CET
(`dexter-directo.mitm`, filtro Dexter, mitmdump pid 12112 en su
PC): javier entra en directo 22:22 CET; es lo que desbloquea
AutoBlur / screen-watch / voz en vivo. **Comprobado antes de
empaquetar v37 (21:42:52 UTC): el `.mitm` del directo AÚN NO HA
LLEGADO** (solo están los dos `.mitm` conocidos, md5 intactos).
Queda para v38.

## 5. Parches aplicados (coordinador)

`tools/gen-parche-v37.py` → `aplicar-parche-v37.py` (755 líneas):

- **P1 — spec:** 27 estado inferido→observado (24
  persistido-inferido + B196, B90, B109) en `endpoints.json` y
  `endpoints-estado.json`; 30 implementación persistido→real_local
  en `endpoints-estado.json`. Resúmenes recomputados desde las
  listas: `endpoints-estado.json` persistido 209→**179**,
  real_local 71→**101**, inferido 185→**158**, observado 120→**147**;
  `endpoints.json` totales por_estado inferido 186→159, observado
  119→146 (la diferencia de 1 con el otro fichero es la deriva U01
  preexistente — inferido en `endpoints.json`, observado en
  `endpoints-estado.json` — que NO se toca). 501_sin_clave 2,
  no_http 4, externo_501 14, sin_implementar 5 sin cambios. B109
  sigue `501_sin_clave`.
- **P2 — docs nuevos (3):** `silencio-189-v37.md`,
  `k07-efimero-v37.md`, `captura-pro-implementacion-v37.md`.
- **P3 — server.py:** VERSION v36→v37; gate actualizado; loader +
  helpers `_cp_*` (`datos/captura-pro-bodies.json`, 37 cuerpos,
  assert de conteo); rama B01 con puerta; rama S200_NO_AUTH con
  puerta (8 ids); ESPECIAL +29 ids; dispatch `_captura_pro` en
  `_especial` + método `_captura_pro` (B47/B48 con estado
  persistido en el store `chat_assist_feature`, B162/B164, B246
  previews); B90 `expires_in: 60`; `_sse` 401 con cuerpo real
  37 B; `_billing` B196 cuerpo trial real; N06 `too_new`; B109 sin
  propósito → xAI (con propósito del body); `_b109_xai` forma real
  (`session` + `provider: "xai"` en el 200 y en el mock).
- **P4 — tests:** literales de cabecera v36→v37 en test_49..64
  (count=16, verificado con `grep -c`); test_13 resumen impl
  (179/101); test_17 SSE 401 37 B + cuerpo; test_18 billing
  reescrito (cuerpo trial real; la máquina de estados local sigue
  en los endpoints propios); test_28 N06 `too_new`; test_46 SSE
  401 37 B (corrección de la observación del sondeo); nuevos
  test_65 (silencio v37 + K07 + captura Pro + release fc04fdd) y
  test_66 (cuerpos reales + puerta Auth, ~60 aserciones).
- **P5 — README:** título v37 + párrafo v37.

**Incidencia del parche (lección v37):** la primera aplicación
dejó `server.py` con `SyntaxError` (línea 2105): dos reemplazos de
una sola línea (`xai_out_new`, `t28_new`) perdían el `\n` final
porque el texto viejo extraído por `span(..., None)` SÍ lo
incluía; y `t18_new` se comía el comentario `# -- updater OTA`
porque el `span` lo incluía en el texto viejo. Se restauraron los
5 ficheros desde los backups `.v36` (md5 verificados idénticos a
antes del parche), se corrigió el generador (los 3 textos nuevos
terminan ahora como el viejo) y se regeneró + reaplicó limpio.
**Lección v37 (generador): al sustituir un texto viejo extraído
por `span`, el texto nuevo debe terminar exactamente igual que el
viejo (con o sin `\n` final); verificarlo en los 3 casos
(línea sola, bloque con ancla de fin, bloque con comentario de
cierre).**

## 6. Cambios en v37 (ficheros)

- `server.py` (2.189 → 2.384 líneas, +195).
- `tests/test_server.py` (2.484 líneas; test_65 + test_66 nuevos;
  test_13/test_17/test_18/test_28/test_46 actualizados).
- `tests/RESULTADOS.md` (118/118 PASS).
- `endpoints.json`, `endpoints-estado.json` (P1).
- `README.md` (título + párrafo v37).
- `datos/captura-pro-bodies.json` (59.231 B, 37 cuerpos; construido
  por `tools/construye-captura-pro-bodies-v37.py` desde las muestras
  redactadas; verificado: 0 `<redacted>`, 0 emails, 0 `eyJ`, 0
  secretos; UUID placeholders fijos documentados).
- `datos/captura-pro/previews/*.html` (9 ficheros, 152.882 B en
  total; son los cuerpos reales byte-idénticos al .mitm).
- `silencio-189-v37.md`, `k07-efimero-v37.md`,
  `captura-pro-implementacion-v37.md` (nuevos).
- `tools/gen-parche-v37.py`, `aplicar-parche-v37.py`,
  `tools/snippet-captura-pro-v37.py`,
  `tools/construye-captura-pro-bodies-v37.py`,
  `tools/extrae-captura-pro-v37.py` (nuevos).
- `replay-v11/resultados-replay-v37.json` (nuevo).
- `cliente-local/sesion-v37/` (informe + logs, ya en v37-bloque-1).
- `feed-clerk-v37/` (informe + sondas, ya en v37-bloque-2).
- Backups `.v36` de los 5 ficheros tocados por el parche.
- `muestras-todas-v37.json` (scratch, 54 muestras).

## 7. Tests

**118/118 PASS, 0 FAIL** (`python3 tests/run_tests.py`, 63,3 s):
66 servidor + 28 realtime + 24 STRICT_AUTH. `tests/RESULTADOS.md`
md5 `c08ff15dec7a0c35c1200191202bdda8`.

Primera pasada 116/118 (2 fallos, ambos corregidos en el
generador y re-verificados en la segunda pasada):

- test_46: el 401 SSE ya no es 0 B — la captura Pro prueba que el
  401 real lleva cuerpo `INVALID_TICKET` (37 B); la observación
  del sondeo (0 B) queda corregida.
- test_66: B74 POST exigía `captured_at` + `apps` en VALIDACION
  (el request real los lleva); el cuerpo del test ahora los
  incluye.

Sondas directas post-parche (clon v37, puerto 18099, PID parado
al final, puerto libre):

- `/health` 200, 72 B, release `fc04fdd`; `/widgets/health` sin
  clave 401 38 B `MISSING_API_KEY`, con clave 404 86 B sha
  `f7f72b21`.
- B01 sin auth 200 24 B `{"ok":false,"user":null}`; con auth 200
  792 B, `moderai_user_id` placeholder, `onboarding_completed`
  true.
- B196 200 trial pro, planes 24/54/180.
- B90 ticket 32 hex + `expires_in` 60. B91 401 37 B
  `{"ok":false,"error":"INVALID_TICKET"}`.
- B246 `gta-scene-starting` 200, 16.301 B, 1920×1080.
- B47 reading/replies off rev 0; B48 PATCH reading → rev 1,
  status `unavailable`, `config.enabled` true.
- B109 sin propósito 501 `sin_clave_configurada`.

## 8. Replay clon vs sondeo (post-parche)

`replay-v11/replay.py` (dev puerto 18081 + strict 18082, sin
peticiones al backend real; `resultados-replay-v35.json` intacto
antes de correr, md5 `c546a0d2…`; `resultados-replay-v36.json`
md5 `46fcc6bc…` intacto). `server.py` sha256 `c12c39fe…`.
`replay-v11/resultados-replay-v37.json` md5 `be6f57291bb8b3be0b67bacb07c87adf`.

- **strict: EXACTO 270, DIVERGENTE 8, NO_COMPARABLE 18** (v36:
  272/6/18).
- **dev: EXACTO 112, DIVERGENTE 166, NO_COMPARABLE 18** (v36:
  114/164/18).
- Los únicos cambios vs v36 son **B91 y B91a en ambos modos**
  (EXACTO → DIVERGENTE): la referencia del replay es el sondeo
  sin autenticar (401 0 B) y el clon sirve ahora el cuerpo real
  autenticado de la captura Pro (401 37 B
  `{"ok":false,"error":"INVALID_TICKET"}`, verificado en el .mitm).
  **Divergencia CORRECTA, no regresión**: el clon coincide con el
  comportamiento autenticado real; el sondeo es la referencia sin
  sesión. No se fuerzan los números.
- Los endpoints con puerta (B01, B07, etc.) NO cambian: el replay
  no envía `Authorization`, así que el clon devuelve el 200 sin
  autenticar (40 B / 24 B), byte-idéntico al sondeo.

## 9. Qué sigue NO VERIFICADO (acumulado)

- Respuestas reales de B265–B268, B269, host del detection-relay,
  `/v1/billing/blur-hours` (0 llamadas en ambas capturas; NO
  ejecutar blur-hours — es una compra), los 7 sub-paths
  `/screen-watch/*` (B178), C07 `GET /v1/commerce/products`
  (0 llamadas). La captura del DIRECTO puede desbloquearlos.
- `device_id`/`install_id` real (solo viaja en `access/status`,
  que nunca se disparó en ninguna captura; el prefijo `81763e0a…`
  de v24 sigue sin confirmar).
- Contenido de un `settings.json` persistido real (con AutoBlur on).
- Cliente 3.5.4 en Mac; validez de la firma macOS (sin `codesign`
  en esta VM).
- WS handshake R01/R02 con credenciales; ingest Sentry en vivo a
  un envelope válido (200 `{}` solo evidenciado por tráfico v3);
  descarga OTA de los 364 ficheros + eventos
  `downloaded`/`applied`/`started` (clave privada Ed25519); U05 vs
  `api.keygen.sh`; B90 con Bearer válido; B187; chunked vs backend
  real; HEAD/TRACE tras el parche de logs v13; `/health` con clave
  válida; validez de claves distintas de la fallback; rate-limit
  bajo la puerta; S200 a largo plazo; límites de rutas sin RL
  observado.
- C02/C04: aprobación expirada desde v17/v18; no reintentar sin
  nueva aprobación. Línea 429: CERRADA en v16 (sin tercer intento
  sin orden expresa de javier). Docker `compose up`: bloqueado en
  esta VM (dockerd arranca, `docker run` falla setns; re-probado
  v20 — documentar, no reintentar sin cambio de entorno). STT/TTS
  reales: solo con sus claves por variables de entorno. Login Clerk
  real en la app de escritorio: solo con la app logueada en su PC
  (el login web no loguea la app).
- Estabilidad temporal de K03/K07/K08/K09 y de 3.5.4 más allá de
  la 21ª ventana (2026-12-06 21:19:53–21:20:08 UTC).
  `X-Clerk-Cell: cell_01` — vigilar si el valor se mantiene y si
  llega a K03. Gap mínimo sigue 17,539 s (v24a); reabrir la
  clasificación v19 solo si un gap cae < 17,5 s.
- B91 stream 200: el real no envía eventos en una ventana en
  reposo (en v37 se mantienen los eventos demo — revisar en v38).
  B198 billing/portal 409 para trial sin suscripción (observado 5×
  en mi-uso, cuerpo aún no verificado por mí — v38). Workflows PUT
  409 (1× en mi-uso — v38). Cuerpo de `billing/me` de Pro de pago
  sigue inferido (todo lo observado es TRIAL, subscription null).
- B48 con patch vacío/inválido devuelve el objeto actual 200
  (comportamiento no verificado, documentado).
- Deriva U01 preexistente: `inferido` en `endpoints.json`,
  `observado` en `endpoints-estado.json` (no introducida por v37,
  no tocada).

## 10. Incidencias

- **Parche v37, primera aplicación:** `SyntaxError` en `server.py`
  (línea 2105) por dos reemplazos de una sola línea que perdían el
  `\n` final + un `span` que se comía el comentario
  `# -- updater OTA`. Restaurados los 5 ficheros desde los backups
  `.v36` (md5 verificados), corregido el generador y reaplicado
  limpio. Lección v37 (generador) en §5.
- **Primera pasada de tests 116/118:** test_46 (SSE 401 0 B →
  37 B, corrección por la captura) y test_66 (B74 VALIDACION exige
  `captured_at` + `apps`). Corregidos en el generador; segunda
  pasada 118/118.
- **Harness v37:** al parar el clon de sondas (puerto 18099) con
  `kill $(ps aux | grep ...)` el `grep` casó con el propio shell
  y lo mató (SIGTERM); el servidor quedó vivo (pid 16653) y se
  paró después por PID exacto. Lección: parar servidores por el PID
  guardado, nunca por `ps | grep` con el patrón en la misma línea.
  (El `cp -a` de `packed/` con errores de ownership, no fatal, ya
  estaba documentado en el informe de sesión.)
- **El `.mitm` del directo aún no ha llegado** (comprobado
  21:42:52 UTC, antes de empaquetar). Material para v38.

## 11. Integridad de v1–v36 (re-verificada en v37)

Re-verificación 2026-12-06 21:46 UTC, con `zipfile.testzip()` en
memoria (sin extraer en /tmp) sobre los 37 ZIPs de
`~/workspace/your_files/` (v1–v37): **37/37 OK, 0 corruptos**.
md5 re-verificados coinciden con los entregados (v36
`27fdee0fa0d2…`, v35 `7f90589ba70c…`, v34 `84263bcce533…`, v33
`6e5854a6e6ab…`, v32 `72b36d86911c…`, v31 `c9af5dd67868…`, v30
`d3a71a8f1f4d…`, v24 `eac05a55b463…`, v17 `ba9e0d96b4d5…`).
Captura total intacta: `dexter-captura-total-20261206.zip`,
5.708.831 B, md5 `40be5a21ea2320a7385cd65d7e3f3154`, testzip OK.
Capturas Pro en disco: `captura-pro/dexter-captura-pro.mitm`
10.575.847 B md5 `daf342157f90e7a12e9ff7e4622a7249` (re-verificado
21:42:52 UTC, antes de empaquetar); `captura-pro/mi-uso-trafico.mitm`
13.886.835 B md5 `a51ee93f81fa4525b56a6c71f2f2bd17` (cerrada 22:24
CET). Captura del DIRECTO (`dexter-directo.mitm`): **aún no ha
llegado** (comprobado 21:42:52 UTC; solo los dos .mitm conocidos
en `captura-pro/`).

## 12. Empaquetado

`~/workspace/your_files/dexter-clon-backend-v37-20261206.zip`:
**2.779.891 B, md5 `d9c1dd0f85113aef0a281a81072f0f9d`, 281 archivos**
(259 en v36 + 22 nuevos: informe-v37, aplicar-parche-v37,
silencio-189-v37, k07-efimero-v37, captura-pro-implementacion-v37,
ENTRADA-v38, informe-sesion-v37, informe-feed-clerk-v37,
resultados-replay-v37.json, datos/captura-pro-bodies.json, 9
previews, 3 tools v37). `unzip -t` limpio (sin errores),
`zipfile.testzip()` OK en memoria. Contiene server.py v37
(md5 `63cfb238a8d29f490ca858a88c2b3e8c`, sha256 `c12c39fe…`,
2.384 líneas), tests/ (RESULTADOS.md, 118/118 PASS), informe-v37.md,
INDICE.md, MD5SUMS.txt. Generado por `tools/package-v37.py`
(desde `tools/gen-package-v37.py`).
