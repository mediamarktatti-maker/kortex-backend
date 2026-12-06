# Sesión v15 del clon Dexter — cliente packed contra el clon v14 (regresión de integración)

Fecha: 2026-12-06, 12:53:16–12:56:36 UTC (13:53:16–13:56:36 CET).
Trabajo en `~/workspace/dexter-clon/cliente-local/sesion-v15/`.
Base: `informe-v14.md` entero, `chunked-desync-v14.md`,
`s200-tercera-ventana-v14.md`, `ENTRADA-v15.md` (bloque 1),
`cliente-local/sesion-v12/informe-sesion-v12.md`,
`cliente-local/sesion-v10/informe-sesion-v10.md`.

## Veredicto

**VERIFICADO — sin regresión.** El cliente packed 3.5.3 contra el clon
v14 (feed `.../prod`, 180 s, passthrough) reproduce el patrón conocido
al completo: manifiesto OTA ×2 con `main_mismatch` byte-idéntico al
real, 1 POST `/v1/desktop/ui-updates` → 200 con el body real,
1 POST `/v1/access/status` → 200, 48 B exactos, y silencio posterior
(≥189 s). Los cambios v13/v14 en la capa HTTP (log_message no-op,
drenaje de cuerpo no leído Content-Length, decodificación chunked
RFC 9112 en `_read_body` + drenaje chunked) no cambian ningún
comportamiento observable del cliente: el `electron.log` es línea por
línea el mismo que V4-trigger y V12-passthrough (113 líneas; multiset
idéntico, solo desplazamientos de intercalado del ruido asíncrono), el
`proxy.ndjson` es evento por evento el mismo (7 eventos), y no hay
ninguna petición nueva ni a `latest.yml` ni a ninguna otra ruta.
**No se propone ningún parche.** Además, la sonda chunked previa
verifica en vivo que `_read_body` v14 decodifica chunked
correctamente (200, 48 B), y el log del clon es ahora exactamente
1 línea por petición real: la sonda 404 NestJS dejó 1 línea (en v12
dejaba 3), confirmando el fix de log de v13 en vivo.

## 0. Montaje (mismo procedimiento que v10/v12)

- **Cliente packed** `sesion-v3/packed/` (sin tocar): runtime Electron
  30.5.1 + binario `Dexter` + `app.asar` parcheado a 127.0.0.1:18084
  (base backend vía proxy). `app-update.yml` cambiado a
  `http://127.0.0.1:18083/prod` para la sesión y **restaurado después**
  (`diff` contra `app-update.yml.v15-backup` limpio, ver §6).
- **Clon v14** en 18083, `server.py` md5
  `f73f9fb49934fa6a0d972e8b5a6b2048` (verificado al arrancar y al final,
  **sin editar**), `VERSION dexter-clon-backend-v14`, router 299/299,
  DB propia `sesion-v15/clon-sesion-v15.db` (no se tocó
  `clon-sesion-v12.db` ni `clon-sesion-v10.db` ni `clon-sesion-v3.db`).
  Log con timestamps de ms en `logs/clon-sesion-v15.log` (fichero propio).
- **Clon arrancado en primer plano de `muse.exec`** (sesión
  `proc_20f8bb990216`), sin `nohup … &` — lección de método de v10
  aplicada; parado al final con `process.kill` (SIGTERM, ver §6).
- **Proxy** `sesion-v3/proxy.py` en 18084, escenario
  `passthrough.json` (`{"access": []}`), sin shim. Xvfb :99.
  userData fresco (`~/.config/Dexter` borrado antes del run; copia
  previa en `logs/V12-passthrough/userdata-prev/`).
- **Sin mitmproxy**: v3 no lo usó (proxy propio `proxy.py`); tampoco
  esta sesión.
- **`run-sesion-v15.sh` hace `cd` a `sesion-v3`** antes de lanzar
  Electron (lección v10): `main.js` resolvió `.env.local` respecto a
  `sesion-v3/`, igual que en V4 y V12 (ver §4).
- Matiz cosmético de método: el `sed v12→v15` sobre el run-sesion
  no renombró el literal `NOMBRE="V12-passthrough"` (mayúscula V),
  así que el directorio de logs de esta sesión es
  `logs/V12-passthrough/` y su cabecera dice "V12-passthrough"
  aunque el clon es v14. No afecta a ningún resultado; para v16
  renombrar `NOMBRE` a `V16-passthrough` en el script.

## 1. Sondas previas a la sesión (12:51:50–12:52:08 UTC, contra el clon v14)

Verificación en vivo de lo que el cliente iba a ver, antes de lanzar
Electron (las sondas quedaron fuera de la ventana de la sesión y no
contaminan sus conteos; la ventana RL de 60 s se dejó expirar — el run
esperó hasta las 12:53:15 antes de arrancar):

| GET/POST | Status | Bytes | Cabeceras relevantes |
|---|---|---|---|
| `GET /prod/renderer/manifest.json` | 200 | 65.621 | md5 `236079a2…` = sobre real (`datos/manifest-envelope.json`); sin `x-*` (feed OTA, `api_headers=False`) |
| `POST /v1/access/status` (cuerpo inválido) | 400 `bad_body` | 31 | `x-ratelimit-limit: 600`, `remaining: 598`, `reset: 50` (598 porque mi curl previo de las 12:51:50 consumió 1 hit en la misma ventana) |
| `GET /prod/latest.yml` | 200 | 357 | md5 `6295a226…` = `datos/latest.yml.real`; `Content-Type: application/yaml`, ETag y Last-Modified reales |
| `POST /v1/desktop/ui-updates` (`{}`) | 400 `VALIDATION_FAILED` + `issues[]` | 1.167 | **sin** `x-ratelimit-*` (correcto: clase de validación sin RL) |
| `OPTIONS /v1/access/status` (sin `Origin`) | **400** `Invalid Preflight Request` | 25 `text/plain` | P3 (v11) sigue aplicado |
| `POST /v1/screen-watchtest` | **404** NestJS exacto | 92 | P2 (v11) sigue aplicado: `{"message":"Route POST:/v1/screen-watchtest not found","error":"Not Found","statusCode":404}` |
| `POST /v1/access/status` cuerpo válido **chunked** (sonda nueva, ejercita `_read_body` v14) | **200** | **48** | `{"ok":true,"unlocked":true,"gate_enabled":false}` (48 B exactos); RL 600/597/50 |

Observación de log — **el fix de v13 verificado en vivo**: la sonda
P2 dejó **1 sola línea** en el log del clon para 1 sola petición
(`POST /v1/screen-watchtest` a las 12:52:08.382). En v12 dejaba 3
líneas (2 con método `None`, del `log_message` en `server.py:786`).
El log completo de las sondas es 1 línea por petición real (8
peticiones, 8 líneas, más la línea de arranque). Sin efecto en el
cable; es el comportamiento de log pedido en v13.

## 2. Sesión V15-passthrough — cronología (180 s, 12:53:16–12:56:36 UTC)

Electron vivo en los 12 muestreos; fin limpio (`SESION
V12-passthrough TERMINADA` — nombre cosmético, ver §0 — exit 0).
Proxy: 7 eventos (idéntico a V4-trigger, V10 y V12). Clon: 5 líneas
en la ventana de la sesión.

| Evento | Hora UTC (ms) | Desde proxy_start | Observación |
|---|---|---|---|
| proxy_start (`t_mono` 0) | 12:53:16.960 | 0,000 s | — |
| Electron spawn (pid 47236) | ~12:53:20 | ~+3,0 s | precisión de segundo en `run.log` |
| **1ª consulta manifiesto** | **12:53:25.899** | +8,939 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| `POST ui-updates` → 200 | 12:53:25.932 (proxy) | +8,972 s | **+33 ms** tras el 1er manifiesto (v3: 38–40 ms; v10: +40 ms; v12: +63 ms) |
| `POST access/status` → 200 | 12:53:26.599 (proxy) | +9,639 s | 203,4 ms; OPTIONS 204 previo (1,6 ms) |
| **2ª consulta manifiesto** | **12:53:44.679** | +27,719 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| **Gap 1ª → 2ª** | | | **18,780 s** |
| Fin de sesión | 12:56:36 | +199 s | silencio total desde las 12:53:26.603 (≥189 s) |

Nota sobre el +33 ms: el `ui-updates` llegó 33 ms después del 1er
manifiesto frente a 38–40 ms en v3, 40 ms en v10 y 63 ms en v12. Es
temporización del cliente bajo Xvfb (el orden de eventos y el
contenido son idénticos: mismo POST, mismo 200, mismo body real); la
latencia del POST en sí fue 224,8 ms (v4: 403,7 ms; v10: 287,5 ms;
v12: 180,2 ms) y varía igual en cada sesión. No es una desviación
del clon.

Modelo del disparador (v4, confirmado): `INe` inferido = 2ª consulta
− 20,000 s = **12:53:24.679**; foco − `INe` = 25,899 − 24,679 =
**1,220 s**, dentro del rango observado en v3/v4 [0,85 s, 1,73 s].
Gap predicho 20 − 1,220 = **18,780 s = gap medido exacto**. El
manifiesto 1 llegó ~+5,9 s tras el spawn (v10: +5,6 s; v12: +4,6 s;
v3: +2,5–3,6 s): foco de ventana algo más lento bajo Xvfb en este
arranque; el modelo lo absorbe entero (la varianza es foco−`INe`,
no el clon).

### Serie completa (13 sesiones con patrón ×2)

| Sesión | Gap 1ª → 2ª |
|---|---|
| Run real (captura total) | 19,5 s |
| P1 / R1 / R3 (v3, feed `.../updater`) | 19,15 s / 18,27 s |
| P2 / P2b (shim, feed `.../prod`) | 18,76 s / 18,79 s |
| P1-repeat / R3b / R3c / R5 (v3) | 18,84 s / 18,93 s / 18,73 s / 19,04 s |
| V4-trigger (v3, feed `.../prod`) | 19,147 s |
| V10-passthrough (v8, feed `.../prod`) | 18,603 s |
| V12-passthrough (v11, feed `.../prod`) | 18,470 s |
| **V15-passthrough (v14, feed `.../prod`)** | **18,780 s** |

Rango 18,27–19,50 s en 13 sesiones. V15 cae dentro del rango.

## 3. Verificaciones pedidas (una por una)

### 3.1 Manifiesto OTA ×2 + `main_mismatch` idéntico al real — SÍ

- 2 consultas, ambas `GET /prod/renderer/manifest.json` → 200,
  65.621 B (sobre firmado, md5 verificado en §1).
- `electron.log`, única línea `[ota]`:
  `[ota] UI update doesn't fit this app { id: 'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }` —
  **byte a byte idéntico al run contra el backend real** y a P2/P2b/V4/V10/V12.
  La 2ª consulta no re-loguea (dedup por `release.id:event`, v4 §2).
- `renderer-ota/state.json` final:
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`
  — idéntico a V4, V10 y V12.

### 3.2 `POST /v1/access/status` → 200, 48 B exactos, silencio — SÍ

- Proxy: 1 OPTIONS (204, 1,6 ms) + 1 POST → **200 en 203,4 ms** a las
  12:53:26.599. **Ningún otro POST en los ~189 s restantes.**
- Cuerpo en cable verificado en vivo post-sesión (sonda con el
  `device_id` real de la sesión contra el clon v14, misma ruta):
  `HTTP/1.1 200`, `Content-Length: 48`,
  `{"ok":true,"unlocked":true,"gate_enabled":false}` (48 B exactos);
  RL `600/599/60` (ventana fresca). La sonda post-sesión insertó una
  fila; **borrada después** y conteo verificado de nuevo en 1 fila
  (ver §6). La fila `sesion_acceso` nº 2 de la sesión (12:53:26.601Z,
  `device_id 07d4b22b…`, mismo id estable que P2b–R5/V4/V10/V12) guarda
  el cuerpo re-serializado con espacios (53 B en la columna `data`):
  es el formato de log de la BD, no el cuerpo en cable — el cuerpo en
  cable es compacto por `_send_json` (`separators=(",", ":")`).
  `unlocked: true`, `gate_enabled: false` como en v3/v10/v12.
- La fila nº 1 de la BD era mi sonda chunked pre-sesión (12:52:08.420Z,
  mismo `device_id`); **borrada** y conteo re-verificado en 1 (ver §6).

### 3.3 `POST /v1/desktop/ui-updates` con el body real → 200 — SÍ

- Proxy: 1 POST → **200 en 224,8 ms** a las 12:53:25.932. Solo uno
  (el 2º manifiesto no genera otro: dedup por `release.id:event`).
- Fila `evento_telemetria` nº 1 (12:53:25.956Z), body real completo
  (6 campos + evento `seen`/`main_mismatch`), idéntico en estructura
  al de P2/P2b/V4/V10/V12:

```json
{"install_id": "07d4b22b76fb544e624ae7960ccdea9d", "app_version": "3.5.3",
 "platform": "linux", "arch": "x64", "channel": "prod",
 "events": [{"event": "seen", "at": "2026-12-06T12:53:25.913Z",
   "release": {"id": "prod-20261121T053940Z-ef84e45", "channel": "prod",
     "app_version": "3.3.7", "built_at": "2026-11-21T05:39:40.963Z",
     "commit": "ef84e457599aa24f314e94df9d90b418eab45f75",
     "files": 364, "bytes": 52408703},
   "reason": "main_mismatch", "data": {"fits": false}}]}
```

`install_id` == `device_id` del `access/status` de la misma sesión.
`bytes` 52.408.703 coincide con la descarga OTA.

### 3.4 Cambios v13/v14 de la capa HTTP: sin regresión — SÍ

- **v13 (log_message no-op + drenaje Content-Length)**: el log del
  clon en la ventana de la sesión es exactamente 5 líneas para 5
  peticiones reales (2 manifiestos, ui-updates, OPTIONS,
  access/status) — 1 línea por petición, sin duplicados ni líneas
  `None`. La sonda 404 pre-sesión dejó 1 línea (v12: 3). El drenaje
  no cambia el cable: el cliente recibió los mismos 200/204/48 B
  que contra v11/v8.
- **v14 (decodificación chunked RFC 9112 en `_read_body` + drenaje
  chunked)**: la sonda chunked pre-sesión (§1, sonda 7) devolvió
  200 con el body real de 48 B — el cuerpo chunked se decodifica y
  se enruta igual que con Content-Length. El cliente no envía
  chunked (Chromium usa Content-Length en estos POST), así que la
  sesión no ejercita el camino chunked desde el cliente; queda
  verificado por sonda directa en cable, que es el camino que
  cambió.
- **Cabeceras `x-ratelimit-*`**: el clon las emite (verificado en
  cable, §1 y sonda post-sesión: 600/599/60 en ventana fresca);
  el proxy las reenvía (todas salvo hop-by-hop); el cliente no
  reacciona a ellas: 1 solo POST `access/status`, 200, silencio
  ≥189 s; 1 solo `ui-updates`; manifiesto ×2 con el gap del modelo;
  cero líneas nuevas de error o reintento en `electron.log` (ver §4).
- **Matiz honesto (NO VERIFICADO directo, igual que en v10/v12)**:
  `proxy.ndjson` no registra cabeceras de respuesta, así que los
  valores exactos `remaining`/`reset` que recibió el cliente no
  quedan en ningún log. Lo inferido por mecanismo: el hit del
  cliente fue el primero de una ventana fresca (las sondas de las
  12:52:08 expiraron a las 12:53:08 y el run esperó hasta las
  12:53:15) → `remaining: 599`, `reset: 60`. La sonda post-sesión
  dio `remaining: 599, reset: 60` porque su ventana también era
  fresca; coherente con el mecanismo, no es el valor del cliente.

### 3.5 `latest.yml` real 3.5.3 en el feed — sin efecto en el cliente (esperado)

- **Ninguna petición a `latest.yml` llegó al clon durante la sesión**
  (log del clon: solo las 5 líneas de §2; la única `GET
  /prod/latest.yml` del log completo es mi sonda de las 12:52:08,
  pre-sesión; cero `GET /health` en todo el log).
  `electron-updater` en Linux sin AppImage no emite la petición
  (`APPIMAGE env is not defined, current application is not an
  AppImage` en el log, igual que en v3/v4/v10/v12 y que en el run real).
  El `latest.yml` real 3.5.3 (357 B, servido por el clon v14) queda
  verificado en cable (§1) pero **no ejercitado por el cliente en
  Linux** — idéntico al real. Sin discrepancia.

## 4. Comparación línea por línea del log del cliente vs v3/v4, v10 y v12

`electron.log`: **113 líneas en V15, 113 en V4-trigger, 113 en
V10-passthrough, 113 en V12-passthrough.** Normalización aplicada:
prefijo Chromium `[pid:MMDD/HHMMSS.micro:LEVEL:fuente(line)]`
eliminado (`normaliza-electron.py` en `sesion-v15/`); los ficheros
`diff-electron-*.txt` y `electron-*-sorted.txt` quedan en `logs/`.

- **Multiset idéntico (orden ignorado)**: `diff` de las líneas
  ordenadas entre V4 y V15 = **0 líneas**; entre V12 y V15 =
  **0 líneas**; entre V10 y V15 = **1 línea**: la conocida
  `[main] .envlocal not found at /home/hatch/.env.local` (V10) vs
  `.../sesion-v3/.env.local` (V15) — la diferencia cosmética de v10,
  ya cerrada en v12 y que sigue cerrada aquí (la línea V15 es
  byte-idéntica a V4). Mismo contenido, sin líneas nuevas ni faltantes.
- **Diff ordenado V4 vs V15 (5 líneas)**: solo desplazamientos de
  intercalado del mismo ruido asíncrono: 2 líneas `dri3`/
  `InitializeSandbox()` y 1 línea `bus.cc(407) Failed to connect to
  the bus`. Las mismas líneas en distinto orden. No es una desviación.
- **Diff ordenado V12 vs V15 (10 líneas)**: los mismos
  desplazamientos anteriores, más 1 línea `Proxy authentication
  parameters ignored, see bug 16709` y 1 línea
  `AttributionReportingCrossAppWeb`. Mismo contenido. No es una
  desviación.
- Todo lo demás idéntico línea por línea, incluido el ruido conocido:
  `uiohook-napi`/`libXtst.so.6`, `Failed to load image …
  electron-vite.svg`, ALSA sin tarjeta, `Sentry SDK failed…`, 8
  `handshake failed` TLS a `clerk.dexterai.org` (login bloqueado por
  TLS externo, como siempre), `Error: ClerkJS: Network error…`,
  `[boot] no screen claimed the window; revealing anyway`,
  `[music] PLAYER_RELOAD { reason: 'youtube_api_blocked' }`,
  `[orb] launch landing ended: widget window closed`.

`proxy.ndjson`: **7 eventos en V15, 7 en V4-trigger, 7 en
V10-passthrough, 7 en V12-passthrough**, misma secuencia
(`proxy_start`, `ui-updates` req/resp 200, OPTIONS req/resp 204,
`access/status` req/resp 200). Latencias: `ui-updates` 224,8 ms
(V4: 403,7 ms; V10: 287,5 ms; V12: 180,2 ms), `access/status`
203,4 ms (V4: 152,5 ms; V10: 149,3 ms; V12: 115,7 ms), OPTIONS
1,6 ms (V4: 1,8 ms; V10: 2,3 ms; V12: 1,8 ms) — latencias de
loopback, sin significado.

**Líneas nuevas, errores nuevos o reintentos nuevos: ninguno.**
Cero POSTs extra, cero `GET /health` de diagnóstico (el gate nunca
llegó a `"unreachable"`), cero errores CORS (passthrough, sin
inyección), cero `[ota]` salvo el `main_mismatch` esperado.

## 5. Qué quedó NO VERIFICADO (sin cambios respecto a v3/v4/v10/v12)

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
- Camino chunked desde el propio cliente: Chromium no envía chunked
  en estos POST; verificado por sonda directa en cable (§1, sonda 7),
  no por el cliente.

## 6. Limpieza final (verificada 12:57 UTC)

- 0 procesos Electron/Xvfb/proxy/clon/probe propios; puertos 18083,
  18084, 18085, 18086 libres (`ss` limpio).
- `server.py` intacto, md5 `f73f9fb49934fa6a0d972e8b5a6b2048`
  (igual al inicio y al final; **no editado**).
- `app-update.yml` restaurado a `.../updater` (`diff` contra
  `app-update.yml.v15-backup` limpio).
- `clon-sesion-v15.db`: 1 `sesion_acceso` (la del cliente,
  12:53:26.601Z), 1 `evento_telemetria` (el `ui-updates` real).
  Borradas: la fila nº 1 de mi sonda chunked pre-sesión (12:52:08.420Z)
  y la fila de mi sonda post-sesión (12:57:02Z); conteo re-verificado
  en 1 tras cada borrado.
- v1–v14 y captura-total intactos (no se tocó nada fuera de
  `sesion-v15/` salvo el `app-update.yml` temporal, ya restaurado).

## 7. Propuestas para el clon

**Ninguna.** No hay desviación que parchear. Observación de método
(§0): el `run-sesion-v15.sh` heredó `NOMBRE="V12-passthrough"` del
`sed`; para v16 renombrar a `V16-passthrough` al adaptar el script.
No es un parche del clon.

## 8. Artefactos (`~/workspace/dexter-clon/cliente-local/sesion-v15/`)

- `informe-sesion-v15.md` (este archivo).
- `run-sesion-v15.sh`, `start-clon-v15.sh`, `probes-v15.sh`,
  `normaliza-electron.py`, `app-update.yml.v15-backup`.
- `clon-sesion-v15.db` — BD de la sesión: 1 `sesion_acceso`, 1
  `evento_telemetria`.
- `logs/clon-sesion-v15.log` — log del clon con timestamps de ms
  (incluye las 7 sondas pre-sesión 12:51:50–12:52:08 y la sonda
  post-sesión 12:57:02).
- `logs/probes-v15.txt` — salida completa de las 7 sondas previas
  (incluida la sonda chunked).
- `logs/sonda-post-sesion.txt` — sonda de cable post-sesión
  (access/status 200, 48 B).
- `logs/V12-passthrough/` — `electron.log` (113 líneas),
  `proxy.ndjson` (7 eventos), `run.log`, `xvfb.log`, `inicio/fin.txt`,
  `userdata-prev/`, `userdata-files.txt`, `proxy.log`. (Nombre de
  directorio heredado del script, ver §0.)
- `logs/diff-electron-v4-vs-v15.txt`,
  `logs/diff-electron-v12-vs-v15.txt`,
  `logs/electron-V4-trigger-sorted.txt`,
  `logs/electron-V10-passthrough-sorted.txt`,
  `logs/electron-V12-passthrough-sorted.txt`,
  `logs/electron-V15-sorted.txt` (diffs 0 líneas V4/V12, 1 línea
  cosmética V10) — diffs normalizados del log del cliente.
