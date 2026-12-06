# Captura del DIRECTO — implementación en el clon v38

**RECONSTRUIDO, no el backend real.** Bloque 4 de v38 (directo):
los cuerpos reales de la captura del directo con OBS (cerrada y
analizada 2026-12-06 23:00 CET) pasan de `inferido` a `observado`
en el clon, y el router crece 305 → **306** con un endpoint nuevo.
La captura está en `captura-pro/dexter-directo.mitm` (14.592.912 B,
md5 `5e31803045f875eb0abe706846e1f71f`). **El .mitm en bruto
contiene sesiones en vivo: NUNCA compartir, nunca subir, análisis
solo local.** Los cuerpos servidos por el clon proceden de las
muestras redactadas (`captura-pro/muestras-directo.json` de la otra
vía + `captura-pro/muestras-directo-v38.json`, extraídas con
`captura-pro/extrae-directo-v38.py`).

## 1. Qué trajo la captura

- ~22:27–22:55 CET (1.765,9 s, ~29 min), **1.648 flujos HTTP, 0 sin
  respuesta, 0 websockets**: backend 1.567 + Clerk 79 + accounts 2.
  Métodos OPTIONS 743, GET 635, POST 270. **112 endpoints Dexter
  distintos (59 no-OPTIONS)**. Plataforma del directo: **Kick**
  (`kick_not_connected`, twitch desconectado).
- **Voz: 0 flujos directos a OpenAI/Inworld/xAI, 0 websockets** —
  el audio/WSS no pasa por el proxy WinINET y no es capturable por
  este método. Pero el lado backend de la voz SÍ quedó:
  `transcript-turn` 36×, `realtime/usage` 22×, `realtime-context`
  9×, `dexter-chat/lines` 3×, `client-secret` xAI 1×.

## 2. Endpoint NUEVO — B270 `POST /public/invite/{slug}/click`

2× 200, `{"ok": true}` (11 B), sin cuerpo de petición y **sin
`Authorization` ni `X-API-Key`** (endpoint público de verdad: el
clic en un enlace de invitación). La ruta NO lleva prefijo `/v1`
(`_local_path` gana la rama `/public/`). Router 305 → **306**.
Estado observado, implementación real_local, local true. El slug
observado es `DEXMEDIA` (el código de invitación público); el clon
acepta cualquier slug.

## 3. Qué se implementa en v38 (directo)

De inferido a observado + persistido a real_local (16 ids):

| ID | Endpoint | Evidencia | Respuesta del clon |
|---|---|---|---|
| B04 | GET `/v1/user/onboarding-progress` | 1× 200, 1.896 B | estados observados + respuestas neutralizadas (ver §5) |
| B104 | POST `/v1/dexter-chat/lines` | 3× 200 | `{"ok": true, "written": true}` |
| B110 | POST `/v1/realtime/usage` | 22× 200 | `{"ok": true}` (antes `{"ok": true, "registrado": true}`) |
| B112 | GET `/v1/stream-manager/prep` | 1× 200, 321 B | prep observado (`title`/`category` a null, ver §5) |
| B113 | POST `/v1/stream-manager/scan` | 1× 200 | `view` observada + `missing: []` |
| B114 | GET `/v1/stream-manager/state` | 6× 200, 1.973 B | `view` observada |
| B116 | POST `/v1/stream-manager/moment` | 1× 200 | `{"ok": true, "speak": true, "reason": null, "key": "go_live:<8 digitos>"}` |
| B117 | POST `/v1/stream-manager/moment/heard` | 1× 200 | `{"ok": true}` |
| B118 | POST `/v1/stream-manager/went-live` | 2× 200 | `{"ok": true}` |
| B119 | POST `/v1/stream-manager/setup-snapshot` | 2× 200 | `{"ok": true, "stored": true, "reason": null}` |
| B132 | GET `/v1/stream-panel/chat-stats` | 51× 200, 145 B | forma observada, `updated_at` = ahora |
| B133 | GET `/v1/stream-panel/stream-stats` | 1× 200, 169 B | forma observada, `updated_at` = ahora |
| B193 | POST `/v1/rewards/chat` | 4× 200 | objeto `chat` completo (`command_on` del request) |
| B57 | POST `/v1/stream-health/snapshot` | 68× 200 | eco del snapshot + diagnóstico (ver §4) |
| B70 | GET `/v1/orchestrator/realtime-context/dexter-context` | 2× 200, 429 B | texto verbatim (estado "nada conectado") |
| B73 | GET `/v1/orchestrator/realtime-context/stream-manager` | 7× 200, ~6,9 KB | `{"ok": true, "stream_manager": ""}` (ver §5) |

Solo cambio de implementación (ya observados): **B59**
`transcript-turn` → `{"ok": true}` (11 B; antes el eco
`reconstruido` de `_generico`) y **N05** `dexter-chat/thread` →
hilo vacío `{"ok": true, "thread": {"id": <placeholder>, "status":
"idle", "last_seq": 0}, "items": [], "run": null}` (el real
acumula los mensajes de javier; el clon sirve el hilo vacío de un
estado fresco).

B113/B114 comparten la misma `view`: clasificación
`kick_not_connected` (plataforma Kick, `twitchConnected: false`,
`platformConnected: false`, `streamPlatforms: []`, `software:
"obs_connected"`, `size: "unknown"`), `intro_open: true`, `intro`
`not_started` con 1 oferta, 6 preguntas (copia de Dexter; `guess`
a null), 1 play (`priority: 100`), `findings: []`, `plan` diario
("Connect Kick so titles, chat and thanks become possible on the
next stream."). `scanned_at` = ahora (formato `Z` en scan,
`+00:00` en state, como en las muestras).

## 4. B57 — `stream-health/snapshot` (68×, cadencia ~26 s)

Petición: `{snapshot: {captured_at, obs_connected, obs_streaming,
obs_recording, target_fps, actual_fps, target_bitrate_kbps,
actual_bitrate_kbps, output_bytes, output_skipped_frames,
output_total_frames, dropped_frames_percent, output_congestion,
bitrate_stability, current_resolution, encoder, overall_status,
issue_flags}}`. Ejemplo real: `obs_streaming: true, target_fps: 60,
actual_fps: 60, dropped_frames_percent: 0`, `overall_status:
"healthy"`, `current_resolution: "1920x1080"`, `encoder:
"obs_x264"`.

Respuesta: `{"ok": true, "stored": true, "snapshot": {...}}` con el
snapshot ecoado + diagnóstico derivado: `fps_ratio` =
actual/target, `fps_health: "good"` si ratio ≥ 0,9 (muestra 1,0),
`bitrate_health: "unknown"` (bitrates null en la muestra),
`dropped_frames_health: "good"` si 0, `overall_status: "unknown"`,
`likely_issue: "insufficient_data"`, `diagnosis_score: 0`,
`diagnosis_confidence: "low"`, `recommendation:
{action: "wait_for_more_data", summary: "I need a few more seconds
of live stream data before judging health."}`, `raw_snapshot` = eco
exacto de la petición, `created_at` = ahora, `id` uuid4,
`user_id` placeholder, `stream_id: null`. Los umbrales exactos del
diagnóstico real son NO VERIFICADOS (una sola muestra con valores
sanos); el clon replica la forma y los derivados observables.

## 5. Qué NO se copia (contenido personal de javier)

- **B04**: los `state.answers` reales llevan su nombre, plataforma
  (Kick), juego (valorant), origen (tiktok) y `name_saved: "Media"`
  → neutralizados (`name: ""`, `platforms: []`, `categories: []`,
  `found_via: ""`, `name_saved: ""`, `workflow_prep` al placeholder).
  Los estados de pasos y sus timestamps se mantienen como
  observados (misma clase que `onboarding_completed_at` de B01).
- **B112**: `title`/`category` reales (su título/categoría del
  directo) → `null`.
- **B73**: el `stream_manager` real es un contexto generado por el
  backend a partir de SUS datos (nombre, setup OBS, noticias de
  Valorant, hora de París, "mostly valorant") — no reproducible.
  El clon sirve `""` (forma preservada, contenido vacío) y lo
  documenta. **B70**, en cambio, es copia genérica de Dexter para el
  estado "nada conectado" y se sirve verbatim.
- **B113/B114**: `questions[].guess: "mostly valorant"` → `null`;
  los ids de preguntas/plays son UUIDs placeholder fijos.
- **N05**: los `items` reales son sus mensajes (voz/chat) → hilo
  vacío.
- **B116**: la `key` real (`go_live:29943210`) es efímera de su
  directo → el clon genera `go_live:<8 dígitos>` por llamada.
- **B57**: `user_id` → placeholder fijo; `id` generado por llamada.
- **B59/B104**: los `text` reales son su voz/chat → no se guardan;
  solo se devuelve el `ok`.

## 6. B90 — el ticket real tiene 22 caracteres, no 32 hex

5 muestras en total (3 en la captura Pro + 2 en el directo), todas
22 caracteres `[A-Za-z0-9_-]` (estilo nanoid), `expires_in: 60`,
respuesta 61 B. **El clon emitía 32 hex (`secrets.token_hex(16)`)
desde v7 por invención propia** — el sondeo nunca capturó un valor
de ticket real. Corregido en v38: el clon genera 22 caracteres del
alfabeto `[A-Za-z0-9_-]`. Tests actualizados (test_17, test_41,
test_66: 32 → 22).

## 7. B146 — dualidad por `Authorization` (como los 8 de v37)

El sondeo (sin sesión) veía 500 `INTERNAL_ERROR` (37 B) sistemático
4/4; el directo (con sesión Clerk, id real) devuelve 200
`{"ok": true}` (11 B). El clon aplica la puerta por presencia de
`Authorization`: sin ella → 500 preservado; con ella → 200
`{"ok": true}`. B147/B148/B149 siguen en 500 (sin evidencia nueva).
Hipótesis alternativa NO VERIFICADA: el discriminador podría ser
que el id de notificación exista (el sondeo usaba un id fabricado);
se documenta y no se implementa.

## 8. B91 stream 200 — el real tampoco envía eventos en la ventana

El único 200 SSE del directo (ticket fresco) midió **0 bytes**:
el stream real no envía eventos en una ventana en reposo, tampoco
en directo. La decisión de v37 se mantiene y queda CONFIRMADA por
evidencia: el clon conserva los eventos demo (`connected` /
`heartbeat` / `ejemplo` / `fin`) para que el SSE sea comprobable
(test_17); es una divergencia conocida y documentada, no un error.
El 401 sigue con el cuerpo real `INVALID_TICKET` (37 B).

## 9. Confirmaciones sin cambio de cuerpo

- **B196** (25×): idéntico al cuerpo trial de la captura Pro salvo
  `chat.used` 0 → 6 (uso acumulado, dinámico) — el clon sigue
  sirviendo `used: 0` (valor de trial fresco). `voice.allowed:
  true` ya estaba en el cuerpo de v37.
- **B244** templates byte-idéntico por 3ª vez (sha256 `0780982e…`).
- **B109** client-secret xAI 1×, misma forma (provider `xai`).
- **B01** `/v1/me` 108×, misma forma. **B90** `expires_in: 60`.
- **B75/B76** (`obs-status`/`obs-summary`): 21×/32× 200 con las
  mismas formas de v37 (`{"ok": true, "changed": false}` /
  `{"ok": true, "scene_changed": false}`).

## 10. Cierres negativos (3 capturas, 0 llamadas)

**AutoBlur B265–B269, screen-watch B178, ui-updates B77, C07,
access/status B89: 0 en las 3 capturas, también con OBS en
directo.** El directo NO desbloqueó AutoBlur: la vía ya no es
"falta directo", es cuenta/backend (trial sin créditos comprables,
vista del backend nula). Próxima prueba posible: Pro de pago +
horas de blur compradas (B269), decisión y gasto de javier.
`device_id`/`install_id` **sigue sin verificar** (0 cuerpos con
`device_id` en las 3 capturas). La `screen_watch_*` aparece solo
como dimensión en `realtime/usage`, nunca como llamada.
