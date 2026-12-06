# Sesión v10 del clon Dexter — cliente packed contra el clon v8 (regresión de integración)

Fecha: 2026-12-06, 11:37:31–11:40:51 UTC (12:37:31–12:41:51 CET).
Trabajo en `~/workspace/dexter-clon/cliente-local/sesion-v10/`.
Base: `informe-v9.md`, `informe-v8.md`, `informe-v6.md`,
`cliente-local/sesion-v3/informe-sesion-v3.md` + adenda,
`informe-trigger-manifiesto-v4.md`, `ENTRADA-v10.md` (bloque 2).

## Veredicto

**VERIFICADO — sin regresión.** El cliente packed 3.5.3 contra el clon
v8 (feed `.../prod`, 180 s, passthrough) reproduce el patrón conocido
al completo: manifiesto OTA ×2 con `main_mismatch` byte-idéntico al
real, 1 POST `/v1/desktop/ui-updates` → 200 con el body real,
1 POST `/v1/access/status` → 200, 48 B exactos, y silencio posterior
(≥179 s). Las cabeceras nuevas `x-ratelimit-*` del clon v8 no provocan
ningún error, reintento nuevo ni comportamiento distinto: el
`electron.log` es línea por línea el mismo que V4-trigger (113 líneas,
solo 3 diferencias cosméticas), el `proxy.ndjson` es evento por evento
el mismo (7 eventos), y no hay ninguna petición nueva ni a
`latest.yml` ni a ninguna otra ruta. **No se propone ningún parche.**

## 0. Montaje (mismo procedimiento que v3/v4)

- **Cliente packed** `sesion-v3/packed/` (sin tocar): runtime Electron
  30.5.1 + binario `Dexter` + `app.asar` parcheado a 127.0.0.1:18084
  (base backend vía proxy). `app-update.yml` cambiado a
  `http://127.0.0.1:18083/prod` para la sesión y **restaurado después**
  (`diff` contra `app-update.yml.orig` limpio, ver §6).
- **Clon v8** en 18083, `server.py` md5
  `1ce6217fb4d6ce2e378ac34857b1316d` (verificado al arrancar y al final,
  **sin editar**), DB propia `sesion-v10/clon-sesion-v10.db`
  (no se tocó `clon-sesion-v3.db`). Log con timestamps de ms en
  `logs/clon-sesion-v10.log` (fichero propio, no se truncó ningún log
  compartido; lección P-G de la adenda v3 aplicada: log por sesión).
- **Proxy** `sesion-v3/proxy.py` en 18084, escenario
  `passthrough.json` (`{"access": []}`), sin shim. Xvfb :99.
  userData fresco (`~/.config/Dexter` borrado antes del run; copia
  previa en `logs/V10-passthrough/userdata-prev/`).
- **Sin mitmproxy**: v3 no lo usó (proxy propio `proxy.py`); tampoco
  esta sesión.
- **Desviación de método (declarada)**: el clon se arrancó con
  `nohup ./start-clon-v10.sh … &` en un `muse.exec`, contra la regla
  "nunca `setsid nohup … &`". El proceso quedó bajo la sesión
  `proc_7a5e2de3b7ec` del runtime y se paró al final con
  `process.kill` (ver §6: puertos libres, 0 procesos). No afectó a
  ningún resultado; queda registrado para no repetirlo.

## 1. Sondas previas a la sesión (11:35:44–11:35:48 UTC, contra el clon v8)

Verificación en vivo de lo que el cliente iba a ver, antes de lanzar
Electron (las 4 sondas quedaron fuera de la ventana de la sesión y no
contaminan sus conteos; la ventana RL de 60 s se dejó expirar — el run
esperó hasta las 11:37:30 antes de arrancar):

| GET/POST | Status | Bytes | Cabeceras relevantes |
|---|---|---|---|
| `GET /prod/renderer/manifest.json` | 200 | 65.621 | md5 `236079a2…` = sobre real (`datos/manifest-envelope.json`); sin `x-*` (feed OTA, `api_headers=False`, v6) |
| `POST /v1/access/status` (cuerpo inválido) | 400 `bad_body` | 31 | `x-ratelimit-limit: 600`, `remaining: 599`, `reset: 60` |
| `GET /prod/latest.yml` | 200 | 357 | md5 `6295a226…` = `datos/latest.yml.real`; `Content-Type: application/yaml`, ETag y Last-Modified reales |
| `POST /v1/desktop/ui-updates` (`{}`) | 400 `VALIDATION_FAILED` + `issues[]` | — | **sin** `x-ratelimit-*` (correcto v8: clase de validación 57/57 sin RL) |

## 2. Sesión V10-passthrough — cronología (180 s, 11:37:31–11:40:51 UTC)

Electron vivo en los 12 muestreos; fin limpio (`SESION
V10-passthrough TERMINADA`, exit 0). Proxy: 7 eventos (idéntico a
V4-trigger). Clon: 5 líneas en la ventana de la sesión.

| Evento | Hora UTC (ms) | Desde proxy_start | Observación |
|---|---|---|---|
| proxy_start (`t_mono` 0) | 11:37:31.969 | 0,000 s | — |
| Electron spawn (pid 28470) | ~11:37:35 | ~+3,5 s | precisión de segundo en `run.log` |
| **1ª consulta manifiesto** | **11:37:40.583** | +8,614 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| `POST ui-updates` → 200 | 11:37:40.623 (proxy) | +8,654 s | **+40 ms** tras el 1er manifiesto (v3: 38–40 ms) |
| `POST access/status` → 200 | 11:37:41.234 (proxy) | +9,266 s | 149,3 ms; OPTIONS 204 previo (2,3 ms) |
| **2ª consulta manifiesto** | **11:37:59.186** | +27,217 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| **Gap 1ª → 2ª** | | | **18,603 s** |
| Fin de sesión | 11:40:51 | +199 s | silencio total desde las 11:37:41.384 (≥179 s) |

Modelo del disparador (v4, confirmado): `INe` inferido = 2ª consulta
− 20,000 s = **11:37:39.186**; foco − `INe` = 40,583 − 39,186 =
**1,397 s**, dentro del rango observado en v3/v4 [0,85 s, 1,73 s].
Gap predicho 20 − 1,397 = **18,603 s = gap medido exacto**. El
manifiesto 1 llegó ~+5,6 s tras el spawn (v3: +2,5–3,6 s): foco de
ventana algo más lento bajo Xvfb en este arranque; el modelo lo
absorbe entero (la varianza es foco−`INe`, no el clon).

### Serie completa (11 sesiones con patrón ×2)

| Sesión | Gap 1ª → 2ª |
|---|---|
| Run real (captura total) | 19,5 s |
| P1 / R1 / R3 (v3, feed `.../updater`) | 19,15 s / 18,27 s |
| P2 / P2b (shim, feed `.../prod`) | 18,76 s / 18,79 s |
| P1-repeat / R3b / R3c / R5 (v3) | 18,84 s / 18,93 s / 18,73 s / 19,04 s |
| V4-trigger (v3, feed `.../prod`) | 19,147 s |
| **V10-passthrough (v8, feed `.../prod`)** | **18,603 s** |

Rango 18,27–19,50 s en 11 sesiones. V10 cae dentro del rango.

## 3. Verificaciones pedidas (una por una)

### 3.1 Manifiesto OTA ×2 + `main_mismatch` idéntico al real — SÍ

- 2 consultas, ambas `GET /prod/renderer/manifest.json` → 200,
  65.621 B (sobre firmado, md5 verificado en §1).
- `electron.log`, única línea `[ota]`:
  `[ota] UI update doesn't fit this app { id: 'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }` —
  **byte a byte idéntico al run contra el backend real** y a P2/P2b/V4.
  La 2ª consulta no re-loguea (dedup por `release.id:event`, v4 §2).
- `renderer-ota/state.json` final:
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`
  — idéntico a V4.

### 3.2 `POST /v1/access/status` → 200, 48 B exactos, silencio — SÍ

- Proxy: 1 OPTIONS (204, 2,3 ms) + 1 POST → **200 en 149,3 ms** a las
  11:37:41.234. **Ningún otro POST en los ~179 s restantes.**
- Cuerpo en cable verificado en vivo post-sesión (sonda con el
  `device_id` real de la sesión contra el clon v8, misma ruta):
  `HTTP/1.1 200`, `Content-Length: 48`,
  `{"ok":true,"unlocked":true,"gate_enabled":false}` (48 B exactos).
  La fila `sesion_acceso` nº 1 de la sesión (11:37:41.236Z,
  `device_id 07d4b22b…`, mismo id estable que P2b–R5/V4) guarda el
  cuerpo re-serializado con espacios (53 B en la columna `data`):
  es el formato de log de la BD, no el cuerpo en cable — el cuerpo en
  cable es compacto por `_send_json` (`server.py:765`,
  `separators=(",", ":")`). La sonda post-sesión insertó una fila nº 2
  (11:41:55Z); **borrada después** y conteo verificado de nuevo en 1
  fila (ver §6). `unlocked: true`, `gate_enabled: false` como en v3.

### 3.3 `POST /v1/desktop/ui-updates` con el body real → 200 — SÍ

- Proxy: 1 POST → **200 en 287,5 ms** a las 11:37:40.623. Solo uno
  (el 2º manifiesto no genera otro: dedup por `release.id:event`).
- Fila `evento_telemetria` nº 1 (11:37:40.649Z), body real completo
  (6 campos + evento `seen`/`main_mismatch`), idéntico en estructura
  al de P2/P2b/V4:

```json
{"install_id": "07d4b22b76fb544e624ae7960ccdea9d", "app_version": "3.5.3",
 "platform": "linux", "arch": "x64", "channel": "prod",
 "events": [{"event": "seen", "at": "2026-12-06T11:37:40.590Z",
   "release": {"id": "prod-20261121T053940Z-ef84e45", "channel": "prod",
     "app_version": "3.3.7", "built_at": "2026-11-21T05:39:40.963Z",
     "commit": "ef84e457599aa24f314e94df9d90b418eab45f75",
     "files": 364, "bytes": 52408703},
   "reason": "main_mismatch", "data": {"fits": false}}]}
```

`install_id` == `device_id` del `access/status` de la misma sesión.
`bytes` 52.408.703 coincide con la descarga OTA.

### 3.4 Cabeceras `x-ratelimit-*`: sin regresión — SÍ

Lo que cambió en v8 respecto a v3 es lo que esta sesión tenía que
probar en vivo:

- **El clon las emite** (verificado en cable, §1 y sonda post-sesión):
  `access/status` 200 → `x-ratelimit-limit: 600` (+ `remaining`/
  `reset` según ventana); `access/status` 400 `bad_body` → 600/599/60;
  `ui-updates` 400 de validación → sin RL (clase exenta, v8).
- **El proxy las reenvía**: `proxy.py` reenvía TODAS las cabeceras de
  respuesta salvo las hop-by-hop (`forward`, líneas 70–71; escritura,
  líneas 150–151). El cliente recibió por tanto las mismas cabeceras
  que el clon emitió.
- **El cliente no reacciona a ellas**: 1 solo POST `access/status`,
  200, silencio ≥179 s; 1 solo `ui-updates`; manifiesto ×2 con el gap
  del modelo; cero líneas nuevas de error o reintento en `electron.log`
  (ver §4). El cliente no lee `x-ratelimit-*` (0 ocurrencias en el JS,
  x-ratelimit-v8.md §6) y el comportamiento en vivo lo confirma.
- **Matiz honesto (NO VERIFICADO directo)**: `proxy.ndjson` no registra
  cabeceras de respuesta, así que los valores exactos
  `remaining`/`reset` que recibió el cliente no quedan en ningún log.
  Lo inferido por mecanismo: el hit del cliente fue el primero de una
  ventana fresca (las sondas de las 11:35:44 expiraron a las 11:36:44
  y el run esperó hasta las 11:37:30) → `remaining: 599`, `reset: 60`.
  La sonda post-sesión dio `remaining: 598, reset: 55` porque mis dos
  sondas de las 11:41 compartían ventana; no es el valor del cliente.

### 3.5 `latest.yml` real 3.5.3 en el feed — sin efecto en el cliente (esperado)

- **Ninguna petición a `latest.yml` llegó al clon durante la sesión**
  (log del clon: solo las 5 líneas de §2; la única `GET
  /prod/latest.yml` es mi sonda de las 11:35:48, pre-sesión).
  `electron-updater` en Linux sin AppImage no emite la petición
  (`APPIMAGE env is not defined, current application is not an
  AppImage` en el log, igual que en v3/v4 y que en el run real).
  El `latest.yml` real 3.5.3 (357 B, servido por el clon v8) queda
  verificado en cable (§1) pero **no ejercitado por el cliente en
  Linux** — idéntico al real. Sin discrepancia.

## 4. Comparación línea por línea del log del cliente vs v3/v4

`electron.log`: **113 líneas en V10, 113 en V4-trigger.**
Diff normalizado (pids, timestamps y rutas de sesión eliminados) entre
`logs/V4-trigger/electron.log` y `logs/V10-passthrough/electron.log`:

- **Única diferencia de contenido (1 línea)**: `[main] .envlocal not
  found at /home/hatch/.env.local` (V10) vs `.../sesion-v3/.env.local`
  (V4). Causa: mi `run-sesion-v10.sh` no hace `cd` a `sesion-v3`, así
  que `main.js` resolvió `.env.local` respecto a otro CWD. El fichero
  no existe en ninguno de los dos sitios; el resultado ("not found")
  es idéntico. **Cosmético, no es una desviación.**
- **2 líneas `bus.cc(407) Failed to connect to the bus` desplazadas**
  (líneas 36–37 en V4, 38–39 en V10): las mismas dos líneas, distinto
  orden de intercalado (ruido asíncrono de dbus). No es una desviación.
- Todo lo demás idéntico línea por línea, incluido el ruido conocido:
  `uiohook-napi`/`libXtst.so.6`, `Failed to load image …
  electron-vite.svg`, ALSA sin tarjeta, `Sentry SDK failed…`, 8
  `handshake failed` TLS a `clerk.dexterai.org` (login bloqueado por
  TLS externo, como siempre), `Error: ClerkJS: Network error…`,
  `[boot] no screen claimed the window; revealing anyway`,
  `[music] PLAYER_RELOAD { reason: 'youtube_api_blocked' }`,
  `[orb] launch landing ended: widget window closed`.

`proxy.ndjson`: **7 eventos en V10, 7 en V4-trigger**, misma secuencia
(`proxy_start`, `ui-updates` req/resp 200, OPTIONS req/resp 204,
`access/status` req/resp 200). Deltas de tiempo: `ui-updates` 287,5 ms
(V4: 403,7 ms), `access/status` 149,3 ms (V4: 152,5 ms) — latencias de
loopback, sin significado.

**Líneas nuevas, errores nuevos o reintentos nuevos: ninguno.**
Cero POSTs extra, cero `GET /health` de diagnóstico (el gate nunca
llegó a `"unreachable"`), cero errores CORS (passthrough, sin
inyección), cero `[ota]` salvo el `main_mismatch` esperado.

## 5. Qué quedó NO VERIFICADO (sin cambios respecto a v3/v4)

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

## 6. Limpieza final (verificada 11:42 UTC)

- 0 procesos Electron/Xvfb/proxy/clon/probe propios; puertos 18083,
  18084, 18085, 18086 libres (`ss` limpio).
- `server.py` intacto, md5 `1ce6217fb4d6ce2e378ac34857b1316d`
  (igual al inicio y al final; **no editado**).
- `app-update.yml` restaurado a `.../updater` (`diff` contra
  `.orig` limpio); copia de seguridad de la sesión en
  `sesion-v10/app-update.yml.v10-backup`.
- `clon-sesion-v10.db`: 1 `sesion_acceso` (la del cliente), 1
  `evento_telemetria` (el `ui-updates` real). La fila nº 2 de mi sonda
  post-sesión fue borrada y el conteo re-verificado en 1.
- v1–v9 y captura-total intactos (no se tocó nada fuera de
  `sesion-v10/` salvo el `app-update.yml` temporal, ya restaurado).

## 7. Propuestas para el clon

**Ninguna.** No hay desviación que parchear. (La única lección es de
método: arrancar el clon en primer plano de `muse.exec` sin `nohup
… &`, y que `run-sesion` haga `cd` al directorio de v3 para que la
ruta de `.env.local` no varíe entre sesiones.)

## 8. Artefactos (`~/workspace/dexter-clon/cliente-local/sesion-v10/`)

- `informe-sesion-v10.md` (este archivo).
- `run-sesion-v10.sh`, `start-clon-v10.sh`, `app-update.yml.v10-backup`.
- `clon-sesion-v10.db` — BD de la sesión: 1 `sesion_acceso`, 1
  `evento_telemetria`.
- `logs/clon-sesion-v10.log` — log del clon con timestamps de ms
  (incluye las 4 sondas pre-sesión 11:35:44–48 y las 2 sondas
  post-sesión 11:41:xx).
- `logs/V10-passthrough/` — `electron.log` (113 líneas),
  `proxy.ndjson` (7 eventos), `run.log`, `xvfb.log`, `inicio/fin.txt`,
  `userdata-prev/`, `userdata-files.txt`, `proxy.log`.
- `logs/probe-clon.log`, `logs/probe-clon.pid` — intento fallido de
  clon de sonda en 18086 (murió al cerrar el shell; la sonda se hizo
  finalmente contra el clon principal, ver §3.2).
- `logs/start-clon.log` — salida del arranque del clon v8.
