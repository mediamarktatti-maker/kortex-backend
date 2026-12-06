# ui-updates — otros eventos, informe v5 (bloque 2)

Fecha: 2026-12-06. Cliente real Dexter 3.5.3 (Electron 30.5.1, `moderai-desktopapp`,
packed parcheado v3). Clon v4 (`server.py` md5 `0bec5e9b440c9291b7d88b87f4df1e68`,
idéntico a v3; el ZIP v4 es `dexter-clon-backend-v4-20261206.zip`).
Fuentes: `~/workspace/dexter-forense/fuente/src-main/main.js` (77.870 líneas),
5 sesiones propias contra el clon en 127.0.0.1:18080 + feed OTA local en 18081.

## Veredicto

- **Inventario completo: 6 eventos, 12 call sites de `ni()` — confirmados por
  grep exhaustivo** (no hay ningún otro llamador ni ningún otro nombre de
  evento en el subsistema OTA). Ver §1.
- **3 eventos nuevos CAPTURADOS en vivo contra el clon, con body real:
  `dropped` (×2 variantes: `unreadable` y `main_mismatch`) y `failed`
  (`never_started`).** Ver §2 y §3. Son los primeros bodies reales de eventos
  distintos de `seen` que existen en todo el proyecto.
- **El camino para forzarlos NO es el servidor: es el estado local en disco
  (`~/.config/Dexter/renderer-ota/state.json` + `bundles/`)**, que `Xj()` lee
  en cada arranque. Es la misma clase de manipulación que el parche v3 del
  cliente packed (QD / `app-update.yml`): el cliente es real, el código es
  real, el POST es real; lo simulado es el estado previo en disco, no el
  evento. Ver §2.
- **Manifiesto corrupto o tocado → CERO eventos.** `Ob()` rechaza el
  manifiesto en `Gj()` y retorna sin llamar a `ni()` (solo log
  `manifest refused`). Ver §4.
- **BLOQUE CERRADO EN LO ALCANZABLE, NO EN LO TOTAL:** `downloaded`,
  `applied` y `started` (y las variantes `failed` por `Qj`, y `dropped`
  `modified`/`files_missing`, y `seen` con `fits:true`) siguen siendo
  **imposibles sin la clave privada Ed25519 de Dexter**, porque todos exigen
  un manifiesto firmado cuyo `main_hash` sea el built-in de la app 3.5.3
  (`9de2978e…`) y con `created_at` posterior al built-in. La evidencia de
  búsqueda está en §5. No hay más caminos por probar en este bloque sin esa
  clave: el inventario de call sites es exhaustivo y cada camino imposible
  tiene su guarda identificada con file:line.

## 1. Inventario exhaustivo de eventos (todo en `fuente/src-main/main.js`)

Búsqueda: `grep -n 'ni(' main.js` → 12 call sites, todos dentro del
subsistema OTA (líneas 69082–69690). `grep` de los literales
`"seen"|"downloaded"|"applied"|"started"|"failed"|"dropped"` fuera de ese
rango no devuelve ningún otro emisor (los demás hits son strings de OBS,
audio y UI sin relación con `ni()`). `ni()` es `function ni(e, t, n = {})`
(69597–69611); su único consumidor de red es `RA()` (69613–69650).

| Evento | Call site(s) | Función que lo emite | Condición exacta |
|---|---|---|---|
| `seen` + `data:{fits:true}` | 69562 | `Ob()` | Manifiesto verificado y su `id` == `me.active.id` o `me.pending.id` |
| `seen` + `reason`, `data:{fits:false}` | 69574–69582 | `Ob()` | Manifiesto verificado pero `Vj()` dice no-encaja (`failed_before`, `other_channel`, `main_mismatch`, `not_newer`, `older_than_built_in`) |
| `downloaded` + `data:{ms, downloaded, bytes}` (+ `reason` = motivo de `Ob`) | 69523–69525 | `SNe()` | Nueva release descargada (364 archivos o los que falten) y verificada sha256/size, manifiesto guardado, `me.pending` fijado |
| `applied` + `reason:"launch"` | 69367 | `Xj()` | Al arrancar, `me.active` pasa `Yj()` (válido y encaja) → se usa como renderer |
| `applied` + `reason` = motivo de `JI` (`"downloaded"`, `"quiet"`, `"lock-screen"`) | 69469 | `JI()` | `me.pending` pasa `Yj()` y la ventana está quieta (`vNe()`/`nNe()`: sin foco, idle ≥180 s, o idle ≥30 s sin ventanas visibles) y no hay arranque en curso ni updater ocupado (`Fj()`) |
| `started` + `data:{tries}` | 69430 | `yNe()` | El renderer confirma arranque con la nueva release por IPC `app:ota:confirm` (registrado en `INe()`, 69654) mientras `me.booting` está fijado |
| `failed` + `reason:"never_started"`, `data:{tries}` | 69350 | `Xj()` | Al arrancar, `me.booting` existe y `Qxe()` es verdad: `quit==true` o `tries >= 3` (`Jxe`, 69142) |
| `failed` + `reason` (`"not_confirmed_in_time"` o `"renderer_<reason>"`) | 69421 | `Qj()` | `me.booting` fijado y (a) pasan 60 s sin confirmación (`NA()`, `uNe` 69202) o (b) el proceso renderer muere (`render-process-gone`, registrado en `INe()`, 69660) con motivo distinto de `clean-exit` |
| `dropped` + `reason:"unreadable"` | 69299 | `Yj()` | `xA(e.id)` devuelve null: falta `bundles/<id>/ota-manifest.json`, no es JSON, o la firma Ed25519 no verifica, o el `id` no coincide |
| `dropped` + `reason` de `Vj()` | 69304 | `Yj()` | El manifiesto almacenado verifica firma pero ya no encaja (`Vj()`: `failed_before`, `other_channel`, `main_mismatch`, `not_newer`, `older_than_built_in`) |
| `dropped` + `reason:"modified"` | 69316 | `Yj()` | Manifiesto almacenado encaja, pero algún archivo del bundle difiere en tamaño o sha256 |
| `dropped` + `reason:"files_missing"` | 69321 | `Yj()` | Manifiesto almacenado encaja, pero falta algún archivo del bundle (`readFileSync` lanza) |

Funciones de apoyo (todas en el mismo fichero):

- `Gj(e, t)` (69082–69126): parsea `{payload, signature}` base64, verifica la
  firma Ed25519 con la pública `ov` (69196–69198) vía `b4()`, y valida schema
  1, `id` `[A-Za-z0-9._-]{1,100}`, `main_hash` hex 64, `created_at` válido.
  Cualquier fallo → `null`. **No hay camino que esquive la firma.**
- `Vj(e, t)` (69128–69140): orden de guardas — `bad` → `other_channel` →
  `main_hash !== Dl.main_hash` → `created_at` vs `builtInAt`/`activeCreatedAt`.
  `Dl` es el built-in `dist/ota-files.json` (`gNe()`, 69257): `main_hash`
  `9de2978e57fcf9125f28d94fb563516e0ce677d9b5dc7644e388fb0a48a023ec`,
  `built_at` `2026-12-02T02:46:50.681Z`.
- `Yj(e)` (69297–69325): revalida un bundle almacenado; es la puerta de
  `dropped`. La llaman `Xj()` (arranque) y `JI()` (aplicación en caliente).
- `Xj()` (69340–69372): corre en el handler `ready` (línea 77011); lee
  `state.json` con `mNe()` (69233–69246), procesa `me.booting` (→ `failed`
  `never_started` o reintento), promueve `pending`→`active`, valida con
  `Yj()` (→ `dropped` o `applied` `launch` + `me.booting` nuevo).
- `SNe(e, t, n)` (69476–69529): descarga `${hc}/renderer/files/<sha256>` con
  4 workers (`pNe`, 69207), verifica size+sha256 por archivo, reusa copias
  locales (`rNe()`), escribe `<id>.partial` → renombra a `<id>`, guarda el
  manifiesto, fija `me.pending`, luego `ni("downloaded")` y `JI("downloaded")`.
- `Ob(e, t = fNe)` (69544–69595): descarga `${hc}/renderer/manifest.json`,
  `Gj()` → si `null`, log `manifest refused: bad signature or format` y
  **retorna sin evento**; si encaja y es nuevo → `SNe()`; si no encaja →
  `seen` + `fits:false`. En `finally` llama a `RA()`.
- `oNe()` (69183–69191): dedupe persistente por `${release.id}:${event}` en
  `reported` (máx. 300, `JD`); un evento ya reportado no se vuelve a emitir
  en la vida del `state.json`.
- `sNe()` (69172–69180): construye `release` `{id, channel?, app_version?,
  built_at (= created_at), commit?, files (nº), bytes (suma de sizes)}`. Si
  `xA()` devuelve null (id en crudo, como en `dropped/unreadable` y
  `failed/never_started`), `release` es solo `{id}`.

## 2. Método general de los intentos C/D/E (válido para los 3)

El clon v4 sirvió `/v1` en 127.0.0.1:18080 (el QD del packed apunta ahí) y
un servidor de manifiesto propio en 18081 sirvió el manifiesto REAL 3.3.7
(`manifest-real.json`, firma intacta). Antes de cada run se plantó un
`state.json` concreto en `~/.config/Dexter/renderer-ota/state.json` (y, en
C/D, un directorio `bundles/<id>/` con su `ota-manifest.json`). El
`state.json` original (`{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`)
se respaldó en `state-json-original-backup.json` y se **restauró al final**;
los `bundles/` plantados se borraron. Harness reutilizable:
`run-intento.sh <NOMBRE> <MANIFIESTO|real> <STATE|limpio> <BUNDLE|ninguno>
[DUR_S]` + `manifest-server-flex.py` (relee el manifiesto en cada petición).

Cada run duró 75 s: chequeo por foco ~+3 s y `startup` a +20 s (patrón ×2 ya
cerrado en v4), `access/status` ×1, Dexter vivo todo el tiempo. En los 3
casos el POST `ui-updates` llegó en los primeros ~25 s con **2 eventos**
(el forzado + el `seen` habitual del manifiesto real), 1 sola vez (dedupe).

## 3. Eventos capturados (bodies reales en el clon)

`install_id` redactado en todos los bodies (identificador de máquina;
precedente v3). Los 3 ficheros `body-*.json` de este directorio contienen el
body íntegro con esa única redacción. El clon respondió `200
{"ok":true,"stored":0}` en los 3 casos (divergencia ya conocida de v3: el
real devolvió `stored:1` con 1 evento; propuesta de `stored:len(events)` en
el informe v3 §5, sin aplicar — `server.py` no se tocó).

### 3.1 `dropped` / `unreadable` — intento C (10:47:25Z)

Planta: `state.json` con `active:{id:"prod-20990101T000000Z-deadbee",
created_at:"2099-01-01T00:00:00.000Z"}`, y
`bundles/prod-20990101T000000Z-deadbee/ota-manifest.json` con 29 B de basura
(`GARBAGE-NOT-JSON-OTA-MANIFEST`). Al arrancar, `Xj()` → `Yj()` → `xA()`
null → `ni("dropped", id, {reason:"unreadable"})`. Sin línea `[ota]` propia
(`Yj` no loguea este caso); el `state.json` final muestra
`reported:["prod-20990101T000000Z-deadbee:dropped",
"prod-20261121T053940Z-ef84e45:seen"]`.

```json
{"event":"dropped","at":"2026-12-06T10:47:25.207Z",
 "release":{"id":"prod-20990101T000000Z-deadbee"},"reason":"unreadable"}
```

En el mismo POST, `seen` habitual (`main_mismatch`, `fits:false`,
`at` 10:47:25.527Z, release completa 364/52408703). `install_id`,
`app_version` `3.5.3`, `platform` `linux`, `arch` `x64`, `channel` `prod`
idénticos a v3. Fichero: `body-dropped-unreadable.json`;
DB: `clon-C-dropped-unreadable.db` (1 fila `evento_telemetria`).

### 3.2 `dropped` / `main_mismatch` — intento D (10:49:11Z)

Planta: `state.json` con `active:{id:"prod-20261121T053940Z-ef84e45",
created_at:"2026-11-21T05:39:40.963Z"}`, y
`bundles/prod-20261121T053940Z-ef84e45/ota-manifest.json` =
`manifest-real.json` (firma Ed25519 válida). Al arrancar, `Yj()` verifica
la firma (OK) pero `Vj()` falla por `main_hash` (3.3.7 `a3fe347e…` ≠
built-in `9de2978e…`). Log Electron:
`[ota] stored UI update no longer fits { id: 'prod-20261121T053940Z-ef84e45',
reason: 'main_mismatch' }`. `state.json` final:
`reported:["prod-20261121T053940Z-ef84e45:dropped",
"prod-20261121T053940Z-ef84e45:seen"]`.

```json
{"event":"dropped","at":"2026-12-06T10:49:11.562Z",
 "release":{"id":"prod-20261121T053940Z-ef84e45","channel":"prod",
  "app_version":"3.3.7","built_at":"2026-11-21T05:39:40.963Z",
  "commit":"ef84e457599aa24f314e94df9d90b418eab45f75","files":364,"bytes":52408703},
 "reason":"main_mismatch"}
```

Nótese: aquí `release` es la completa (`sNe()` sobre el manifiesto
verificado), a diferencia de 3.1 donde es solo `{id}`. Escenario real que
simula: bundle descargado cuando la app era 3.3.7 (entonces encajaba) y app
actualizada después a 3.5.7/3.5.3 por electron-updater — al siguiente
arranque `Yj()` lo descarta. Fichero: `body-dropped-main-mismatch.json`;
DB: `clon-D-dropped-mismatch.db`.

### 3.3 `failed` / `never_started` — intento E (10:51:01Z)

Planta: `state.json` con `booting:{id:"prod-20261121T053940Z-ef84e45",
at:<ahora ms>, tries:3}` (sin `active`/`pending`). Al arrancar, `Xj()` ve
`Qxe()` verdad (`tries >= 3`) → `ni("failed", id, {reason:"never_started",
data:{tries:3}})` y `Zj(id)` (lo añade a `bad`). Logs Electron:
`[ota] last UI update never started, dropping it { id: '...', at: ...,
tries: 3 }` y, de regalo, el `seen` posterior sale con
`reason:"failed_before"` (no `main_mismatch`): `Zj()` ya había metido el id
en `bad` antes de que `Ob()` corriera, y `Vj()` comprueba `bad` primero —
confirmación en vivo del orden de guardas de `Vj()`. `state.json` final:
`bad:["prod-20261121T053940Z-ef84e45"]`,
`reported:["prod-20261121T053940Z-ef84e45:failed",
"prod-20261121T053940Z-ef84e45:seen"]`.

```json
{"event":"failed","at":"2026-12-06T10:51:01.100Z",
 "release":{"id":"prod-20261121T053940Z-ef84e45"},
 "reason":"never_started","data":{"tries":3}}
```

Fichero: `body-failed-never-started.json`; DB:
`clon-E-failed-neverstarted.db`.

## 4. Intentos A y B: manifiesto servido por el clon → 0 eventos

### 4.1 A — manifiesto corrupto (10:43:41–10:45:25)

Servido `manifest-corrupto.json` (35 B, `ESTO-NO-ES-UN-MANIFIESTO-NI-JSON`
+ bytes no UTF-8) en `/prod/renderer/manifest.json`. El cliente lo pidió
2× (foco 10:43:54, startup 10:44:14) + 1 curl de readiness. Log Electron,
2×: `[ota] manifest refused: bad signature or format`. **`POST
/v1/desktop/ui-updates` ×0; `evento_telemetria` 0 filas.** Solo
`access/status` ×1. `state.json` final: `{"bad":[]}` (el cliente lo
reescribió vacío al arrancar; `reported` no se tocó porque no hubo evento).

### 4.2 B — manifiesto con `main_hash` = built-in, firma original (10:45:27–10:47:11)

Servido `manifest-mainhash-tocado.json` (65.624 B): el sobre real con el
`payload` modificado (`main_hash` → `9de2978e…`, el built-in de 3.5.3) y la
**firma original sin tocar** (por tanto inválida para ese payload). Es
exactamente el manifiesto que haría falta para que `Vj()` pasara, salvo por
la firma. Resultado idéntico a A: 2 peticiones del cliente, 2×
`[ota] manifest refused: bad signature or format`, **0 ui-updates, 0 filas**.
Esto demuestra en vivo que **cambiar el contenido invalida la firma y la
firma es lo primero que se comprueba** (`Gj()` verifica antes de validar
campos): no existe manifiesto servible por el clon que pase `Vj()` sin la
clave privada.

Nota de implementación: `server.py` no puede servir estos manifiestos por
sí mismo — `_ota_envelope_bytes()` exige sobre de 65.621 B con sha256
`8015aa08…`; por eso el feed se sirvió con `manifest-server-flex.py`
independiente en 18081, igual que hizo v3 con su `manifest-server.py`. El
clon siguió sirviendo `/v1` en 18080. `server.py` no se modificó.

## 5. Qué queda imposible y por qué (cierre del bloque)

| Evento / variante | Guarda que lo bloquea | Evidencia |
|---|---|---|
| `downloaded` | `SNe()` solo corre si `Vj()` da `ok`: `main_hash` == built-in y `created_at` > built-in. Solo un manifiesto firmado con esos valores pasa; firmarlo exige la clave privada. B demuestra que tocar el contenido rompe la firma. | §4.2 + `Ob()` 69544, `Vj()` 69128, `Gj()` 69082 |
| `applied` (`launch` y `downloaded`/`quiet`/`lock-screen`) | `Xj()`/`JI()` exigen `Yj()` OK sobre un bundle almacenado (firma válida + `Vj()` OK). El único manifiesto con firma válida disponible es el 3.3.7, que falla `Vj()` por `main_mismatch` (D lo demuestra: se descarta, no se aplica). `JI()` además exige ventana quieta. | §3.2 + `Yj()` 69297, `Xj()` 69340, `JI()` 69452 |
| `started` | `yNe()` exige `me.booting` fijado (solo lo fijan `Xj()`-apply o `JI()`-apply) + IPC `app:ota:confirm` del renderer. Sin `applied` previo no hay `booting`; `Xj()` además lo pone a `void 0` al arrancar si no hay `active` válido. | `yNe()` 69426, `INe()` 69654, `Xj()` 69340 |
| `failed` por `Qj()` (`not_confirmed_in_time`, `renderer_*`) | `Qj()` exige `me.booting` fijado; mismo bloqueo que `started`. Solo la variante `never_started` es alcanzable (E). | `Qj()` 69417, `NA()` 69332 |
| `dropped` `modified` / `files_missing` | `Yj()` comprueba `Vj()` ANTES de leer los archivos; con el único manifiesto firmado disponible `Vj()` ya falla. Exigirían un bundle de un manifiesto que encaje (→ clave privada). | `Yj()` 69297–69325 |
| `seen` con `fits:true` | `Ob()` lo emite si el id del manifiesto == `me.active`/`me.pending`, pero `Xj()` en el mismo arranque ya descartó (`dropped`) cualquier `active`/`pending` que no encaje — y el real 3.3.7 nunca encaja en 3.5.3. | `Ob()` 69562, `Xj()` 69340 |

**Veredicto de cierre:** el bloque 2 queda cerrado en todo lo verificable
sin la clave privada Ed25519 de Dexter. Lo capturable (`seen`,
`dropped/unreadable`, `dropped/main_mismatch`, `failed/never_started`) está
capturado con body real; lo demás (`downloaded`, `applied`, `started`,
`failed` por `Qj`, `dropped` `modified`/`files_missing`, `seen` `fits:true`)
exige un manifiesto firmado que encaje, y la única vía para fabricarlo es
la clave privada del publicador, que no existe en ningún material extraído
(verificado en el forense Dexter: 0 claves privadas; solo la pública `ov`
embebida en el cliente). No se propone más trabajo en este bloque salvo que
aparezca esa clave o un manifiesto real más nuevo que 3.5.3.

## 6. Propuestas para el clon (NO se editó `server.py`)

1. **Repetida de v3 §5 (sigue vigente):** B77 `POST /v1/desktop/ui-updates`
   debería responder `{"ok":true,"stored":len(payload["events"])}` en vez de
   `stored:0` siempre. Evidencia nueva: los 3 POST de este informe llevaban
   2 eventos cada uno y el clon respondió `stored:0` en los 3; el backend
   real devolvió `stored:1` con 1 evento (run 1 real). Cambio de 1 línea.
2. **Sin cambios por los eventos nuevos:** el clon ya valida los 6 campos y
   persiste el payload íntegro en `evento_telemetria` (las 3 filas contienen
   el body completo, incluidos los eventos `dropped`/`failed` con sus
   `release` parciales `{id}` y completas). No hay divergencia de forma que
   corregir; los formatos de §3 son los que el clon ya acepta.

## 7. Limpieza y estado final

- `state.json` restaurado a su contenido previo
  (`{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`);
  `bundles/` plantados borrados; `~/.config/Dexter/renderer-ota/` solo
  contiene `state.json`.
- Puertos 18080/18081 libres; 0 procesos propios (clon, manifest-server,
  Xvfb :99, Dexter) al final de cada run y al cierre.
- `server.py` intacto (md5 `0bec5e9b440c9291b7d88b87f4df1e68` antes y después).
  v1–v4 y captura-total no tocados.
- Desviación respecto a la tarea: el clon corrió en **18080** (no 18083)
  porque el cliente packed v3 tiene el QD parcheado a `127.0.0.1:18080/v1`;
  re-parchear el asar solo para cambiar el puerto no aportaba nada. El feed
  OTA corrió en 18081 como en v3.

## 8. Artefactos (`~/workspace/dexter-clon/cliente-local/ui-updates/otros-eventos-v5/`)

- `informe-otros-eventos-v5.md` — este informe.
- `body-dropped-unreadable.json`, `body-dropped-main-mismatch.json`,
  `body-failed-never-started.json` — bodies reales con `install_id`
  redactado.
- `run-intento.sh`, `manifest-server-flex.py` — harness reutilizable.
- `manifest-corrupto.json`, `manifest-mainhash-tocado.json` — manifiestos
  de los intentos A/B.
- `state-C.json`, `state-D.json`, `state-E.json` — plantas de estado;
  `state-json-original-backup.json` — respaldo del `state.json` previo.
- Por intento X ∈ {A-corrupto, B-mainhash, C-dropped-unreadable,
  D-dropped-mismatch, E-failed-neverstarted}: `clon-X-raw.log`,
  `clon-X.db`, `electron-X.log`, `timeline-X.txt`,
  `manifest-X-hits.log`, `manifest-X-server.log`, `xvfb-X.log`.

Resumen de los 5 runs (todos 75 s, Dexter vivo, `access/status` ×1):

| Run | Manifiesto servido | Estado plantado | ui-updates | Eventos en el POST |
|---|---|---|---|---|
| A-corrupto | basura 35 B | limpio | 0 | — (2× `manifest refused`) |
| B-mainhash | `main_hash`=built-in, firma original | limpio | 0 | — (2× `manifest refused`) |
| C-dropped-unreadable | real 3.3.7 | `active` falso + bundle basura | 1 | `dropped/unreadable` + `seen/main_mismatch` |
| D-dropped-mismatch | real 3.3.7 | `active` real + bundle real | 1 | `dropped/main_mismatch` + `seen/main_mismatch` |
| E-failed-neverstarted | real 3.3.7 | `booting` tries:3 | 1 | `failed/never_started` + `seen/failed_before` |
