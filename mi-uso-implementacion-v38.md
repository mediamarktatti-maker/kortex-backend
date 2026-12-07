# Segunda captura (mi-uso) — implementación en el clon v38

**RECONSTRUIDO, no el backend real.** Bloque 4 de v38 (mi-uso):
los cuerpos reales de la segunda captura mitmproxy (uso propio de
javier, cerrada y analizada 2026-12-06 22:24 CET) pasan de
`inferido` a `observado` en el clon. La captura está en
`captura-pro/mi-uso-trafico.mitm` (13.886.835 B, md5
`a51ee93f81fa4525b56a6c71f2f2bd17`). **El .mitm en bruto contiene
sesiones en vivo y navegación sin filtro: NUNCA compartir, nunca
subir, análisis solo local.** Los cuerpos servidos por el clon
proceden de las muestras redactadas
(`captura-pro/muestras-mi-uso-v38.json`, extraídas con
`captura-pro/extrae-mi-uso-v38.py`).

## 1. Qué trajo la captura (recordatorio)

- ~22:14–22:20 CET (~336 s), **1.132 flujos HTTP, 0 websockets**:
  backend 1.003 + muse.ai 46 + Brave updater 25 + Clerk 22.
  Métodos GET 646, POST 138, OPTIONS 329, PATCH 17, PUT 2. Status
  200×670, 204×327, **409×6**. Sin tráfico a widgets/OpenAI/Inworld/
  xAI (no hubo voz en esa sesión).
- Trial Pro (status `trial`, plan `pro`, 2026-12-06 → 09,
  subscription null, `free_plan` true, `can_buy_credits` false).

## 2. B198 — `POST /v1/billing/portal` → 409 `NO_BILLING_ACCOUNT`

5× idéntico, 41 B: `{"ok": false, "error": "NO_BILLING_ACCOUNT"}`.
Petición `{}` (2 B). Es el trial sin suscripción que gestionar: no
hay cuenta de facturación (Stripe) que abrir. El clon sirve el 409
siempre (nunca tiene cuenta de facturación real; un Pro de pago con
portal Stripe devolvería una URL, no implementado — sin Stripe).
Estado inferido → observado; implementación real_local (antes el
mock 200 con `portal_url: null`).

## 3. B165 — `PUT /v1/workflows/{id}` (ya en el router, persistido → real_local)

Dos muestras sobre el workflow de onboarding ("prep my stream",
`trigger_phrase` idéntico):

- **200** (1×, 1.036 B): `{"ok": true, "workflow": {...}}` con la
  revisión subida 1 → 2. Petición: objeto completo del workflow +
  `expected_revision: 1`. Respuesta: mismos campos de la petición
  (`name`, `description`, `enabled`, `steps`, `cooldown_seconds`,
  `privileged_actions_acknowledged`, `trigger_type`,
  `trigger_phrase`) + campos de servidor (`trigger_phrase_normalized`
  = frase en minúsculas, `schema_version: 1`, `revision: 2`,
  `risk_level: "medium"`, `created_at` preservado,
  `updated_at` = ahora en `+00:00`, `trigger_event: null`,
  `trigger_event_config: {}`, `trigger_last_fired_at: null`,
  `execution_device_id: null`).
- **409** (1×, 40 B): `{"ok": false, "error": "REVISION_CONFLICT"}`.
  Petición con `expected_revision: 1` cuando la revisión actual ya
  era 2 (el PUT anterior la había subido). **El backend comprueba la
  revisión optimista**: `expected_revision` distinto de la actual →
  409, sin aplicar el cambio.

Implementación: el PUT opera sobre el workflow del store (el de
B162/B164, id placeholder `51054761…`); id distinto → 404
`recurso_no_encontrado` (como B164); `expected_revision` presente
y distinto de la actual → 409 `REVISION_CONFLICT` (40 B); si no,
aplica los campos, sube `revision` +1, pone `updated_at` a ahora y
devuelve `{"ok": true, "workflow": {...}}`. B162/B164 reflejan el
override persistido (como B47 hace con las features). Sin
`expected_revision` en la petición → se aplica sin comprobar
(comportamiento no verificado, documentado).

## 4. B48 — corrección con las 2 muestras de `PATCH /v1/chat-assist/reading`

La v37 devolvía solo el objeto de la feature parcheada; **el real
devuelve el objeto COMPLETO de B47** (`{ok, available, personality,
session_id, features: [reading, replies]}`), 1.436/1.430 B. Las dos
muestras fijan además la semántica exacta:

- Muestra 1: `expected_revision: 0`, patch `{enabled: true,
  paused: false}` → reading `revision` 0 → **1** y `generation` 0
  → **1**, `status` `"unavailable"` (twitch desconectado),
  `config`/`effective` con el patch aplicado; replies intacto
  (`revision` 0, `generation` 1, `status` `"off"`).
- Muestra 2: `expected_revision: 1`, patch `{enabled: false}` →
  reading `revision` 1 → **2** y `generation` 1 → **2**, `status`
  `"off"`.

**`revision` y `generation` suben juntas en cada PATCH.** La v37 no
tocaba `generation` ni `effective`: corregido en v38 (se persiste
`generation`, B47 la aplica, `effective` = `config` tras el patch,
y B48 devuelve el objeto completo). El `updated_at` real usa
`+00:00` con microsegundos (`2026-12-06T21:17:00.574971+00:00`); el
clon emite ahora el mismo formato (antes `Z`).

**Sigue NO VERIFICADO:** `expected_revision` distinto de la actual
en B48 (¿409 `REVISION_CONFLICT` como en B165?). Las dos muestras
llevan la revisión correcta; el clon sigue ignorando el campo
(como en v37) y aplica el patch. No se inventa el 409 para B48.

## 5. Clerk (documentar, no en el router)

- `POST /v1/client/sessions/{id}/tokens` (11× 200) y `/touch`
  (9× 200): mantenimiento de sesión Clerk, dos sesiones distintas.
  Solo conteos y status; ningún cuerpo se guarda (contienen tokens).

## 6. Qué NO se copia (contenido personal de javier)

- B165: el `name` del workflow en la petición/respuesta es "prep
  my stream" (el de onboarding, público por diseño); los UUID de
  `steps[].id` son los del template (`onboarding-steam-1`,
  `onboarding-music-2`). Sin contenido personal.
- B48: `session_id`/`user_id` → UUIDs placeholder fijos (como en
  v37); `request_id` no se devuelve.
