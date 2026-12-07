# Sesión v53 del clon Dexter — cliente packed 3.5.4 contra el clon v52 (feed `.../prod`, AutoBlur en frío, DUR=195)

## Veredicto

**VERIFICADO — sin regresión de comportamiento en ninguna de las dos
pasadas, sin parche a `server.py` desde este bloque.** El cliente
packed **3.5.4** (el mismo construido en v20: `packed/` copiado de
`sesion-v52` con `rsync -a --no-owner --no-group`, `app.asar` md5
`a33e5397c9acb2d3104e779c8694d2d7`, 56.256.975 B; binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a`) contra el clon v52
(feed `.../prod`, **195 s**, passthrough) reproduce el patrón
conocido al completo en ambas pasadas:

- **(a) SIN `DEXTER_CLON_API_KEY`** (solo presencia): la clave fallback
  embebida del cliente pasa la puerta — manifiesto OTA ×2 con
  `main_mismatch` byte-idéntico al real, 1 POST
  `/v1/desktop/ui-updates` → 200 con el body real (`app_version`
  **3.5.4**), 1 POST `/v1/access/status` → 200, 48 B exactos,
  silencio en toda la ventana de observación.
- **(b) CON `DEXTER_CLON_API_KEY` = clave real** (solo en memoria/entorno
  del proceso, extraída del `main.js` 3.5.4 con el método de v20–v52,
  variable `Y1` re-localizada junto a la PUBLIC KEY, sha256[:8]
  `933ad702`, §0.1; valor nunca impreso ni escrito): el cliente pasa
  la validación exacta y reproduce el patrón idéntico — manifiesto ×2,
  1 `ui-updates` 200, 1 `access/status` 200/48 B, silencio en toda la
  ventana.

En ninguna de las dos sesiones aparece ningún 401
`MISSING_API_KEY`/`INVALID_API_KEY`; `electron.log` **94 líneas** y
`proxy.ndjson` **7 eventos** en ambas (referencia 3.5.4); log del clon
exactamente 1 línea por petición real; cero peticiones nuevas,
cero `GET /latest.yml`, cero `GET /health` en ventana de sesión.
**No se propone ningún parche a `server.py` desde este bloque.**
`server.py` intacto, md5
`26e560d86c5f8512c6138d8d1ccceded` (v52, igual al inicio, al arrancar cada
pasada y al final — el parche v53 se aplicará DESPUÉS de las sesiones).

**AutoBlur en frío: el cliente 3.5.4 NO intenta nada.** Cero
`auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas pasadas),
cero `/v1/auto-blur/*` en los logs del clon de ambas pasadas (ventana de sesión y log completo, salvo mis 6 sondas post-sesión en (b)), cero filas nuevas en BD.
La rama 404 NestJS deliberada del clon **no llega a ejercitarse por el
cliente** — pero se re-verificó por sonda directa (§3.9): B265–B268 → 404 NestJS exacto con la clave 3.5.4, shas idénticos a v20–v52
(`939e19a6`, `49f86dea`, `99284e92`, `49cc7f60`). B269
`POST /v1/billing/blur-hours` → 404 NestJS 94 B sha `00c4992f`;
C07 `GET /v1/commerce/products` → 404 NestJS 92 B sha `5f82b1bb`.

**Gap: clasificación v19 CONFIRMADA, no se reabre.** Gap (a) 18,588 s,
gap (b) **18,830 s** — ambos > 17,5 s, y el mínimo de la serie sigue
siendo 17,539 s (v24a). La 2ª consulta absoluta cae en +27,830 s
(a) / **+25,740 s (b)** — ambas dentro de la banda de observación
25,34–30,00 s (la (b), a 0,400 s del borde inferior; en v52b cayó por
debajo por 0,437 s) — solo observación, decisión v24, se vigila en v54.

**Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS con DUR=195 (ver §3.2).**
El método fin.txt − último POST da **(a) [202,676, 203,676] s** y
**(b) [204,709, 205,709] s** — ambos por encima de 189 s con más
de 13 s de margen. Vigesimonovena versión consecutiva (v25–v53) en que el literal
se establece en las dos pasadas. El invariante de ventana (cero
peticiones tras el último POST, Electron vivo en los 14
muestreos) se mantiene. Sin incidencia de harness en v53 (la fecha
hardcodeada de `analiza-sesion.py` ya es 2026-12-07 desde v44).

**Seguimiento (§3.12): el `device_id` / `install_id` SE MANTIENE en
`987207e7…`** (29ª/30ª pasada consecutiva con el nuevo valor de v39;
antes `27af5841…` en v35–v38, 8 pasadas). Causa del cambio de v39
sigue NO VERIFICADA.

**Sondas previas: (b) 13/13** — 13/13 idénticas a v52b (shas incluidos,
§1b; diff normalizado 0 salvo etiquetas v52→v53). Sondas (a): 12/12 con los valores de v52
(diff normalizado 0 salvo la cabecera de versión v52→v53 y los
`x-request-id` efímeros).

## 0. Montaje

- **Clon arrancado en primer plano de `muse.exec`** (sesiones
  `proc_746b20149100` y `proc_0b2a5b48eb21`), sin `nohup … &`;
  parado al final **por PID exacto** (66782 (a), 67441 (b)) — sin
  `pkill -f` en ningún script de v53. El PID real del python se
  verificó con `ss -ltnp` (66782 / 67441, proceso `python3`
  directo, sin subshell).
- **Proxy** `sesion-v3/proxy.py` en 18084, escenario `passthrough.json`
  (`{"access": []}`), sin shim. Xvfb :99. userData fresco
  (`~/.config/Dexter` borrado antes de cada run; copia previa en
  `logs/V53-passthrough/userdata-prev/` y `logs/V53b-passthrough/userdata-prev/`).
- **`run-sesion-v53.sh` / `run-sesion-v53b.sh` hacen `cd` a `sesion-v53`**
  antes de lanzar Electron (lección v10): `main.js` resolvió
  `.env.local` respecto a `sesion-v53/`. `NOMBRE="V53-passthrough"` /
  `"V53b-passthrough"`, directorios de logs `logs/V53-passthrough/` y
  `logs/V53b-passthrough/` — el `sed` se aplicó en dos
  pasadas (`V52→V53` y `v52→v53`), así que la `V` mayúscula quedó
  bien desde el montaje (lección v46 aplicada, sin renombre manual).
- **`app-update.yml`** cambiado a `http://127.0.0.1:18087/prod` para las
  dos sesiones y **restaurado después** (`diff` contra
  `app-update.yml.v53-backup`, que fija `http://127.0.0.1:18087/updater`,
  limpio, ver §6). **Lección v31–v43 APLICADA: el cambio a `.../prod` se
  hizo ANTES de arrancar la primera pasada** (al copiar `packed/` de
  `sesion-v52`); el primer `ui-updates` de la pasada (a) llevó
  `channel: "prod"` y la línea `[ota]` fue `reason: 'main_mismatch'`
  desde el primer intento — sin repetición necesaria en v53.
- **Pasada (b), lanzador**: `arranca-clon-v53b.py` extrae la clave real
  del `main.js` **3.5.4** con el método de v20–v52 (ver §0.1),
  sha256[:8] `933ad702` (verificado en el log de arranque).

### 0.1 La clave real (solo en memoria)

`arranca-clon-v53b.py` extrae la clave fallback del `main.js` 3.5.4
con el método de v20: busca `-----BEGIN PUBLIC KEY-----`, toma el
segmento de 2.000 caracteres y casa `Y1 = "<clave>"`. El log de
arranque registra solo `sha256[:8]=933ad702 == 933ad702 esperado:
True` y `longitud=14`; **el valor NUNCA se imprime ni se escribe en
ningún fichero** (misma regla que en v20–v52; es la clave compartida
embebida en el cliente, no una credencial de javier).

### 0.2 Montaje sin incidencia (lección v38 aplicada)

`sesion-v53/` copiado de `sesion-v52/` con
`rsync -a --no-owner --no-group` (excluidos `logs/`, `*.db`,
`informe-sesion-v*.md` y `app-update.yml.*`); ficheros renombrados v52→v53 y `sed -i`
sobre los scripts (sin `sed > mismo-fichero`, dos pasadas para la
`V` mayúscula). Verificación del montaje: `diff` de `find` idéntico
salvo los informes y los backups de `app-update.yml`; asar md5
`a33e5397c9acb2d3104e779c8694d2d7`, binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a` (idénticos a v52).
`sesion-v52/` intacto (solo `logs/tmp/norm-v52a.txt` y
`norm-v52b.txt` regenerados para la comparación de multisets).
**Lección v43 aplicada: `logs/` creado en el montaje antes de
arrancar el clon** — el `tee` de la pasada (a) funcionó a la primera.
`analiza-sesion.py` ya fija `datetime(2026, 12, 7, …)` desde v44
(lección v44 aplicada: sin incidencia de fecha en v53).

### 0.3 Sin incidencia de harness en v53

Ninguna. La fecha hardcodeada de `analiza-sesion.py` ya es
2026-12-07 (corregida en v44) y la sesión v53 corre el mismo día;
los silencios salieron correctos al primer análisis.

### 0.4 Textos heredados CORREGIDOS en v53 (lección v52)

La cabecera de `run-sesion-v53.sh` / `run-sesion-v53b.sh` y de
`probes-autoblur-v53b.py` ya dice **"(clon v52, …)"** — el texto
heredado "(clon v51, …)" de v52 se corrigió al derivar los scripts
(`sed s/clon v51/clon v52/g` sobre los 8 scripts de sesión;
también "Clon v51 propio" → "Clon v52 propio" en
`start-clon-v53.sh` / `start-clon-v53b.sh`; el clon real de v53
es v52: `server.py` md5
`26e560d86c5f8512c6138d8d1ccceded` verificado al arrancar cada
pasada y al final).

## 1. Sondas previas a las sesiones

### 1a. Sondas (a) — 12/12 con los valores de v52 (diff normalizado 0 salvo etiquetas y request-ids)

`probes-v53.sh` contra el clon v52 (PID 66782), 03:33:28 UTC.
Manifiesto 65.621 B md5 `236079a2…`; latest.yml 357 B md5
`be883356…`; `GET /` sin clave 401 38 B `MISSING_API_KEY`;
`GET /v1/me` sin clave 401; `GET /` con clave test 404 (puerta por
presencia); `access/status` cuerpo inválido 400 `bad_body`;
`ui-updates {}` 400 `VALIDATION_FAILED` 1.167 B; OPTIONS sin Origin
400 `Invalid Preflight Request` 25 B; `screen-watchtest` 404;
`access/status` CHUNKED válido 200 48 B exactos.
Envelope ×2: `POST /api/4512100240130048/envelope/ {}` con clave test
→ **401 99 B Sentry exacto** y sin clave → **401 99 B** (cambio
deliberado v43, G-12, igual que en v52).
Diff normalizado (request-ids efímeros, `Date`, etiqueta de versión v52→v53,
timestamp de cierre) contra `probes-v52.txt`: **0 diferencias de fondo**
(solo la cabecera `X-Dexter-Clon: dexter-clon-backend-v51` → v52,
esperada por el bump).

### 1b. Sondas (b) — 13/13 idénticas a v52b

`probes-v53b.py` contra el clon v52 CON clave (PID 67441),
03:37:41 UTC. `GET /` sin clave 401 38 B sha `d0161c4b`;
`GET /v1/me` sin clave 401; `GET /` con clave test 401
`INVALID_API_KEY` sha `cdf0999b`; `GET /` con clave real 404 72 B
sha `91d4e3c2`; `GET /v1/me` con clave real 200 24 B sha
`eb034864` (`{"ok":false,"user":null}`); manifiesto 200 65.621 B
sha `8015aa08`; `access/status` inválido 400 31 B sha `f60254ae`;
latest.yml 200 357 B sha `dcee3111`; `ui-updates {}` 400 1.167 B
sha `ce6c11c5`; OPTIONS 400 25 B sha `1fb253bc`;
`screen-watchtest` 404 92 B sha `5c81d915`;
`access/status` CHUNKED 200 48 B sha `a57ba66f`.
**Envelope: 401 99 B sha `e4ac73bd`** (cambio deliberado v43).
Diff normalizado contra `probes-v52b.txt`: **0 diferencias**
(salvo las etiquetas v52b→v53b).

## 2. Cronología de cada pasada (log del clon)

### 2a. Pasada (a) — 03:33:30–03:37:03 UTC (clon v52, PID 66782)

| Hora (UTC) | Evento |
|---|---|
| 03:33:25.128 | Sonda manual previa: `GET /health` contra el clon (línea extra en el log, no tráfico del cliente — ver §3.8) |
| 03:33:28.094–28.396 | Sondas (a) 12/12 (ver §1a) |
| **03:33:39.664** | **1ª consulta manifiesto** (+9,242 s desde proxy_start 03:33:30.422) |
| 03:33:39.708 | `POST /v1/desktop/ui-updates` → 200 |
| 03:33:40.317 | `OPTIONS /v1/access/status` → 204 |
| 03:33:40.324 | `POST /v1/access/status` → 200, 48 B (último POST) |
| **03:33:58.252** | **2ª consulta manifiesto** (+27,830 s; gap 18,588 s) |
| 03:36:59.733 | Última línea Chromium (+199,409 s tras el último POST) |
| 03:37:03 | fin.txt → silencio [202,676, 203,676] s |

### 2b. Pasada (b) — 03:37:43–03:41:16 UTC (clon v52 CON clave, PID 67441)

| Hora (UTC) | Evento |
|---|---|
| 03:37:36.241 | Sonda manual previa: `GET /health` contra el clon (línea extra en el log, no tráfico del cliente — ver §3.8) |
| 03:37:41.484–41.524 | Sondas (b) 13/13 (ver §1b) |
| **03:37:50.659** | **1ª consulta manifiesto** (+6,910 s desde proxy_start 03:37:43.749) |
| 03:37:50.705 | `POST /v1/desktop/ui-updates` → 200 |
| 03:37:51.232 | `OPTIONS /v1/access/status` → 204 |
| 03:37:51.291 | `POST /v1/access/status` → 200, 48 B (último POST) |
| **03:38:09.489** | **2ª consulta manifiesto** (+25,740 s; gap 18,830 s) |
| 03:41:13.664 | Última línea Chromium (+202,373 s tras el último POST) |
| 03:41:16 | fin.txt → silencio [204,709, 205,709] s |
| 03:41:20.171–20.178 | Sondas AutoBlur post-sesión 6/6 (§3.9) |

## 3. Análisis

### 3.1 Manifiesto OTA ×2 — SÍ (a y b)

Manifiesto 65.621 B md5 `236079a2…` en las dos consultas de cada
pasada (log del clon; el manifiesto va fuera del proxy — 0
manifiestos en `proxy.ndjson` en v53 **y en v52/v51/v50/v49/v48/v47/v46/v45/v44/v43/v42/v41/v40/v39/v38/v37/v36/v35/v34**,
comportamiento establecido). `state.json` final en ambas pasadas:
`{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`
(idéntico a v52; también en los `userdata-prev`).

### 3.2 Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo): (a) [202,676, 203,676] s, (b) [204,709, 205,709] s.
Ambos por encima de 189 s con más de 13 s de margen.
**Vigesimonovena vez consecutiva** (v25–v53). Ancla proxy (última
línea Chromium − último POST): +199,409 s (a) / +202,373 s (b);
mismo veredicto. Invariante de ventana: cero peticiones tras
el último POST en toda la ventana, Electron vivo en los 14
muestreos de cada pasada. Detalle en `silencio-189-v53.md`.

### 3.3 Gap 1ª → 2ª consulta manifiesto — en rango, sin aviso

Gap (a) 18,588 s, (b) 18,830 s — ambos > 17,5 s (criterio
principal y único, decisión v24). El mínimo de la serie sigue
17,539 s (v24a); los gaps de v53 no lo amenazan (margen > 1,0 s).
Clasificación v19 CONFIRMADA, no se reabre. La 1ª consulta es
jitter puro de arranque (9,242 / 6,910 s); la 2ª es la observación.

### 3.4 Segundas consultas absolutas — ambas en banda

2ª consulta absoluta: (a) +27,830 s — **dentro de la banda** de
observación 25,34–30,00 s; (b) +25,740 s — **dentro de la banda**,
a 0,400 s del borde inferior (solo observación, decisión v24, sin
re-apertura). Precedente: v52b +24,903 s (por debajo de la banda
por 0,437 s — 2ª vez); v51b +26,037 s (a 0,697 s del borde),
v50b +27,543 s (a 2,203 s), v49b +25,469 s (a 0,129 s),
v48b +25,390 s (a 0,050 s), v47b +25,499 s (a 0,159 s),
v46b +26,037 s (a 0,697 s), v45b +25,795 s (a 0,455 s),
v44b +27,278 s, v43b +25,562 s (a 0,222 s del borde),
v42b +27,020 s, v41b +26,766 s, v40b +26,179 s, v39b +25,184 s
(por debajo de la banda — 1ª vez).
El gap (18,830 s) sigue en rango y es el único criterio. Se sigue
vigilando en v54.

### 3.5 `ui-updates` 200 con body real — SÍ (a y b)

`POST /v1/desktop/ui-updates` → 200 en ambas pasadas con
`app_version` 3.5.4, `channel: "prod"`, `reason: 'main_mismatch'`,
364 ficheros, 52.408.703 bytes; `install_id`/`device_id`
`987207e7…` en ambas. `access/status` → 200, 48 B exactos
(`{"ok":true,"unlocked":true,"gate_enabled":false}`).

### 3.6 Latencias — sin outlier con efecto

Medidas por el proxy (`proxy.ndjson`, `dur_ms` de la respuesta):
(a): ui-updates 261,6 ms, access/status 161,8 ms.
(b): ui-updates 195,0 ms, access/status 116,0 ms.
En línea con la serie (máximo ui-updates 551,8 ms de v38b).
Sin outlier con efecto en el veredicto.

### 3.7 `electron.log` — 94 líneas, multiset idéntico (ordenado)

`electron.log` 94 líneas (92 no vacías) en ambas pasadas;
`[ota] UI update doesn't fit this app { id:
'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }`;
26 líneas ERROR, 0 sentry, `music warmup skipped` 1, en ambas.
Multiset Electron (a) vs (b): **0 líneas de diferencia**
(`normaliza-electron.py` + `LC_ALL=C sort`). Vs v52a/v52b:
idéntico salvo las 4 líneas de ruta (sesion-v52→sesion-v53).
Eventos proxy idénticos (7 en ambas).
Nota: sin ordenar, el diff de los ficheros normalizados muestra
reordenación de líneas (orden asíncrono de Chromium entre
ejecuciones — 2 líneas `dri3`/`InitializeSandbox` desplazadas);
la comparación canónica es la ordenada, como en v52.

### 3.8 Log del clon — 1 línea por petición real

(a) 19 líneas, (b) 28 líneas (2 clave + 1 arranque + 1 `GET /health`
manual + 13 sondas + 5 sesión + 6 sondas AutoBlur post-sesión).
La (a) tiene **19 líneas, igual que v52a** (una sola sonda manual
`GET /health` previa, 03:33:25.128). La (b) tiene 28, igual que
v52b, por la sonda manual `GET /health` previa (03:37:36.241)
más las 6 sondas AutoBlur post-sesión. Las líneas extra son esas
sondas, no tráfico del cliente. Sin efecto en el veredicto.
`server.py` md5 intacto al final.

### 3.9 AutoBlur en frío — 0 intentos; sondas post-sesión 6/6

Cero `auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas).
Sondas post-sesión (b) 6/6 con los shas de v20–v52: B265
`49f86dea`, B266 `99284e92`, B267 `939e19a6`, B268 `49cc7f60`,
B269 `00c4992f`, C07 `5f82b1bb` (todos 404 NestJS).

### 3.10 BD del clon — sin filas nuevas; `eventos_telemetria` 0 (cambio deliberado v43)

`sesion_acceso` 2 filas, `evento_telemetria` 1,
`eventos_telemetria` **0** en cada DB. Fila 1: `device_id`
`07d4b22b…` (sonda CHUNKED); fila 2: `device_id` `987207e7…`
(sesión). Sin filas nuevas tras la ventana.
**Igual que v52**: es el cambio deliberado de v43 (G-12) — el clon
v52 rechaza los envelopes sin DSN con 401 Sentry exacto y NO los
almacena. 0 filas es el comportamiento correcto, no una regresión.

### 3.11 Comparación con v52

Mismo patrón al completo: manifiesto ×2, ui-updates 200,
access/status 200/48 B, silencio ≥189 s, Electron 94 líneas,
proxy 7 eventos, multiset idéntico salvo rutas. **Únicas
diferencias: los gaps** (18,588/18,830 s vs 18,974/18,795 s en
v52 — ambos en rango), la 2ª absoluta (27,830/25,740 s vs
27,424/24,903 s — la (b) vuelve a la banda tras caer por debajo
por 0,437 s en v52) y el silencio
([202,676, 203,676]/[204,709, 205,709] s vs [203,683, 204,683]/
[205,582, 206,582] s). Sin regresión.

### 3.12 `device_id` / `install_id` SE MANTIENE en `987207e7…` — causa del cambio de v39 sigue NO VERIFICADA

El `device_id` / `install_id` **se mantiene en
`987207e7f69fd061bd1a01e929f990ea`** — 29ª/30ª pasada consecutiva
con el nuevo valor de v39 (antes `27af5841…` en v35–v38,
8 pasadas). El `userdata-prev` de ambas pasadas ya contiene
`987207e7…` (leveldb `Partitions/moderai/Local Storage/leveldb/000003.log`). Causa del cambio de v39 sigue NO
VERIFICADA (precedente v35; el cliente es idéntico — mismo `packed/`,
mismo asar md5 — y el clon no genera el id, solo lo almacena; el
cambio es ambiental, no del clon). Se vigila en v54.

## 4. Integridad

- `sesion-v52/` intacto (md5 asar y binario re-verificados
  idénticos a los de v53).
- Clones parados por PID exacto (66782, 67441); puertos
  18084/18087 libres al final.
- `app-update.yml` restaurado a `http://127.0.0.1:18087/updater`
  (`diff` limpio contra `app-update.yml.v53-backup`); copia de la
  versión `/prod` usada guardada en `app-update.yml.v53-prod-used`.

## 5. Artefactos (`~/workspace/dexter-clon/cliente-local/sesion-v53/`)

- `informe-sesion-v53.md` (este informe), `logs/V53-passthrough/`,
  `logs/V53b-passthrough/`, `logs/probes-v53.txt`,
  `logs/probes-v53b.txt`, `logs/probes-autoblur-v53b.txt`,
  `logs/clon-sesion-v53.log`, `logs/clon-sesion-v53b.log`,
  `clon-sesion-v53.db`, `clon-sesion-v53b.db`,
  `logs/tmp/norm-v53a.txt`, `logs/tmp/norm-v53b.txt`.
- Scripts: `run-sesion-v53.sh`, `run-sesion-v53b.sh`,
  `start-clon-v53.sh`, `start-clon-v53b.sh`, `arranca-clon-v53b.py`,
  `probes-v53.sh`, `probes-v53b.py`, `probes-autoblur-v53b.py`,
  `analiza-sesion.py`, `normaliza-electron.py`.
