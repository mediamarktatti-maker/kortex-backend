# Resumen de inventario — clon Dexter (backend)

Fecha: 2026-12-06. Generado por `build_spec.py` desde el material local en `~/workspace/dexter-forense/`.
Regla: cada cifra procede de un conteo o verificacion real en esta pasada; lo no verificable se marca NO VERIFICADO.
Secretos: ningun valor de clave/token se reproduce en este inventario (solo existencia + ubicacion).

## 1. Endpoints del contrato v8 — 289

Fuente canonica: `dexter-forense/v8-work/contrato/contrato.json` (289 entradas, assert en el generador).
Spec OpenAPI: `dexter-forense/v8-work/spec/` (6 YAML: backend, clerk, realtime, telemetria, updater, widgets) + `flujos.md`.

| Grupo | Endpoints |
|---|---:|
| backend | 264 |
| clerk | 6 |
| realtime | 3 |
| telemetria | 4 |
| updater | 5 |
| widgets | 7 |
| **Total** | **289** |

- Por estado: inferido 283, observado 6.
- Por metodo: DELETE 17, GET 100, GET/POST 1, IPC 1, PATCH 20, POST 144, PUT 3, WS 1, WSS 2.
- Observados (6): B89 `POST /v1/access/status`, B263 `GET /health`, T01/T02 Sentry envelope,
  T03 Clerk telemetry, W02 YouTube iframe_api, W03 YouTube embed.
- Literal presente en el JS del cliente (corpus completo: todos los .js/.mjs de `fuente/` + 2 minificados
  del asar): 284/289. Sin literal: 5/289 — ver
  `endpoints.json > discrepancias_sin_literal`: los 5 restantes son NO VERIFICABLES por este
  metodo, no ausentes (B01 `/me`, 3 chars, demasiado corto; U01-U04 plantillas con
  `{feed}`/`{origen}`, cuyo origen real es la URL R2 de `app-update.yml`). 0 endpoints con
  literal genuinamente ausente.
- Stub local: `dexter-forense/v8-work/stub/server.py` — implementa solo `GET /health` (72 B, forma
  observada) y `POST /v1/access/status` (forma inferida); resto `/v1/*` -> 501.
  Replay verificado: **12/12 PASS** (`v8-work/pruebas-stub/RESULTADOS.md`).

## 2. Entidades de BD inferidas — 39

Fuente: `entidades.json`. TODAS marcadas RECONSTRUIDO: la BD real tiene 0 archivos en el material
(0 .db/.sqlite/.sql; audit huecos D3). Campos extraidos programaticamente del contrato
(union de `request_body.campos` + `response.campos_leidos` de sus endpoints); los tipos
DESCONOCIDO son campos cuyo tipo el cliente no revela.

Entidades: usuario, dispositivo, sesion_acceso, suscripcion_billing, ticket_evento, evento_telemetria, comando, nota, recordatorio, temporizador, encuesta, sorteo, recompensa, flujo_trabajo, accion_programada, diseno_overlay, plantilla_diseno, widget, pista_musica, integracion, moderacion, notificacion, turno_chat, job_orquestador, saludo, ajustes_asistente, diagnostico, feedback, fundador, partida_juego, sesion_realtime, release_updater, chat_assist, panel_stream, gestor_stream, analisis_vision, wakeword_evento, accion_proactiva, migracion_beta.

## 3. Canal OTA (renderer) — 364 archivos

- Manifiesto: id `prod-20261121T053940Z-ef84e45`, channel `prod`, app_version **3.3.7**,
  main_hash `a3fe347e34c5347ebb85545afd8b57be957ec803ba7a408bdfbaec2a0a66f64f`,
  created_at `2026-11-21T05:39:40.963Z`, commit `ef84e457599aa24f314e94df9d90b418eab45f75`, schema 1.
- Archivos: **364**, **52.408.703 B** en total. Por extension: js 85, webp 108, woff2 69, wav 36,
  mp3 30, woff 9, svg 5, ttf 4, css 3, png 3, mov 2, onnx 2, webm 1, jpg 1, m4a 1, html 1, txt 1,
  json 1, mjs 1, wasm 1.
- Verificacion sha256+tamano re-ejecutada en esta pasada: **364/364 OK**, 0 ausentes, 0 con hash incorrecto.
- En disco: `dexter-forense/backend-hunt/ota-renderer/` (369 ficheros = 364 + payload + firma + pubkey + download.py + VERIFICACION.txt).
- R2: base `https://pub-74bbdb71b8694c30a1d545f83a85ed5e.r2.dev/prod`,
  manifiesto `.../prod/renderer/manifest.json` (HTTP 200, 65.621 B, firma Ed25519 VALIDA),
  archivos `.../prod/renderer/files/<sha256>`. Listado del bucket DESACTIVADO (5x 404).
- Firma Ed25519: clave publica en `fuente/src-main/main.js` (const `ov`, linea 69196) y copia PEM en
  `ota-renderer/ota-pubkey.pem` (113 B). Clave privada AUSENTE (huecos D10).
- `main_hash` OPACO (37 candidatos probados, 0 coincidencias).
- Nota: el manifiesto OTA es de la 3.3.7, anterior a la instalada 3.5.3.

## 4. Modelos ONNX (re-verificados en esta pasada con onnxruntime)

- Wakeword `dexter_wakeword.onnx` (2.480.474 B, sha256 `a2b28285ad203bb9…`,
  69 nodos, 617.261 params, opset 17, PyTorch 2.14.1): ejecutado sobre `hey_dexter.wav` —
  **prob max 0,9774, 5/6 ventanas >= 0,88, DETECTADO**; control `hello_world.wav` max 0,0297, no detectado.
  Protocolo: `model.json` (keyword "Hey Dexter", 16 kHz, ventana 25600, hop 1280, umbral 0,88,
  consecutive 2, refractory 1500 ms). Scripts: `onnx-ejec/ejecucion/run_wakeword.py`.
- VAD `silero_vad.onnx` (2.327.524 B, sha256 `1a153a22f4509e29…`,
  **689 nodos** (no 684), 545.597 params, opset 16, grafo `spox`): ejecutado sobre `hey_dexter.wav` —
  **23/62 ventanas con voz (37,1%)**, umbral 0,5. Protocolo real del app: ventanas [1,576] = 64 historial + 512 nuevas.
  Scripts: `onnx-ejec/ejecucion/run_vad.py`.
- Discrepancia menor: el `--help` de `run_vad.py` dice "684 nodos" (cifra v6, anterior a la correccion a 689).
- WASM ORT: `ort-wasm-simd-threaded.wasm` 14.239.897 B (stock onnxruntime-web, version inferida 1.30.0).

## 5. Cliente (base URL, headers, hosts)

- Base principal: `https://dexter-backend-prod.up.railway.app/v1` (main.js:31200 y :69199; renderer cV/D9e).
  Alternativa: `https://dexterbackend-production.up.railway.app`. Widgets/OBS beta:
  `https://dexter.up.railway.app` y `https://widgets.up.railway.app` (renderer:195937-195938).
- Headers: `Vn()` = X-API-Key (fallback embebido; valor NO reproducido) + X-Client-Timezone (IANA del sistema);
  `Da()` = Authorization Bearer (Clerk getToken) + X-Billing-Direct: 1 + X-Billing-Free: 2 + Vn() +
  Content-Type si hay body + Idempotency-Key si idempotente.
  Main `POST /desktop/ui-updates`: Content-Type + X-API-Key + X-Client-Version + X-Client-Platform.
- Hosts del inventario final: **20** (+ 6 solo-web sin relevancia de backend). Ver `cliente.json`.
  Verificado en vivo: Clerk `/v1/environment` 200 (9.510 B); R2 listados 4x404 + manifiesto OTA 200;
  Railway `/health` 200 (72 B); `/v1/access/status` x9 sin respuesta. Nunca interrogado: resto de `/v1/*`,
  Supabase, `/api/*` web, OpenAI/x.ai/Inworld, PostHog, Sentry, `accounts.dexterai.org`.
- Web (dexter-web): precios Free $0 / Standard $24 / Pro $54 / MAX $180/mes, anual -20% ($19/$43/$144),
  trial 3 dias; Supabase `POST /functions/v1/send-download-link` (solo web); PostHog solo web
  (0 menciones en la app); waitlist **41.987** (2026-12-05 09:16 UTC).

## 6. Las 7 piezas imposibles en su forma original (audit huecos, 02-desarrollador.md)

De 20 piezas auditadas: 5 tenemos, 9 parcial, 6 falta; **13 reconstruibles, 7 imposibles en original**.
Las 7 imposibles (solo cabe sustituto propio):

| # | Pieza | Motivo |
|---|---|---|
| D1 | Fuente original .ts/.tsx | 0 sourcemaps de Dexter; JS beautificado 500.037 lineas, identificadores minificados |
| D2 | Codigo del backend | 0 repos GitHub, 0 Wayback, 0 subdominios API en CT, R2 5x404; solo 1 respuesta real con cuerpo (`GET /health`, 72 B) |
| D3 | Base de datos real | 0 archivos, 0 esquema, 0 filas; solo esquema reconstruido desde el contrato |
| D6 | Reentrenar el wakeword | Sin dataset ni checkpoint `runs/v10b/last.pt`; solo el .onnx exportado (uso si, reentreno no) |
| D10 | Firmar OTA como Dexter | Clave privada Ed25519 ausente; `main_hash` opaco (37 candidatos, 0 coincidencias) |
| D15 | Firma Authenticode de Dexter | Certificado + clave privada de Dexter Forge Inc. imposibles de obtener |
| D18 | Contenido/plantillas del backend | Saludos, rutinas, plantillas del designer servidos por el backend o ausentes |

Reconstruibles con trabajo/cuentas propias (13): D1 reescritura JS, D2 backend 264 endpoints, D3 esquema propio,
D4 Clerk propio, D5 voz (OpenAI+xAI+Inworld), D7 assets, D8 config build/updater, D9 instalador NSIS,
D11 Sentry propio, D12 musica/widgets, D13 OBS, D14 binarios stock, D16 web, D17 WASM stock, D19 tests, D20 infra.
(La tabla D del audit lista 20 piezas; el conteo "13 reconstruibles" del informe incluye D3 como disenables
desde cero y D6-uso; ver 02-desarrollador.md para el desglose exacto por pieza.)

## 7. Discrepancias encontradas (contrato v8 vs material)

1. **5 rutas v6 reclasificadas, no perdidas**: `/v1/client/sync`, `/v1/event`, `/v1/realtime`,
   `/v1/tickets/accept`, `/v1/verify` NO estan en `backend.yaml` porque en el contrato v8 viven en
   otros grupos: C02 (`/v1/client/sync`, clerk), C04 (`/v1/verify` + `/v1/tickets/accept`, clerk,
   una sola entrada con dos URLs), C06, R01/R02 (`/v1/realtime`, realtime). Verificado en contrato.json.
2. **`GET /health` (B263) SI tiene literal en el cliente — la nota v8 es incorrecta**: el contrato y
   RESPUESTAS.md dicen "0 ocurrencias de '/health' en el codigo". Verificado en esta pasada: hay
   **1 ocurrencia** en `fuente/src-main/main.js:76280` — template literal `` `${n.origin}/health` ``
   dentro de `QDe()`, handler IPC `net:diagnose`: sonda el `/health` de CUALQUIER origen que le pase
   el renderer (para diagnosticar `access_unreachable`) y solo devuelve `http_<status>`; el cuerpo
   de la respuesta NO se lee en ningun sitio. La sustancia de v8 (nadie parsea el cuerpo) se mantiene,
   pero el "0 ocurrencias" es falso y el endpoint tiene un lector parcial (status) en main.
3. **main.js beautificado: 77.870 lineas por `wc -l`** (el archivo termina en newline) frente a 77.871
   en RESUMEN-contrato.json: discrepancia de 1 linea por metodo de conteo; NO VERIFICADO cual es exacto.
4. **tZ() con URL/clave vacias en la copia entregada**: en `fuente/src-renderer`, la funcion de override
   de migracion beta devuelve literales vacios (redactados en el forense); los valores reales de URL y
   clave de migracion NO estan en el material. NO VERIFICADO.
5. **Correccion huecos a v8**: `xm()` es `Math.round`, no constructor de cabeceras; `tZ` no es la clave
   de migracion beta (es la funcion; la clave es el localStorage `dexter.betaMigration.moved`).
6. **run_vad.py `--help` desactualizado**: dice 684 nodos; el conteo correcto verificado es 689.
7. **VERIFICACION.txt vs conteo grep**: `grep -c '^OK'` devuelve 365 por una linea con espacios en el
   nombre de fichero; el parseo exacto por tabuladores da **364 lineas OK, 364 rutas unicas, 0 duplicados**,
   y la re-verificacion sha256 da 364/364. La cifra correcta es 364.
8. **10 rutas sin resolver en v8** (segun huecos D2): entre ellas el origen de `/health` y la URL remota
   del manifiesto OTA — ambas explicadas ahora por el codigo/trafico (punto 2: `net:diagnose` en
   main.js:76280; manifiesto: `app-update.yml` + `hc` en main.js:69273, `_Ne()` lee la URL R2).
   Quedan como NO VERIFICADO el detalle de las 8 restantes; ver `contrato.md` / `_work_routes.json`.
9. **T01/T02 (Sentry) sin URL literal de envelope, pero con DSN literal**: el path
   `/api/4512100240130048/envelope/` lo construye el SDK; lo que SI esta literal en
   `fuente/src-main/main.js:66908` es el DSN completo (host + project id; valor NO reproducido).
   U05 (Keygen): host `api.keygen.sh` literal en main.js:48711 (clase KeygenProvider, linea 48714).
   T03 (Clerk telemetry): `clerk-telemetry.com` 1 ocurrencia en el renderer; la URL completa se
   construye dinamicamente. C03 (`accounts.dexterai.org/user`): 0 ocurrencias — la URL viene del
   environment de Clerk en runtime, no de un literal.

## 8. Archivos de esta spec

- `~/workspace/dexter-clon/spec/endpoints.json` — 289 endpoints con metodo, ruta, grupo, estado,
  call site, headers, body/respuesta (origen observado vs inferido) y chequeo literal en el JS.
- `~/workspace/dexter-clon/spec/entidades.json` — 39 entidades RECONSTRUIDAS con campos y tipos.
- `~/workspace/dexter-clon/spec/ota.json` — manifiesto OTA 3.3.7, 364 archivos verificados, R2, Ed25519.
- `~/workspace/dexter-clon/spec/cliente.json` — base URL, headers, 20 hosts, puntos de redireccion a localhost.
- `~/workspace/dexter-clon/spec/resumen-inventario.md` — este archivo.
- Generador re-ejecutable: `~/workspace/dexter-clon/spec/build_spec.py`.
