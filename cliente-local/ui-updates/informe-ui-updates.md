# ui-updates — informe v3 (trabajador 2)

Fecha: 2026-12-06. Cliente real Dexter 3.5.3 (Electron 30.5.1, `moderai-desktopapp`).
Fuentes: `~/workspace/dexter-forense/fuente/src-main/main.js` (beautificado v4,
500.037 líneas totales del cliente), captura larga run 1
(`dexter-forense/captura-total/trafico/captura-larga.mitm`), manifiesto OTA real,
y dos sesiones propias contra el clon v2 en 127.0.0.1:18080.

## Veredicto

- **Trigger: SÍ, encontrado y reproducido.** No es un evento de UI, ni login,
  ni suscripción, ni ninguna ventana (orb/notch/pointer/game/gun): es la
  **telemetría del actualizador OTA del renderer**. El POST solo existe si el
  chequeo del manifiesto OTA genera un evento en el outbox local.
- **Body real: SÍ, conseguido dos veces.** Una, extraído del `.mitm` de la
  captura real contra el backend de Railway (run 1, 2026-12-05 23:25:15 UTC);
  otra, reproducido en vivo contra el clon con el cliente packed parcheado
  (2026-12-06 09:31:23 UTC), byte-idéntico en estructura y valores salvo
  `install_id` (deriva del machine-id, que rota en esta VM) y `at`.
- **El clon v2 acepta el body real: SÍ.** Replay del body exacto del run packed
  → `200 {"ok":true,"stored":0}` (22 B). Divergencia real vs clon: el backend
  real devolvió `stored:1` con 1 evento; el clon devuelve siempre `stored:0`
  (propuesta de cambio al final).

## 1. Forense del cliente (todo en `fuente/src-main/main.js`)

### 1.1 El POST: `RA()` (líneas 69613–69650, fetch en 69631)

```js
async function RA() {
  if (Ms && (clearTimeout(Ms), (Ms = null)),
    !(Nb || !((e = me.outbox) != null && e.length) || !QD)) { ... }
    const t = aNe({ outbox: me.outbox, reported: me.reported ?? [] },
        { install_id: Bj(), app_version: V.getVersion(),
          platform: process.platform, arch: process.arch,
          channel: (hc || "").split("/").pop() || "" }),
      n = await Kp.fetch(`${QD}/desktop/ui-updates`, { method: "POST",
        headers: { "Content-Type": "application/json",
          ...(e1 ? { "X-API-Key": e1 } : {}),
          "X-Client-Version": V.getVersion(),
          "X-Client-Platform": process.platform },
        body: JSON.stringify(t), signal: AbortSignal.timeout(15e3) });
    (n.ok || n.status === 400) &&
      (me.outbox.splice(0, t.events.length), eo(),
      n.ok && me.outbox.length && (Ms = setTimeout(() => void RA(), 1e3)));
```

- `QD` (línea 69199): `https://dexter-backend-prod.up.railway.app/v1` (sin `/`
  final). `e1` (línea 69200): clave API fallback del cliente (valor NO
  reproducido en este informe, como en v2).
- **Guarda de envío:** si el outbox está vacío NO hay llamada. Si `ok` o `400`,
  vacía del outbox los eventos enviados y persiste el estado (`eo()`); si
  quedan eventos, reintenta a 1 s; si la respuesta no es ok/400 o hay excepción
  de red, los eventos quedan y se reintentan en el siguiente ciclo (contrato
  v8 B77, mismo tratamiento).
- **Límites** (líneas 69169–69171): outbox máx. 100 eventos (`XD`), reportados
  máx. 300 (`JD`), máx. 50 eventos por envío (`iNe`).

### 1.2 Quién llena el outbox: `ni()` (69597–69611) + `oNe()` (69183–69191)

```js
function ni(e, t, n = {}) {
  const r = typeof t == "string" ? xA(t) : t, i = r ? sNe(r) : { id: t };
  (me.outbox ?? (me.outbox = []), me.reported ?? (me.reported = []));
  oNe(s, { event: e, at: new Date().toISOString(), release: i, ...n }) &&
    (eo(), Ms || (Ms = setTimeout(() => void RA(), 5e3)), ...);
}
function oNe(e, t) {  // dedupe por `${release.id}:${event}` en reported
  const n = `${t.release.id}:${t.event}`;
  return e.reported.includes(n) ? !1 : (e.reported.push(n), ..., e.outbox.push(t), !0);
}
```

- Cada evento es `{event, at (ISO), release, ...extras}`. `release` lo construye
  `sNe()` (69172–69180): `{id, channel?, app_version?, built_at (= created_at),
  commit?, files (nº), bytes (suma de sizes)}`.
- **Dedupe persistente:** un mismo `release.id:event` solo se reporta UNA vez
  en la vida del `state.json` (`~/.config/Dexter/renderer-ota/state.json`,
  escrito por `eo()`, líneas 69248–69255). Esto explica por qué en la captura
  total el POST apareció solo en el run 1 y no en los runs 2–4: `reported` ya
  contenía `prod-20261121T053940Z-ef84e45:seen` (el `state.json` en disco antes
  de mis sesiones era exactamente
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`).
- `ni()` programa el envío diferido 5 s (`Ms`); pero `Ob()` además llama a
  `RA()` directamente en su `finally` (línea 69593), así que tras un chequeo
  OTA el POST sale casi inmediato (en el run real: evento 23:25:14.667Z,
  POST 23:25:15.28Z, 0,6 s después).

### 1.3 Todos los eventos posibles (únicos llamadores de `ni()`)

| Evento | Dónde (línea) | Cuándo |
|---|---|---|
| `seen` + `data:{fits:false}`, `reason` | `Ob()` 69574–69582 | Manifiesto descargado y verificado, pero NO encaja (`Vj()` 69128–69140: `failed_before`, `other_channel`, `main_mismatch`, `not_newer`, `older_than_built_in`) |
| `seen` + `data:{fits:true}` | `Ob()` 69562 | Manifiesto ya es el activo/pendiente (mismo id) |
| `downloaded` + `data:{ms, downloaded, bytes}` | `SNe()` 69522–69525 | Nueva release descargada y verificada |
| `applied` + `reason: launch/downloaded` | `Xj()` 69367, `JI()` 69469 | Release aplicada al arrancar / tras descargar, en ventana quieta |
| `started` + `data:{tries}` | `yNe()` 69430 | El renderer confirma arranque con la nueva release (`app:ota:confirm`) |
| `failed` + `reason` | `Xj()` 69350 (`never_started`), `Qj()` 69421 (`not_confirmed_in_time`, `renderer_<reason>`) | La release no arrancó / el renderer murió |
| `dropped` + `reason` | `Yj()` 69299–69321 (`unreadable`, `modified`, `files_missing`, no-encaja) | Bundle almacenado inválido |

Ningún evento proviene de interacción con la UI (clics, ventanas orb/notch/
pointer/game/gun, login, música, voz). El sistema es exclusivamente OTA.

### 1.4 La cadena completa del trigger

1. **Puerta `AA()`** (línea 69232): `AA = () => !!(Dl && hc && ov.trim())`.
   - `Dl` = `dist/ota-files.json` local válido (schema 1 + `main_hash` +
     `built_at` + `files` array), leído por `gNe()` (69257).
   - `hc` = URL del feed OTA, leída de `process.resourcesPath/app-update.yml`
     (línea `url:`) por `_Ne()` (69270). En el paquete real:
     `https://pub-74bbdb71b8694c30a1d545f83a85ed5e.r2.dev/prod` → de ahí
     `channel = "prod"` (último segmento, línea 69629).
   - `ov` = clave pública Ed25519 embebida (líneas 69196–69198).
2. **`Xj()`** (69340–69372) carga `Dl`/`hc` y el estado (`mNe()`, lee
   `state.json`); si `!V.isPackaged` retorna sin inicializar nada. Se llama
   desde el handler `ready` (línea 77011, `Kxe(Xj(), …)`), ANTES de `INe()`
   (línea 77108).
3. **`INe()`** (69652–69690) solo registra temporizadores si `AA()` es verdad:
   `Ob("startup", 0)` a los 20 s (`lNe`, línea 69204), `Ob("interval")` cada
   30 min (`dNe`, 69205), `Ob("window-focus")` en cada foco de ventana,
   `JI("quiet")` cada 30 s (`hNe`, 69208). Sin `AA()`, nada de esto existe.
4. **`Ob()`** (69544–69595): si `AA()` y no hay chequeo en curso (`Ab`) y han
   pasado 5 min desde el último (`fNe`, 69206) y no hay update arrancando ni
   diálogo de electron-updater (`Fj()`, 68598), descarga
   `${hc}/renderer/manifest.json?t=<ms>`, verifica la firma Ed25519 con `Gj()`
   (69082–69126, schema 1, id `[A-Za-z0-9._-]{1,100}`, `main_hash` hex 64,
   `created_at` válido), evalúa encaje con `Vj()` y, según el resultado, llama
   a `ni("seen", …)` (o a `SNe()` → `ni("downloaded")` → `JI()` →
   `ni("applied")` si encaja y es nueva). `JI()` (69452–69471) solo cambia si
   no hay arranque en curso, no hay updater ocupado y la ventana está quieta
   (`vNe()`/`nNe()`, 69437–69450/69146–69157: sin foco, idle ≥180 s, o idle
   ≥30 s sin ventanas visibles).
5. **`RA()`** envía el outbox (máx. 50 eventos) con el body de 6 campos.

### 1.5 `install_id`: `Bj()` (68637) ← `bxe()` (68616)

`sha256("dexter:" + machine-id)[:32]` en Linux (lee `/etc/machine-id`;
fallback `hostname()`). Es el MISMO valor que el `device_id` de
`POST /v1/access/status`: el renderer lo obtiene por IPC `app:get-device-id`
(main.js:77046) vía `window.appInfo.getDeviceId` (renderer
`index-DPvWmDWj.js:123230-123257`, `qle()`; fallback localStorage
`dexter.access.device_id` con UUID aleatorio si el IPC falla).
**Verificado en vivo:** en mi run packed, `install_id` del POST al clon ==
`sha256("dexter:"+/etc/machine-id actual)[:32]` (comparación booleana, valores
no reproducidos). El valor de la captura real (Dec 5) difiere porque
`/etc/machine-id` rotó después (mtime 2026-12-06 07:58) — la fórmula es la
misma, el insumo cambió.

### 1.6 Por qué en desempaquetado NUNCA se dispara

`Xj()` retorna en la primera línea si `!V.isPackaged`, sin asignar `Dl`/`hc`;
`AA()` queda falso para siempre; `INe()` no registra ni el temporizador ni el
handler de foco; `Ob()`/`ni()` no se ejecutan jamás; el outbox permanece
vacío; `RA()` no llama. Además en la copia desempaquetada NO existe
`app-update.yml` (solo `dist/ota-files.json` sí existe), así que aunque se
forzara `Xj()`, `hc` sería `null`. **Abrir/cerrar ventanas, pulsar en la UI o
dejarlo correr no puede dispararlo en este modo.** En la sesión v2 el log de
Electron tenía 0 líneas `[ota]` (solo `[updater] skipped (dev mode)`), y el
`state.json` en disco era anterior a esa sesión (00:18, no reescrito a las
07:24): confirmación de que el subsistema OTA no llegó a inicializarse.

## 2. Body real

### 2.1 Captura real contra Railway (run 1, 2026-12-05 23:25:15 UTC)

Extraído del `.mitm` con el lector `mitmproxy` del venv de la captura total
(`captura-larga.mitm`, flujo nº 9 de `flows.txt`). Request 434 B, resp
`200 {"ok":true,"stored":1}` (22 B). Headers: `Content-Type: application/json`,
`X-API-Key` (fallback, valor no reproducido), `X-Client-Version: 3.5.3`,
`X-Client-Platform: linux`, `User-Agent: … Dexter/3.5.3 Chrome/124.0.6367.243
Electron/30.5.1 …`, más `sentry-trace`/`baggage`.

```json
{"install_id":"<32 hex, ver §1.5>","app_version":"3.5.3","platform":"linux",
 "arch":"x64","channel":"prod",
 "events":[{"event":"seen","at":"2026-12-05T23:25:14.667Z",
  "release":{"id":"prod-20261121T053940Z-ef84e45","channel":"prod",
   "app_version":"3.3.7","built_at":"2026-11-21T05:39:40.963Z",
   "commit":"ef84e457599aa24f314e94df9d90b418eab45f75","files":364,"bytes":52408703},
  "reason":"main_mismatch","data":{"fits":false}}]}
```

- Guardado en `ui-updates/body-real.json` con `install_id` redactado (es un
  identificador de máquina; precedente v2: no reproducir valores de
  `device_id`/`install_id` en archivos).
- Huella del body EXACTO de 434 B (para verificar contra el `.mitm` sin
  revelar el valor): sha256
  `3664e9f9c02242e94cf86922d3c58fffe04e1c5e47e8a3131214b7c7ed50a767`.
- Todos los campos de `release` verificados contra el manifiesto OTA real
  (`backend-hunt/ota-renderer/manifest-payload.bin`): id, channel `prod`,
  app_version `3.3.7`, 364 ficheros, 52.408.703 B, `created_at`
  2026-11-21T05:39:40.963Z, commit `ef84e45…` — idénticos. El `main_hash` del
  manifiesto (`a3fe347e…`) difiere del built-in de 3.5.3 (`9de2978e…`, en
  `cliente-local/app/dist/ota-files.json`) → `main_mismatch`, exactamente el
  `reason` del body. La app instalada (3.5.3) es MÁS NUEVA que el manifiesto
  (3.3.7): el canal OTA va por detrás; por eso el evento es `seen`+`fits:false`
  y nunca `downloaded`/`applied` con este manifiesto.
- Cronología del run real (UTC): Dexter lanzado 23:25:09 → manifiesto nº 1
  pedido 23:25:13.57 → evento `seen` 23:25:14.667 → POST 23:25:15.28 →
  manifiesto nº 2 pedido 23:25:33.11 (temporizador `startup` de 20 s). El
  primer chequeo (~+4,5 s, antes de los 20 s) solo puede ser `Ob("window-focus")`
  (inferencia por tiempos; el log no registra el motivo de `Ob`).

### 2.2 Reproducción en vivo contra el clon (run packed, 2026-12-06 09:31–09:34)

Método (`ui-updates/run-packed.sh` + `packed-test/manifest-server.py`):
copia de `app-dexter` (binario `Dexter` real), asar extraído con
`@electron/asar` v4.3.4, parche QD → `http://127.0.0.1:18080/v1` en los 3
ficheros (6 sustituciones, igual que `parche-cliente.py`; 0 restos del host
real, verificado tras reempaquetar), `app-update.yml` → 
`http://127.0.0.1:18081/prod`, manifiesto REAL servido en local
(`ui-updates/manifest-real.json`, 65.621 B, firma intacta). `state.json`
respaldado (`state-json-backup-20261206.json`) y borrado antes (dedupe limpio),
RESTAURADO al final. Sin proxy externo, sin login.

Resultados (150 s, Dexter vivo todo el tiempo):
- Manifiesto pedido 2× por el cliente: 09:31:23 (~2 s tras arrancar, chequeo
  por foco de ventana) y 09:31:43 (+20 s, temporizador `startup`). El curl de
  readiness fue el tercer hit. Log Electron: 1 línea `[ota] UI update doesn't
  fit this app { id: 'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }`.
- **`POST /v1/desktop/ui-updates` ×1 al clon, ya en t+15 s**, 0 más en 135 s.
  Fila en `clon-ui-packed.db` (`evento_telemetria`): body con los 6 campos;
  `events[0]` idéntico al real salvo `at` (2026-12-06T09:31:23.348Z) e
  `install_id` (el de la máquina actual, fórmula §1.5 verificada). El resto
  (`seen`, `main_mismatch`, `fits:false`, release completa 364/52408703) es
  byte a byte el mismo.
- `POST /v1/access/status` ×1 (el sondeo habitual). Nada más.
- Tráfico lateral en el servidor de manifiesto (no relacionado con ui-updates):
  `GET /health` 09:33:16 y `GET /` 09:33:33. El primero coincide con el
  diagnóstico de red `net:diagnose` (`main.js:76264-76287`, que pide
  `${origin}/health`); para el segundo no se encontró call-site. No afectan
  al resultado.

### 2.3 Control negativo desempaquetado (`run-unpacked.sh`, 09:28–09:30)

Cliente parcheado v2 (Electron stock) contra el clon, 75 s, sin preflight
POST: `access/status` ×1, **`ui-updates` ×0**, 0 líneas `[ota]` en el log.
Reproduce la sesión v2 (180 s, mismo resultado). Confirma §1.6 en vivo.

### 2.4 Replay del body real contra el clon v2

Body exacto del run packed (reconstruido desde `clon-ui-packed.db`) →
`200 {"ok":true,"stored":0}` (22 B). Segunda replay con la forma exacta de
Dec 5 (mismo `events[0]`, `install_id` neutro) → mismo `200 stored:0`.
El clon valida los 6 campos y persiste el payload; la única divergencia es
`stored`.

## 3. Schema del body (con evidencia)

| Campo | Tipo | Valor real | Evidencia |
|---|---|---|---|
| `install_id` | string, 32 hex | sha256 `dexter:<machine-id>` | main.js:68616–68637, 69624; verificado §1.5 |
| `app_version` | string | `3.5.3` | `V.getVersion()`, main.js:69626 |
| `platform` | string | `linux` | `process.platform`, main.js:69627 |
| `arch` | string | `x64` | `process.arch`, main.js:69628 |
| `channel` | string | `prod` | último segmento de `hc`, main.js:69629; `app-update.yml` real |
| `events` | array, máx. 50 | 1 evento `seen` | `aNe()` 69193–69195, `iNe`=50 (69171) |

Evento: `{event, at (ISO), release:{id, channel?, app_version?, built_at,
commit?, files, bytes}, reason?, data?}` — `sNe()` 69172–69180. Campos
opcionales (`channel?`, `app_version?`, `commit?`) se omiten si el manifiesto
no los trae (`|| void 0`); en el manifiesto real todos están presentes.
`data` y `reason` son extras por evento (`seen` no-encaja: `reason` +
`data:{fits:false}`; `downloaded`: `data:{ms,downloaded,bytes}`).

## 4. Qué quedó NO VERIFICADO

- **Otros eventos (`downloaded`/`applied`/`started`/`failed`/`dropped`):** con
  el manifiesto real disponible (3.3.7, más antiguo que la app 3.5.3) el único
  evento observable es `seen`+`main_mismatch`. Observar los demás exigiría un
  manifiesto firmado con `main_hash` igual al built-in y `created_at` posterior
  — imposible sin la clave privada Ed25519 del publicador (solo está la
  pública `ov`). Los formatos de esos eventos son solo los del código
  (tabla §1.3), no tráfico real.
- **Reintentos de `RA()`:** no se observó ningún fallo de envío (todos los
  POST fueron 200 al primer intento). El código dice: reintento a 1 s si
  quedan eventos tras un `ok`; eventos retenidos si no-ok/no-400 o excepción.
  NO VERIFICADO en tráfico.
- **El motivo exacto del primer chequeo OTA** (`window-focus` vs otro): el log
  no registra el argumento de `Ob()`; la atribución es inferencia por tiempos
  (antes de los 20 s del temporizador `startup`), consistente en los dos runs
  (real y packed).
- **Las dos sondas `GET /health` y `GET /` al feed OTA** en el run packed:
  mecanismo del primero identificado (`net:diagnose`, main.js:76264–76287);
  qué invocó `net:diagnose` en ese momento y el origen del `GET /`, sin
  determinar. Irrelevante para ui-updates.
- **Login/suscripción:** innecesarios para este endpoint (no hay `Authorization`
  en `RA()`; el sondeo B77 y el run real lo confirman: 200 sin sesión). No se
  probó con cuenta de javier ni hace falta para este endpoint.
- **`stored` del clon:** ver propuesta abajo; el valor `stored:1` del backend
  real con 1 evento se observó una sola vez (run 1).

## 5. Propuesta concreta para el clon (NO se editó `server.py`)

En `server.py`, handler B77 (`POST /v1/desktop/ui-updates`, ~líneas
1009–1058): hoy responde siempre `{"ok":true,"stored":0}`. Evidencia en
contra: el backend real devolvió `stored:0` con `events:[]` (sondeo B77) y
`stored:1` con 1 evento (run 1 real). Propuesta: devolver
`{"ok":true,"stored":len(payload["events"])}` (0 con array vacío, N con N
eventos), manteniendo el resto (validación de los 6 campos, persistencia en
`evento_telemetria`). Es un cambio de 1 línea en la respuesta y alinea el clon
con los dos únicos valores reales observados.

## 6. Artefactos (`~/workspace/dexter-clon/cliente-local/ui-updates/`)

- `informe-ui-updates.md` — este informe.
- `body-real.json` — body real de Dec 5 con `install_id` redactado (sha256 del
  body exacto de 434 B: `3664e9f9…767`, §2.1).
- `manifest-real.json` — manifiesto OTA real `{payload, signature}` (65.621 B)
  extraído de `captura-larga.mitm`.
- `run-unpacked.sh`, `run-packed.sh`, `packed-test/manifest-server.py` —
  guiones reproducibles de ambas sesiones.
- `clon-unpacked-raw.log`, `electron-unpacked.log`, `timeline-unpacked.txt`,
  `clon-ui-unpacked.db` — control negativo (0 ui-updates).
- `clon-packed-raw.log`, `electron-packed.log`, `timeline-packed.txt`,
  `clon-ui-packed.db`, `packed-test/manifest-hits.log` — run packed
  (1 ui-updates, body en `evento_telemetria`).
- `clon-replay-raw.log`, `clon-ui-replay.db` — replays 2/2 → 200 `stored:0`.
- `packed-test/app-dexter/` — Dexter 3.5.3 packed con asar parcheado (6
  sustituciones, 0 restos del host real) y `app-update.yml` local;
  `packed-test/asar-src/` — fuente del asar parcheado.
- `state-json-backup-20261206.json` — `state.json` previo, restaurado en
  `~/.config/Dexter/renderer-ota/state.json` al final del run packed. NOTA:
  a las 09:36 el `state.json` en disco ya era `{"bad":[]}` — lo reescribió
  la sesión `sesion-v3` de otro trabajador (arrancó 09:34, comparte el mismo
  `userData`); no se tocó. El respaldo previo a mi run se conserva en este
  fichero.
- `logs/realtime-debug.txt` — log propio de la app creado por el run
  desempaquetado (warmup música, como en v2).

Limpieza final verificada: puertos 18080/18081 libres; sin procesos propios
(clon, manifest-server, Dexter, Electron, Xvfb) — el Xvfb :99 y el Dexter
`sesion-v3` visibles en `ps` a las 09:34 son de otro trabajador, no se tocaron.
