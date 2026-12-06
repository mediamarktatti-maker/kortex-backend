# Captura Pro autenticada — implementacion en el clon v37

**RECONSTRUIDO, no el backend real.** Bloque 4 de v37: los cuerpos
autenticados reales de la primera captura mitmproxy (cerrada y
analizada 2026-12-06 22:14 CET por la otra via) pasan del
`inferido` al `observado` en el clon. La captura esta en
`captura-pro/dexter-captura-pro.mitm` (10.575.847 B, md5
`daf342157f90e7a12e9ff7e4622a7249`). **El .mitm en bruto contiene
sesiones en vivo (tokens efimeros, JWT de Clerk): NUNCA compartir,
nunca subir, analisis solo local.** Los cuerpos servidos por el clon
proceden de las muestras redactadas (`flows-inventario.json`,
`flows-fase2.json`, `muestras-cola.json`) y estan en
`datos/captura-pro-bodies.json` + `datos/captura-pro/previews/*.html`
(los 9 HTML de B246).

## 1. Que trajo la captura

- ~21:32–22:08 CET (2.156 s), **1.196 flujos HTTP, 0 sin
  respuesta, 0 websockets**: backend 1.097 + Clerk 99. Metodos GET
  510, POST 160, OPTIONS 526 (44% preflights). Status 200 x676,
  204 x517, **401 x3** (solo `GET /v1/events`). Sin trafico a
  widgets/openai/inworld/x.ai (no hubo voz en esa sesion).
- **102 endpoints distintos (52 no-OPTIONS); 0 genuinamente nuevos**
  — todos los no-OPTIONS casan con el router 305; los 48 "sin
  coincidencia" de la primera pasada eran solo preflights OPTIONS
  (el clon ya responde 204 generico).
- Trial: status `trial`, plan `pro`, 2026-12-06 → 09, subscription
  null, `free_plan` true, `can_buy_credits` false. **Es un TRIAL Pro
  (termina el 9 dic, sin tarjeta, no se cobrara nada)** — no un Pro
  de pago. Todo lo observado es TRIAL; el cuerpo de `billing/me`
  de Pro de pago sigue inferido.

## 2. Dualidad de autenticacion (evidencia, no suposicion)

Los 7 endpoints `S200_NO_AUTH` tienen DOS comportamientos
observados: sin sesion Clerk -> 200 `{"ok":false,"error":"Not
authenticated"}` (40 B, captura-total/sondeo); con sesion Clerk ->
datos reales (captura Pro). Verificado en el .mitm: **todas** las
peticiones Pro a `/v1/integrations`, `/v1/me`, `/v1/billing/me`,
`/v1/moderation/config`, `/v1/timers/all`, `/v1/commands` y
`/v1/integrations/settings` llevan AMBOS `Authorization` y
`X-API-Key` (16/1/40/10/40/18/20 llamadas).

**Decision v37: puerta por presencia del header `Authorization`.**
Conjunto con puerta: **B01, B07, B08, B37, B142, B152, B217, B221**.
Sin `Authorization` -> comportamiento actual preservado (B01:
`{"ok":false,"user":null}` 24 B; resto: 40 B "Not authenticated") —
test_09 y test_29 siguen pasando. Con `Authorization: Bearer ...`
-> cuerpo real observado (en modo dev el JWT no se verifica; en
STRICT_AUTH si — documentado). Los demas endpoints sirven el cuerpo
real siempre. B196 sirve el cuerpo trial siempre (no hay forma sin
autenticar observada que preservar).

## 3. Que se implementa en v37 (~30 endpoints)

Con cuerpo real: B01 (con puerta), B07, B08, B37, B142, B152, B217,
B221 (con puerta), B135, B139, B214, B47, B48 (PATCH con estado
persistido), B85, B82, B76, B75, B175, B174, B190, B125, B49, B226,
B74, B122, B126, B253, B254, B172, B33, B34, B162, B164, B169, B231,
B20, B246 (9 previews HTML reales), B196 (cuerpo trial en
`_billing`), B90 (+`expires_in: 60`), B91 (401 con cuerpo real),
B109 (forma real + `session`/`provider`; sin proposito -> xAI),
N06 (`too_new`).

- **B244**: ya era byte-identico; se marca observado-autenticado,
  sin cambio de cuerpo.
- **B91 stream 200**: se mantiene el stream demo
  (connected/heartbeat/ejemplo/fin). La captura muestra 0 bytes en
  la ventana (no hubo eventos), pero cambiar a stream vacio romperia
  el proposito del test SSE; se documenta el gap para v38. **El 401
  cambia al cuerpo real** `{"ok":false,"error":"INVALID_TICKET"}`
  (37 B, verificado en el .mitm).
- **B109**: sin proposito (o xai/read_aloud/grok) -> `_b109_xai`;
  se anade `session` (generado por llamada) + `provider: "xai"` al
  200 y al mock; sigue 501 sin XAI_API_KEY. La clave real es
  `client_secret` (verificado en el .mitm: claves
  `['ok','client_secret','value','expires_at','session','provider']`,
  provider `xai`, expires_at int). La forma del valor real es
  `xai-realtime-client-secret-max-<random>` (solo el prefijo, nunca
  un valor real).
- **B47 clave real**: `user_id` (verificado en el .mitm: las
  features llevan `user_id` primero). Los `user_<redacted>` /
  `client_<redacted>` de los JSON redactados son artefactos del
  redactor; el INFORME §6.1/§6.3 muestra las claves reales
  (`moderai_user_id`, `twitch_user_id`, `kick_user_id`,
  `client_secret`).
- **B48 logica de status**: enabled=false -> status "off";
  enabled=true + twitch desconectado -> status "unavailable" (como
  se observo en mi-uso). Persistencia por feature en el store de
  recursos (kind `chat_assist_feature`); B47 aplica los overrides
  sobre la plantilla; B48 sube revision, pone updated_at a ahora y
  devuelve el objeto completo. Patch vacio/invalido -> devuelve el
  objeto actual 200 (comportamiento no verificado, documentado).
- **B162/B164**: B162 devuelve la lista con el workflow de
  onboarding (UUID placeholder fijo). B164 lo devuelve cuando el id
  es el placeholder, si no 404 `recurso_no_encontrado` (como
  `_generico` hace hoy).
- **B246**: sirve los ficheros de preview extraidos como bytes JSON
  cuando el id de plantilla existe; id desconocido -> 404
  `recurso_no_encontrado`.
- **Correccion B246 (verificada por mi en el .mitm)**: el INFORME
  decia "gta-scene-starting 48.903 B" — **el .mitm dice 16.301 B**
  (x3 flujos identicos). Las 9 respuestas reales de preview son de
  13.388 a 20.742 B. El cuerpo real es JSON
  `{"ok":true,"srcdoc":"<!doctype html>...","width":...,"height":...}`.

## 4. Que NO se copia (contenido personal de javier)

- B174 `summary`: el resumen real es texto de SU sesion
  (YouTube/email) -> el clon sirve `{"ok":true,"summary":""}`.
- B172 `notes: "Call me Media."` -> `notes: ""`
  (`updated_at` dinamico).
- B190 `earning.email` -> null (el codigo DEXMEDIA + el enlace +
  el copy de marketing son publicos por diseno segun el INFORME /
  ENTRADA-v26, se mantienen verbatim).
- B162 workflow: el UUID real NO se copia — UUID placeholder fijo
  nuevo; el nombre es "prep my stream" (del trigger_phrase,
  workflow de onboarding por defecto).
- B01 `moderai_user_id` -> UUID placeholder fijo;
  `onboarding_completed_at` se mantiene como observado
  (`2026-12-06T18:58:55.409+00:00`, evidencia, no secreto).
- B47 session_id/user_id -> UUIDs placeholder fijos. B109 session
  -> generado por llamada; secret/value -> falsos con la forma
  real del prefijo.

## 5. Campos dinamicos (segun ENTRADA-v26 §1.2)

- B196: periodo/ventana trial = ahora -> ahora+3d, usage 0/0,
  chat.used 0, resets_at = proximo lunes 00:00 UTC.
- B214 server_now/state_at = ahora; B125 generated_at = ahora;
  B74 captured_at = ahora, app_count 262 (valor del snapshot
  observado, documentado).
- B33 chart from = hoy-6d, to = hoy, points [].
- B47/B48 updated_at = ahora al parchear.

## 6. Que sigue sin implementar (evidencia 0 en la captura)

- **B265–B269 (AutoBlur)**: 0 llamadas en la captura Pro. Siguen
  `sin_implementar`. La sesion no tuvo directo ni blur.
- **C07** `GET /v1/commerce/products`: 0 llamadas. Sigue
  `externo_501`.
- **B178** (7 sub-paths `/screen-watch/*`): 0 llamadas. Sigue
  sin evidencia real.
- `access/status`: 0 llamadas (la app ya estaba desbloqueada antes
  de la captura) -> **device_id/install_id sigue sin verificar**
  por la captura. `ui-updates`: 0 llamadas. `screen-watch`: 0.
- **Segunda captura (mi-uso, cerrada 22:24 CET, 1.132 flujos,
  ~336 s)**: material para v38, NO entra en v37 (llego despues de
  cerrar el alcance). Hallazgos que se llevan a v38: 2 endpoints
  "nuevos" segun la otra via — **corregido por mi: PATCH
  `/v1/chat-assist/reading` NO es nuevo** (casa con B48 PATCH
  `/v1/chat-assist/{id}` con id="reading"; la muestra da la
  peticion/respuesta exactas y se implementa B48 en v37) — y Clerk
  POST `/v1/client/sessions/{id}/tokens` (11x) + `/touch` (9x)
  (Clerk, no backend). **409s: billing/portal 5x (trial sin
  suscripcion), workflows PUT 1x 409 + 1x 200** (cuerpo aun no
  verificado por mi — v38). Siguen en 0: AutoBlur, C07,
  ui-updates, screen-watch, access/status. Uso real: integrations
  269 flujos, moderation/config, timers, automations, 10 looks
  anadidos. **Captura del DIRECTO lanzada 22:24 CET
  (`dexter-directo.mitm`, filtro Dexter)** — javier entra en
  directo 22:22 CET; es lo que desbloquea AutoBlur / screen-watch /
  voz en vivo. **Para v38, no v37.**

## 7. Cambios de spec en v37

- `endpoints.json`: estado inferido -> observado en **27 ids**: los
  24 persistido-inferido (B135, B139, B214, B47, B48, B85, B82, B76,
  B190, B125, B49, B226, B122, B126, B253, B254, B172, B33, B34,
  B162, B169, B231, B20, B246) + B196, B90, B109.
- `endpoints-estado.json`: implementacion persistido -> real_local
  en **30 ids** (los 24 + B75, B175, B174, B74, B164, N06); estado
  inferido -> observado en los 27. Resumen: persistido 209 -> **179**,
  real_local 71 -> **101**, inferido 185 -> **158**, observado 120 ->
  **147**; 501_sin_clave 2, no_http 4, externo_501 14,
  sin_implementar 5 sin cambios. B109 sigue `501_sin_clave`.
