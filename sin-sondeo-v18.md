# Auditoría de endpoints sin sondeo — bloque 2 de ENTRADA-v18

**RECONSTRUIDO, no el backend real.** Informe del trabajador del
bloque 2 de ENTRADA-v18 (R01, R02, T02, U01, U02, U04, U05).
Base: v17 (98/98 tests; `server.py` md5
`621bbd05035a38f5253b557aed24a7f0`). **No se editó `server.py` ni
ningún archivo compartido**: solo este informe y la evidencia bajo
`sin-sondeo-v18/`. `server.py` verificado intacto al final
(md5 `621bbd05035a38f5253b557aed24a7f0`).

**Veredicto en una línea: T02 sondado (401 byte-idéntico a T01);
R01/R02 sin handshake observable sin clave (el upgrade cuelga,
pero el GET de control confirma endpoint vivo + auth requerida);
U01/U02 DIVERGEN — el feed publicó Dexter 3.5.4 hoy a las 12:29
UTC y el clon sigue sirviendo 3.5.3 (parche P-U01 propuesto, no
aplicado); U04 cubierto (manifiesto idéntico + fichero OTA servido
en local); U05 sin URL concreta y sin ruta local (correcto);
C02/C04 siguen BLOQUEADOS (no reintentados).**

Sondas en vivo: 2026-12-06 13:26–13:48 UTC (14:26–14:48 CET).
Método del sondeo: curl, `User-Agent: Dexter/3.5.3`, sin Bearer,
sin claves, 1 req/s, parser de última línea HTTP. Evidencia por
sonda: `.curl-body` / `.curl-headers` / `.curl-meta` (+
`resultados-v18.json` consolidado) bajo `sin-sondeo-v18/`
(12 sondas, 42 ficheros, 376 KB).

## 1. Tabla de sondas

| Sonda | Método / URL | Resultado |
|---|---|---|
| T02-sentry | POST `o4512096377634816.ingest.us.sentry.io/api/4512100240130048/envelope/` (envelope vacío `{}`) | **401, 99 B**, sha `e4ac73bd…`, 0,64 s |
| R01-openai-ws (×2) | WS handshake `wss://api.openai.com/v1/realtime?intent=transcription` sin `Authorization` | **sin respuesta, curl 28** (20 s y 30 s), 0 B |
| R02-xai-ws (×2) | WS handshake `wss://api.x.ai/v1/realtime?model=grok-voice-latest` sin subprotocolo | **sin respuesta, curl 28** (20 s y 30 s), 0 B |
| R01-openai-get | GET `https://api.openai.com/v1/realtime?intent=transcription` | **405, 153 B**, `Invalid method for URL (GET /v1/realtime)` |
| R02-xai-get | GET `https://api.x.ai/v1/realtime?model=grok-voice-latest` | **401, 142 B**, `No credentials presented. [WKE=unauthenticated:no-credentials]` |
| U01-latest-yml | GET `{R2}/prod/latest.yml` | **200, 357 B, version 3.5.4**, sha `dcee3111…` |
| U01-latest-mac-yml | GET `{R2}/prod/latest-mac.yml` | **200, 864 B, version 3.5.4**, sha `a7fb4f23…` |
| U03-manifest | GET `{R2}/prod/renderer/manifest.json` | **200, 65.621 B**, sha `8015aa08…` (= datos del clon) |
| U02-setup354 | HEAD `{R2}/prod/Dexter-Windows-3.5.4-Setup.exe` | **200, Content-Length 115048880** (= size del yml) |
| U01-linux | GET `{R2}/prod/latest-linux.yml` | **404, 27.150 B**, sha `62c1c0b2…` (= página 404 R2) |

## 2. T02 — telemetría main (Sentry): SONDADO, idéntico a T01

- **Contrato v8**: `POST https://o4512096377634816.ingest.us.sentry.io/api/4512100240130048/envelope/`,
  SDK `@sentry/electron` en `src-main/main.js` (1 ocurrencia del
  host). Mismo path+método que T01 (renderer); fusionados en
  `telemetria.yaml` como T01+T02.
- **Sonda de hoy** (método exacto del sondeo para T01: envelope
  vacío `{}`, sin DSN): **401, 99 B**,
  `{"detail":"bad envelope authentication header","causes":["missing field 'dsn' at line 1 column 2"]}`,
  sha256 `e4ac73bd4ec52def42cbf3b6bf6b36fe61436c9e99fa698325cc12f80058c66b`
  — **byte-idéntico al T01 del sondeo** (`resultados.json`,
  401/99 B, mismo sha). El 401 rechaza antes de ingerir: no se
  creó ningún evento en el Sentry de Dexter.
- **Respuesta real a un envelope válido (evidencia de tráfico
  v3, no de esta sonda)**: `captura-total/trafico/flows.json`
  idx 49 — POST al mismo endpoint, SDK
  `sentry.javascript.electron 7.19.0` (proceso main = T02),
  **200, 2 B, cuerpo `{}`**, sha
  `44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a`
  (`respuestas/0049-resp.bin`, `content_type application/json`);
  mismo patrón en `flows-login.json` (200, 2 B). Es decir: el
  ingest real acepta con `200 {}`; el clon hoy devuelve
  `200 {"ok":true,"almacenado":true,"bytes":N}` (ver §6, parche
  opcional P-T02).
- **Clon (verificación local §5)**: intake
  `POST /api/4512100240130048/envelope/` → 200
  `{"ok":true,"almacenado":true,"bytes":128}`. Funciona; la
  divergencia es solo la forma del cuerpo de respuesta, que el
  cliente ignora (fire-and-forget).
- **Veredicto T02: CERRADO como sondeado.** Lo que queda NO
  VERIFICADO: el 200 `{}` en vivo contra el ingest real con un
  envelope válido (requeriría el DSN con clave de ingesta, que
  no se reproduce; la evidencia es el tráfico v3, no una sonda
  de este bloque).

## 3. R01 / R02 — realtime WS: handshake NO OBSERVABLE sin clave

### R01 — OpenAI STT (`wss://api.openai.com/v1/realtime?intent=transcription`)

- **Contrato v8 / cliente**: `src-main/main.js:31491`
  (`new WebSocket(url, {headers: {Authorization: Bearer <OPENAI_API_KEY>}})`),
  ping cada 15 s, `setNoDelay(true)`. Sin key, `stt:start`
  devuelve `{ok:false, error:'Missing OPENAI_API_KEY'}` **sin
  conectar** (`main.js:31546-31548`): el propio cliente nunca
  intenta el handshake sin clave.
- **Observado sin clave (2 intentos, 20 s y 30 s)**: el handshake
  WS (cabeceras `Upgrade: websocket`, `Sec-WebSocket-Version:
  13`, `Sec-WebSocket-Key`, sin `Authorization`) **no recibe
  respuesta del origen**: curl 28, status 000, 0 B. La única
  línea HTTP en ambos `.curl-headers` es el `200 Connection
  Established` del proxy CONNECT (no es respuesta del origen;
  los `.curl-meta` lo dejan en `status: 0` con nota).
- **Control de alcanzabilidad** (GET plano a la misma URL, sin
  Upgrade): **405, 153 B**,
  `{"error":{"message":"Invalid method for URL (GET /v1/realtime)","type":"invalid_request_error","param":null,"code":null}}`,
  `Server: cloudflare`, `openai-version: 2020-10-01`. El host
  responde y la ruta existe; solo el upgrade WS queda sin
  respuesta observable desde esta VM. Hipótesis (no verificada):
  el proxy de salida no reenvía/completa el `Upgrade`, o el
  edge retiene upgrades sin auth; no se puede distinguir desde
  aquí y no se inventa otra causa.
- **Qué NO se puede observar sin clave**: `101 Switching
  Protocols`, `session.created` / `session.updated`,
  `transcription_session.*`, deltas de transcripción, ni el
  `session.update` exacto en el cable (solo inferido del
  cliente: `gpt-4o-transcribe`, PCM 24 kHz, `server_vad`
  0.7/350 ms/600 ms). Todo eso exige `OPENAI_API_KEY` de
  javier (bloque 5 de ENTRADA-v18).

### R02 — xAI realtime (`wss://api.x.ai/v1/realtime?model=grok-voice-latest`)

- **Contrato v8 / cliente**: `index-DPvWmDWj.js:114989-114997`
  (URL con `model=` + `conversation_id=` opcional; auth por
  **subprotocolo** `xai-client-secret.<clave efímera>`, sin
  cabecera `Authorization`). La efímera sale de B109
  (`POST /realtime/client-secret`); sin ella el cliente no
  conecta.
- **Observado sin clave (2 intentos, 20 s y 30 s)**: idéntico a
  R01 — handshake sin subprotocolo **sin respuesta del origen**:
  curl 28, status 000, 0 B; solo el CONNECT 200 del proxy.
- **Control de alcanzabilidad** (GET plano): **401, 142 B**,
  `{"code":"The request does not have valid authentication credentials","error":"No credentials presented. [WKE=unauthenticated:no-credentials]"}`,
  `Server: cloudflare`, `x-trace-id` presente. Confirma: el
  endpoint existe, exige credenciales, y ninguna fue presentada.
- **Qué NO se puede observar sin clave**: `101`, `session.created`,
  `response.output_audio.delta`, transcripciones, `function_call_arguments.done`,
  ni el refresco de sesión. Exige la efímera real vía B109 con
  clave xAI de javier (bloque 5 de ENTRADA-v18).
- **Clon**: R01/R02 no tienen equivalente HTTP (`_local_path`
  None, grupo realtime); el puente `realtime/realtime.py`
  atiende el turno WS solo con `--realtime-mock` o con claves
  por entorno. Sin claves no hay sesión que auditar en local:
  el mock no se ejercitó en este bloque (fuera de su alcance:
  este bloque audita los endpoints reales, no el mock).

### Veredicto R01/R02: NO VERIFICADO el handshake (por diseño: sin
credenciales no hay sesión). Lo observable sin clave queda
documentado arriba con evidencia: endpoint vivo, auth requerida,
upgrade sin respuesta desde esta VM.

## 4. U01 / U02 — feed R2: DIVERGENCIA — Dexter 3.5.4 publicado hoy

**Hallazgo principal del bloque.** El feed cambió entre la
verificación v13 (2026-12-06 12:21 UTC, 3.5.3) y mis sondas
(13:26 UTC): **Dexter 3.5.4 publicado hoy**.

### latest.yml (U01) — 200, 357 B, sha `dcee31112cd941c59d8ac5d042944844e4c992fa72fac1f93ceebccd268806fc`

```
version: 3.5.4
files:
  - url: Dexter-Windows-3.5.4-Setup.exe
    sha512: 4V3jXqadpmw6/jfqS6ZEtNs8Gz8L7w6JMNrb/TMUQK3IKU9HhvKXxOo92ltUUWgd8yhkn4fwA2xfmQ3UjJP+xA==
    size: 115048880
path: Dexter-Windows-3.5.4-Setup.exe
sha512: 4V3jXqadpmw6/jfqS6ZEtNs8Gz8L7w6JMNrb/TMUQK3IKU9HhvKXxOo92ltUUWgd8yhkn4fwA2xfmQ3UjJP+xA==
releaseDate: '2026-12-06T12:29:13.513Z'
```

ETag `"be883356f5ee2e1ef7b71c34f1224794"`, Last-Modified
`Sun, 06 Dec 2026 12:30:23 GMT`, `Content-Type: application/yaml`,
`Cache-Control: no-cache`. Antes (3.5.3): size 114997072
(+51.808 B en 3.5.4), releaseDate 2026-12-02T02:49:40.092Z.

### latest-mac.yml (U01) — 200, 864 B, sha `a7fb4f235dda99ae7771d4303e4a5292ad1f4d8757cf2b3214de473dddb74fe0`

`version: 3.5.4`, 4 artefactos (x64/arm64 × zip/dmg),
releaseDate `'2026-12-06T12:28:07.544Z'`, ETag
`"19b650639418ebac429c23d5e0393bf9"`, Last-Modified
`Sun, 06 Dec 2026 12:30:24 GMT`. Tamaños 3.5.4: x64 zip
135.336.026, arm64 zip 127.301.251, x64 dmg 139.469.394,
arm64 dmg 131.441.934 (path: `Dexter-Mac-3.5.4-x64-Installer.zip`).

### U02 — descarga del instalador

- HEAD `Dexter-Windows-3.5.4-Setup.exe`: **200**,
  `Content-Length: 115048880` (= size del yml),
  `Content-Type: application/x-msdos-program`, ETag
  `"47d05d177b6f2041a5e370ee07a53707-14"`, Last-Modified
  `Sun, 06 Dec 2026 12:30:04 GMT`. El instalador existe; **no
  se descargó** (solo sonda de existencia, como en v13).
- `latest-linux.yml`: sigue **404, 27.150 B**, sha
  `62c1c0b2…` (= `datos/r2-404.html`): no hay nada para Linux
  tampoco en 3.5.4.

### Estado del clon (verificación local §5)

El clon sirve **3.5.3** en las 4 rutas (`/updater/latest.yml`,
`/updater/latest-mac.yml`, `/prod/latest.yml`,
`/prod/latest-mac.yml`): sha `b02433fc…` / `070c2517…`.
**Divergencia real**: un cliente 3.5.3 contra el clon recibe
`update-not-available` (correcto para 3.5.3), pero el feed real
hoy ya ofrece 3.5.4. Parche propuesto en §6 (P-U01, no aplicado).

## 5. U04 — ficheros OTA: CUBIERTO, sin cambios

- **Manifiesto** (`{R2}/prod/renderer/manifest.json`): **200,
  65.621 B**, sha `8015aa0899a4055cebc1080315e2fa56a78468a3cf1076cbc97965d949f3b217`,
  ETag `"236079a2a5ebc600ef2defca7ead4fb5"`, Last-Modified
  `Sat, 21 Nov 2026 05:39:50 GMT` — **byte-idéntico** a
  `datos/manifest-envelope.json` (cmp OK). Sobre
  `prod-20261121T053940Z-ef84e45`, app 3.3.7: la 3.5.4 no trae
  manifiesto OTA nuevo (al menos a las 13:26 UTC).
- **Clon local** (puerto 18099, DB temporal, parado al final):
  `/prod/renderer/manifest.json` → 200, 65.621 B, sha
  `8015aa08…`; `/updater/ota-manifest.json` → 200, 61.538 B
  (payload decodificado); `/updater/files/ddf48b05…` (primer
  fichero del manifiesto, `assets/ActivitiesPage-Do9IvdXd.js`,
  955 B) → **200, 955 B, sha coincide con el manifiesto**;
  `/updater/files/000…0` → 404. U04 funciona de punta a punta
  en local.
- **Veredicto U04: CUBIERTO, sin cambios.** NO VERIFICADO: la
  descarga `SNe` de los 364 archivos y los eventos
  `downloaded`/`applied`/`started` (imposible sin la clave
  privada Ed25519 de Dexter; ya anotado en v17).

## 6. U05 — Keygen: SIN URL CONCRETA, sin ruta local (correcto)

- **Contrato v8**: `GET https://api.keygen.sh/v1/accounts/{account}/artifacts?product={product}`,
  clase `KeygenProvider` del SDK electron-updater
  (`main.js:48711-48714`). Nota del contrato: **"SIN EVIDENCIA
  DE USO: el feed real de Dexter es el provider generic
  (U01/U02); no hay configuración Keygen en el código Dexter."**
- **No sondeable**: `{account}` y `{product}` son
  placeholders; no existe ninguna URL concreta que probar, y
  probar `api.keygen.sh` a ciegas no diría nada de Dexter.
  **NO VERIFICADO por diseño.**
- **Clon**: grupo `updater` sin entrada en `LOCAL_UPDATER`
  (`_local_path` → None); verificado en local con clave:
  `GET /v1/accounts/test/artifacts?product=dexter` → **404
  NestJS** `{"message":"Route GET:/v1/accounts/test/artifacts not found","error":"Not Found","statusCode":404}`;
  sin clave → 401 `MISSING_API_KEY` (puerta v17). El clon no
  inventa un endpoint Keygen: correcto.
- **Parche propuesto: ninguno.**

## 7. C02 / C04 — BLOQUEADOS (no reintentados)

Como ordena ENTRADA-v18 §2 y consta en informe-v17 §bloque 2:
los POST Clerk (`POST /v1/client/sync`, `POST /v1/verify`,
`POST /v1/tickets/accept`) quedan **NO VERIFICADO** — la
aprobación requerida expiró en v17 antes de llegar al servidor
y no hay ventana con aprobación vigente en este bloque. **No se
reintentaron.** Solo se registra el bloqueo.

## 8. Verificación local del clon (resumen)

Clon v17 arrancado en primer plano (`python3 server.py --host
127.0.0.1 --port 18099`, DB temporal
`sin-sondeo-v18/clon-test.db`, eliminada después), parado al
final, puerto 18099 libre confirmado, ningún `server.py` en
ejecución. Con `X-API-Key: test`:

| Ruta local | Resultado |
|---|---|
| `GET /updater/latest.yml` | 200, 357 B, sha `b02433fc…` (**3.5.3, desactualizado**, ver §4) |
| `GET /updater/latest-mac.yml` | 200, 864 B, sha `070c2517…` (**3.5.3, desactualizado**) |
| `GET /prod/latest.yml` / `/prod/latest-mac.yml` | 200, mismos bytes 3.5.3 |
| `GET /prod/renderer/manifest.json` | 200, 65.621 B, sha `8015aa08…` (= real) |
| `GET /updater/ota-manifest.json` | 200, 61.538 B |
| `GET /updater/files/ddf48b05…` (U04) | 200, 955 B, sha = manifiesto |
| `GET /updater/files/000…0` | 404 |
| `POST /api/4512100240130048/envelope/` (T02) | 200 `{"ok":true,"almacenado":true,"bytes":128}` |
| `GET /v1/accounts/test/artifacts` (U05) | 404 NestJS |
| `GET /` sin clave | 401 `MISSING_API_KEY` (puerta v17 intacta) |

## 9. Parches propuestos (NO aplicados — los aplica el coordinador)

### P-U01 — Actualizar el feed a Dexter 3.5.4 (recomendado)

Evidencia: cuerpos reales en `sin-sondeo-v18/U01-latest-yml.curl-body`
(357 B, sha `dcee3111…`) y `U01-latest-mac-yml.curl-body`
(864 B, sha `a7fb4f23…`); HEAD del instalador 3.5.4 (200,
115.048.880 B). Cambios:

1. `datos/latest.yml.real` ← nuevo cuerpo 3.5.4;
   `datos/latest-mac.yml.real` ← nuevo cuerpo 3.5.4
   (copiar los `.curl-body`, no re-escribir a mano).
2. `server.py` (~líneas 209–228):
```diff
-# Cuerpos EXACTOS del feed (3.5.3; latest-yml-v8.md §2). Se sirven TAL
+# Cuerpos EXACTOS del feed (3.5.4; sin-sondeo-v18.md §4). Se sirven TAL
 # CUAL, sin reserializar. El yml reconstruido de v2/v3 (version 3.3.7,
-# del renderer) era falso: latest.yml versiona el BINARIO (3.5.3).
+# del renderer) era falso: latest.yml versiona el BINARIO (3.5.4).
 assert hashlib.sha256(LATEST_YML_BYTES).hexdigest() == \
-    "b02433fcf117cbb8fcf4ce740f5d5892ae060b6fa01a622db18a28f383d25c76", \
+    "dcee31112cd941c59d8ac5d042944844e4c992fa72fac1f93ceebccd268806fc", \
     "latest.yml.real: sha256 no coincide con el cuerpo observado (U01a)"
-LATEST_YML_ETAG = '"6295a226551b2dff564ec071bf2455db"'
-LATEST_YML_LM = "Wed, 02 Dec 2026 02:50:53 GMT"
+LATEST_YML_ETAG = '"be883356f5ee2e1ef7b71c34f1224794"'
+LATEST_YML_LM = "Sun, 06 Dec 2026 12:30:23 GMT"
 assert hashlib.sha256(LATEST_MAC_YML_BYTES).hexdigest() == \
-    "070c2517e681b71d733fbb1117421adccd5871e64d25786e17d96a9aa2996ff4", \
+    "a7fb4f235dda99ae7771d4303e4a5292ad1f4d8757cf2b3214de473dddb74fe0", \
     "latest-mac.yml.real: sha256 no coincide con el cuerpo observado"
-LATEST_MAC_YML_ETAG = '"e7eb8585af8564a4aeca12eedfd1de9e"'
-LATEST_MAC_YML_LM = "Wed, 02 Dec 2026 02:50:54 GMT"
+LATEST_MAC_YML_ETAG = '"19b650639418ebac429c23d5e0393bf9"'
+LATEST_MAC_YML_LM = "Sun, 06 Dec 2026 12:30:24 GMT"
```
3. `tests/test_server.py` — `test_20`-adyacente `test_41_latest_yml_reales`
   y el test de `latest.yml` (~líneas 415–425): `3.5.3` →
   `3.5.4`, `Dexter-Windows-3.5.3-Setup.exe` →
   `Dexter-Windows-3.5.4-Setup.exe`, sha `b02433fc…` →
   `dcee3111…`, ETag/LM nuevos; `Dexter-Mac-3.5.3-x64-Installer.zip` →
   `Dexter-Mac-3.5.4-x64-Installer.zip`, sha `070c2517…` →
   `a7fb4f23…`, ETag `"19b650639418ebac429c23d5e0393bf9"`.
   (Los `app_version: 3.5.3` de otros tests son cuerpos de
   petición de ejemplo, no del feed: no se tocan.)
4. Tras aplicar: suite completa (98/98) + replay; el replay no
   cubre U01/U02 contra el feed vivo, así que la verificación es
   la suite + `cmp` de los cuerpos.

Nota: la 3.5.4 es el binario; el manifiesto OTA sigue en 3.3.7
(§5), así que **no** hay que tocar `datos/manifest-envelope.json`
ni `ota-manifest.json`. Si el coordinador prefiere esperar a
capturar el cliente 3.5.4 antes de mover el feed, el parche
queda en espera con la misma evidencia — pero el feed real ya
no sirve 3.5.3.

### P-T02 — Intake Sentry: responder `200 {}` como el real (opcional, cosmético)

Evidencia: tráfico v3 idx 49 (`0049-resp.bin`, 2 B `{}`,
sha `44136fa355…`). El cliente ignora la respuesta, así que es
fidelidad de cable, no de comportamiento. Diff orientativo en
`server.py` (rama `T01`/`T02` de `_especial`, ~línea 1524):
seguir almacenando el envelope en `eventos_telemetria`, pero
responder `200` con cuerpo `{}` y `Content-Type: application/json`
en vez de `{"ok":true,"almacenado":true,"bytes":N}`. Requiere
actualizar `test_20_telemetria_intake` (hoy afirma
`obj["almacenado"]`). **No recomendado como urgente**: la
respuesta actual es observabilidad local útil y el cliente no la
lee; se propone solo para que el coordinador decida. Si se
rechaza, T02 queda cerrado igual (sondeado + intake verificado).

### Sin parche

- R01/R02: nada reproducible en local sin claves; el puente
  `realtime/` ya cubre el turno con mocks/claves por entorno.
- U04: cubierto, sin cambios. U05: sin ruta local, correcto.
- C02/C04: bloqueados, nada que proponer hasta la ventana con
  aprobación vigente.

## 10. Qué queda NO VERIFICADO (acumulado de este bloque)

- Handshake WS R01/R02 con credenciales (`101`,
  `session.created/updated`, deltas de audio/transcripción,
  `function_call_arguments.done`): solo con claves de javier.
- Respuesta del ingest Sentry en vivo a un envelope válido
  (200 `{}` solo evidenciado por tráfico v3, no por sonda).
- Descarga `SNe` de los 364 archivos OTA y eventos
  `downloaded`/`applied`/`started` (clave privada Ed25519).
- U05 contra `api.keygen.sh` (sin URL concreta; sin evidencia
  de uso por Dexter).
- C02/C04 (POST Clerk sin sesión): aprobación expirada, no
  reintentados.
- Estabilidad temporal de K03/K07/K08/K09 (Clerk, v17) y de la
  3.5.4 (primera observación hoy 13:26 UTC; el feed puede
  moverse de nuevo).
- El cliente 3.5.4 en sí (binario nuevo, 115.048.880 B): no
  descargado ni analizado; su `main.js` podría cambiar call
  sites (R01/R02/T02/U01-U04). Si se captura, re-auditar.

## 11. Evidencia

Bajo `~/workspace/dexter-clon/sin-sondeo-v18/` (12 sondas):

| Fichero | Contenido |
|---|---|
| `T02-sentry.curl-{body,headers,meta}` | POST envelope vacío → 401, 99 B, sha `e4ac73bd…` |
| `R01-openai-ws{,2}.curl-{headers,meta}` | WS sin auth → sin respuesta (curl 28, 20 s / 30 s) |
| `R02-xai-ws{,2}.curl-{headers,meta}` | WS sin subprotocolo → sin respuesta (curl 28, 20 s / 30 s) |
| `R01-openai-get.curl-{body,headers,meta}` | GET → 405, 153 B |
| `R02-xai-get.curl-{body,headers,meta}` | GET → 401, 142 B |
| `U01-latest-yml.curl-{body,headers,meta}` | 200, 357 B, **3.5.4**, sha `dcee3111…` |
| `U01-latest-mac-yml.curl-{body,headers,meta}` | 200, 864 B, **3.5.4**, sha `a7fb4f23…` |
| `U03-manifest.curl-{body,headers,meta}` | 200, 65.621 B, sha `8015aa08…` (= clon) |
| `U02-setup354.curl-{headers,meta}` | HEAD exe 3.5.4 → 200, 115.048.880 B |
| `U01-linux.curl-{body,headers,meta}` | GET → 404, 27.150 B, sha `62c1c0b2…` |
| `resultados-v18.json` | Consolidado de las 12 sondas |
| `clon_*.body` (8 ficheros) | Respuestas del clon v17 local (puerto 18099) |

Fuentes: contrato v8 (`spec/endpoints.json`: R01/R02/T02/U01/
U02/U04/U05, call sites y literales), `endpoints-estado.json`
(299 endpoints), `feed-r2-v13.md` (última verificación del feed,
3.5.3 a las 12:21 UTC), `informe-v17.md` (puerta X-API-Key,
bloqueo C02/C04), `realtime/README-realtime.md` (R01/R02 en el
cliente 3.5.3), `captura-total/trafico/flows.json` idx 49 +
`respuestas/0049-resp.bin` (200 `{}` del ingest, T02),
`captura-total/sondeo-backend/resultados.json` (T01 401/99 B).

## 12. Incidencia de ejecución (para el coordinador)

Dos llamadas `muse.exec` de este bloque devolvieron
`userConfirmationRequired: true` con `userConfirmationStatus:
timed_out` (la segunda tanda de handshakes WS y el reintento a
30 s). En ambos casos el comando **sí se ejecutó** y su salida
está completa en los ficheros de evidencia (curl 28, status 000,
0 B, verificados dos veces por host). No se reintentó nada por
esa vía. Se deja constancia por si el padre quiere revisar el
mecanismo de confirmación; el trabajo no quedó bloqueado por ello.
