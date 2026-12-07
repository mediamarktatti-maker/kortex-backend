# Sesión v44 del clon Dexter — cliente packed 3.5.4 contra el clon v43 (feed `.../prod`, AutoBlur en frío, DUR=195)

## Veredicto

**VERIFICADO — sin regresión de comportamiento en ninguna de las dos
pasadas, sin parche a `server.py` desde este bloque.** El cliente
packed **3.5.4** (el mismo construido en v20: `packed/` copiado de
`sesion-v43` con `rsync -a --no-owner --no-group`, `app.asar` md5
`a33e5397c9acb2d3104e779c8694d2d7`, 56.256.975 B; binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a`) contra el clon v43
(feed `.../prod`, **195 s**, passthrough) reproduce el patrón
conocido al completo en ambas pasadas:

- **(a) SIN `DEXTER_CLON_API_KEY`** (solo presencia): la clave fallback
  embebida del cliente pasa la puerta — manifiesto OTA ×2 con
  `main_mismatch` byte-idéntico al real, 1 POST
  `/v1/desktop/ui-updates` → 200 con el body real (`app_version`
  **3.5.4**), 1 POST `/v1/access/status` → 200, 48 B exactos,
  silencio en toda la ventana de observación.
- **(b) CON `DEXTER_CLON_API_KEY` = clave real** (solo en memoria/entorno
  del proceso, extraída del `main.js` 3.5.4 con el método de v20–v43,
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
`1b26b67ae3cad6ff7b676396ae5ec445` (v43, igual al inicio, al arrancar cada
pasada y al final — el parche v44 se aplicó DESPUÉS de las sesiones).

**AutoBlur en frío: el cliente 3.5.4 NO intenta nada.** Cero
`auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas pasadas),
cero `/v1/auto-blur/*` en los logs del clon de ambas pasadas (ventana de sesión y log completo, salvo mis 6 sondas post-sesión en (b)), cero filas nuevas en BD.
La rama 404 NestJS deliberada del clon **no llega a ejercitarse por el
cliente** — pero se re-verificó por sonda directa (§3.9): B265–B268 → 404 NestJS exacto con la clave 3.5.4, shas idénticos a v20–v43
(`939e19a6`, `49f86dea`, `99284e92`, `49cc7f60`). B269
`POST /v1/billing/blur-hours` → 404 NestJS 94 B sha `00c4992f`;
C07 `GET /v1/commerce/products` → 404 NestJS 92 B sha `5f82b1bb`.

**Gap: clasificación v19 CONFIRMADA, no se reabre.** Gap (a) 18,800 s,
gap (b) **18,532 s** — ambos > 17,5 s, y el mínimo de la serie sigue
siendo 17,539 s (v24a). La 2ª consulta absoluta cae en +26,795 s
(a) / **+27,278 s (b)** — ambas dentro de la banda de observación
25,34–30,00 s (ver §3.4); la (b) se recupera del borde inferior
(v43b +25,562 s, a 0,222 s del borde) y queda ahora a 1,938 s del
borde (solo observación, decisión v24).

**Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS con DUR=195 (ver §3.2).**
El método fin.txt − último POST da **(a) [204,504, 205,504] s** y
**(b) [202,975, 203,975] s** — ambos por encima de 189 s con más
de 13 s de margen. Vigésima versión consecutiva (v25, v26, v27,
v28, v29, v30, v31, v32, v33, v34, v35, v36, v37, v38, v39, v40, v41, v42, v43, v44) en que el literal
se establece en las dos pasadas. El invariante de ventana (cero
peticiones tras el último POST, Electron vivo en los 14
muestreos) se mantiene. Sin incidencia de harness en v44 salvo la
de la fecha del analizador (ver §0.3), sin efecto en el veredicto.

**Seguimiento (§3.12): el `device_id` / `install_id` SE MANTIENE en
`987207e7…`** (11ª/12ª pasada consecutiva con el nuevo valor de v39;
antes `27af5841…` en v35–v38, 8 pasadas). Causa del cambio de v39
sigue NO VERIFICADA.

**Sondas previas: (b) 13/13** — 12/13 idénticas a v43b (shas incluidos,
§1b; diff normalizado 0); la 13ª (envelope Sentry) muestra el cambio
**deliberado de v43** (401 99 B exacto sin DSN, antes 200 2 B).
Sondas (a): 12/12 con los valores de v43 (diff normalizado 0
diferencias de fondo salvo los 2 envelope, mismo cambio deliberado).

## 0. Montaje

- **Clon arrancado en primer plano de `muse.exec`** (sesiones
  `proc_64d1b940424d` y `proc_25365e254c74`), sin `nohup … &`;
  parado al final **por PID exacto** (29855 (a), 32497 (b)) — sin
  `pkill -f` en ningún script de v44. El PID real del python se
  verificó con `ss -ltnp` (29855 / 32497, proceso `python3`
  directo, sin subshell).
- **Proxy** `sesion-v3/proxy.py` en 18084, escenario `passthrough.json`
  (`{"access": []}`), sin shim. Xvfb :99. userData fresco
  (`~/.config/Dexter` borrado antes de cada run; copia previa en
  `logs/V44-passthrough/userdata-prev/` y `logs/V44b-passthrough/userdata-prev/`).
- **`run-sesion-v44.sh` / `run-sesion-v44b.sh` hacen `cd` a `sesion-v44`**
  antes de lanzar Electron (lección v10): `main.js` resolvió
  `.env.local` respecto a `sesion-v44/`. `NOMBRE="V44-passthrough"` /
  `"V44b-passthrough"`, directorios de logs `logs/V44-passthrough/` y
  `logs/V44b-passthrough/`.
- **`app-update.yml`** cambiado a `http://127.0.0.1:18087/prod` para las
  dos sesiones y **restaurado después** (`diff` contra
  `app-update.yml.v44-backup`, que fija `http://127.0.0.1:18087/updater`,
  limpio, ver §6). **Lección v31–v43 APLICADA: el cambio a `.../prod` se
  hizo ANTES de arrancar la primera pasada** (al copiar `packed/` de
  `sesion-v43`); el primer `ui-updates` de la pasada (a) llevó
  `channel: "prod"` y la línea `[ota]` fue `reason: 'main_mismatch'`
  desde el primer intento — sin repetición necesaria en v44.
- **Pasada (b), lanzador**: `arranca-clon-v44b.py` extrae la clave real
  del `main.js` **3.5.4** con el método de v20–v43 (ver §0.1),
  sha256[:8] `933ad702` (verificado en el log de arranque).

### 0.1 La clave real (solo en memoria)

`arranca-clon-v44b.py` extrae la clave fallback del `main.js` 3.5.4
con el método de v20: busca `-----BEGIN PUBLIC KEY-----`, toma el
segmento de 2.000 caracteres y casa `Y1 = "<clave>"`. El log de
arranque registra solo `sha256[:8]=933ad702 == 933ad702 esperado:
True` y `longitud=14`; **el valor NUNCA se imprime ni se escribe en
ningún fichero** (misma regla que en v20–v43; es la clave compartida
embebida en el cliente, no una credencial de javier).

### 0.2 Montaje sin incidencia (lección v38 aplicada)

`sesion-v44/` copiado de `sesion-v43/` con
`rsync -a --no-owner --no-group` (excluidos `logs/`, `*.db` e
`informe-sesion-v*.md`); ficheros renombrados v43→v44 y `sed -i`
sobre los scripts (sin `sed > mismo-fichero`). Verificación del
montaje: `diff` de `find` idéntico salvo los informes y los
backups de `app-update.yml`; asar md5
`a33e5397c9acb2d3104e779c8694d2d7`, binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a` (idénticos a v43).
`sesion-v43/` intacto (solo `logs/tmp/norm-v43a.txt` y
`norm-v43b.txt` regenerados para la comparación de multisets).
**Lección v43 aplicada: `logs/` creado en el montaje antes de
arrancar el clon** — el `tee` de la pasada (a) funcionó a la primera.

### 0.3 Incidencia de harness: fecha hardcodeada en `analiza-sesion.py` (sin efecto)

`analiza-sesion.py` (copiado desde v36) fija la fecha de los
timestamps del log del clon en `datetime(2026, 12, 6, …)` (líneas
40 y 59). La sesión v44 corre el 2026-12-07, así que el primer
análisis dio silencio `[86604, 86605] s` (un día de más). Se
corrigió la fecha a `2026, 12, 7` con `sed -i` y se re-analizaron
ambas pasadas: **(a) [204,504, 205,504] s, (b) [202,975, 203,975] s**,
correctos. El ancla proxy (última línea Chromium − último POST)
no se vio afectada (ambos extremos usan la misma fecha fijada).
**Lección v44: actualizar la fecha hardcodeada del analizador en
cada versión** (o derivarla de `fin.txt`); verificar siempre el
silencio a mano (fin.txt − último POST) antes de darlo por bueno.

## 1. Sondas previas a las sesiones

### 1a. Sondas (a) — 12/12 con los valores de v43 (diff normalizado 0 salvo el cambio deliberado v43)

`probes-v44.sh` contra el clon v43 (PID 29855), 00:49:58 UTC.
Manifiesto 65.621 B md5 `236079a2…`; latest.yml 357 B md5
`be883356…`; `GET /` sin clave 401 38 B `MISSING_API_KEY`;
`GET /v1/me` sin clave 401; `GET /` con clave test 404 (puerta por
presencia); `access/status` cuerpo inválido 400 `bad_body`;
`ui-updates {}` 400 `VALIDATION_FAILED` 1.167 B; OPTIONS sin Origin
400 `Invalid Preflight Request` 25 B; `screen-watchtest` 404;
`access/status` CHUNKED válido 200 48 B exactos.
**Cambio deliberado v43 en los 2 envelope** (el clon es v43, las
sondas de v43 corrían contra v42): `POST /api/4512100240130048/envelope/ {}`
con clave test → **401 99 B Sentry exacto** (antes 200 2 B `{}`) y
sin clave → **401 99 B** (antes 401 38 B) — G-12 cerrado en v43.
Diff normalizado (request-ids, `Date`, etiqueta de versión v43→v44,
timestamps) contra `probes-v43.txt`: **0 diferencias de fondo**
salvo esas 2 respuestas.

### 1b. Sondas (b) — 13/13 (12/13 idénticas a v43b + el cambio deliberado v43)

`probes-v44b.py` contra el clon v43 CON clave (PID 32497),
00:55:15 UTC. `GET /` sin clave 401 38 B sha `d0161c4b`;
`GET /v1/me` sin clave 401; `GET /` con clave test 401
`INVALID_API_KEY` sha `cdf0999b`; `GET /` con clave real 404 72 B
sha `91d4e3c2`; `GET /v1/me` con clave real 200 24 B sha
`eb034864` (`{"ok":false,"user":null}`); manifiesto 200 65.621 B
sha `8015aa08`; `access/status` inválido 400 31 B sha `f60254ae`;
latest.yml 200 357 B sha `dcee3111`; `ui-updates {}` 400 1.167 B
sha `ce6c11c5`; OPTIONS 400 25 B sha `1fb253bc`;
`screen-watchtest` 404 92 B sha `5c81d915`;
`access/status` CHUNKED 200 48 B sha `a57ba66f`.
**Envelope: 401 99 B sha `e4ac73bd`** (antes 200 2 B sha `44136fa3`
en v43b contra clon v42) — mismo cambio deliberado v43 que en §1a.
Diff normalizado contra `probes-v43b.txt`: **0 diferencias**
salvo esa respuesta.

## 2. Cronología de cada pasada (log del clon)

### 2a. Pasada (a) — 00:50:00–00:53:34 UTC (clon v43, PID 29855)

| Hora (UTC) | Evento |
|---|---|
| 00:49:58.782 | Sonda: `GET /` (probes (a)) |
| 00:49:58.816 | Sonda: `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| 00:49:58.855 | Sonda: `POST /v1/access/status` (cuerpo inválido) |
| 00:49:58.894 | Sonda: `POST /v1/desktop/ui-updates` |
| 00:49:58.909 | Sonda: `OPTIONS /v1/access/status` |
| 00:49:58.962 | Sonda: `POST /v1/access/status` (CHUNKED válido) |
| 00:49:59.133/59.142 | Sondas: `POST /api/4512100240130048/envelope/` ×2 |
| **00:50:08.999** | **1ª consulta manifiesto** (+7,995 s desde proxy_start 00:50:01.004) |
| 00:50:09.033 | `POST /v1/desktop/ui-updates` → 200 |
| 00:50:09.494 | `OPTIONS /v1/access/status` → 204 |
| 00:50:09.496 | `POST /v1/access/status` → 200, 48 B (último POST) |
| **00:50:27.799** | **2ª consulta manifiesto** (+26,795 s; gap 18,800 s) |
| 00:53:30.517 | Última línea Chromium (+201,021 s tras el último POST) |
| 00:53:34 | fin.txt → silencio [204,504, 205,504] s |

### 2b. Pasada (b) — 00:55:23–00:58:56 UTC (clon v43 CON clave, PID 32497)

| Hora (UTC) | Evento |
|---|---|
| 00:55:15.934–15.962 | Sondas (b) 13/13 (ver §1b) |
| **00:55:32.469** | **1ª consulta manifiesto** (+8,746 s desde proxy_start 00:55:23.723) |
| 00:55:32.515 | `POST /v1/desktop/ui-updates` → 200 |
| 00:55:33.020 | `OPTIONS /v1/access/status` → 204 |
| 00:55:33.025 | `POST /v1/access/status` → 200, 48 B (último POST) |
| **00:55:51.001** | **2ª consulta manifiesto** (+27,278 s; gap 18,532 s) |
| 00:58:53.779 | Última línea Chromium (+200,754 s tras el último POST) |
| 00:58:56 | fin.txt → silencio [202,975, 203,975] s |
| 00:59:01.403–01.413 | Sondas AutoBlur post-sesión 6/6 (§3.9) |

## 3. Análisis

### 3.1 Manifiesto OTA ×2 — SÍ (a y b)

Manifiesto 65.621 B md5 `236079a2…` en las dos consultas de cada
pasada (log del clon; el manifiesto va fuera del proxy — 0
manifiestos en `proxy.ndjson` en v44 **y en v43/v42/v41/v40/v39/v38/v37/v36/v35/v34**,
comportamiento establecido). `state.json` final en ambas pasadas:
`{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`
(idéntico a v43; también en los `userdata-prev`).

### 3.2 Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo): (a) [204,504, 205,504] s, (b) [202,975, 203,975] s.
Ambos por encima de 189 s con más de 13 s de margen.
**Vigésima vez consecutiva** (v25–v44). Ancla proxy (última
línea Chromium − último POST): +201,021 s (a) / +200,754 s (b);
mismo veredicto. Invariante de ventana: cero peticiones tras
el último POST en toda la ventana, Electron vivo en los 14
muestreos de cada pasada. Detalle en `silencio-189-v44.md`.

### 3.3 Gap 1ª → 2ª consulta manifiesto — en rango, sin aviso

Gap (a) 18,800 s, (b) 18,532 s — ambos > 17,5 s (criterio
principal y único, decisión v24). El mínimo de la serie sigue
17,539 s (v24a); los gaps de v44 no lo amenazan (margen > 0,99 s).
Clasificación v19 CONFIRMADA, no se reabre. La 1ª consulta es
jitter puro de arranque (7,995 / 8,746 s); la 2ª es la observación.

### 3.4 Segundas consultas absolutas — ambas en banda

2ª consulta absoluta: (a) +26,795 s, (b) +27,278 s — **ambas
dentro de la banda** de observación 25,34–30,00 s (solo
observación, decisión v24, sin re-apertura). Precedente: v43b
+25,562 s, v42b +27,020 s, v41b +26,766 s, v40b +26,179 s, v39b
+25,184 s. La (b) se recupera del borde inferior (v43b a 0,222 s
del borde) y queda ahora a 1,938 s del borde; se sigue vigilando
en v45.

### 3.5 `ui-updates` 200 con body real — SÍ (a y b)

`POST /v1/desktop/ui-updates` → 200 en ambas pasadas con
`app_version` 3.5.4, `channel: "prod"`, `reason: 'main_mismatch'`,
364 ficheros, 52.408.703 bytes; `install_id`/`device_id`
`987207e7…` en ambas. `access/status` → 200, 48 B exactos
(`{"ok":true,"unlocked":true,"gate_enabled":false}`).

### 3.6 Latencias — sin outlier con efecto

Medidas por el proxy (`proxy.ndjson`, `dur_ms` de la respuesta):
(a): ui-updates 161,9 ms, access/status 211,1 ms.
(b): ui-updates 189,4 ms, access/status 157,2 ms.
En línea con la serie (máximo ui-updates 551,8 ms de v38b).
Sin outlier con efecto en el veredicto.

### 3.7 `electron.log` — 94 líneas, multiset idéntico

`electron.log` 94 líneas (92 no vacías) en ambas pasadas;
`[ota] UI update doesn't fit this app { id:
'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }`;
26 líneas ERROR, 0 sentry, `music warmup skipped` 1, en ambas.
Multiset Electron (a) vs (b): **0 líneas de diferencia**
(`normaliza-electron.py` + `LC_ALL=C sort`). Vs v43a/v43b:
idéntico salvo las 4 líneas de ruta (sesion-v43→sesion-v44).
Eventos proxy idénticos (7 en ambas).

### 3.8 Log del clon — 1 línea por petición real

(a) 19 líneas, (b) 28 líneas (2 clave + 1 arranque + 13 sondas +
5 sesión + 6 sondas AutoBlur post-sesión + 1 health; igual que v43b
salvo el health inicial). `server.py` md5 intacto al final.

### 3.9 AutoBlur en frío — 0 intentos; sondas post-sesión 6/6

Cero `auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas).
Sondas post-sesión (b) 6/6 con los shas de v20–v43: B265
`49f86dea`, B266 `99284e92`, B267 `939e19a6`, B268 `49cc7f60`,
B269 `00c4992f`, C07 `5f82b1bb` (todos 404 NestJS).

### 3.10 BD del clon — sin filas nuevas; `eventos_telemetria` 0 (cambio deliberado v43)

`sesion_acceso` 2 filas, `evento_telemetria` 1,
`eventos_telemetria` **0** en cada DB. Fila 1: `device_id`
`07d4b22b…` (sonda CHUNKED); fila 2: `device_id` `987207e7…`
(sesión). Sin filas nuevas tras la ventana.
**Diferencia con v43 (1 fila en `eventos_telemetria`): es el
cambio deliberado de v43 (G-12)** — la sesión v43 corrió contra
el clon v42 (pre-parche), que almacenaba los envelopes sin DSN;
el clon v43 rechaza los envelopes sin DSN con 401 Sentry exacto
y NO los almacena. Las sondas (a)/(b) envían `{}` sin DSN, así que
0 filas es el comportamiento correcto del clon v43, no una
regresión.

### 3.11 Comparación con v43

Mismo patrón al completo: manifiesto ×2, ui-updates 200,
access/status 200/48 B, silencio ≥189 s, Electron 94 líneas,
proxy 7 eventos, multiset idéntico salvo rutas. **Únicas
diferencias: los gaps** (18,800/18,532 s vs 18,577/18,978 s en
v43 — ambos en rango), la 2ª absoluta (26,795/27,278 s vs
26,657/25,562 s — ambas en banda) y `eventos_telemetria` 0 vs 1
(cambio deliberado v43, §3.10). Sin regresión.

### 3.12 `device_id` / `install_id` SE MANTIENE en `987207e7…` — causa del cambio de v39 sigue NO VERIFICADA

El `device_id` / `install_id` **se mantiene en
`987207e7f69fd061bd1a01e929f990ea`** — 11ª/12ª pasada consecutiva
con el nuevo valor de v39 (antes `27af5841…` en v35–v38,
8 pasadas). El `userdata-prev` de la pasada (a) ya contiene
`987207e7…` (resto del userData de v43 (b)). Causa del cambio de
v39 sigue NO VERIFICADA (precedente v35; el cliente es idéntico
— mismo `packed/`, mismo asar md5 — y el clon no genera el id,
solo lo almacena; el cambio es ambiental, no del clon). Se
vigila en v45.

## 4. Integridad

- `sesion-v43/` intacto (md5 asar y binario re-verificados
  idénticos a los de v44).
- Clones parados por PID exacto (29855, 32497); puertos
  18084/18087 libres al final.
- `app-update.yml` restaurado a `http://127.0.0.1:18087/updater`
  (`diff` limpio contra `app-update.yml.v44-backup`); copia de la
  versión `/prod` usada guardada en `app-update.yml.v44-prod-used`.

## 5. Artefactos (`~/workspace/dexter-clon/cliente-local/sesion-v44/`)

- `informe-sesion-v44.md` (este informe), `logs/V44-passthrough/`,
  `logs/V44b-passthrough/`, `logs/probes-v44.txt`,
  `logs/probes-v44b.txt`, `logs/probes-autoblur-v44b.txt`,
  `logs/clon-sesion-v44.log`, `logs/clon-sesion-v44b.log`,
  `clon-sesion-v44.db`, `clon-sesion-v44b.db`,
  `logs/tmp/norm-v44a.txt`, `logs/tmp/norm-v44b.txt`.
- Scripts: `run-sesion-v44.sh`, `run-sesion-v44b.sh`,
  `start-clon-v44.sh`, `start-clon-v44b.sh`, `arranca-clon-v44b.py`,
  `probes-v44.sh`, `probes-v44b.py`, `probes-autoblur-v44b.py`,
  `analiza-sesion.py`, `normaliza-electron.py`.
