# Sesión v3 del clon Dexter — updater packed + reintentos del sondeo (trabajador 1)

Fecha: 2026-12-06, 09:34–09:55 UTC (10:34–10:55 CET).
Método: cliente real 3.5.3 empaquetado (asar + binario `Dexter`,
`app.isPackaged=true`) contra el clon v2, bajo Xvfb :99, sin login,
sin credenciales, sin cuenta. Trabajo en
`~/workspace/dexter-clon/cliente-local/sesion-v3/`.

## Veredicto

**Updater packed: ACTIVADO y VERIFICADO.** `[updater] checking (startup)`
en las 7 sesiones; el manifiesto OTA se consulta **2 veces por arranque**
(igual que contra el backend real). **Contra el clon, el manifiesto NO
llega**: el cliente pide `GET /updater/renderer/manifest.json` y el clon
responde 404 (no existe esa ruta; U03 sirve otra ruta y otros bytes) →
el cliente lo ignora en silencio y **NO se reproduce `main_mismatch`**.
**Con el sobre real servido localmente (shim de control), `main_mismatch`
SÍ se reproduce byte a byte** (`prod-20261121T053940Z-ef84e45`), y por
primera vez se captura el **body real de `POST /v1/desktop/ui-updates`**
(6 campos + evento `seen`/`main_mismatch`).

**Reintentos: CONFIRMADOS, sin discrepancia con el schema en el bucle
interno** (timeout 10 s + 2/4/6 s, tope 25 s). **Hallazgo nuevo**: tras
agotar el bucle interno el cliente pasa a `"unreachable"`, dispara un
diagnóstico (`GET /health`) y reintenta en un **ciclo externo
`BY=[5 s, 10 s, 20 s, 30 s]`** no mencionado en el resumen de schemas de
la ENTRADA (ver §4, R4). El `electron-updater` (`latest.yml`) **no se
consulta nunca en Linux** — idéntico al run real (ver §2).

## 0. Montaje (qué se construyó y cómo se verificó)

- **Cliente packed** `sesion-v3/packed/` (318 MB): runtime Electron
  30.5.1 copiado de la captura total (`app-dexter`, binario real llamado
  `Dexter`, no symlink — el nombre importa: con binario `electron` el
  updater se salta; verificado en v3).
- **Asar propio** `packed-build/app-v3.asar`, sha256
  `37b16b17d482da4f98f998f96863bf7f88904d02ee0f100b525d6d0f98f3c9be`
  (56.035.324 B; el original mide 56.036.200 B — la diferencia son
  876 B de cabecera del empaquetador, no de contenido):
  fuente `cliente-local/app/` (parche v2) con la base cambiada a
  `http://127.0.0.1:18084` (proxy), 6 sustituciones (2 por fichero),
  0 restos del host real salvo el fallback conocido
  `dexterbackend-production.up.railway.app` (2× en AppShell, inalcanzable
  tras el parche, igual que en v2). Lista de ficheros **idéntica** a la
  del asar original (697 entradas, `diff` limpio); `app.asar.unpacked`
  con los 5 paquetes nativos **idéntico en contenido** al de v3
  (incluido el `uiohook_napi.node` ELF linux-x64, copiado del prebuild;
  el de la copia desempaquetada es el PE32+ de Windows). Empaquetado con
  `@electron/asar` 4.3.4 (en `dexter-forense/tools/node_modules`):
  el `--unpack` solo acepta UN patrón — hace falta un único glob con
  llaves `**/node_modules/{@koromix,bufferutil,koffi,uiohook-napi,utf-8-validate}/**`
  (con varios `--unpack` solo aplica el último; sin prefijo `**/` no
  casa nada).
- **Clon propio en 18083** (no en 18080): el 18080 lo ocupaba el clon
  de otro trabajador v3 y el **18081 su manifest-server** (sesión
  packed paralela en vivo). Mismo `server.py` v2
  (md5 `9c7abb7145e5c26dd866fc8383f6b399`, verificado al arrancar y al
  final — **no editado**), router 299/299, DB propia
  `clon-sesion-v3.db`. `app-update.yml` del packed:
  `http://127.0.0.1:18083/updater` (P1/R) o
  `http://127.0.0.1:18085/prod` (P2, shim).
- **Proxy de inyección** `proxy.py` (18084 → clon 18083): reenvío
  transparente validado antes de las sesiones (health 200, access 200
  48 B exactos, OPTIONS 204, cuerpos byte-idénticos directo vs proxy).
  Log NDJSON con `t_wall` ISO ms + `t_mono` (precisión 1 ms). Escenarios
  en `escenarios/`: `delay_response` (retiene la respuesta N s),
  `status` (responde el código sin reenviar), `close` (cierra sin
  responder). El primer intento de validación falló porque el 18081 ya
  estaba ocupado (el proxy murió con `Address already in use` y los
  curls contestó el manifest-server del otro trabajador: 501/`not
  found` — no era mi proxy).
- **Shim R2** `shim.py` (18085, solo P2): sirve el **sobre OTA real
  reconstruido** `manifest-envelope.json` (65.621 B, sha256
  `8015aa0899a4055cebc1080315e2fa56a78468a3cf1076cbc97965d949f3b217` —
  byte-idéntico al servido por el backend real, desde
  `manifest-payload.bin` 49.126 B sha256 `fca1dfc8…` +
  `manifest-signature.bin` 64 B) en `/prod/renderer/manifest.json`, y
  un `latest.yml` 3.5.3 reconstruido (el real no está en el material).
- **Identidad fresca por sesión**: `~/.config/Dexter` borrado antes de
  cada run (snapshot previo en `logs/<sesion>/userdata-prev/`). Es
  imprescindible: si localStorage conserva el `device_id` marcado
  `unlocked`, el efecto del gate toma el atajo `v7e(A)` y **no corre el
  bucle de reintentos**. El `device_id` en sí es estable por arranque
  del runtime (pre-reinicio `39301e84…` en P1 y P2-parcial; tras el
  reinicio del servicio pasó a `07d4b22b…` en P2b/R1–R4) y vive en
  `Partitions/moderai/Local Storage/leveldb`.
- `libXtst.so.6` NO instalable (`apt-get: Unable to locate package
  libxtst6`): el hotkey de ratón queda desactivado como en v3 packed
  (no fatal).

## 1. Sesiones realizadas (7 runs; 6 completos + 1 parcial)

| Sesión | Escenario | Duración | Resultado |
|---|---|---|---|
| P1-passthrough | passthrough vs clon | ~130 s (cortada manual, ver §6) | updater checking ✓; manifiesto ×2 → 404; access 1×200 + silencio ≥126 s |
| P2-sobre-real | passthrough + shim (sobre real) | ~35 s (**cortada por reinicio del runtime**, ver §6) | manifiesto ×2 → 200 65.621 B; **`main_mismatch` ✓**; ui-updates real capturado |
| P2b-sobre-real | = P2, repetición completa | 180 s (12/12 vivo) | idéntico a P2, sesión limpia |
| R1-slow-first | 1er 200 retenido 12 s | 120 s (8/8 vivo) | timeout 10 s + reintento a los 12,0 s |
| R2-500-first | 1er intento 500 | 120 s (8/8 vivo) | reintento a los 2,02 s → 200 |
| R3-fail3 | 500, 500, cierre | 120 s (8/8 vivo) | 2,03 s / 4,01 s; reintento de transporte Chromium a 1 ms (ver §4) |
| R4-fail-always | 500 siempre (×5) | 120 s (8/8 vivo) | ciclo interno 2/4/6 s + ciclo externo 5/10 s; diagnóstico /health |

Totales observados: **17 POST `/v1/access/status` en el proxy** (P1 1,
P2 1, P2b 1, R1 2, R2 2, R3 4, R4 6), de los que **8 llegaron al clon**
(los demás fueron 500 inyectados o cerrados por el proxy); **2 POST
`/v1/desktop/ui-updates`** (P2, P2b); **manifiesto OTA ×2 por arranque,
verificado en 5 sesiones** (P1, R1, R3 contra el clon; P2, P2b contra
el shim — 10 fetches en total; en R2 y R4 no se contrastó el conteo en
el log del clon). Electron vivo en todos los muestreos de todas las
sesiones. Flujos como en v2: IPC registrado,
ventana revelada (`[boot] no screen claimed the window; revealing
anyway`), orb/landing lanzado y cerrado, login bloqueado por Clerk
(TLS externo roto, como siempre).

## 2. Updater packed: real vs clon

### Contra el clon (P1, R1–R4; `app-update.yml` → 18083/updater)

- `[updater] checking (startup)` en el log de Electron en todas las
  sesiones (línea 38 aprox.). **Modo packed confirmado.**
- El cliente pide el manifiesto **2 veces por arranque** (log del clon):
  P1 (sin timestamps — log previo al reinicio del clon), R1
  09:45:21.537 y 09:45:40.688 (separación 19,15 s; 1ª a +2,5 s del
  arranque de Electron), R3 09:50:24.043 y 09:50:42.313 (separación
  18,27 s; 1ª a +3,0 s). El 2º disparo no está identificado en código
  (observado, no explicado — ver §5).
- Ambas peticiones son `GET /updater/renderer/manifest.json` → **404
  `ruta_no_encontrada`**. El cliente lo traga en silencio (el código
  suprime los 404: `!a.includes("HTTP 404")`): **cero líneas `[ota]`**
  en el log de Electron, **cero `main_mismatch`**, outbox vacío (0
  `ui-updates`, 0 filas `evento_telemetria` en P1/R).
- `electron-updater` (`latest.yml`): **ninguna petición llegó al clon
  en ninguna sesión**, pese a `[updater] checking (startup)` y a que
  U01 (`/updater/latest.yml`, 200, 292 B) existe y responde. **Esto es
  IDÉNTICO al run real**: en `captura-larga.mitm`/`flows.json` (51
  flujos) no hay ningún `latest.yml` del cliente; el `latest.yml → 200,
  v3.5.3` citado en el informe de captura total es un **sondeo manual**
  (`sondeo-backend/respuestas/updater/U01a-…-latest-yml.body`, 357 B),
  no tráfico del cliente. En Linux sin AppImage (`APPIMAGE env is not
  defined, current application is not an AppImage` — aparece en ambos
  logs) el `checkForUpdates()` no emite la petición ni resuelve con
  líneas de resultado en el log. **No es una discrepancia del clon.**

### Con el sobre real (P2, P2b; shim 18085/prod) — control

- Manifiesto ×2 → **200, 65.621 B**: P2 09:39:14.360 y 09:39:33.119
  (separación 18,76 s); P2b 09:41:23.767 y 09:41:42.556 (separación
  18,79 s; 1ª a +6,8 s del arranque de Electron). Run real: ×2 con
  separación 19,5 s (ts 1796513113.57 y 1796513133.11).
- Electron, línea 47 en ambas: `[ota] UI update doesn't fit this app
  { id: 'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }` —
  **idéntico al run real, byte a byte** (mismo id, mismo motivo).
- **38–40 ms después del 1er manifiesto, el cliente dispara
  `POST /v1/desktop/ui-updates` → 200** (P2 09:39:14.400, P2b
  09:41:23.805). Es el evento `seen` del outbox. El 2º manifiesto no
  genera otro POST (el evento ya está reportado: dedup por
  `release.id:event`). En P2b, silencio total los ~170 s restantes
  (proxy: solo 7 eventos en 180 s).

### Body real de `ui-updates` (primera captura; filas 1–2 de `evento_telemetria` en `clon-sesion-v3.db`)

```json
{"install_id": "<32 hex, ver DB>", "app_version": "3.5.3",
 "platform": "linux", "arch": "x64", "channel": "prod",
 "events": [{"event": "seen", "at": "2026-12-06T09:41:23.786Z",
   "release": {"id": "prod-20261121T053940Z-ef84e45", "channel": "prod",
     "app_version": "3.3.7", "built_at": "2026-11-21T05:39:40.963Z",
     "commit": "ef84e457599aa24f314e94df9d90b418eab45f75",
     "files": 364, "bytes": 52408703},
   "reason": "main_mismatch", "data": {"fits": false}}]}
```

Los 6 campos del request real quedan **VERIFICADOS** (cierra el ítem
"body real de ui-updates NO VERIFICADO" de v1/v2). `install_id` ==
`device_id` del `access/status` de la misma sesión. `bytes` 52.408.703
coincide con la descarga OTA (52.408.703 B).

### Discrepancias clon-vs-real (updater)

| # | Real | Clon v2 | Causa |
|---|---|---|---|
| D1 | `GET {R2}/prod/renderer/manifest.json` → 200, 65.621 B (sobre firmado) | `GET /updater/renderer/manifest.json` → **404** | Falta la ruta (ver propuesta P-A) |
| D2 | Sobre firmado (firma Ed25519 válida) | U03 `/updater/ota-manifest.json` sirve el **payload decodificado** (61.538 B, sha256 `d9fc472e…`), sin `payload`/`signature` | El cliente lo rechazaría (`Gj` → null → `manifest refused: bad signature or format`) aunque la ruta coincidiera (ver P-B) |
| D3 | `GET {R2}/prod/renderer/files/{sha256}` (descarga de ficheros OTA) | `GET /updater/renderer/files/{sha256}` → **404**; U04 es `/updater/files/{sha256}` (otra ruta) | Falta la ruta (ver P-C) |
| — | `latest.yml` no pedido por el cliente en Linux | `latest.yml` tampoco pedido (U01 existe y responde) | **Sin discrepancia** (comportamiento idéntico) |

## 3. Código de referencia (grounding de lo esperado)

Renderer (`dist/assets/index-DPvWmDWj.js`, copia parcheada):
`Tj` = POST con `AbortController` timeout **`b7e=1e4`** (10 s);
`Sle(ok, body)`: no-2xx o `ok!==true` → `"error"`;
`m7e=[2e3,4e3,6e3]`, `g7e=25e3`; `f7e(E,elapsed)` = `m7e[E-1]` o
`null` si `E>3` o `elapsed+delay>25000`. Bucle interno: hasta 4
intentos con backoffs 2/4/6 s. Main (`dist-electron/main.js`):
`Ob` = chequeo OTA (`${hc}/renderer/manifest.json`, `hc` = `url:` de
`app-update.yml`); `Vj` = `main_hash !== mainHash` →
`main_mismatch`; 404 suprimido en silencio. `Mj()`/`_Ne()` leen el feed
de `app-update.yml`. `VI` (`[updater] checking`) usa
`electron-updater` (`checkForUpdates`).

## 4. Reintentos del sondeo — tabla con tiempos exactos

Tiempos `t_mono` del proxy (t=0 al arrancar el proxy; Electron
arranca ~+3,5 s después). Gaps medidos entre POSTs sucesivos.

### R1 — primer 200 lento 12 s (retenido por el proxy; el clon respondió 200 a los ~175 ms)

| Intento | Hora (UTC) | t_mono | Qué pasó |
|---|---|---|---|
| OPTIONS #1 | 09:45:22.208 | 6,558 | 204 |
| POST #1 | 09:45:22.214 | 6,563 | reenviado al clon al instante (200 del clon a +175 ms); respuesta **retenida 12 s** por el proxy |
| OPTIONS #2 | 09:45:34.211 | 18,561 | 204 (preflight caducado a los 12 s) |
| POST #2 | 09:45:34.214 | 18,564 | 200 en 124,6 ms → unlocked, fin del bucle |
| (respuesta #1) | 09:45:34.390 | 18,740 | el proxy la escribe a los 12,176 s → **`client_aborted`** (el cliente ya había abortado) |

Gap #1→#2 = **12,00 s = timeout 10 s + backoff 2 s**. Exacto según
schema. Sin más peticiones en ~100 s.

### R2 — primer intento 500 (`INTERNAL_ERROR` inyectado)

| Intento | Hora | t_mono | Qué pasó |
|---|---|---|---|
| OPTIONS | 09:48:01.002 | 6,950 | 204 |
| POST #1 | 09:48:01.007 | 6,955 | **500 inyectado** (0,2 ms; no llega al clon) |
| POST #2 | 09:48:03.027 | 8,975 | 200 en 164 ms → unlocked |

Gap = **2,02 s**. Sin 2º preflight (caché de preflight de Chromium,
~5 s). Sin más peticiones en ~110 s.

### R3 — 500, 500, conexión cortada

| Intento | Hora | t_mono | Qué pasó |
|---|---|---|---|
| OPTIONS | 09:50:24.614 | 7,340 | 204 |
| POST #1 | 09:50:24.619 | 7,344 | **500 inyectado** |
| POST #2 | 09:50:26.647 | 9,373 | **500 inyectado** |
| OPTIONS | 09:50:30.653 | 13,379 | 204 (preflight caducado) |
| POST #3 | 09:50:30.657 | 13,383 | **conexión cerrada sin respuesta** |
| POST #4 | 09:50:30.658 | 13,384 | 200 en 120,3 ms → unlocked |

Gaps JS: #1→#2 = **2,03 s**, #2→#3 = **4,01 s** (m7e[0], m7e[1]).
**POST #4 llegó 1 ms después de #3: NO es un reintento JS** — es el
reintento automático de Chromium a nivel de transporte cuando el
servidor cierra la conexión sin responder (el fetch de #3 se reintentó
en una conexión nueva y su 200 resolvió el mismo `NS()`; el bucle JS
vio `unlocked` y paró). Evidencia: el log de Electron de R3 tiene UNA
sola línea Sentry/boot/orb (sin recarga del renderer ni remontaje), y
el clon solo vio UN POST en R3 (09:50:30.779, el reintentado). El
conteo a nivel de proxy (4 POSTs) ≠ intentos JS (3 llamadas `NS()`).
El backoff JS queda intacto; la anomalía es de transporte, no del
cliente ni del clon.

### R4 — fallo siempre (500 ×5 inyectados; el 6º se reenvía y da 200)

| Intento | Hora | t_mono | Gap | Qué pasó |
|---|---|---|---|---|
| POST #1 | 09:52:50.434 | 6,870 | — | **500** |
| POST #2 | 09:52:52.497 | 8,933 | **2,06 s** | **500** |
| POST #3 | 09:52:56.506 | 12,943 | **4,01 s** | **500** |
| POST #4 | 09:53:02.516 | 18,952 | **6,01 s** | **500** → bucle interno agotado → estado `"unreachable"` |
| GET /health | 09:53:02.535 | 18,971 | +19 ms | **diagnóstico `net:diagnose`** (main): DNS + `GET {origin}/health` → 200 + control; es el paso que muestra la UI "can't reach servers" |
| POST #5 | 09:53:07.537 | 23,974 | **5,02 s** | **500** (ciclo externo, `BY[0]=5 s`) |
| POST #6 | 09:53:17.547 | 33,983 | **10,01 s** | 200 en 138,4 ms → unlocked (ciclo externo, `BY[1]=10 s`) |

**Bucle interno confirmado al milisegundo: 2,06 / 4,01 / 6,01 s.**
**Hallazgo: ciclo externo `BY=[5e3,1e4,2e4,3e4]`** (renderer,
efecto sobre estado `"unreachable"`): tras agotar el bucle interno el
cliente sigue sondeando cada 5 s, 10 s, 20 s, 30 s (tope 30 s) hasta
que un intento da `unlocked`/`locked`. El resumen de la ENTRADA
("reintentos 2/4/6 tope 25 s") describe solo el bucle interno. Sin más
peticiones tras el 200 en ~85 s.

### Discrepancias clon-vs-real (reintentos)

**Ninguna en el bucle interno** (R1–R4 reproducen 10 s + 2/4/6 s al
milisegundo). El ciclo externo `BY` es comportamiento del cliente,
no del clon: el clon lo soporta tal cual (responde 200 cuando se le
pregunta). Nota de método: en R4 el 6º intento da 200 porque el
escenario se agota y el proxy reenvía; el cliente habría seguido con
`BY[2]=20 s` si hubiera seguido fallando (no observado — ver §5).

## 5. Qué quedó NO VERIFICADO

- **Descarga/instalación de `electron-updater`**: no existe una versión
  mayor que 3.5.3 en ningún feed; `latest.yml` 3.3.7 < instalada → no
  hay nada que descargar en ningún escenario alcanzable.
- **Manifiesto OTA que ENCAJE** (`main_hash` igual + `created_at`
  mayor): requeriría un sobre firmado con la clave privada Ed25519 de
  Dexter (no existe en el material); el camino de descarga `SNe` (364
  ficheros) no es verificable sin una firma válida.
- **Ciclo externo más allá de 10 s**: `BY[2]=20 s` y `BY[3]=30 s` no se
  observaron (R4 terminó en el paso de 10 s). El tope de 30 s y la
  repetición indefinida quedan sin probar.
- **Disparador del 2º manifiesto** (~19 s tras el 1º; observado 5
  veces: 19,5 s real; 18,8 s P2/P2b; 19,15 s R1; 18,27 s R3): la
  separación es estable pero el disparador en código (temporizador vs
  foco de ventana) no está identificado.
- **Login Clerk, voz realtime/STT/TTS**: sin cambios respecto a v2
  (bloqueados por TLS externo / sin interacción).
- **P1**: observación cortada a ~130 s (silencio confirmado ≥126 s,
  no 180 s) por el corte manual de §6.
- **P2**: sesión parcial (~35 s) por el reinicio del runtime; su
  contenido quedó cubierto por la repetición completa P2b.

## 6. Incidentes

1. **Bug `PPID` en `run-sesion.sh`**: `PPID` es readonly en bash; la
   asignación `PPID=$!` falló y el `kill $PPID` del paso 5 habría
   matado al shell padre. Detectado durante P1 (t+115 s): corté P1 con
   `process.kill` a ~t+125 s antes de que llegara al paso 5.
   **Corregido** (`PROXY_PID`) antes de P2; todas las sesiones
   posteriores terminaron limpias (exit 0).
2. **Reinicio del servicio de ejecución** durante el lanzamiento de P2
   (~09:39:44 UTC): mató Electron/proxy/shim/Xvfb y mi clon (sesión
   `proc_da5a3bcd9961`, SIGTERM). P2 quedó parcial pero con toda la
   evidencia clave ya capturada; se repitió entera como P2b.
3. **Puertos ocupados por otro trabajador v3** (sesión packed paralela
   en vivo): clon 18080, manifest-server 18081, renderer 17872. Por
   eso mi clon va en 18083, proxy 18084, shim 18085. Sus procesos
   terminaron solos ~09:36:02 (último artefacto `body-real.json`;
   su `electron-packed.log` termina 09:34:01) — **no los maté yo**; mi
   `process.kill` solo afectó a mi árbol de sesión.
4. **Mi primera validación del proxy** contestó el manifest-server del
   otro trabajador (18081 ocupado): 501/`not found`. Resuelto cambiando
   a 18084 y reempaquetando el asar.
5. **Actividad posterior a mi limpieza (no mía, no tocada)**: a las
   09:59 UTC otro agente arrancó una sesión con mi harness
   (`start-clon.sh` + proxy 18084 + `packed/Dexter`; pids 6102/6137/
   6169, en vivo al cerrar este informe). Esa instancia truncó
   `logs/clon-sesion-v3.log` (nuevo banner 09:59:22) y está escribiendo
   en `clon-sesion-v3.db`. **Las citas del log del clon en este
   informe proceden de lecturas hechas durante mis sesiones** (y de
   los ficheros preservados `clon-sesion-v3-P1.log` y
   `clon-sesion-v3-P2parcial.log`); los conteos de BD del §8 son el
   estado al final de mis sesiones (~09:55 UTC), no el actual.

## 7. Propuestas concretas para el clon (NO aplicadas — `server.py` sin tocar, md5 `9c7abb71…` al inicio y al final)

**P-A — ruta del manifiesto OTA (prioritaria, D1).**
`GET /updater/renderer/manifest.json` → 200 con el **sobre firmado**
(65.621 B, sha256 `8015aa08…`, reconstruible desde
`backend-hunt/ota-renderer/manifest-payload.bin` +
`manifest-signature.bin`; copia verificada en
`sesion-v3/manifest-envelope.json`). Con esto, el cliente packed
contra el clon reproducirá `main_mismatch` exactamente como en P2b
(sin shim). No basta con cambiar la ruta: hay que servir el sobre,
no el payload.

**P-B — U03 sirve bytes que el cliente rechazaría (D2).**
`/updater/ota-manifest.json` sirve el payload decodificado (61.538 B).
Si se mantiene como alias, debe servir el sobre firmado; si no, el
cliente lo descartaría con `manifest refused: bad signature or
format` (el `Gj` exige `payload`+`signature` base64 y firma Ed25519
válida). El cliente nunca pide esta ruta; es solo un alias de
conveniencia.

**P-C — ruta de ficheros OTA (D3).**
`GET /updater/renderer/files/{sha256}` → 200 con el fichero OTA
(verificación sha256+tamaño como en `_serve_ota_file`). U04
(`/updater/files/{sha256}`) no coincide con lo que pide el cliente.
Solo observable si alguna vez encaja un manifiesto (hoy imposible
sin la clave de firma — ver §5), pero la ruta debe existir para que
el clon sea fiel.

**P-D — `latest.yml` (sin urgencia).** U01 ya existe y responde 200
(292 B, versión 3.3.7). El cliente Linux no lo pide (ver §2); no hay
nada que cambiar, pero conviene no borrarlo: en Windows/macOS el
`electron-updater` sí lo usaría.

**P-E — body real de `ui-updates` (dato, no cambio).** El clon ya lo
persiste en `evento_telemetria`; el ejemplo real de §2 puede usarse
como fixture de validación (6 campos + evento `seen` con
`reason`/`data.fits`). Nada que cambiar en el handler.

## 8. Artefactos (`~/workspace/dexter-clon/cliente-local/sesion-v3/`)

- `informe-sesion-v3.md` (este archivo).
- `packed/` — runtime Electron 30.5.1 + binario `Dexter` + `app.asar`
  parcheado (sha256 `37b16b17…`) + `app.asar.unpacked` (nativos Linux)
  + `app-update.yml` (restaurado al clon: `18083/updater`; copia del
  shim en `app-update.yml.clon`).
- `packed-build/` — `app-src/` (fuente parcheada a 18084), `app-v3.asar`
  y su `.unpacked`.
- `proxy.py`, `shim.py`, `escenarios/*.json`, `run-sesion.sh`,
  `start-clon.sh`, `manifest-envelope.json` (sobre real, 65.621 B).
- `clon-sesion-v3.db` — BD de la sesión: 10 `sesion_acceso` (2 de
  validación + 8 del cliente), 2 `evento_telemetria` (ui-updates P2/P2b)
  **al final de mis sesiones (~09:55 UTC)** — otro agente la está
  escribiendo desde las 09:59 (ver §6.5).
- `logs/` — por sesión: `electron.log`, `proxy.ndjson` (tiempos ms),
  `shim.ndjson` (P2/P2b), `run.log`, `xvfb.log`, `inicio/fin.txt`,
  `userdata-prev/`, `userdata-files.txt`; `clon-sesion-v3*.log` (log
  del clon; el de P1 sin timestamps, los demás con ms); logs de
  validación del proxy.

## 9. Limpieza final (verificada al final de mis sesiones, ~09:56 UTC)

0 procesos Electron/Xvfb/proxy/shim/clon propios; puertos
18080–18085, 17872 y 6099 libres; `server.py` intacto
(md5 `9c7abb7145e5c26dd866fc8383f6b399`); originales forenses sin tocar
(`app.asar` original md5 `5127db1f…` intacto en `packed/` de origen y
en `dinamico/`); ZIPs forenses intactos. **Después** de esa
verificación, otro agente arrancó su propia sesión con este harness
(ver §6.5) — sus procesos/puertos actuales no son míos.
