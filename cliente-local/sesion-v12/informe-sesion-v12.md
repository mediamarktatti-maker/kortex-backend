# Sesión v12 del clon Dexter — cliente packed contra el clon v11 (regresión de integración)

Fecha: 2026-12-06, 12:11:40–12:18:05 UTC (13:11:40–13:18:05 CET).
Trabajo en `~/workspace/dexter-clon/cliente-local/sesion-v12/`.
Base: `informe-v11.md` entero, `ENTRADA-v12.md` (bloque 2),
`cliente-local/sesion-v10/informe-sesion-v10.md`,
`cliente-local/sesion-v3/informe-sesion-v3.md` + adenda,
`informe-trigger-manifiesto-v4.md`.

## Veredicto

**VERIFICADO — sin regresión.** El cliente packed 3.5.3 contra el clon
v11 (feed `.../prod`, 180 s, passthrough) reproduce el patrón conocido
al completo: manifiesto OTA ×2 con `main_mismatch` byte-idéntico al
real, 1 POST `/v1/desktop/ui-updates` → 200 con el body real,
1 POST `/v1/access/status` → 200, 48 B exactos, y silencio posterior
(≥189 s). Los parches P1–P5 no cambian ningún comportamiento observable
del cliente: el `electron.log` es línea por línea el mismo que
V4-trigger y V10-passthrough (113 líneas; multiset idéntico, solo
desplazamientos de intercalado del ruido asíncrono), el `proxy.ndjson`
es evento por evento el mismo (7 eventos), y no hay ninguna petición
nueva ni a `latest.yml` ni a ninguna otra ruta. **No se propone ningún
parche.** Además, la lección de método de v10 queda cerrada: esta vez
el `run-sesion` sí hace `cd` a `sesion-v3` y la línea `.envlocal` es
ahora byte-idéntica a la de V4 (en v10 difería en la ruta).

## 0. Montaje (mismo procedimiento que v10, con las dos lecciones aplicadas)

- **Cliente packed** `sesion-v3/packed/` (sin tocar): runtime Electron
  30.5.1 + binario `Dexter` + `app.asar` parcheado a 127.0.0.1:18084
  (base backend vía proxy). `app-update.yml` cambiado a
  `http://127.0.0.1:18083/prod` para la sesión y **restaurado después**
  (`diff` contra `app-update.yml.v12-backup` limpio, ver §6).
- **Clon v11** en 18083, `server.py` md5
  `2ec63a5a22aa5c226c09bfe913fa22b0` (verificado al arrancar y al final,
  **sin editar**), `VERSION dexter-clon-backend-v11`, router 299/299,
  DB propia `sesion-v12/clon-sesion-v12.db` (no se tocó
  `clon-sesion-v10.db` ni `clon-sesion-v3.db`). Log con timestamps de
  ms en `logs/clon-sesion-v12.log` (fichero propio).
- **Clon arrancado en primer plano de `muse.exec`** (sesión
  `proc_963607e1d1de`), sin `nohup … &` — lección de método de v10
  aplicada; parado al final con `process.kill` (SIGTERM, ver §6).
- **Proxy** `sesion-v3/proxy.py` en 18084, escenario
  `passthrough.json` (`{"access": []}`), sin shim. Xvfb :99.
  userData fresco (`~/.config/Dexter` borrado antes del run; copia
  previa en `logs/V12-passthrough/userdata-prev/`).
- **Sin mitmproxy**: v3 no lo usó (proxy propio `proxy.py`); tampoco
  esta sesión.
- **`run-sesion-v12.sh` hace `cd` a `sesion-v3`** antes de lanzar
  Electron (lección v10): `main.js` resolvió `.env.local` respecto a
  `sesion-v3/`, igual que en V4 (ver §4).

## 1. Sondas previas a la sesión (12:11:49 UTC, contra el clon v11)

Verificación en vivo de lo que el cliente iba a ver, antes de lanzar
Electron (las 6 sondas quedaron fuera de la ventana de la sesión y no
contaminan sus conteos; la ventana RL de 60 s se dejó expirar — el run
esperó hasta las 12:13:30 antes de arrancar):

| GET/POST | Status | Bytes | Cabeceras relevantes |
|---|---|---|---|
| `GET /prod/renderer/manifest.json` | 200 | 65.621 | md5 `236079a2…` = sobre real (`datos/manifest-envelope.json`); sin `x-*` (feed OTA, `api_headers=False`) |
| `POST /v1/access/status` (cuerpo inválido) | 400 `bad_body` | 31 | `x-ratelimit-limit: 600`, `remaining: 599`, `reset: 60` |
| `GET /prod/latest.yml` | 200 | 357 | md5 `6295a226…` = `datos/latest.yml.real`; `Content-Type: application/yaml`, ETag y Last-Modified reales |
| `POST /v1/desktop/ui-updates` (`{}`) | 400 `VALIDATION_FAILED` + `issues[]` | 1.167 | **sin** `x-ratelimit-*` (correcto: clase de validación sin RL) |
| `OPTIONS /v1/access/status` (sin `Origin`) | **400** `Invalid Preflight Request` | 25 `text/plain` | **P3 aplicado** (v10: este caso no se sondó; en v8 era 204) |
| `POST /v1/screen-watchtest` | **404** NestJS exacto | 92 | **P2 aplicado**: `{"message":"Route POST:/v1/screen-watchtest not found","error":"Not Found","statusCode":404}` |

Observación de log (solo log del servidor, sin efecto en el cable):
la sonda P2 dejó **3 líneas** en el log del clon para 1 sola petición
(`POST /v1/screen-watchtest` a las 12:11:49.420 y dos
`None /v1/screen-watchtest` a las .421/.423). El `curl` recibió
exactamente una respuesta 404 de 92 B con el cuerpo exacto; el
triple-log es cosmético del `log_message` del clon
(`server.py:786`, se dispara por cada `send_response`). No afecta al
cliente ni a ningún veredicto; no se propone parche (ver §7).

## 2. Sesión V12-passthrough — cronología (180 s, 12:13:30–12:16:49 UTC)

Electron vivo en los 12 muestreos; fin limpio (`SESION
V12-passthrough TERMINADA`, exit 0). Proxy: 7 eventos (idéntico a
V4-trigger y V10). Clon: 5 líneas en la ventana de la sesión.

| Evento | Hora UTC (ms) | Desde proxy_start | Observación |
|---|---|---|---|
| proxy_start (`t_mono` 0) | 12:13:30.276 | 0,000 s | — |
| Electron spawn (pid 37842) | ~12:13:34 | ~+3,7 s | precisión de segundo en `run.log` |
| **1ª consulta manifiesto** | **12:13:38.576** | +8,300 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| `POST ui-updates` → 200 | 12:13:38.639 (proxy) | +8,363 s | **+63 ms** tras el 1er manifiesto (v3: 38–40 ms; v10: +40 ms; ver nota) |
| `POST access/status` → 200 | 12:13:39.446 (proxy) | +9,170 s | 115,7 ms; OPTIONS 204 previo (1,8 ms) |
| **2ª consulta manifiesto** | **12:13:57.046** | +26,770 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| **Gap 1ª → 2ª** | | | **18,470 s** |
| Fin de sesión | 12:16:49 | +199 s | silencio total desde las 12:13:39.563 (≥189 s) |

Nota sobre el +63 ms: el `ui-updates` llegó 63 ms después del 1er
manifiesto frente a 38–40 ms en v3 y 40 ms en v10. Es temporización del
cliente bajo Xvfb (el orden de eventos y el contenido son idénticos:
mismo POST, mismo 200, mismo body real); la latencia del POST en sí
fue 180,2 ms (v4: 403,7 ms; v10: 287,5 ms) y varía igual en cada
sesión. No es una desviación del clon.

Modelo del disparador (v4, confirmado): `INe` inferido = 2ª consulta
− 20,000 s = **12:13:37.046**; foco − `INe` = 38,576 − 37,046 =
**1,530 s**, dentro del rango observado en v3/v4 [0,85 s, 1,73 s].
Gap predicho 20 − 1,530 = **18,470 s = gap medido exacto**. El
manifiesto 1 llegó ~+4,6 s tras el spawn (v10: +5,6 s; v3: +2,5–3,6 s):
foco de ventana algo más lento bajo Xvfb en este arranque; el modelo
lo absorbe entero (la varianza es foco−`INe`, no el clon).

### Serie completa (12 sesiones con patrón ×2)

| Sesión | Gap 1ª → 2ª |
|---|---|
| Run real (captura total) | 19,5 s |
| P1 / R1 / R3 (v3, feed `.../updater`) | 19,15 s / 18,27 s |
| P2 / P2b (shim, feed `.../prod`) | 18,76 s / 18,79 s |
| P1-repeat / R3b / R3c / R5 (v3) | 18,84 s / 18,93 s / 18,73 s / 19,04 s |
| V4-trigger (v3, feed `.../prod`) | 19,147 s |
| V10-passthrough (v8, feed `.../prod`) | 18,603 s |
| **V12-passthrough (v11, feed `.../prod`)** | **18,470 s** |

Rango 18,27–19,50 s en 12 sesiones. V12 cae dentro del rango.

## 3. Verificaciones pedidas (una por una)

### 3.1 Manifiesto OTA ×2 + `main_mismatch` idéntico al real — SÍ

- 2 consultas, ambas `GET /prod/renderer/manifest.json` → 200,
  65.621 B (sobre firmado, md5 verificado en §1).
- `electron.log`, única línea `[ota]` (línea 47):
  `[ota] UI update doesn't fit this app { id: 'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }` —
  **byte a byte idéntico al run contra el backend real** y a P2/P2b/V4/V10.
  La 2ª consulta no re-loguea (dedup por `release.id:event`, v4 §2).
- `renderer-ota/state.json` final:
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`
  — idéntico a V4 y V10.

### 3.2 `POST /v1/access/status` → 200, 48 B exactos, silencio — SÍ

- Proxy: 1 OPTIONS (204, 1,8 ms) + 1 POST → **200 en 115,7 ms** a las
  12:13:39.446. **Ningún otro POST en los ~189 s restantes.**
- Cuerpo en cable verificado en vivo post-sesión (sonda con el
  `device_id` real de la sesión contra el clon v11, misma ruta):
  `HTTP/1.1 200`, `Content-Length: 48`,
  `{"ok":true,"unlocked":true,"gate_enabled":false}` (48 B exactos).
  La fila `sesion_acceso` nº 1 de la sesión (12:13:39.448Z,
  `device_id 07d4b22b…`, mismo id estable que P2b–R5/V4/V10) guarda el
  cuerpo re-serializado con espacios (53 B en la columna `data`):
  es el formato de log de la BD, no el cuerpo en cable — el cuerpo en
  cable es compacto por `_send_json` (`server.py:793`,
  `separators=(",", ":")`). La sonda post-sesión insertó una fila nº 2
  (12:17:22Z); **borrada después** y conteo verificado de nuevo en 1
  fila (ver §6). `unlocked: true`, `gate_enabled: false` como en v3/v10.
- P1 no afecta a esta ruta: el cuerpo del cliente es válido y no toca
  ninguno de los 14 pares con marca `"ausente"`.

### 3.3 `POST /v1/desktop/ui-updates` con el body real → 200 — SÍ

- Proxy: 1 POST → **200 en 180,2 ms** a las 12:13:38.639. Solo uno
  (el 2º manifiesto no genera otro: dedup por `release.id:event`).
- Fila `evento_telemetria` nº 1 (12:13:38.668Z), body real completo
  (6 campos + evento `seen`/`main_mismatch`), idéntico en estructura
  al de P2/P2b/V4/V10:

```json
{"install_id": "07d4b22b76fb544e624ae7960ccdea9d", "app_version": "3.5.3",
 "platform": "linux", "arch": "x64", "channel": "prod",
 "events": [{"event": "seen", "at": "2026-12-06T12:13:38.588Z",
   "release": {"id": "prod-20261121T053940Z-ef84e45", "channel": "prod",
     "app_version": "3.3.7", "built_at": "2026-11-21T05:39:40.963Z",
     "commit": "ef84e457599aa24f314e94df9d90b418eab45f75",
     "files": 364, "bytes": 52408703},
   "reason": "main_mismatch", "data": {"fits": false}}]}
```

`install_id` == `device_id` del `access/status` de la misma sesión.
`bytes` 52.408.703 coincide con la descarga OTA.

### 3.4 Cabeceras `x-ratelimit-*` y parches P1–P5: sin regresión — SÍ

- **El clon las emite** (verificado en cable, §1 y sonda post-sesión):
  `access/status` 200 → `x-ratelimit-limit: 600` (+ `remaining`/
  `reset` según ventana); `access/status` 400 `bad_body` → 600/599/60;
  `ui-updates` 400 de validación → sin RL (clase exenta).
- **El proxy las reenvía**: `proxy.py` reenvía TODAS las cabeceras de
  respuesta salvo las hop-by-hop. El cliente recibió por tanto las
  mismas cabeceras que el clon emitió.
- **El cliente no reacciona a ellas**: 1 solo POST `access/status`,
  200, silencio ≥189 s; 1 solo `ui-updates`; manifiesto ×2 con el gap
  del modelo; cero líneas nuevas de error o reintento en `electron.log`
  (ver §4). El cliente no lee `x-ratelimit-*` y el comportamiento en
  vivo lo confirma.
- **P1** (validación `invalid_value` en ausente solo en 14 pares):
  ningún cuerpo del cliente toca esos pares; `ui-updates` y
  `access/status` responden 200 como en v10. Sin efecto observable.
- **P2** (404 NestJS en `/v1/*` fuera del router): el cliente no pide
  ninguna ruta desconocida; la única 404 NestJS fue mi sonda
  pre-sesión. Sin efecto observable.
- **P3** (OPTIONS sin `Origin` → 400): el preflight del cliente
  lleva `Origin` (Chromium) y dio 204 en 1,8 ms, como en v10. El 400
  solo se dispara sin `Origin`, caso que el cliente no produce. Sin
  efecto observable. (CORS con `Origin` sigue NO VERIFICADO, como en
  v11.)
- **P4** (W01 → 404 vacío): el cliente no pide
  `/v1/designer/a/{id}` en esta sesión. Sin efecto observable.
- **P5** (404 HTML de R2 para fichero desconocido del updater): el
  cliente no pide ningún fichero OTA (el manifiesto no encaja, no hay
  descarga). Sin efecto observable.
- **Matiz honesto (NO VERIFICADO directo, igual que en v10)**:
  `proxy.ndjson` no registra cabeceras de respuesta, así que los
  valores exactos `remaining`/`reset` que recibió el cliente no quedan
  en ningún log. Lo inferido por mecanismo: el hit del cliente fue el
  primero de una ventana fresca (las sondas de las 12:11:49 expiraron
  a las 12:12:49 y el run esperó hasta las 12:13:30) → `remaining:
  599`, `reset: 60`. La sonda post-sesión dio `remaining: 599,
  reset: 60` porque su ventana también era fresca (la del cliente
  expiró a las 12:14:39); coherente con el mecanismo, no es el valor
  del cliente.

### 3.5 `latest.yml` real 3.5.3 en el feed — sin efecto en el cliente (esperado)

- **Ninguna petición a `latest.yml` llegó al clon durante la sesión**
  (log del clon: solo las 5 líneas de §2; la única `GET
  /prod/latest.yml` es mi sonda de las 12:11:49, pre-sesión).
  `electron-updater` en Linux sin AppImage no emite la petición
  (`APPIMAGE env is not defined, current application is not an
  AppImage` en el log, igual que en v3/v4/v10 y que en el run real).
  El `latest.yml` real 3.5.3 (357 B, servido por el clon v11) queda
  verificado en cable (§1) pero **no ejercitado por el cliente en
  Linux** — idéntico al real. Sin discrepancia.

## 4. Comparación línea por línea del log del cliente vs v3/v4 y v10

`electron.log`: **113 líneas en V12, 113 en V4-trigger, 113 en
V10-passthrough.** Normalización aplicada: prefijo Chromium
`[pid:MMDD/HHMMSS.micro:LEVEL:fuente(line)]` eliminado, ruta de
`.env.local` normalizada (los ficheros `diff-electron-*.txt` quedan
en `logs/`).

- **Multiset idéntico (orden ignorado)**: `diff` de las líneas
  ordenadas entre V4 y V12 = **0 líneas**; entre V10 y V12 = **0
  líneas**. Mismo contenido, sin líneas nuevas ni faltantes.
- **Diff ordenado V4 vs V12 (14 líneas)**: solo desplazamientos de
  intercalado del mismo ruido asíncrono: 1 línea `bus.cc(407) Failed
  to connect to the bus` (líneas 17/18), 2 líneas `dri3`/
  `InitializeSandbox()` (líneas 23–24 vs 30–31) y 1 línea
  `AttributionReportingCrossAppWeb` (líneas 34/42). Las mismas líneas
  en distinto orden. No es una desviación.
- **Diff ordenado V10 vs V12 (20 líneas)**: los mismos
  desplazamientos anteriores, más `[updater] checking (startup)` +
  `APPIMAGE env is not defined…` desplazadas 3 líneas (36–37 en V10,
  39–40 en V12) y otra `AttributionReportingCrossAppWeb`. Mismo
  contenido. No es una desviación.
- **La diferencia cosmética de v10 queda CERRADA**: la línea
  `[main] .envlocal not found at …` es ahora byte-idéntica a V4
  (`/home/hatch/workspace/dexter-clon/cliente-local/sesion-v3/.env.local`,
  línea 4 en ambas), porque `run-sesion-v12.sh` hace `cd` a
  `sesion-v3`. En v10 decía `/home/hatch/.env.local`. El fichero no
  existe en ningún caso; el resultado ("not found") es idéntico.
- Todo lo demás idéntico línea por línea, incluido el ruido conocido:
  `uiohook-napi`/`libXtst.so.6`, `Failed to load image …
  electron-vite.svg`, ALSA sin tarjeta, `Sentry SDK failed…`, 8
  `handshake failed` TLS a `clerk.dexterai.org` (login bloqueado por
  TLS externo, como siempre), `Error: ClerkJS: Network error…`,
  `[boot] no screen claimed the window; revealing anyway`,
  `[music] PLAYER_RELOAD { reason: 'youtube_api_blocked' }`,
  `[orb] launch landing ended: widget window closed`.

`proxy.ndjson`: **7 eventos en V12, 7 en V4-trigger, 7 en
V10-passthrough**, misma secuencia (`proxy_start`, `ui-updates`
req/resp 200, OPTIONS req/resp 204, `access/status` req/resp 200).
Latencias: `ui-updates` 180,2 ms (V4: 403,7 ms; V10: 287,5 ms),
`access/status` 115,7 ms (V4: 152,5 ms; V10: 149,3 ms), OPTIONS 1,8 ms
(V4: 1,8 ms; V10: 2,3 ms) — latencias de loopback, sin significado.

**Líneas nuevas, errores nuevos o reintentos nuevos: ninguno.**
Cero POSTs extra, cero `GET /health` de diagnóstico (el gate nunca
llegó a `"unreachable"`), cero errores CORS (passthrough, sin
inyección), cero `[ota]` salvo el `main_mismatch` esperado.

## 5. Qué quedó NO VERIFICADO (sin cambios respecto a v3/v4/v10)

- Manifiesto que ENCAJE + descarga `SNe` de 364 ficheros: imposible
  sin la clave privada Ed25519 de Dexter.
- `electron-updater` en Linux: sin discrepancia (no se consulta el
  `latest.yml` ni en real ni en clon).
- Login Clerk, voz realtime/STT/TTS: sin cambios respecto a v3.
- Valores exactos `x-ratelimit-remaining`/`reset` recibidos por el
  cliente: inferidos por mecanismo (ventana fresca → 599/60), no
  registrados en log (ver §3.4).
- `latest.yml` real ejercitado por el cliente: solo posible en
  Windows/macOS (en Linux el updater no lo pide).
- CORS con `Origin` (P3 solo cubre el caso sin `Origin`; el sondeo se
  hizo sin `Origin`).

## 6. Limpieza final (verificada 12:18 UTC)

- 0 procesos Electron/Xvfb/proxy/clon/probe propios; puertos 18083,
  18084, 18085, 18086 libres (`ss` limpio).
- `server.py` intacto, md5 `2ec63a5a22aa5c226c09bfe913fa22b0`
  (igual al inicio y al final; **no editado**).
- `app-update.yml` restaurado a `.../updater` (`diff` contra
  `app-update.yml.v12-backup` limpio).
- `clon-sesion-v12.db`: 1 `sesion_acceso` (la del cliente), 1
  `evento_telemetria` (el `ui-updates` real). La fila nº 2 de mi sonda
  post-sesión fue borrada y el conteo re-verificado en 1.
- v1–v11 y captura-total intactos (no se tocó nada fuera de
  `sesion-v12/` salvo el `app-update.yml` temporal, ya restaurado).

## 7. Propuestas para el clon

**Ninguna.** No hay desviación que parchear. Observación sin parche
(§1): la ruta 404 NestJS (P2) deja 3 líneas en el log del clon por
petición (2 con método `None`, del `log_message` en `server.py:786`
al dispararse por cada `send_response`); es solo ruido en stderr del
servidor, invisible en el cable y en el cliente. Si el coordinador lo
considera, es un ajuste de log de una línea, no un parche de
fidelidad — no lo propongo como diff porque la tarea es regresión de
integración y el comportamiento en cable es exacto.

## 8. Artefactos (`~/workspace/dexter-clon/cliente-local/sesion-v12/`)

- `informe-sesion-v12.md` (este archivo).
- `run-sesion-v12.sh`, `start-clon-v12.sh`, `app-update.yml.v12-backup`.
- `clon-sesion-v12.db` — BD de la sesión: 1 `sesion_acceso`, 1
  `evento_telemetria`.
- `logs/clon-sesion-v12.log` — log del clon con timestamps de ms
  (incluye las 6 sondas pre-sesión 12:11:49 y la sonda post-sesión
  12:17:22).
- `logs/probes-v12.txt` — salida completa de las 6 sondas previas.
- `logs/V12-passthrough/` — `electron.log` (113 líneas),
  `proxy.ndjson` (7 eventos), `run.log`, `xvfb.log`, `inicio/fin.txt`,
  `userdata-prev/`, `userdata-files.txt`, `proxy.log`.
- `logs/diff-electron-v4-vs-v12.txt`,
  `logs/diff-electron-v10-vs-v12.txt`,
  `logs/diff-electron-v4-vs-v12-sorted.txt` (0 líneas: multiset
  idéntico) — diffs normalizados del log del cliente.
