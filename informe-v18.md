# Informe v18 — clon Dexter backend

**RECONSTRUIDO, no el backend real.** v18 del clon (trabajo en
`~/workspace/dexter-clon/`). Base: v17 (98/98 tests; `server.py`
md5 `621bbd05…`). **Tests 98/98 PASS** (46 servidor + 28 realtime
+ 24 STRICT_AUTH; sin tests nuevos). `server.py` md5
**`1ec336afb1fa57fce1d49a42db656ee0`** (sha256 `0b193a9c…`);
`VERSION` = `dexter-clon-backend-v18`. Replay clon vs sondeo:
strict **272 EXACTO / 3 CLASE / 3 DIVERGENTE / 18 NO_COMPARABLE**,
dev 114/3/161/18 — el único cambio vs v11–v17 es U01a (véase §4:
referencia del sondeo desactualizada, no regresión).

## Resumen

- **Bloque 1 — sesión del cliente packed contra el clon v17 con
  la puerta de clave (dos pasadas): VERIFICADO, sin regresión,
  sin parche.** Informe completo en
  `cliente-local/sesion-v18/informe-sesion-v18.md` (380 líneas).
- **Bloque 2 — auditoría de endpoints sin sondeo (R01, R02, T02,
  U01, U02, U04, U05): COMPLETADO.** Informe del trabajador en
  `sin-sondeo-v18.md` (403 líneas) + evidencia en `sin-sondeo-v18/`
  (40 ficheros). **Hallazgo mayor: Dexter 3.5.4 publicado hoy**
  (feed R2, 12:29 UTC) — el clon servía 3.5.3 y divergía.
  **Parche P-U01 aplicado** (feed a 3.5.4). **T02 sondado**
  (401 byte-idéntico a T01) y **parche P-T02 aplicado** (intake
  Sentry responde `200 {}` como el real). R01/R02: handshake WS
  no observable sin clave (documentado con controles GET). U04
  cubierto sin cambios. U05 sin URL concreta (correcto, sin
  parche). C02/C04 siguen bloqueados (aprobación expirada, no
  reintentados).

## 1. Bloque 1 — sesión packed vs clon v17 (dos pasadas)

Trabajador: sesión del cliente real 3.5.3 (copia local parcheada)
contra el clon v17, 180 s por pasada, feed `.../prod`, sin login,
sin Clerk. Pasada (a) SIN `DEXTER_CLON_API_KEY` (solo presencia
de clave) y pasada (b) CON la clave real (solo en memoria y en el
entorno del proceso, extraída de `main.js` con el mismo método que
`get_api_key()`; valor nunca impreso ni escrito).

- Manifiesto OTA ×2 en ambas pasadas, `main_mismatch`
  byte-idéntico al real (`prod-20261121T053940Z-ef84e45`).
- 1 `POST /v1/access/status` → 200, 48 B exactos; silencio
  190,2 s (a) / 190,9 s (b).
- 1 `POST /v1/desktop/ui-updates` → 200 con el body real
  completo, persistido en BD.
- Gaps 18,381 s (a) / 18,202 s (b). El gap (b) está 68 ms por
  debajo del mínimo previo de la serie (18,27 s): timing de foco
  del cliente bajo Xvfb (foco−`INe` = 1,798 s vs máx. previo
  1,73 s); orden, contenido, estados y cuerpos idénticos —
  documentado en el informe §3.6 como no-desviación del clon,
  sin parche.
- `electron.log` 113 líneas y `proxy.ndjson` 7 eventos en ambas
  pasadas, multiset idéntico a V4/V12/V15 (diff ordenado 0
  líneas); log del clon 5 líneas / 5 peticiones en cada ventana
  (1 por petición); 0 `GET /latest.yml`, 0 `GET /health`;
  **0 401 `MISSING_API_KEY`/`INVALID_API_KEY` en ninguna sesión**.
- Pre-sesión (b): 12/12 byte-idéntico a la verificación v17 del
  coordinador (shas `d0161c4b` MISSING, `cdf0999b` INVALID,
  `91d4e3c2` 404 NestJS 72 B, `eb034864` /v1/me 200/24 B).
  Pre-sesión (a): puerta 401/38 B sin clave, 404 NestJS con clave
  `test` de presencia, chunked 200/48 B en ambas.
- Cosmético cerrado en v18: `NOMBRE` renombrado a
  `V18-passthrough` / `V18b-passthrough`.
- Verificado por el coordinador: `server.py` md5 `621bbd05…`
  intacto; ambos `electron.log` 113 líneas; ambos `proxy.ndjson`
  7 eventos; `main_mismatch` 1× en cada log; ambas BD 1
  `sesion_acceso` + 1 `evento_telemetria`; 0
  `MISSING_API_KEY`/`INVALID_API_KEY` en los logs del clon;
  puertos 18083–86 libres; ningún fichero de `sesion-v18/`
  contiene el valor real de la clave (escaneado con la clave solo
  en memoria: 0 ficheros).

**Parche: ninguno.**

## 2. Bloque 2 — auditoría sin sondeo (R01/R02/T02/U01/U02/U04/U05)

### 2.1 T02 — telemetría Sentry (main): SONDADO, idéntico a T01

- Sonda (método exacto del sondeo para T01: envelope vacío `{}`,
  sin DSN): POST al ingest Sentry →
  **401, 99 B, sha256
  `e4ac73bd4ec52def42cbf3b6bf6b36fe61436c9e99fa698325cc12f80058c66b`**
  — **byte-idéntico al T01 del sondeo** (401/99 B, mismo sha).
  El 401 rechaza antes de ingerir: no se creó ningún evento en
  el Sentry de Dexter.
- **Verificado por el coordinador**: el sha coincide con el
  `resultados.json` del sondeo (T01: 401, 99 B, sha `e4ac73bd…`).
- Respuesta real a un envelope válido (tráfico v3, no sonda):
  POST al mismo endpoint, SDK `sentry.javascript.electron
  7.19.0` (proceso main = T02), **200, 2 B, cuerpo `{}`**, sha
  `44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a`
  (`respuestas/0049-resp.bin`). **Verificado por el coordinador**:
  el fichero mide 2 B, contenido `{}`, sha exacto. **Corrección
  al informe del trabajador**: el flujo Sentry es el **idx 50**
  de `flows.json` (no el 49; el 49 es una descarga de diccionario
  de Chrome) — el fichero de respuesta se llama `0049-resp.bin`
  por su numeración propia; la evidencia (200, 2 B, `{}`) es la
  misma y queda confirmada también en `flows-login.json` idx 43
  (200, 2 B).
- **Parche P-T02 APLICADO** (propuesto por el trabajador,
  aplicado por el coordinador): la rama T01/T02 de `_especial`
  (`server.py`, intake local) sigue almacenando el envelope en
  `eventos_telemetria`, pero responde `200` con cuerpo `{}` (vía
  `_send_json(200, {})`) en vez de
  `{"ok":true,"almacenado":true,"bytes":N}`. El cliente ignora la
  respuesta (fire-and-forget); la observabilidad local se
  conserva en la BD, no en el cable. `test_20` actualizado:
  afirma `raw == b"{}"` y que la fila `sentry` quedó en
  `eventos_telemetria`; la segunda parte (T03 `/v1/event` →
  `almacenado`) sin cambios.

### 2.2 R01/R02 — realtime WS: handshake NO OBSERVABLE sin clave

- R01 OpenAI STT (`wss://api.openai.com/v1/realtime?intent=transcription`):
  handshake sin `Authorization` **sin respuesta del origen en
  20 s ni en 30 s** (curl 28, status 000, 0 B, ×2 intentos). El
  propio cliente nunca intenta el handshake sin clave
  (`main.js:31546-31548`: sin `OPENAI_API_KEY`, `stt:start`
  devuelve `{ok:false, error:'Missing OPENAI_API_KEY'}` sin
  conectar). Control GET a la misma URL: **405, 153 B**
  (`Invalid method for URL (GET /v1/realtime)`), `Server:
  cloudflare` — endpoint vivo, ruta existe, solo el upgrade WS
  queda sin respuesta observable desde esta VM (hipótesis no
  verificada: el proxy de salida no completa el `Upgrade`, o el
  edge retiene upgrades sin auth).
- R02 xAI realtime (`wss://api.x.ai/v1/realtime?model=grok-voice-latest`):
  handshake sin subprotocolo **sin respuesta del origen en 20 s
  ni en 30 s** (curl 28, 0 B, ×2 intentos). Control GET:
  **401, 142 B** (`No credentials presented.
  [WKE=unauthenticated:no-credentials]`), `Server: cloudflare`.
- **Verificado por el coordinador**: los 4 `.curl-headers` de
  handshake contienen solo el `200 Connection Established` del
  proxy CONNECT (39 B cada uno, sin respuesta del origen); los
  cuerpos GET (153 B / 142 B) y sus metas están en
  `sin-sondeo-v18/`. Los `.curl-meta` dejan `status: 0` con nota.
- NO VERIFICADO: `101 Switching Protocols`, `session.created` /
  `session.updated`, deltas de audio/transcripción,
  `function_call_arguments.done`, refresco de sesión. Exigen las
  claves de javier (bloque 5 de ENTRADA-v18).
- **Parche: ninguno.** El puente `realtime/` ya cubre el turno
  con mocks/claves por entorno; sin claves no hay sesión que
  auditar en local.

### 2.3 U01/U02 — feed R2: Dexter 3.5.4 publicado hoy

**Hallazgo principal del bloque.** El feed cambió entre la
verificación v13 (2026-12-06 12:21 UTC, 3.5.3) y las sondas del
trabajador (13:26 UTC): **Dexter 3.5.4 publicado hoy**.

- `latest.yml`: 200, 357 B, sha
  `dcee31112cd941c59d8ac5d042944844e4c992fa72fac1f93ceebccd268806fc`,
  `version: 3.5.4`, `Dexter-Windows-3.5.4-Setup.exe`,
  size 115048880, `releaseDate: '2026-12-06T12:29:13.513Z'`,
  ETag `"be883356f5ee2e1ef7b71c34f1224794"`, Last-Modified
  `Sun, 06 Dec 2026 12:30:23 GMT`.
- `latest-mac.yml`: 200, 864 B, sha
  `a7fb4f235dda99ae7771d4303e4a5292ad1f4d8757cf2b3214de473dddb74fe0`,
  `version: 3.5.4`, 4 artefactos, `releaseDate:
  '2026-12-06T12:28:07.544Z'`, ETag
  `"19b650639418ebac429c23d5e0393bf9"`, Last-Modified
  `Sun, 06 Dec 2026 12:30:24 GMT`.
- Instalador Windows 3.5.4: HEAD 200, `Content-Length:
  115048880`, ETag `"47d05d177b6f2041a5e370ee07a53707-14"`,
  Last-Modified `Sun, 06 Dec 2026 12:30:04 GMT`. **No
  descargado** (solo existencia).
- `latest-linux.yml`: sigue 404, 27.150 B, sha `62c1c0b2…`
  (= página 404 R2).
- Manifiesto OTA: 200, 65.621 B, sha `8015aa08…` — **byte-idéntico**
  a `datos/manifest-envelope.json` (3.3.7). La 3.5.4 no trae
  manifiesto nuevo.
- **Verificado por el coordinador con re-fetch independiente**
  (`feed-r2-v18.md`, 13:54:44–13:54:46 UTC): los 4 cuerpos
  byte-idénticos a los del trabajador (`cmp`, 0 diferencias);
  shas, ETags y Last-Modified coinciden. El feed es estable
  entre las 13:26 y las 13:54 UTC.
- **Parche P-U01 APLICADO** (propuesto por el trabajador,
  aplicado por el coordinador): `datos/latest.yml.real` y
  `datos/latest-mac.yml.real` sustituidos por los cuerpos reales
  3.5.4 (copiados de los fetches del coordinador, no re-escritos
  a mano); `server.py` actualizado (shas, ETags, Last-Modified
  nuevos + asserts; comentarios 3.5.3 → 3.5.4 en las 3 ubicaciones
  de código); `test_41` y el test de `latest.yml` (~línea 417)
  actualizados a 3.5.4 (shas, ETags, Last-Modified, nombres de
  instalador). `datos/manifest-envelope.json` NO se toca. Los
  `app_version: 3.5.3` de otros tests son cuerpos de petición de
  ejemplo, no del feed: no se tocan.

### 2.4 U04 — ficheros OTA: CUBIERTO, sin cambios

- Manifiesto 200, 65.621 B, sha `8015aa08…` (= datos del clon).
- Clon local: `/prod/renderer/manifest.json` → 200, 65.621 B;
  `/updater/ota-manifest.json` → 200, 61.538 B;
  `/updater/files/ddf48b05…` (primer fichero, 955 B) → 200, sha
  = manifiesto; `/updater/files/000…0` → 404.
- **Parche: ninguno.** NO VERIFICADO: descarga `SNe` de los 364
  archivos y eventos `downloaded`/`applied`/`started` (imposible
  sin la clave privada Ed25519 de Dexter).

### 2.5 U05 — Keygen: SIN URL CONCRETA, sin ruta local (correcto)

- `{account}`/`{product}` son placeholders; el contrato dice que
  no hay evidencia de uso (el feed real es el provider generic).
  Clon verificado: `GET /v1/accounts/test/artifacts?product=dexter`
  → 404 NestJS con clave, 401 `MISSING_API_KEY` sin clave.
- **Parche: ninguno.**

### 2.6 C02/C04 — BLOQUEADOS (no reintentados)

POST Clerk (`POST /v1/client/sync`, `POST /v1/verify`,
`POST /v1/tickets/accept`): la aprobación requerida expiró en
v17 antes de llegar al servidor; no hay ventana con aprobación
vigente en este bloque. **No se reintentaron.** Solo se registra
el bloqueo.

## 3. Tests

**98/98 PASS** (`python3 tests/run_tests.py`, 46 servidor + 28
realtime + 24 STRICT_AUTH). Primera ejecución tras los parches:
97/98 — `test_20` fallaba por error del coordinador al
reescribirlo (`ValueError: not enough values to unpack`: `req()`
devuelve 3 valores, no 4); corregido el desempaquetado y la
segunda ejecución dio 98/98. Sin tests nuevos: `test_20` y
`test_41` actualizados a los cuerpos reales 3.5.4 / `{}`.

## 4. Replay clon vs sondeo (post-parche)

Re-ejecutado por el coordinador (`replay-v11/replay.py`, 2
pasadas dev+strict, sin peticiones al backend real):

| Modo | EXACTO | CLASE | DIVERGENTE | NO_COMPARABLE |
|---|---|---|---|---|
| dev | 114 | 3 | 161 | 18 |
| strict | **272** | 3 | **3** | 18 |

vs v11–v17: strict 273/3/2/18, dev 115/3/160/18. **El único
cambio es U01a (EXACTO → DIVERGENTE en ambos modos). No es una
regresión**: el replay compara el clon contra el cuerpo real
registrado en el sondeo del 5 de diciembre (3.5.3, sha
`b02433fc…`); el clon ahora sirve el cuerpo real **actual**
(3.5.4, sha `dcee3111…`, 200, 357 B), verificado en vivo hoy a
las 13:54 UTC. La referencia del replay es la desactualizada, no
el clon. T01 y T04 siguen siendo los únicos DIVERGENTE
deliberados (T01: intake Sentry local 200 vs 401 del sondeo sin
DSN — el replay reproduce la sonda sin DSN; T04: traza
Cloudflare en vivo). No se tocó `resultados.json` del sondeo
(es historia) ni el script del replay (no se inventa una
comparación); la divergencia queda documentada aquí.
`resultados-replay.json` actualizado; copia v17 preservada en
`resultados-replay-v17.json`, copia v18 en
`resultados-replay-v18.json`. `server.py` sha256 del replay:
`0b193a9c…` (= el entregado).

## 5. Cambios en v18 (ficheros)

- `server.py` (md5 `1ec336af…`, sha256 `0b193a9c…`): constantes
  del feed a 3.5.4 (shas/ETags/Last-Modified + asserts +
  comentarios); rama T01/T02 responde `200 {}` (antes
  `{"ok":true,"almacenado":true,"bytes":N}`); `VERSION` v18.
- `datos/latest.yml.real` (357 B, sha `dcee3111…`) y
  `datos/latest-mac.yml.real` (864 B, sha `a7fb4f23…`): cuerpos
  reales 3.5.4 del feed R2.
- `tests/test_server.py`: `test_20` (intake `{}` + fila en BD),
  `test_41` y test `latest.yml` a 3.5.4.
- `README.md`: párrafo v18.
- Nuevos informes: `informe-v18.md` (este), `sin-sondeo-v18.md`
  + evidencia `sin-sondeo-v18/` (en disco, no en el ZIP),
  `feed-r2-v18.md` + evidencia `feed-r2-v18/` (en disco, no en
  el ZIP), `cliente-local/sesion-v18/informe-sesion-v18.md`,
  `ENTRADA-v19.md`.
- Sin cambios: `schema.sql`, `endpoints-estado.json`, `auth/`,
  `realtime/`, `datos/` salvo los dos `.real` del feed.

## 6. Qué sigue NO VERIFICADO (acumulado)

- Handshake WS R01/R02 con credenciales (`101`,
  `session.created/updated`, deltas de audio/transcripción,
  `function_call_arguments.done`): solo con claves de javier
  (bloque 5 de ENTRADA-v18).
- Respuesta del ingest Sentry en vivo a un envelope válido
  (200 `{}` solo evidenciado por tráfico v3, no por sonda).
- Descarga `SNe` de los 364 archivos OTA y eventos
  `downloaded`/`applied`/`started` (clave privada Ed25519).
- U05 contra `api.keygen.sh` (sin URL concreta; sin evidencia de
  uso por Dexter).
- C02/C04 (POST Clerk sin sesión): aprobación expirada, no
  reintentados.
- Estabilidad temporal de K03/K07/K08/K09 (Clerk, v17) y de la
  3.5.4 (primera observación hoy 13:26 UTC, segunda 13:54 UTC;
  el feed puede moverse de nuevo).
- **El cliente 3.5.4 en sí** (binario nuevo, 115.048.880 B): no
  descargado ni analizado; su `main.js` podría cambiar call
  sites (R01/R02/T02/U01–U04). Si se captura, re-auditar.
- Resto de la lista acumulada (véase ENTRADA-v19.md §4): 429
  real (línea cerrada en v16), Docker `compose up`, voz real
  STT/TTS (claves de javier), login Clerk real (cuenta de
  javier), SSE 200 headers (extrapolación), bucket exacto de
  `x-ratelimit-*`, CORS con `Origin`, puerta en OPTIONS/feed
  R2/`/widgets/health` en el host backend, `/health` con clave
  válida, validez de claves distintas del fallback, rate-limit
  bajo la puerta, S200 a largo plazo, B90 con Bearer válido,
  límites de rutas sin RL observado, B187, chunked contra el
  backend real, HEAD/TRACE tras el parche de log v13.

## 7. Incidencias

1. **Incidencia del trabajador (bloque 2, §12 de su informe)**:
   dos `muse.exec` devolvieron `userConfirmationRequired: true`
   con `userConfirmationStatus: timed_out`, pero ambos comandos
   **sí se ejecutaron** y su salida está completa y verificada
   en la evidencia (los 4 handshakes WS con curl 28). No se
   reintentó nada por esa vía. Se deja constancia para que el
   padre revise el mecanismo de confirmación; el trabajo no
   quedó bloqueado.
2. **Error del coordinador al reescribir `test_20`**: primera
   suite 97/98 por desempaquetado de 4 valores de `req()` (son
   3); corregido, 98/98.
3. **Corrección de cita del trabajador**: el flujo Sentry es
   `flows.json` idx 50, no 49 (véase §2.1); la evidencia es la
   misma.
4. `MD5SUMS.txt` estaba desactualizado durante la tarea (listaba
   el md5 de v14); regenerado al empaquetar.
