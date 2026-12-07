# Sesión v85 del clon Dexter — cliente packed 3.5.4 contra el clon v84 (feed `.../prod`, AutoBlur en frío, DUR=195)

## Veredicto

**VERIFICADO — sin regresión de comportamiento en ninguna de las dos
pasadas, sin parche a `server.py` desde este bloque.** El cliente
packed **3.5.4** (el mismo construido en v20: `packed/` copiado de
`sesion-v84` con `rsync -a --no-owner --no-group`, `app.asar` md5
`a33e5397c9acb2d3104e779c8694d2d7`, 56.256.975 B; binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a`) contra el clon v84
(feed `.../prod`, **195 s**, passthrough) reproduce el patrón
conocido al completo en ambas pasadas:

- **(a) SIN `DEXTER_CLON_API_KEY`** (solo presencia): la clave fallback
  embebida del cliente pasa la puerta — manifiesto OTA ×2 con
  `main_mismatch` byte-idéntico al real, 1 POST
  `/v1/desktop/ui-updates` → 200 con el body real (`app_version`
  **3.5.4**), 1 POST `/v1/access/status` → 200, 48 B exactos,
  silencio en toda la ventana de observación.
- **(b) CON `DEXTER_CLON_API_KEY` = clave real** (solo en memoria/entorno
  del proceso, extraída del `main.js` 3.5.4 con el método de v20–v75,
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
`2a45a5d150c7fb71ab11618964e6947f` (v84, igual al inicio, al arrancar cada
pasada y al final — el parche v85 se aplicará DESPUÉS de las sesiones).

**AutoBlur en frío: el cliente 3.5.4 NO intenta nada.** Cero
`auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas pasadas),
cero `/v1/auto-blur/*` en los logs del clon de ambas pasadas (ventana de sesión y log completo, salvo mis 6 sondas post-sesión en (b)), cero filas nuevas en BD.
La rama 404 NestJS deliberada del clon **no llega a ejercitarse por el
cliente** — pero se re-verificó por sonda directa (§3.9): B265–B268 → 404 NestJS exacto con la clave 3.5.4, shas idénticos a v20–v84
(`939e19a6`, `49f86dea`, `99284e92`, `49cc7f60`). B269
`POST /v1/billing/blur-hours` → 404 NestJS 94 B sha `00c4992f`;
C07 `GET /v1/commerce/products` → 404 NestJS 92 B sha `5f82b1bb`.

**Gap: clasificación v19 REABIERTA en v85a y re-examinada.** Gap (a) 17,374 s,
gap (b) **18,123 s** — (a) POR DEBAJO de 17,5 s por 0,126 s (segunda
vez en la serie tras v82b 17,302 s — el mínimo de la serie sigue
siendo 17,302 s, v82b); (b) por encima. La 2ª consulta absoluta cae en
+27,172 s (a) / **+28,638 s (b)** — ambas DENTRO de la banda de
observación 25,34–30,00 s (la (a) a 1,832 s del borde inferior; la
(b) a 3,298 s del borde inferior — y la (b) SE MANTIENE EN BANDA
tras volver en v79b); solo observación, decisión v24. El trigger
de v19 §3.6 (gap < 17,5 s con la 2ª absoluta fuera de 25,5–26,7 s)
SE CUMPLE en (a) (+27,172 s fuera de 25,5–26,7 por 0,472 s por
arriba), así que la clasificación se re-examina en §3.3
(ver §3.3: timing de foco del cliente bajo Xvfb, sin parche).
Se vigila en v85.

**Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS con DUR=195 (ver §3.2).**
El método fin.txt − último POST da **(a) [201,751, 202,751] s** y
**(b) [201,391, 202,391] s** — ambos por encima de 189 s con más
de 12 s de margen. Sexagésima primera versión consecutiva (v25–v85) en que el literal
se establece en las dos pasadas. El invariante de ventana (cero
peticiones tras el último POST, Electron vivo en los 14
muestreos) se mantiene. Sin incidencia de harness en v85 (la fecha
hardcodeada de `analiza-sesion.py` ya es 2026-12-07 desde v44).

**Seguimiento (§3.12): el `device_id` / `install_id` SE MANTIENE en
v85 en `f51f922c983a8d0dd08333cde6802dcd`** — 15ª pasada en (a), 16ª en (b)
(13ª/14ª pasada en v84a/v84b; antes `e4c16dfd…` en v70–v77, 16 pasadas; antes
`5154008e…` en v65b–v69b, 9 pasadas; antes
`b95bed3a…` en v61–v65a, 9 pasadas; antes
`5ed50dbd…` en v55–v60, 12 pasadas; antes `987207e7…` en v39–v54,
32 pasadas). Sin reinicio nuevo de la VM en v85 (`/etc/machine-id`
con mtime 14:13:14, valor `b31d1327…` — el mismo reinicio de v78;
`uptime` 211 min a las 17:44:56 UTC). La función exacta de
derivación sigue NO VERIFICADA. G-13 sigue abierto (causa
verificada 5 veces, estabilidad en curso, no cierre).

**Sondas previas: (b) 13/13** — 13/13 idénticas a v84b (shas incluidos,
§1b; diff normalizado 0 salvo las etiquetas v84b→v85b — los
contadores RL coinciden, `remaining` 599, `reset` 60, bucket fresco
por ejecución única — ver §3.13). Sondas (a):
12/12 con los valores de v84
(diff normalizado 0 salvo la cabecera de versión v83→v84 y los
`x-request-id` efímeros, más los timestamps).

## 0. Montaje

- **Clon arrancado en primer plano de `muse.exec`** (sesiones
  `proc_57cce1a0b7d3` (a) y `proc_b675a92b1b20` (b), sin `nohup … &`;
  parado al final **por PID exacto** (33866 (a), 34563 (b)) — sin
  `pkill -f` en ningún script de v85. El PID real del python se
  verificó con `ss -ltnp` (33866 / 34563, proceso `python3`
  directo, sin subshell).
- **Proxy** `sesion-v3/proxy.py` en 18084, escenario `passthrough.json`
  (`{"access": []}`), sin shim. Xvfb :99. userData fresco
  (`~/.config/Dexter` borrado antes de cada run; copia previa en
  `logs/V85-passthrough/userdata-prev/` y `logs/V85b-passthrough/userdata-prev/`).
- **`run-sesion-v85.sh` / `run-sesion-v85b.sh` hacen `cd` a `sesion-v85`**
  antes de lanzar Electron (lección v10): `main.js` resolvió
  `.env.local` respecto a `sesion-v85/`. `NOMBRE="V85-passthrough"` /
  `"V85b-passthrough"`, directorios de logs `logs/V85-passthrough/` y
  `logs/V85b-passthrough/` — el `sed` se aplicó en dos
  pasadas (`V84→V85` y `v84→v85`), así que la `V` mayúscula quedó
  bien desde el montaje (lección v46 aplicada, sin renombre manual).
- **`app-update.yml`** cambiado a `http://127.0.0.1:18087/prod` para las
  dos sesiones y **restaurado después** (`diff` contra
  `app-update.yml.v85-backup`, que fija `http://127.0.0.1:18087/updater`,
  limpio, ver §6). **Lección v31–v43 APLICADA: el cambio a `.../prod` se
  hizo ANTES de arrancar la primera pasada** (al copiar `packed/` de
  `sesion-v84`); el primer `ui-updates` de la pasada (a) llevó
  `channel: "prod"` y la línea `[ota]` fue `reason: 'main_mismatch'`
  desde el primer intento — sin repetición necesaria en v85.
- **Pasada (b), lanzador**: `arranca-clon-v85b.py` extrae la clave real
  del `main.js` **3.5.4** con el método de v20–v84 (ver §0.1),
  sha256[:8] `933ad702` (verificado en el log de arranque).

### 0.1 La clave real (solo en memoria)

`arranca-clon-v85b.py` extrae la clave fallback del `main.js` 3.5.4
con el método de v20: busca `-----BEGIN PUBLIC KEY-----`, toma el
segmento de 2.000 caracteres y casa `Y1 = "<clave>"`. El log de
arranque registra solo `sha256[:8]=933ad702 == 933ad702 esperado:
True` y `longitud=14`; **el valor NUNCA se imprime ni se escribe en
ningún fichero** (misma regla que en v20–v81; es la clave compartida
embebida en el cliente, no una credencial de javier).

### 0.2 Montaje sin incidencia (lección v38 aplicada)

`sesion-v85/` copiado de `sesion-v84/` con
`rsync -a --no-owner --no-group` (excluidos `logs/`, `*.db` e
`informe-sesion-v84.md`);
ficheros renombrados v84→v85 y `sed -i`
sobre los scripts (sin `sed > mismo-fichero`, dos pasadas para la
`V` mayúscula, más el `sed` adicional `s/clon v83/clon v84/g` y
`Clon v83 propio` → `Clon v84 propio`, lección v64). Sin intento
abortado en v85 (el montaje fue directo, sin `restart drain`).
Verificación del montaje: `diff` de `find` idéntico
salvo los renombres v84→v85 (más los ficheros
`app-update.yml.v81-backup`/`v81-prod-used` y
`app-update.yml.v84-backup`/`v84-prod-used` heredados sin renombrar, y
`deriva-informe-v85.py`, propio de v85);
asar md5
`a33e5397c9acb2d3104e779c8694d2d7`, binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a` (idénticos a v84).
`sesion-v84/` intacto (los multisets de v84 se regeneraron frescos
desde sus `electron.log` para la comparación).
**Lección v43 aplicada: `logs/` creado en el montaje antes de
arrancar el clon** — el `tee` de la pasada (a) funcionó a la primera.
`analiza-sesion.py` ya fija `datetime(2026, 12, 7, …)` desde v44
(lección v44 aplicada: sin incidencia de fecha en v85).

### 0.3 Textos heredados CORREGIDOS en v84 (lección v62)

La cabecera de `run-sesion-v85.sh` / `run-sesion-v85b.sh` y de
`probes-autoblur-v85b.py` ya dice **"(clon v84, …)"** — el texto
heredado "(clon v83, …)" de v84 se corrigió al derivar los scripts
(`sed s/clon v83/clon v84/g` sobre los 8 scripts de sesión;
también "Clon v83 propio" → "Clon v84 propio" en
`start-clon-v85.sh` / `start-clon-v85b.sh`; el clon real de v85
es v84: `server.py` md5
`2a45a5d150c7fb71ab11618964e6947f` verificado al arrancar cada
pasada y al final).

**Corrección v85 (lección v85): ninguna de cabeceras obsoletas — las cabeceras §2a/§2b del informe de
sesión de v84 llevaban las horas y PID reales de v84** (§2a: 16:54:32–16:58:05,
PID 28169; §2b: 16:58:46–17:02:19, PID 28831) — la lección v84 se
aplicó y el defecto de v75 no se repitió. En v85 las cabeceras
llevan las horas y PID reales de la sesión (§2a: 17:36:15–17:39:48,
PID 33866; §2b: 17:40:59–17:44:32, PID 34563).

## 1. Sondas previas a las sesiones

### 1a. Sondas (a) — 12/12 con los valores de v84 (diff normalizado 0 salvo etiquetas y request-ids)

`probes-v85.sh` contra el clon v84 (PID 33866), 17:36:12 UTC.
Manifiesto 65.621 B md5 `236079a2…`; latest.yml 357 B md5
`be883356…`; `GET /` sin clave 401 38 B `MISSING_API_KEY`;
`GET /v1/me` sin clave 401; `GET /` con clave test 404 (puerta por
presencia); `access/status` cuerpo inválido 400 `bad_body`;
`ui-updates {}` 400 `VALIDATION_FAILED` 1.167 B; OPTIONS sin Origin
400 `Invalid Preflight Request` 25 B; `screen-watchtest` 404;
`access/status` CHUNKED válido 200 48 B exactos.
Envelope ×2: `POST /api/4512100240130048/envelope/ {}` con clave test
→ **401 99 B Sentry exacto** y sin clave → **401 99 B** (cambio
deliberado v43, G-12, igual que en v59).
Diff normalizado (request-ids efímeros, `Date`, etiqueta de versión v84→v85,
timestamp de cierre) contra `probes-v84.txt`: **0 diferencias de fondo**
(solo la cabecera `X-Dexter-Clon: dexter-clon-backend-v83` → v84,
esperada por el bump, y los UUID de `x-request-id`).

### 1b. Sondas (b) — 13/13 idénticas a v84b

`probes-v85b.py` contra el clon v84 CON clave (PID 34563),
17:40:47 UTC (una sola ejecución — lección v66 aplicada, ver §3.13). `GET /` sin clave 401 38 B sha `d0161c4b`;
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
Diff normalizado contra `probes-v84b.txt`: **0 diferencias de fondo**
(solo las etiquetas v84b→v85b; los contadores RL coinciden —
`remaining` 599, `reset` 60, bucket fresco por ejecución única, como
en v84 — ver §3.13).

## 2. Cronología de cada pasada (log del clon)

### 2a. Pasada (a) — 17:36:15–17:39:48 UTC (clon v84, PID 33866)

| Hora (UTC) | Evento |
|---|---|
| 17:36:12.974 | Sonda manual previa: `GET /health` contra el clon (línea extra en el log, no tráfico del cliente — ver §3.8) |
| 17:36:12.991–13.699 | Sondas (a) 12/12 (ver §1a) |
| **17:36:25.439** | **1ª consulta manifiesto** (+9,798 s desde proxy_start 17:36:15.641) |
| 17:36:25.556 | `POST /v1/desktop/ui-updates` → 200 |
| 17:36:26.245 | `OPTIONS /v1/access/status` → 204 |
| 17:36:26.249 | `POST /v1/access/status` → 200, 48 B (último POST) |
| **17:36:42.813** | **2ª consulta manifiesto** (+27,172 s; gap 17,374 s) |
| 17:39:45.603 | Última línea Chromium (+199,354 s tras el último POST) |
| 17:39:48 | fin.txt → silencio [201,751, 202,751] s |

### 2b. Pasada (b) — 17:40:59–17:44:32 UTC (clon v84 CON clave, PID 34563)

| Hora (UTC) | Evento |
|---|---|
| 17:40:46.918 | Sonda manual previa: `GET /health` contra el clon (línea extra en el log (b), mía — ver §3.8) |
| 17:40:47.053–47.087 | Sondas (b) 13/13 (ver §1b; la sonda de manifiesto es 17:40:47.061) |
| **17:41:10.050** | **1ª consulta manifiesto** (+10,515 s desde proxy_start 17:40:59.535) |
| 17:41:10.104 | `POST /v1/desktop/ui-updates` → 200 |
| 17:41:10.604 | `OPTIONS /v1/access/status` → 204 |
| 17:41:10.609 | `POST /v1/access/status` → 200, 48 B (último POST) |
| **17:41:28.173** | **2ª consulta manifiesto** (+28,638 s; gap 18,123 s) |
| 17:44:30.005 | Última línea Chromium (+199,396 s tras el último POST) |
| 17:44:32 | fin.txt → silencio [201,391, 202,391] s |
| 17:44:35.957–35.966 | Sondas AutoBlur post-sesión 6/6 (§3.9) |

## 3. Análisis

### 3.1 Manifiesto OTA ×2 — SÍ (a y b)

Manifiesto 65.621 B md5 `236079a2…` en las dos consultas de cada
pasada (log del clon; el manifiesto va fuera del proxy — 0
manifiestos en `proxy.ndjson` en v85 **y en v84/v83/v82/v81/v80/v79/v78/v77/v76/v75/v74/v73/v66/v65/v64/v63/v62/v61/v60/v59/v58/v57/v56/v55/v54/v53/v52/v51/v50/v49/v48/v47/v46/v45/v44/v43/v42/v41/v40/v39/v38/v37/v36/v35/v34**,
comportamiento establecido). `state.json` final en ambas pasadas:
`{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`
(idéntico a v84; también en los `userdata-prev`).

### 3.2 Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo): (a) [201,751, 202,751] s, (b) [201,391, 202,391] s.
Ambos por encima de 189 s con más de 12 s de margen.
**Sexagésima primera vez consecutiva** (v25–v85). Ancla proxy (última
línea Chromium − último POST): +199,354 s (a) / +199,396 s (b);
mismo veredicto. Invariante de ventana: cero peticiones tras
el último POST en toda la ventana, Electron vivo en los 14
muestreos de cada pasada. Detalle en `silencio-189-v85.md`.

### 3.3 Gap 1ª → 2ª consulta manifiesto — (a) POR DEBAJO de 17,5 s por segunda vez; clasificación v19 REABIERTA y re-examinada

Gap (a) 17,374 s, (b) 18,123 s. La (a) cae POR DEBAJO de 17,5 s
por 0,126 s — **segunda vez en la serie** tras v82b (17,302 s) —
y es el segundo valor más bajo de la serie; el mínimo sigue
17,302 s (v82b). La (b) queda por encima. El trigger de v19 §3.6
(gap < 17,5 s con la 2ª absoluta fuera de su rango absoluto
25,5–26,7 s) se cumple en (a): la 2ª absoluta es +27,172 s,
fuera de 25,5–26,7 por 0,472 s por arriba (aunque DENTRO de la
banda de observación 25,34–30,00 s, decisión v24 — ver §3.4). La
clasificación v19 se REABRE en v85 y se re-examina aquí con el
método de v19 §3.6:

- Modelo del disparador (v4, confirmado): `INe` inferido = 2ª
  consulta − 20,000 s; foco − `INe`: (a) 2,626 s (`INe` 7,172 s;
  foco +9,798 s), (b) 1,877 s (`INe` 8,638 s; foco +10,515 s) —
  la (a) por encima del rango observado en v3/v4 [0,85 s, 1,73 s]
  y de v19b (2,432 s), en la misma dirección que v19b; la (b) por
  encima del rango v3/v4 pero por debajo de v19b. La 1ª consulta
  llega tarde respecto a `INe`; la 2ª no se retrasa.
- **Evidencia de que es timing de foco del cliente bajo Xvfb y no del
  clon:**
  1. La 2ª consulta (a) cae en +27,172 s — dentro de la banda de
     observación (25,34–30,00 s); el temporizador de 20 s no disparó
     tarde. La 1ª consulta (a), +9,798 s, y (b), +10,515 s, están
     AMBAS por encima del máximo anterior de la serie (9,110 s):
     nuevo máximo de 1ª consulta +10,515 s (v85b). El gap se
     estrecha porque la 1ª llegó tarde, no porque la 2ª llegara
     antes ni porque el clon respondiera antes.
  2. **Todos los observables del clon son idénticos**: mismos status,
     mismos cuerpos, mismas filas de BD (2/1/0 en ambas), mismo
     multiset de `electron.log` (diff ordenado 0 líneas (a) vs (b);
     vs v84a/v84b solo las 4 líneas de ruta, §3.7), misma secuencia
     de eventos del proxy (7 en ambas), mismo `state.json` final.
     Latencias de loopback: (a) ui-updates 591,4 ms / access/status
     201,0 ms; (b) ui-updates 230,8 ms / access/status 191,9 ms —
     en rango, sin outlier nuevo (el máximo de la serie sigue
     753,8 ms de v82b).
  3. **Ningún cambio de v84 puede mover ese temporizador**: las
     sesiones corren contra `server.py` v84 byte-idéntico al de v84
     (md5 `2a45a5d1…` verificado al arrancar cada pasada y al final);
     el clon sirve el manifiesto bajo demanda; no hay ningún camino
     por el que adelante o retrase el foco del cliente.
  4. El gap (b), 18,123 s, queda por encima de 17,5 s — la misma
     versión del clon, la misma tarde, en la pasada con clave.
- No se propone parche: no hay ningún comportamiento del clon que
  explique una desviación del temporizador de foco del cliente. Se
  deja constancia como **segunda vez por debajo de 17,5 s (17,374 s,
  v85a)** para las próximas sesiones: si un gap futuro vuelve a caer
  por debajo de 17,5 s, re-examinar con el mismo método. La 1ª consulta
  es jitter puro de arranque (9,798 / 10,515 s — nuevo máximo de la
  serie); la 2ª es la observación.

### 3.4 Segundas consultas absolutas — (a) y (b) EN BANDA

2ª consulta absoluta: (a) +27,172 s — **dentro de la banda** de
observación 25,34–30,00 s (a 1,832 s del borde inferior).
Precedentes (a): v84a +27,775 s (a 2,435 s del borde inferior),
v83a +26,351 s (a 1,011 s del borde inferior),
v82a +25,901 s (a 0,561 s del borde inferior),
v81a +27,051 s (a 1,711 s del borde inferior),
v80a +26,775 s (a 1,435 s del borde inferior),
v79a +27,376 s (a 2,036 s del borde inferior),
v78a +27,606 s (a 2,266 s del borde inferior),
v77a +29,642 s (a 4,302 s del borde inferior),
v76a +26,594 s (a 1,254 s del borde inferior),
v75a +27,331 s (a 1,991 s del borde inferior),
v74a +27,538 s (a 2,198 s del borde inferior),
v73a +26,642 s (a 1,302 s del borde inferior),
v72a +26,611 s (a 1,271 s del borde inferior),
v71a +26,886 s (a 1,546 s del borde inferior),
v70a +28,915 s (a 1,085 s del borde SUPERIOR),
v69a +25,767 s (a 0,427 s del borde inferior),
v68a +27,213 s (a 1,873 s del borde inferior),
v67a +28,323 s (a 1,677 s del borde SUPERIOR —
segunda (a) más cercana al borde superior tras v61a +29,326 s),
v66a +26,592 s (a 1,252 s del borde inferior —
vuelve a banda tras caer por debajo por 0,049 s en v65a),
v65a +25,291 s (POR DEBAJO de la banda por 0,049 s
— 1ª (a) por debajo), v64a +27,295 s (a 1,955 s del borde inferior),
v63a +26,705 s (a 1,365 s del borde inferior),
v62a +27,094 s (a 1,754 s del borde inferior),
v61a +29,326 s (a 0,674 s del borde SUPERIOR — la (a) más cercana
al borde superior de la serie), v60a +27,663 s (a 2,323 s del
borde inferior), v59a +25,998 s (a 0,658 s del borde), v58a
+26,424 s (a 1,084 s del borde), v57a +25,417 s (a 0,077 s del
borde — el valor (a) más ajustado de la serie hasta v75), v56a +26,865 s
(a 1,525 s del borde), v55a +32,644 s (por encima de la banda por
2,644 s — 1ª vez que la (a) salía por arriba));
(b) +28,638 s — **dentro de la banda** (a 3,298 s del borde
inferior — SE MANTIENE EN BANDA tras volver en v79b).
Precedentes (b): v84b +26,559 s (a 1,219 s del borde inferior —
se mantiene en banda tras volver en v79b),
v83b +25,820 s (a 0,480 s del borde inferior —
se mantiene en banda tras volver en v79b),
v82b +25,400 s (a 0,060 s del borde inferior —
se mantiene en banda tras volver en v79b; segundo valor (b) más
ajustado de la serie tras v55b +25,360 s, a 0,020 s del borde),
v81b +26,526 s (a 1,186 s del borde inferior —
se mantiene en banda tras volver en v79b),
v80b +25,770 s (a 0,430 s del borde inferior —
se mantiene en banda tras volver en v79b),
v79b +26,354 s (a 1,014 s del borde inferior —
vuelve a la banda tras caer por debajo por 0,414 s en v78b),
v78b +24,926 s (POR DEBAJO de la banda por 0,414 s —
5ª vez en la serie tras v39b, v52b, v72b y v75b),
v77b +26,143 s (a 0,803 s del borde inferior —
se mantiene en banda tras volver en v76b),
v76b +26,310 s (a 0,970 s del borde inferior —
vuelve a la banda tras caer por debajo por 0,053 s en v75b),
v75b +25,287 s (POR DEBAJO de la banda por 0,053 s —
4ª vez en la serie tras v39b, v52b y v72b),
v74b +26,074 s (a 0,734 s del borde inferior —
se mantiene en banda tras volver en v73b),
v73b +26,051 s (a 0,711 s del borde inferior —
vuelve a la banda tras caer por debajo por 0,232 s en v72b),
v72b +25,108 s (POR DEBAJO de la banda por 0,232 s —
3ª vez en la serie tras v39b y v52b),
v71b +25,813 s (a 0,473 s del borde inferior),
v70b +25,799 s (a 0,459 s del borde inferior),
v69b +25,410 s (a 0,070 s del borde inferior —
tercer valor (b) más ajustado de la serie tras v55b +25,360 s
y v82b +25,400 s — corrección v83: en v82 decía "segundo"),
v68b +26,318 s (a 0,978 s del borde inferior),
v67b +25,895 s (a 0,555 s del borde inferior),
v66b +25,659 s (a 0,319 s del borde inferior),
v65b +27,421 s (a 2,081 s del borde inferior),
v64b +25,968 s (a 0,628 s del borde inferior),
v63b +26,584 s (a 1,244 s del borde inferior),
v62b +26,426 s (a 1,086 s del borde inferior),
v61b +25,800 s (a 0,460 s del borde inferior),
v60b +26,133 s (a 0,793 s del borde inferior),
v59b +26,312 s (a 0,972 s del borde inferior),
v58b +25,646 s (a 0,306 s del borde inferior),
v57b +25,896 s (a 0,556 s del borde inferior),
v56b +26,266 s (a 0,926 s del borde inferior),
v55b +25,360 s (a 0,020 s del borde — el valor más
ajustado de la serie), v54b +25,908 s (a 0,568 s del borde), v53b
+25,740 s (a 0,400 s del borde),
v52b +24,903 s (por debajo de la banda por 0,437 s — 2ª vez);
v51b +26,037 s (a 0,697 s del borde), v50b +27,543 s (a 2,203 s),
v49b +25,469 s (a 0,129 s), v48b +25,390 s (a 0,050 s),
v47b +25,499 s (a 0,159 s), v46b +26,037 s (a 0,697 s),
v45b +25,795 s (a 0,455 s), v44b +27,278 s, v43b +25,562 s
(a 0,222 s del borde), v42b +27,020 s, v41b +26,766 s,
v40b +26,179 s, v39b +25,184 s (por debajo de la banda — 1ª vez).
El gap (18,123 s en (b); 17,374 s en (a)) — (a) POR DEBAJO de
17,5 s por segunda vez en la serie, ver §3.3 (clasificación v19
reabierta y re-examinada); el gap sigue siendo el único
criterio (decisión v24). Se sigue vigilando en v85.

### 3.5 `ui-updates` 200 con body real — SÍ (a y b)

`POST /v1/desktop/ui-updates` → 200 en ambas pasadas con
`app_version` 3.5.4, `channel: "prod"`, `reason: 'main_mismatch'`,
364 ficheros, 52.408.703 bytes; `install_id`/`device_id`
`f51f922c…` en ambas (15ª pasada en (a), 16ª en (b), §3.12). `access/status` → 200, 48 B exactos
(`{"ok":true,"unlocked":true,"gate_enabled":false}`).

### 3.6 Latencias — sin outlier con efecto

Medidas por el proxy (`proxy.ndjson`, `dur_ms` de la respuesta):
(a): ui-updates 591,4 ms, access/status 201,0 ms.
(b): ui-updates 230,8 ms, access/status 191,9 ms.
En línea con la serie (máximo ui-updates 753,8 ms de v82b).
Sin outlier con efecto en el veredicto.

### 3.7 `electron.log` — 94 líneas, multiset idéntico (ordenado)

`electron.log` 94 líneas (92 no vacías) en ambas pasadas;
`[ota] UI update doesn't fit this app { id:
'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }`;
26 líneas ERROR, 0 sentry, `music warmup skipped` 1, en ambas.
Multiset Electron (a) vs (b): **0 líneas de diferencia**
(`normaliza-electron.py` + `LC_ALL=C sort`). Vs v84a: idéntico
salvo 4 líneas de ruta; vs v84b: idéntico salvo 4 líneas de ruta
(sesion-v84→sesion-v85).
Eventos proxy idénticos (7 en ambas, normalizados sin
timestamps/duraciones). Nota: sin ordenar, el diff de los ficheros normalizados muestra
reordenación de líneas (orden asíncrono de Chromium entre
ejecuciones); la comparación canónica es la ordenada, como en v84.

### 3.8 Log del clon — 1 línea por petición real

(a) 19 líneas, (b) 28 líneas (2 [key] + 1 arranque + 1 sonda manual
`GET /health` + 13 sondas + 5 sesión + 6 sondas AutoBlur post-sesión).
La (a) tiene **19 líneas, igual que v84a** (una sola sonda manual
`GET /health` previa, 17:36:12.974). La (b) tiene 28, igual que
v84b (28) con la sonda manual `GET /health` previa (17:40:46.918,
mía, antes de las sondas — ver §3.13), y con las 6 sondas AutoBlur
post-sesión. Las líneas extra son esas sondas, no tráfico del
cliente. Sin efecto en el veredicto.
`server.py` md5 intacto al final.

### 3.9 AutoBlur en frío — 0 intentos; sondas post-sesión 6/6

Cero `auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas).
Sondas post-sesión (b) 6/6 con los shas de v20–v84: B265
`49f86dea`, B266 `99284e92`, B267 `939e19a6`, B268 `49cc7f60`,
B269 `00c4992f`, C07 `5f82b1bb` (todos 404 NestJS).

### 3.10 BD del clon — sin filas nuevas; `eventos_telemetria` 0 (cambio deliberado v43)

`sesion_acceso` 2 filas en ambas, `evento_telemetria` 1,
`eventos_telemetria` **0** en cada DB. Fila 1: `device_id`
`07d4b22b…` (sonda CHUNKED); fila 2: `device_id` `f51f922c…`
(sesión, 15ª/16ª pasada con el mismo valor, §3.12). Sin 3ª fila en
la (b): las sondas (b) se ejecutaron una sola vez en v85 (lección v66 aplicada, ver §3.13). Sin filas nuevas tras la ventana.
**Igual que v84**: es el cambio deliberado de v43 (G-12) — el clon
v84 rechaza los envelopes sin DSN con 401 Sentry exacto y NO los
almacena. 0 filas es el comportamiento correcto, no una regresión.

### 3.11 Comparación con v84

Mismo patrón al completo: manifiesto ×2, ui-updates 200,
access/status 200/48 B, silencio ≥189 s, Electron 94 líneas,
proxy 7 eventos, multiset idéntico salvo rutas. **Únicas
diferencias: los gaps** (17,374/18,123 s vs 18,770/18,422 s en
v84 — (a) POR DEBAJO de 17,5 s por segunda vez en la serie,
clasificación v19 reabierta y re-examinada, ver §3.3), la 2ª absoluta
(27,172/28,638 s vs 27,775/26,559 s — la (a) a 1,832 s del
borde inferior tras los 2,435 s de v84a; la (b) SE MANTIENE EN
BANDA a 3,298 s tras los 1,219 s de v84b), el silencio
([201,751, 202,751]/[201,391, 202,391] s vs [203,289, 204,289]/
[203,944, 204,944] s), las latencias (en rango en v85, sin
outlier nuevo, §3.6) y el `device_id` (**SE MANTIENE** en
`f51f922c…` 15ª/16ª pasada, §3.12).
Sin regresión de comportamiento.

### 3.12 `device_id` / `install_id` SE MANTIENE en v85 — 15ª/16ª pasada con `f51f922c…`

El `device_id` / `install_id` **SE MANTIENE en v85 en
`f51f922c983a8d0dd08333cde6802dcd`** — 15ª pasada en (a), 16ª en (b)
(13ª/14ª pasada en v84a/v84b; antes `e4c16dfdd9af4ba6d296e2f1a4e7c672`
en v70–v77, 16 pasadas; antes `5154008ed663fa6fa7867e6e273e9687` en
v65b–v69b, 9 pasadas; antes `b95bed3a314ff6ce6688a5f6d1dac4d2` en
v61–v65a, 9 pasadas; antes `5ed50dbd…` en v55–v60, 12 pasadas;
antes `987207e7f69fd061bd1a01e929f990ea` en v39–v54, 32 pasadas).
Sin reinicio nuevo en v85: la VM no se reinició desde las
~14:12:58 UTC (`/etc/machine-id` con mtime 14:13:14, mismo valor
`b31d1327d69448aab6fec32179c7757d`; `uptime` 211 min a las
17:44:56 UTC) y el `userdata-prev` de la pasada (b) ya
contiene `f51f922c…`, coherente con la re-derivación en cada
arranque desde la identidad de la máquina (causa verificada en
v55, v61, v65, v70 y v78).
**Pendiente:** la función exacta de derivación (sha256/md5/sha1 del
machine-id en texto o bytes crudos y uuid5 con los 4 namespaces
estándar NO reproducen el valor — verificado en v61 con el par
anterior y en v70 con el par nuevo; el `main.js` 3.5.4 no contiene
la generación — probablemente vive en el renderer). G-13: causa
identificada y verificada (quinta vez); derivación exacta
pendiente; estabilidad en curso (15ª/16ª pasada), no cierre. Se
vigila en v86 (¿se mantiene `f51f922c…` 17ª/18ª pasada?).

### 3.13 Sin incidencia de harness en v85

Sin incidencia en v85: las sondas (b) se ejecutaron **una sola
vez**, con `python3 probes-v85b.py` sin redirigir (lección v66
aplicada — el script escribe él mismo `logs/probes-v85b.txt`
vía `OUT`; redirigir duplicaría la cabecera, como en v66).
13/13, shas idénticos a v84b; diff normalizado 0 salvo las
etiquetas v84b→v85b (los contadores RL coinciden — `remaining`
599, `reset` 60, bucket fresco por ejecución única, como en v84).
El log del clon (b) suma 28 líneas (2 [key] + 1 arranque + 1 sonda manual
`GET /health` previa (17:40:46.918, mía, antes de las sondas) + 13 sondas +
5 sesión + 6 AutoBlur post-sesión) y la DB `clon-sesion-v85b.db` tiene
2 filas `sesion_acceso` (1 CHUNKED `07d4b22b…` de las sondas + 1 de
la sesión). Sin reinicio de la VM en v85 (ver §3.12); sin
incidencia de harness durante las sesiones.

## 4. Integridad

- `sesion-v84/` intacto (md5 asar y binario re-verificados
  idénticos a los de v85).
- Clones parados por PID exacto (33866, 34563); puertos
  18084/18087 libres al final.
- `app-update.yml` restaurado a `http://127.0.0.1:18087/updater`
  (`diff` limpio contra `app-update.yml.v85-backup`); copia de la
  versión `/prod` usada guardada en `app-update.yml.v85-prod-used`.

## 5. Artefactos (`~/workspace/dexter-clon/cliente-local/sesion-v85/`)

- `informe-sesion-v85.md` (este informe), `logs/V85-passthrough/`,
  `logs/V85b-passthrough/`, `logs/probes-v85.txt`,
  `logs/probes-v85b.txt`, `logs/probes-autoblur-v85b.txt`,
  `clon-sesion-v85.log`, `logs/clon-sesion-v85b.log`,
  `clon-sesion-v85.db`, `clon-sesion-v85b.db`,
  `logs/norm-v85a.txt`, `logs/norm-v85b.txt`.
- Scripts: `run-sesion-v85.sh`, `run-sesion-v85b.sh`,
  `start-clon-v85.sh`, `start-clon-v85b.sh`, `arranca-clon-v85b.py`,
  `probes-v85.sh`, `probes-v85b.py`, `probes-autoblur-v85b.py`,
  `analiza-sesion.py`, `normaliza-electron.py`.
