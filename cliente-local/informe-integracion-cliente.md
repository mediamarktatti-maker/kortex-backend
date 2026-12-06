# Integración cliente real Dexter → clon local (v2, trabajador 2)

Fecha: 2026-12-06, sesión 07:11:21–07:14:45 CET (180 s de observación).
Método: cliente extraído (Electron 30.5.1, app 3.5.3 `moderai-desktopapp`)
parcheado en copia, lanzado con Electron stock + Xvfb :99, contra el clon
local en 127.0.0.1:18080. Sin mitmproxy: la evidencia es el log del clon
(método+ruta con timestamp), la BD del clon y el log de Electron.
Sin login, sin credenciales, sin cuenta.

## Veredicto

**SÍ, el cliente arranca contra el clon y se queda vivo 180 s.**
Hace exactamente 1 sondeo de `POST /v1/access/status`, recibe 200 y
**se calla para siempre** (0 peticiones más en 175 s), igual que en la
captura total contra el backend real. No llama a `GET /health`, no llama
a `POST /v1/desktop/ui-updates`, no consulta el manifiesto OTA en esta
pasada (modo desempaquetado: updater saltado). La ventana principal se
revela, el orb/landing se lanza y se cierra, y el login queda bloqueado
porque Clerk no llega (TLS externo roto en esta VM, ver §5).

**Advertencia de alcance (leer primero): la sesión corrió contra el clon
v1** (banner de arranque: `dexter-clon-backend-v1`, router 289/289).
**Durante la sesión otro trabajador reescribió el clon a v2**
(`VERSION = "dexter-clon-backend-v2"`, 299 endpoints): `endpoints.json`
07:13:29, `endpoints-estado.json` 07:13:51, `server.py` 07:15:34,
`tests/` 07:17:47. El proceso de la sesión ya había cargado el código v1
en memoria, así que la sesión es v1 coherente; **los replays y la sonda
(07:15–07:16) ya cargaron código v2** y sus status reflejan v2, no v1.
El ZIP v1 está intacto (md5 `41230c22…` verificado al final, sin tocar).
Detalle en §6.

## 1. Parche aplicado (solo la copia; originales intactos)

Script reproducible: `parche-cliente.py` (en este directorio).
Regla: `https://dexter-backend-prod.up.railway.app/v1` →
`http://127.0.0.1:18080/v1`, y la forma sin `/v1` →
`http://127.0.0.1:18080`. Solo 6 sustituciones en 3 ficheros;
`diff -rq` original vs copia difiere SOLO en esos 3 ficheros.
Copia previa verificada: 614/614 archivos, `diff` limpio.

| Fichero (en `cliente-local/app/`) | Líneas | Nº | Uso |
|---|---|---|---|
| `dist-electron/main.js` | 20026, 47116 | 2 | L20026 base designer (hace strip de `/v1`); L47116 `QD`, base de `POST /desktop/ui-updates` y del OTA local |
| `dist/assets/AppShell-w-TrG6Rt.js` | 27 | 2 | `Um()` y `u_()`, base de llamadas renderer (`${base}/v1…`) |
| `dist/assets/index-DPvWmDWj.js` | 669, 1395 | 2 | L669 `cV()` (con override previo por localStorage); L1395 `D9e()` (`${host}/v1`) |

No tocado:

- **Claves**: la clave API fallback embebida y la clave pública Ed25519
  del updater siguen intactas (solo existencia/longitud; valores NO
  reproducidos en ningún archivo ni informe).
- **Host fallback** `dexterbackend-production.up.railway.app`: queda 2×
  en `AppShell` como literal de respaldo, solo usado si la base quedara
  vacía; tras el parche no es alcanzable.
- **Updater R2**: `app-update.yml` no existe en el asar desempaquetado
  (el feed R2 vive en el paquete instalado). En esta pasada sigue
  apuntando al R2 real en el paquete instalado, pero **no se ejecuta**:
  `[updater] skipped (dev mode)` en modo desempaquetado.

## 2. Sesión (intento 2; el intento 1 falló, ver §5)

- 07:11:21 locks Singleton limpiados; 745 MB libres.
- 07:11:23 clon v1 en escucha (`router 289/289`, `GET /health` 200).
  Preflight (marcado, restado del conteo del cliente):
  `GET /health` → 200, 72 B; `POST /v1/access/status` → 400
  (`bad_body`: mi `device_id` de prueba medía 31 caracteres, no 32 —
  error mío, no del clon); `POST /v1/desktop/ui-updates` → 201
  (respuesta genérica v1; en v2 actual es 200, ver §6).
- 07:11:26 Electron (pid 6620) con la app parcheada, multiproceso
  (`--no-sandbox --disable-gpu --disable-dev-shm-usage`, SIN
  `--single-process`); Xvfb :99 vivo.
- 07:11:36 Electron VIVO a los 10 s; 12 muestreos × 15 s, siempre vivo.
- 07:14:36–41 parada de Electron + Xvfb; 07:14:45 clon parado.
  Puertos 18080/6099 libres, 0 procesos Electron/Xvfb/clon (el proceso
  en el puerto 50163 es un test-server de otro trabajador, no tocado).

## 3. Llamadas observadas (ventana de sesión, log del clon)

Total en el log: 6 líneas. Restando readiness (1× `GET /health`) y
preflight (1× health, 1× access 400, 1× ui-updates 201), **el cliente
hizo exactamente 2 peticiones**, ambas a las 07:11:29 (~3 s tras
arrancar Electron), y ninguna más hasta las 07:14:36:

| # | Método y ruta | Veces (cliente) | Status | Evidencia |
|---|---|---|---|---|
| 1 | `OPTIONS /v1/access/status` | 1 | 204 (replay v2; por código `do_OPTIONS`) | log clon 07:11:29 |
| 2 | `POST /v1/access/status` | 1 | **200** (v1: body `{ok:true, unlocked:true}`; ver nota) | log clon 07:11:29 + fila en `sesion_acceso` 07:11:29.382Z |
| — | `GET /health` | 0 | — | solo readiness + preflight |
| — | `POST /v1/desktop/ui-updates` | 0 | — | solo preflight |
| — | resto de rutas (287) | 0 | — | nada más en 180 s |

Nota sobre el 200 de `access/status`: en v1 el handler inserta la fila
en `sesion_acceso` solo en el camino de éxito y responde 200
`{"ok":true,"unlocked":true}` (sin `gate_enabled`). La fila existe:
1 fila, `device_id` de 32 caracteres hex, `unlocked:true`. El replay
post-sesión con el mismo `device_id` (ya con código v2) devolvió 200
`{"ok":true,"unlocked":true,"gate_enabled":false}` (48 B exactos, igual
que el backend real). El `device_id` de 31 caracteres → 400 `bad_body`
(explica el 400 del preflight).

### ¿Se detiene el sondeo? SÍ

1 único `POST /v1/access/status` a los ~3 s del arranque y silencio
total durante los 175 s restantes. Reproduce exactamente el
comportamiento de la captura total (1 vez y se calla tras el primer
200). NO VERIFICADO: qué haría si el primer 200 tardara o fallara
(reintentos 10 s + 2/4/6 s según ENTRADA); aquí el primer intento fue
200 inmediato.

### `ui-updates`: NO llamado por el cliente

0 llamadas en 180 s. Explicación por código: `RA()` en `main.js`
solo dispara el `POST` si el outbox tiene eventos pendientes; con el
outbox vacío no hay llamada. En la captura total se vio 1 vez por
arranque (había eventos pendientes). El body real de 6 campos
(`install_id, app_version, platform, arch, channel, events`) queda
**NO VERIFICADO en esta sesión** (ningún body del cliente llegó al
clon). La única fila `desktop_ui_updates` en la BD es la del preflight.

### OTA: NO consultado en esta pasada

`[updater] skipped (dev mode)` — el binario lanzado es el Electron
stock con un directorio de app, no un binario llamado `Dexter`, y el
modo es desempaquetado, así que electron-updater no corre y no hay
consulta al manifiesto. **NO VERIFICADO**: hace falta la pasada
packed (asar + binario `Dexter`) para observar la consulta al
manifiesto OTA y el descarte por `main_mismatch`.

## 4. Flujos observados (log Electron, 112 líneas)

| Flujo | Estado | Evidencia |
|---|---|---|
| Proceso main: IPC, renderer server | ACTIVADO | `[main] IPC handlers registered ✅`; renderer server `http://127.0.0.1:17872` |
| Ventana principal | ACTIVADO | `[boot] no screen claimed the window; revealing anyway` 07:11:35 |
| Renderer carga (assets locales) | ACTIVADO | consola 07:11:29 (Sentry warn, CSP warn; sin errores de carga de assets) |
| Orb / landing widget | ACTIVADO (y cerrado) | `[orb] launch landing ended: widget window closed` (igual que en v3 packed) |
| `access/status` (gate) | ACTIVADO | 1 POST → 200, sondeo detenido |
| `ui-updates` | NO DISPARADO | outbox vacío; 0 llamadas |
| Login Clerk | BLOQUEADO | `ClerkJS: Network error … Failed to fetch (clerk.dexterai.org)` 07:11:33; TLS externo roto en esta VM (§5). Sin credenciales en cualquier caso |
| Música / YouTube | BLOQUEADO | warmup 07:12:13–14: `youtube_api_blocked`, `ready:false` (`logs/realtime-debug.txt`) |
| Updater OTA | NO DISPARADO | `[updater] skipped (dev mode)` |
| Voz realtime / STT / TTS | NO OBSERVADO | IPC registrado (`sttRealtime`, `tts`, `desktop`), sin turnos en 180 s sin interacción |
| Hotkey ratón (uiohook) | DESACTIVADO | `uiohook-napi unavailable: invalid ELF header` (binario win32 en la copia); no fatal |

## 5. Problemas encontrados

1. **Intento 1 fallido (07:10)**: con `--single-process` Electron muere
   a los ~10 s con `Trace/breakpoint trap` (SIGTRAP), justo tras
   registrar IPC — **el mismo punto exacto en que murió la pasada
   unpacked de v3** (`electron.log` de v3 termina en las mismas líneas).
   Sin `--single-process` (intento 2, como la pasada packed de v3) vive
   180 s. Conclusión: en esta VM el modo unpacked exige multiproceso.
2. **Carrera de readiness**: el clon tarda ~5 s en escuchar (carga del
   router); el preflight a los 2 s dio 000. Corregido con espera por
   `GET /health` 200 (hasta 30 s).
3. **Preflight 400**: mi `device_id` de prueba tenía 31 caracteres;
   el clon exige exactamente 32. Sirvió para confirmar la regla.
4. **TLS externo roto en la VM**: Chromium no confía en la CA del
   egress (`CertVerifyProcBuiltin … No matching issuer found`,
   `handshake failed … net_error -202`) e ignora la auth del proxy de
   entorno (`Proxy authentication parameters ignored`). Todo HTTPS
   externo del renderer falla (Clerk, YouTube). Es limitación del
   entorno, no del cliente ni del clon; el tráfico al clon (localhost)
   no se ve afectado.
5. **Clon v1 → v2 reescrito en caliente por otro trabajador** (ver §6):
   la sesión es v1, los replays son v2. La discrepancia 201 (sesión) vs
   200 (replays) en `ui-updates` se explica por ese cambio de código.
6. **DB live contaminada por mis replays/sonda**: la BD viva
   `dexter-clon.db` tiene ahora 2 filas `sesion_acceso` y 5
   `evento_telemetria` (1 replay + 4 sonda). El snapshot
   `dexter-clon-sesion.db` conserva el estado exacto de fin de sesión
   (1 fila `sesion_acceso`, 1 fila `recursos`, 0 `evento_telemetria`).

## 6. Nota sobre v1 vs v2 (importante para la v2 del clon)

- Sesión (07:11–07:14): código v1 — banner `dexter-clon-backend-v1`,
  router 289/289, `B89` sin `gate_enabled`, `B77` sin handler especial
  (cae en `_generico` → 201 con eco).
- Replays/sonda (07:15–07:16): código v2 — `VERSION =
  "dexter-clon-backend-v2"`, 299 endpoints, `B89` con `gate_enabled`
  (48 B exactos), `B77` especial → 200 `{"ok":true,"stored":0}` (22 B).
  Sonda 4/4 a `ui-updates` → 200 `stored:0`; replay `OPTIONS` → 204,
  `POST access/status` (mismo `device_id`) → 200 con `gate_enabled`,
  `GET /health` → 200 72 B.
- Los resultados del **cliente** (arranque, 1 sondeo + silencio,
  ventana, orb) son válidos para v1 y no dependen del cambio; los
  status de replay son v2. Si la v2 quiere reclamar la integración,
  conviene repetir la sesión contra el código v2 ya estable.

## 7. Artefactos guardados (`~/workspace/dexter-clon/cliente-local/`)

- `app/` — copia parcheada del cliente (614 archivos; solo 3 difieren
  del original).
- `parche-cliente.py` — parche reproducible (6 sustituciones; verifica
  0 restos del host real; no vuelca contenido de ficheros).
- `run-sesion.sh` — guión de la sesión (intento 2; documenta el
  intento 1 en el informe).
- `clon-sesion.log` — log del clon v1 con timestamps (6 peticiones).
- `clon-raw.log`, `clon-replay.log`, `clon-probe.log` — salida bruta
  del clon en cada arranque.
- `electron-sesion.log` — log Electron (112 líneas).
- `timeline-sesion.txt` — muestreo cada 15 s (12/12 vivo).
- `xvfb-sesion.log` — log Xvfb.
- `pf-health.json`, `pf-access.json`, `pf-ui.json` — cuerpos preflight.
- `dexter-clon-sesion.db` — snapshot SQLite con el estado exacto de
  fin de sesión (1 `sesion_acceso`, 1 `recursos` preflight).
- `replays.sh`, `replays.txt` — replays de status (código v2).
- `logs/realtime-debug.txt` — log propio de la app (warmup música).

Limpieza final verificada 07:17: puertos 18080/6099/8080/17872 libres;
sin procesos Electron/Xvfb/clon/mitm propios (queda un test-server de
otro trabajador en el puerto 50163, no tocado). ZIP v1 intacto
(md5 `41230c22…`).
