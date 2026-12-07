# Sesión v43 del clon Dexter — cliente packed 3.5.4 contra el clon v42 (feed `.../prod`, AutoBlur en frío, DUR=195)

## Veredicto

**VERIFICADO — sin regresión de comportamiento en ninguna de las dos
pasadas, sin parche a `server.py` desde este bloque.** El cliente
packed **3.5.4** (el mismo construido en v20: `packed/` copiado de
`sesion-v42` con `rsync -a --no-owner --no-group`, `app.asar` md5
`a33e5397c9acb2d3104e779c8694d2d7`, 56.256.975 B; binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a`) contra el clon v42
(feed `.../prod`, **195 s**, passthrough) reproduce el patrón
conocido al completo en ambas pasadas:

- **(a) SIN `DEXTER_CLON_API_KEY`** (solo presencia): la clave fallback
  embebida del cliente pasa la puerta — manifiesto OTA ×2 con
  `main_mismatch` byte-idéntico al real, 1 POST
  `/v1/desktop/ui-updates` → 200 con el body real (`app_version`
  **3.5.4**), 1 POST `/v1/access/status` → 200, 48 B exactos,
  silencio en toda la ventana de observación.
- **(b) CON `DEXTER_CLON_API_KEY` = clave real** (solo en memoria/entorno
  del proceso, extraída del `main.js` 3.5.4 con el método de v20–v42,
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
`445dce06ae1680727d96cd66ec90997c` (igual al inicio, al arrancar cada
pasada y al final).

**AutoBlur en frío: el cliente 3.5.4 NO intenta nada.** Cero
`auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas pasadas),
cero `/v1/auto-blur/*` en los logs del clon de ambas pasadas (ventana de sesión y log completo, salvo mis 6 sondas post-sesión en (b)), cero filas nuevas en BD.
La rama 404 NestJS deliberada del clon **no llega a ejercitarse por el
cliente** — pero se re-verificó por sonda directa (§3.9): B265–B268 → 404 NestJS exacto con la clave 3.5.4, shas idénticos a v20–v42
(`939e19a6`, `49f86dea`, `99284e92`, `49cc7f60`). B269
`POST /v1/billing/blur-hours` → 404 NestJS 94 B sha `00c4992f`;
C07 `GET /v1/commerce/products` → 404 NestJS 92 B sha `5f82b1bb`.

**Gap: clasificación v19 CONFIRMADA, no se reabre.** Gap (a) 18,577 s,
gap (b) **18,978 s** — ambos > 17,5 s, y el mínimo de la serie sigue
siendo 17,539 s (v24a). La 2ª consulta absoluta cae en +26,657 s
(a) / **+25,562 s (b)** — ambas dentro de la banda de observación
25,34–30,00 s (ver §3.4); la (b) queda a 0,222 s del borde inferior
(solo observación, decisión v24).

**Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS con DUR=195 (ver §3.2).**
El método fin.txt − último POST da **(a) [203,700, 204,700] s** y
**(b) [205,387, 206,387] s** — ambos por encima de 189 s con más
de 14 s de margen. Decimonovena versión consecutiva (v25, v26, v27,
v28, v29, v30, v31, v32, v33, v34, v35, v36, v37, v38, v39, v40, v41, v42, v43) en que el literal
se establece en las dos pasadas. El invariante de ventana (cero
peticiones tras el último POST, Electron vivo en los 14
muestreos) se mantiene. Sin incidencia de harness en v43 salvo la
del log del clon (a) (ver §0.3), sin efecto en el veredicto.

**Seguimiento (§3.12): el `device_id` / `install_id` SE MANTIENE en
`987207e7…`** (9ª/10ª pasada consecutiva con el nuevo valor de v39;
antes `27af5841…` en v35–v38, 8 pasadas). Causa del cambio de v39
sigue NO VERIFICADA.

**Sondas previas: (b) 13/13 idénticas** a la verificación
v18–v42 del coordinador (shas incluidos, §1b; diff normalizado 0
diferencias). Sondas (a): 12/12 con los valores de v42
(diff normalizado 0 diferencias de fondo).

## 0. Montaje

- **Clon arrancado en primer plano de `muse.exec`** (sesiones
  `proc_1a643b25b520` y `proc_107ef4cc8cf0`), sin `nohup … &`;
  parado al final **por PID exacto** (22221 (a), 23193 (b)) — sin
  `pkill -f` en ningún script de v43. El PID real del python se
  verificó con `ss -ltnp` (22221 / 23193, proceso `python3`
  directo, sin subshell).
- **Proxy** `sesion-v3/proxy.py` en 18084, escenario `passthrough.json`
  (`{"access": []}`), sin shim. Xvfb :99. userData fresco
  (`~/.config/Dexter` borrado antes de cada run; copia previa en
  `logs/V43-passthrough/userdata-prev/` y `logs/V43b-passthrough/userdata-prev/`).
- **`run-sesion-v43.sh` / `run-sesion-v43b.sh` hacen `cd` a `sesion-v43`**
  antes de lanzar Electron (lección v10): `main.js` resolvió
  `.env.local` respecto a `sesion-v43/`. `NOMBRE="V43-passthrough"` /
  `"V43b-passthrough"`, directorios de logs `logs/V43-passthrough/` y
  `logs/V43b-passthrough/`.
- **`app-update.yml`** cambiado a `http://127.0.0.1:18087/prod` para las
  dos sesiones y **restaurado después** (`diff` contra
  `app-update.yml.v43-backup`, que fija `http://127.0.0.1:18087/updater`,
  limpio, ver §6). **Lección v31–v42 APLICADA: el cambio a `.../prod` se
  hizo ANTES de arrancar la primera pasada** (al copiar `packed/` de
  `sesion-v42`); el primer `ui-updates` de la pasada (a) llevó
  `channel: "prod"` y la línea `[ota]` fue `reason: 'main_mismatch'`
  desde el primer intento — sin repetición necesaria en v43.
- **Pasada (b), lanzador**: `arranca-clon-v43b.py` extrae la clave real
  del `main.js` **3.5.4** con el método de v20–v42 (ver §0.1),
  sha256[:8] `933ad702` (verificado en el log de arranque).

### 0.1 La clave real (solo en memoria)

`arranca-clon-v43b.py` extrae la clave fallback del `main.js` 3.5.4
con el método de v20: busca `-----BEGIN PUBLIC KEY-----`, toma el
segmento de 2.000 caracteres y casa `Y1 = "<clave>"`. El log de
arranque registra solo `sha256[:8]=933ad702 == 933ad702 esperado:
True` y `longitud=14`; **el valor NUNCA se imprime ni se escribe en
ningún fichero** (misma regla que en v20–v42; es la clave compartida
embebida en el cliente, no una credencial de javier).

### 0.2 Montaje sin incidencia (lección v38 aplicada)

`sesion-v43/` copiado de `sesion-v42/` con
`rsync -a --no-owner --no-group` (excluidos `logs/`, `*.db` e
`informe-sesion-v*.md`); ficheros renombrados v42→v43 y `sed -i`
sobre los scripts (sin `sed > mismo-fichero`). Verificación del
montaje: `diff` de `find` idéntico salvo los informes y los
backups de `app-update.yml`; asar md5
`a33e5397c9acb2d3104e779c8694d2d7`, binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a` (idénticos a v42).
`sesion-v42/` intacto (solo `logs/tmp/norm-v42a.txt` y
`norm-v42b.txt` regenerados para la comparación de multisets).

### 0.3 Incidencia de harness: `tee` del clon (a) sin `logs/` (sin efecto)

`start-clon-v43.sh` arrancó antes de que existiera `logs/` (el
`rsync` lo excluyó y nadie lo creó en el montaje): `tee` falló con
`No such file or directory` y `logs/clon-sesion-v43.log` no se
escribió. El clon sirvió igual y sus 19 líneas quedaron en la
salida de la sesión `proc_1a643b25b520` (1 arranque + 1 health +
12 sondas + 5 sesión, completas: la última es el 2º manifiesto
00:20:52.192 y tras él el cliente no emite más peticiones); el
fichero se reconstruyó desde esa salida y se verificó línea a
línea contra ella. `logs/` se creó antes de las sondas (a) y el
`tee` de la pasada (b) funcionó con normalidad. Lección v43:
crear `logs/` en el montaje, antes de arrancar el clon.

## 1. Sondas previas a las sesiones

### 1a. Sondas (a) — 12/12 idénticas a v42 (diff normalizado 0)

`probes-v43.sh` contra el clon v42 (PID 22221), 00:20:18 UTC.
Manifiesto 65.621 B md5 `236079a2…`; latest.yml 357 B md5
`be883356…`; `GET /` sin clave 401 38 B `MISSING_API_KEY`;
`GET /v1/me` sin clave 401; `GET /` con clave test 404 (puerta por
presencia); `access/status` cuerpo inválido 400 `bad_body`;
`ui-updates {}` 400 `VALIDATION_FAILED` 1.167 B; OPTIONS sin Origin
400 `Invalid Preflight Request` 25 B; `screen-watchtest` 404;
`access/status` CHUNKED válido 200 48 B exactos;
`envelope/` con clave 200 2 B `{}`; sin clave 401. Diff normalizado
(request-ids, `Date`, etiqueta de versión v42→v43, timestamps)
contra `probes-v42.txt`: **0 diferencias de fondo**.

### 1b. Sondas (b) — 13/13 idénticas a v42b (diff normalizado 0)

`probes-v43b.py` contra el clon v42 CON clave (PID 23193),
00:25:08 UTC. `GET /` sin clave 401 38 B sha `d0161c4b`;
`GET /v1/me` sin clave 401; `GET /` con clave test 401
`INVALID_API_KEY` sha `cdf0999b`; `GET /` con clave real 404 72 B
sha `91d4e3c2`; `GET /v1/me` con clave real 200 24 B sha
`eb034864` (`{"ok":false,"user":null}`); manifiesto 200 65.621 B
sha `8015aa08`; `access/status` inválido 400 31 B sha `f60254ae`;
latest.yml 200 357 B sha `dcee3111`; `ui-updates {}` 400 1.167 B
sha `ce6c11c5`; OPTIONS 400 25 B sha `1fb253bc`;
`screen-watchtest` 404 92 B sha `5c81d915`; `envelope/` 200 2 B
sha `44136fa3`; `access/status` CHUNKED 200 48 B sha `a57ba66f`.
Diff normalizado contra `probes-v42b.txt`: **0 diferencias**.

## 2. Cronología de cada pasada (log del clon)

### 2a. Pasada (a) — 00:20:25–00:23:58 UTC (clon v42, PID 22221)

| Hora (UTC) | Evento |
|---|---|
| 00:20:18.483 | Sonda: `GET /` (probes (a)) |
| 00:20:18.535 | Sonda: `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| 00:20:18.565 | Sonda: `POST /v1/access/status` (cuerpo inválido) |
| 00:20:18.595 | Sonda: `POST /v1/desktop/ui-updates` |
| 00:20:18.612 | Sonda: `OPTIONS /v1/access/status` |
| 00:20:18.692 | Sonda: `POST /v1/access/status` (CHUNKED válido) |
| 00:20:18.957/19.520 | Sondas: `POST /api/4512100240130048/envelope/` ×2 |
| **00:20:33.615** | **1ª consulta manifiesto** (+8,080 s desde proxy_start 00:20:25.535) |
| 00:20:33.659 | `POST /v1/desktop/ui-updates` → 200 |
| 00:20:34.296 | `OPTIONS /v1/access/status` → 204 |
| 00:20:34.300 | `POST /v1/access/status` → 200, 48 B (último POST) |
| **00:20:52.192** | **2ª consulta manifiesto** (+26,657 s; gap 18,577 s) |
| 00:23:54.927 | Última línea Chromium (+200,627 s tras el último POST) |
| 00:23:58 | fin.txt → silencio [203,700, 204,700] s |

### 2b. Pasada (b) — 00:25:11–00:28:44 UTC (clon v42 CON clave, PID 23193)

| Hora (UTC) | Evento |
|---|---|
| 00:25:08.008–08.212 | Sondas (b) 13/13 (ver §1b) |
| **00:25:17.830** | **1ª consulta manifiesto** (+6,584 s desde proxy_start 00:25:11.246) |
| 00:25:17.891 | `POST /v1/desktop/ui-updates` → 200 |
| 00:25:18.597 | `OPTIONS /v1/access/status` → 204 |
| 00:25:18.613 | `POST /v1/access/status` → 200, 48 B (último POST) |
| **00:25:36.808** | **2ª consulta manifiesto** (+25,562 s; gap 18,978 s) |
| 00:28:40.678 | Última línea Chromium (+202,065 s tras el último POST) |
| 00:28:44 | fin.txt → silencio [205,387, 206,387] s |
| 00:28:57.639–57.696 | Sondas AutoBlur post-sesión 6/6 (§3.9) |

## 3. Análisis

### 3.1 Manifiesto OTA ×2 — SÍ (a y b)

Manifiesto 65.621 B md5 `236079a2…` en las dos consultas de cada
pasada (log del clon; el manifiesto va fuera del proxy — 0
manifiestos en `proxy.ndjson` en v43 **y en v42/v41/v40/v39/v38/v37/v36/v35/v34**,
comportamiento establecido). `state.json` final en ambas pasadas:
`{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`
(idéntico a v42; también en los `userdata-prev`).

### 3.2 Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo): (a) [203,700, 204,700] s, (b) [205,387, 206,387] s.
Ambos por encima de 189 s con más de 14 s de margen.
**Decimonovena vez consecutiva** (v25–v43). Ancla proxy (última
línea Chromium − último POST): +200,627 s (a) / +202,065 s (b);
mismo veredicto. Invariante de ventana: cero peticiones tras
el último POST en toda la ventana, Electron vivo en los 14
muestreos de cada pasada. Detalle en `silencio-189-v43.md`.

### 3.3 Gap 1ª → 2ª consulta manifiesto — en rango, sin aviso

Gap (a) 18,577 s, (b) 18,978 s — ambos > 17,5 s (criterio
principal y único, decisión v24). El mínimo de la serie sigue
17,539 s (v24a); los gaps de v43 no lo amenazan (margen > 1,07 s).
Clasificación v19 CONFIRMADA, no se reabre. La 1ª consulta es
jitter puro de arranque (8,080 / 6,584 s); la 2ª es la observación.

### 3.4 Segundas consultas absolutas — ambas en banda

2ª consulta absoluta: (a) +26,657 s, (b) +25,562 s — **ambas
dentro de la banda** de observación 25,34–30,00 s (solo
observación, decisión v24, sin re-apertura). Precedente: v42b
+27,020 s, v41b +26,766 s, v40b +26,179 s, v39b +25,184 s. La (b)
queda a 0,222 s del borde inferior de la banda — la más cercana
desde v39b (+25,184 s, 0,156 s bajo la banda); se vigila en v44.

### 3.5 `ui-updates` 200 con body real — SÍ (a y b)

`POST /v1/desktop/ui-updates` → 200 en ambas pasadas con
`app_version` 3.5.4, `channel: "prod"`, `reason: 'main_mismatch'`,
364 ficheros, 52.408.703 bytes; `install_id`/`device_id`
`987207e7…` en ambas. `access/status` → 200, 48 B exactos
(`{"ok":true,"unlocked":true,"gate_enabled":false}`).

### 3.6 Latencias — sin outlier con efecto

Medidas por el proxy (`proxy.ndjson`, `dur_ms` de la respuesta):
(a): ui-updates 306,1 ms, access/status 188,2 ms.
(b): ui-updates 189,6 ms, access/status 127,7 ms.
En línea con la serie (máximo ui-updates 551,8 ms de v38b).
Sin outlier con efecto en el veredicto. Nota de método: v42
reportó 229,5/109,9 ms (a) y 228,9/161,2 ms (b) con un método no
reproducible desde los artefactos guardados; las cifras de v43
son las del proxy y no son comparables 1:1 con las de v42 — la
comparación válida es contra el máximo de la serie, no contra v42.

### 3.7 `electron.log` — 94 líneas, multiset idéntico

`electron.log` 94 líneas (92 no vacías) en ambas pasadas;
`[ota] UI update doesn't fit this app { id:
'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }`;
26 líneas ERROR, 0 sentry, `music warmup skipped` 1, en ambas.
Multiset Electron (a) vs (b): **0 líneas de diferencia**
(`normaliza-electron.py` + `LC_ALL=C sort`). Vs v42a/v42b:
idéntico salvo las 4 líneas de ruta (sesion-v42→sesion-v43).
Eventos proxy idénticos (7 en ambas).

### 3.8 Log del clon — 1 línea por petición real

(a) 19 líneas, (b) 28 líneas (2 clave + 1 arranque + 13 sondas +
5 sesión + 6 sondas AutoBlur post-sesión + 1 health; igual que v42b
salvo el health inicial). `server.py` md5 intacto al final.

### 3.9 AutoBlur en frío — 0 intentos; sondas post-sesión 6/6

Cero `auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas).
Sondas post-sesión (b) 6/6 con los shas de v20–v42: B265
`49f86dea`, B266 `99284e92`, B267 `939e19a6`, B268 `49cc7f60`,
B269 `00c4992f`, C07 `5f82b1bb` (todos 404 NestJS).

### 3.10 BD del clon — sin filas nuevas

`sesion_acceso` 2 filas, `evento_telemetria` 1,
`eventos_telemetria` 1 en cada DB. Fila 1: `device_id`
`07d4b22b…` (sonda CHUNKED); fila 2: `device_id` `987207e7…`
(sesión). Sin filas nuevas tras la ventana.

### 3.11 Comparación con v42

Mismo patrón al completo: manifiesto ×2, ui-updates 200,
access/status 200/48 B, silencio ≥189 s, Electron 94 líneas,
proxy 7 eventos, multiset idéntico salvo rutas. **Únicas
diferencias: los gaps** (18,577/18,978 s vs 18,282/18,219 s en
v42 — ambos en rango) y la 2ª absoluta (26,657/25,562 s vs
27,299/27,020 s — ambas en banda). Sin regresión.

### 3.12 `device_id` / `install_id` SE MANTIENE en `987207e7…` — causa del cambio de v39 sigue NO VERIFICADA

El `device_id` / `install_id` **se mantiene en
`987207e7f69fd061bd1a01e929f990ea`** — 9ª/10ª pasada consecutiva
con el nuevo valor de v39 (antes `27af5841…` en v35–v38,
8 pasadas). El `userdata-prev` de la pasada (a) ya contiene
`987207e7…` (resto del userData de v42 (b)). Causa del cambio de
v39 sigue NO VERIFICADA (precedente v35; el cliente es idéntico
— mismo `packed/`, mismo asar md5 — y el clon no genera el id,
solo lo almacena; el cambio es ambiental, no del clon). Se
vigila en v44.

## 4. Integridad

- `sesion-v42/` intacto (md5 asar y binario re-verificados
  idénticos a los de v43).
- Clones parados por PID exacto (22221, 23193); puertos
  18084/18087 libres al final.
- `app-update.yml` restaurado a `http://127.0.0.1:18087/updater`
  (`diff` limpio contra `app-update.yml.v43-backup`); copia de la
  versión `/prod` usada guardada en `app-update.yml.v43-prod-used`.

## 5. Artefactos (`~/workspace/dexter-clon/cliente-local/sesion-v43/`)

- `informe-sesion-v43.md` (este informe), `logs/V43-passthrough/`,
  `logs/V43b-passthrough/`, `logs/probes-v43.txt`,
  `logs/probes-v43b.txt`, `logs/probes-autoblur-v43b.txt`,
  `logs/clon-sesion-v43.log`, `logs/clon-sesion-v43b.log`,
  `clon-sesion-v43.db`, `clon-sesion-v43b.db`,
  `logs/tmp/norm-v43a.txt`, `logs/tmp/norm-v43b.txt`.
- Scripts: `run-sesion-v43.sh`, `run-sesion-v43b.sh`,
  `start-clon-v43.sh`, `start-clon-v43b.sh`, `arranca-clon-v43b.py`,
  `probes-v43.sh`, `probes-v43b.py`, `probes-autoblur-v43b.py`,
  `analiza-sesion.py`, `normaliza-electron.py`.
