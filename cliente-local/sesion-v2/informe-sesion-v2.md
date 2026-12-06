# Sesión de integración cliente real → clon v2 ESTABLE (trabajador 3)

Fecha: 2026-12-06, sesión 07:24:33–07:27:58 CET (180 s de observación).
Método: mismo que la sesión v1 del trabajador 2 — cliente extraído
(Electron 30.5.1, app 3.5.3 `moderai-desktopapp`) parcheado en copia,
lanzado con Electron stock + Xvfb :99, contra el clon local en
127.0.0.1:18080. Sin mitmproxy: la evidencia es el log del clon
(método+ruta con timestamp), la BD del clon y el log de Electron.
Sin login, sin credenciales, sin cuenta.

## Veredicto

**SÍ, el cliente arranca contra el clon v2 estable y se queda vivo 180 s.**
Banner de arranque verificado ANTES de lanzar el cliente:
`dexter-clon-backend-v2`, `router 299/299`. Hace exactamente 1 sondeo de
`POST /v1/access/status`, recibe 200 con el body v2 exacto de 48 B
(`{"ok":true,"unlocked":true,"gate_enabled":false}`) y **se calla para
siempre** (0 peticiones más en 175 s), igual que en la sesión v1 y en la
captura total contra el backend real. No llama a `GET /health`, no llama
a `POST /v1/desktop/ui-updates`, no consulta el manifiesto OTA en esta
pasada (modo desempaquetado: updater saltado). La ventana principal se
revela, el orb/landing se lanza y se cierra, y el login queda bloqueado
porque Clerk no llega (TLS externo roto en esta VM, ver §5).

**La integración queda reclamada para v2**: esta sesión corrió
íntegramente contra código v2 ya estable (banner v2 al arrancar, replays
v2 al cerrar, sin reescrituras en caliente durante la sesión).

## 1. Parche (reutilizado, no re-aplicado)

- Copia parcheada `cliente-local/app/` verificada antes de la sesión:
  **0 restos** del host real `dexter-backend-prod.up.railway.app`
  (grep sobre toda la copia), 5 ocurrencias de `127.0.0.1:18080`.
  No hizo falta re-aplicar `parche-cliente.py`; el original en
  `~/workspace/dexter-forense/extraido/exe-app/` no se tocó.
- Guión adaptado: `sesion-v2/run-sesion-v2.sh` (copia de `run-sesion.sh`
  del trabajador 2 con `W` apuntando a `sesion-v2/`; la única otra
  diferencia es la ruta de la app, que sigue en `cliente-local/app/`).

## 2. Sesión (intento 2; el intento 1 falló por error mío, ver §5)

- 07:24:33 locks Singleton limpiados; 438 MB libres.
- 07:24:35 clon v2 en escucha (`dexter-clon-backend-v2`, `router
  299/299`, `GET /health` 200).
  Preflight (marcado, restado del conteo del cliente):
  `GET /health` → 200, 72 B; `POST /v1/access/status` → 400
  (`bad_body`: `device_id` de prueba de 31 caracteres, no 32);
  `POST /v1/desktop/ui-updates` → **200** `{"ok":true,"stored":0}`
  (22 B; en v1 era 201 genérico — cambio v2 confirmado en vivo).
- 07:24:38 Electron (pid 11080) con la app parcheada, multiproceso
  (`--no-sandbox --disable-gpu --disable-dev-shm-usage`, SIN
  `--single-process`); Xvfb :99 vivo.
- 07:24:48 Electron VIVO a los 10 s; 12 muestreos × 15 s, siempre vivo.
- 07:27:48–54 parada de Electron + Xvfb; 07:27:58 clon parado.
  Puertos 18080/6099/17872 libres, 0 procesos Electron/Xvfb/clon
  propios. ZIP v1 intacto (md5 `41230c22…` re-verificado al final).

## 3. Llamadas observadas (ventana de sesión, log del clon)

Total en el log: 6 líneas. Restando readiness (1× `GET /health`) y
preflight (1× health, 1× access 400, 1× ui-updates 200), **el cliente
hizo exactamente 2 peticiones**, ambas a las 07:24:41 (~3 s tras
arrancar Electron), y ninguna más hasta las 07:27:48:

| # | Método y ruta | Veces (cliente) | Status | Evidencia |
|---|---|---|---|---|
| 1 | `OPTIONS /v1/access/status` | 1 | 204 (replay v2; por código `do_OPTIONS`) | log clon 07:24:41 |
| 2 | `POST /v1/access/status` | 1 | **200**, body v2 exacto 48 B `{"ok":true,"unlocked":true,"gate_enabled":false}` | log clon 07:24:41 + fila en `sesion_acceso` 07:24:41.538Z |
| — | `GET /health` | 0 | — | solo readiness + preflight |
| — | `POST /v1/desktop/ui-updates` | 0 | — | solo preflight |
| — | resto de rutas (297) | 0 | — | nada más en 180 s |

La fila `sesion_acceso` del snapshot: 1 única fila, `device_id` de 32
caracteres hex, `unlocked:true`, respuesta almacenada
`{"ok": true, "unlocked": true, "gate_enabled": false}` (longitud del
`device_id` verificada; valor NO reproducido en ningún archivo).
La BD viva estaba limpia al arrancar la sesión (0 filas
`sesion_acceso` antes del POST del cliente; la del preflight fue 400
y no insertó nada).

### ¿Se detiene el sondeo? SÍ

1 único `POST /v1/access/status` a los ~3 s del arranque y silencio
total durante los 175 s restantes. Reproduce exactamente el
comportamiento de la sesión v1 y de la captura total (1 vez y se calla
tras el primer 200). NO VERIFICADO: qué haría si el primer 200 tardara
o fallara (reintentos 10 s + 2/4/6 s según ENTRADA); aquí el primer
intento fue 200 inmediato.

### `ui-updates`: NO llamado por el cliente

0 llamadas en 180 s. Explicación por código (misma que en v1): `RA()`
en `main.js` solo dispara el `POST` si el outbox tiene eventos
pendientes; con el outbox vacío no hay llamada. El body real de 6
campos (`install_id, app_version, platform, arch, channel, events`)
queda **NO VERIFICADO en esta sesión** (ningún body del cliente llegó
al clon). En v2 ya no existe tabla `desktop_ui_updates` (error `no such
table` al consultarla); los `ui-updates` se registran en
`evento_telemetria` (las 2 filas del snapshot son las 2 del preflight:
intento 1 + intento 2).

### OTA: NO consultado en esta pasada

`[updater] skipped (dev mode)` — el binario lanzado es el Electron
stock con un directorio de app, no un binario llamado `Dexter`, y el
modo es desempaquetado, así que electron-updater no corre y no hay
consulta al manifiesto. **NO VERIFICADO**: hace falta la pasada
packed (asar + binario `Dexter`) para observar la consulta al
manifiesto OTA y el descarte por `main_mismatch`.

## 4. Flujos observados (log Electron, 112 líneas — mismo nº que en v1)

| Flujo | Estado | Evidencia |
|---|---|---|
| Proceso main: IPC, renderer server | ACTIVADO | `[main] IPC handlers registered ✅`; renderer server `http://127.0.0.1:17872` |
| Ventana principal | ACTIVADO | `[boot] no screen claimed the window; revealing anyway` 07:24:47 |
| Renderer carga (assets locales) | ACTIVADO | consola 07:24:41 (Sentry warn, CSP warn; sin errores de carga de assets) |
| Orb / landing widget | ACTIVADO (y cerrado) | `[orb] launch landing ended: widget window closed` (igual que en v1 y en v3 packed) |
| `access/status` (gate) | ACTIVADO | 1 POST → 200 v2 (48 B), sondeo detenido |
| `ui-updates` | NO DISPARADO | outbox vacío; 0 llamadas |
| Login Clerk | BLOQUEADO | `ClerkJS: Network error … Failed to fetch (clerk.dexterai.org)` 07:24:45; TLS externo roto en esta VM (§5). Sin credenciales en cualquier caso |
| Música / YouTube | BLOQUEADO | warmup 07:25:25–26: `youtube_api_blocked`, `ready:false` (`logs/realtime-debug.txt`) |
| Updater OTA | NO DISPARADO | `[updater] skipped (dev mode)` |
| Voz realtime / STT / TTS | NO OBSERVADO | IPC registrado (`sttRealtime`, `tts`, `desktop`), sin turnos en 180 s sin interacción |
| Hotkey ratón (uiohook) | DESACTIVADO | `uiohook-napi unavailable: invalid ELF header` (binario win32 en la copia); no fatal |

## 5. Problemas encontrados

1. **Intento 1 fallido (07:23, error mío)**: al adaptar el guión cambié
   `W` a `sesion-v2/` sin corregir la ruta de la app (`$W/app` no
   existe); Electron murió al instante con `Unable to find Electron
   app at …/sesion-v2/app`. Corregido a la ruta absoluta de
   `cliente-local/app`. Artefactos del intento fallido conservados en
   `sesion-v2/intento1-fallido/` (su preflight dejó 1 fila
   `evento_telemetria` en la BD viva; su `access/status` fue 400, sin
   fila). El intento 2 (07:24) es la sesión válida.
2. **Carrera de readiness**: el clon tarda ~5 s en escuchar (carga del
   router 299); el preflight a los 2 s dio 000 en v1. Aquí la espera
   por `GET /health` 200 (hasta 30 s) ya estaba en el guión y funcionó
   (listo a los ~3 s del arranque del clon).
3. **Preflight 400**: `device_id` de prueba de 31 caracteres; el clon
   exige exactamente 32. Confirma la regla (replay 31 → 400, §6).
4. **TLS externo roto en la VM**: Chromium no confía en la CA del
   egress (`CertVerifyProcBuiltin … No matching issuer found`,
   `handshake failed … net_error -202`) e ignora la auth del proxy de
   entorno. Todo HTTPS externo del renderer falla (Clerk, YouTube).
   Limitación del entorno, no del cliente ni del clon; el tráfico al
   clon (localhost) no se ve afectado.
5. **DB live contaminada por mis replays**: la BD viva
   `dexter-clon.db` tiene ahora 2 filas `sesion_acceso` y 3
   `evento_telemetria` (1 replay access + 1 replay ui-updates). El
   snapshot `dexter-clon-sesion-v2.db` conserva el estado exacto de
   fin de sesión (1 fila `sesion_acceso`, 2 `evento_telemetria`,
   0 `recursos`).

## 6. Replays post-sesión contra v2 (07:28:19, `replays-v2.txt`)

Clon v2 rearrancado (banner `dexter-clon-backend-v2`, router 299/299).
`device_id` = última fila `sesion_acceso` (la del cliente; longitud 32,
valor no impreso). **5/5 exactos:**

| Replay | Status | Tamaño | Body |
|---|---|---|---|
| `OPTIONS /v1/access/status` | 204 | — | — |
| `POST /v1/access/status` (device_id cliente, 32 hex) | 200 | **48 B** | `{"ok":true,"unlocked":true,"gate_enabled":false}` |
| `POST /v1/access/status` (device_id 31 chars) | 400 | 31 B | `{"ok":false,"error":"bad_body"}` |
| `GET /health` | 200 | **72 B** | `{"status":"ok","api_version":"v1","uptime_s":100002,"release":"8effdc3"}` |
| `POST /v1/desktop/ui-updates` | 200 | **22 B** | `{"ok":true,"stored":0}` |

Bodies guardados en `rp-access-32.json`, `rp-access-31.json`,
`rp-health.json`, `rp-ui.json`.

## 7. Diferencias vs la sesión v1

| Aspecto | Sesión v1 (trabajador 2) | Sesión v2 (esta) |
|---|---|---|
| Código del clon durante la sesión | v1 en memoria (reescrito a v2 en caliente) | **v2 estable de principio a fin** |
| Router / endpoints | 289/289 | **299/299** |
| `POST /v1/access/status` (cliente) | 200 `{"ok":true,"unlocked":true}` (sin `gate_enabled`) | 200 **48 B con `gate_enabled:false`** |
| `POST /v1/desktop/ui-updates` (preflight) | 201 genérico | **200 `{"ok":true,"stored":0}` (22 B)** |
| Tabla `desktop_ui_updates` | existía (1 fila preflight) | **no existe**; registro en `evento_telemetria` |
| Tabla `recursos` (fin de sesión) | 1 fila (preflight) | **0 filas** |
| Comportamiento del cliente | 1 sondeo + silencio 175 s | **idéntico**: 1 sondeo + silencio 175 s |
| Ventana / orb / Clerk / música / OTA / hotkey | igual | **idéntico en todos los flujos** |
| Electron | 112 líneas de log, vivo 180 s | 112 líneas de log, vivo 180 s |

Conclusión: **nada cambió en el comportamiento observable del cliente
entre v1 y v2**; lo que cambió es el servidor (body de `access/status`
con `gate_enabled`, `ui-updates` 200 con `stored:0`, esquema de BD).
La integración queda verificada contra v2.

## 8. Qué sigue NO VERIFICADO

- Body real de `POST /v1/desktop/ui-updates` enviado por el cliente
  (6 campos): nunca llega porque el outbox está vacío.
- Consulta OTA al manifiesto y descarte por `main_mismatch`:
  requiere pasada packed (asar + binario `Dexter`).
- Qué hace el sondeo si el primer 200 tarda o falla (reintentos).
- Voz realtime / STT / TTS en uso real (sin interacción en 180 s).
- Login Clerk (bloqueado por TLS externo en esta VM; sin credenciales
  en cualquier caso).

## 9. Artefactos guardados (`~/workspace/dexter-clon/cliente-local/sesion-v2/`)

- `run-sesion-v2.sh` — guión de la sesión (adaptado de v1).
- `clon-sesion.log` — log del clon v2 con timestamps (6 peticiones).
- `clon-raw.log`, `clon-replay.log` — salida bruta del clon en cada arranque.
- `electron-sesion.log` — log Electron (112 líneas).
- `timeline-sesion.txt` — muestreo cada 15 s (12/12 vivo).
- `xvfb-sesion.log` — log Xvfb.
- `pf-health.json`, `pf-access.json`, `pf-ui.json` — cuerpos preflight.
- `dexter-clon-sesion-v2.db` — snapshot SQLite con el estado exacto de
  fin de sesión (1 `sesion_acceso`, 2 `evento_telemetria`, 0 `recursos`).
- `replays-v2.sh`, `replays-v2.txt` — replays de status (código v2, 5/5).
- `rp-access-32.json`, `rp-access-31.json`, `rp-health.json`, `rp-ui.json`
  — bodies de los replays.
- `logs/realtime-debug.txt` — log propio de la app (warmup música).
- `intento1-fallido/` — artefactos del intento 1 (ruta de app errónea).

Limpieza final verificada 07:28: puertos 18080/6099/17872 libres;
sin procesos Electron/Xvfb/clon propios. Artefactos de la sesión v1
en `cliente-local/` raíz NO tocados (mtimes 07:11–07:19). ZIP v1
intacto (md5 `41230c22…`).
