# Sesión v38 del clon Dexter — cliente packed 3.5.4 contra el clon v37 (feed `.../prod`, AutoBlur en frío, DUR=195)

Fecha: 2026-12-06. Trabajo en `~/workspace/dexter-clon/cliente-local/sesion-v38/`.
Base: `informe-sesion-v37.md` entero, `informe-v37.md` §1,
`ENTRADA-v38.md` §1 (bloque 1), `criterios-sesion-v24.md`.

## Veredicto

**VERIFICADO — sin regresión de comportamiento en ninguna de las dos
pasadas, sin parche a `server.py` desde este bloque.** El cliente
packed **3.5.4** (el mismo construido en v20: `packed/` copiado de
`sesion-v37` y completado con `rsync -a`, `app.asar` md5
`a33e5397c9acb2d3104e779c8694d2d7`, 56.256.975 B) contra el clon v37
(feed `.../prod`, **195 s**, passthrough) reproduce el patrón
conocido al completo en ambas pasadas:

- **(a) SIN `DEXTER_CLON_API_KEY`** (solo presencia): la clave fallback
  embebida del cliente pasa la puerta — manifiesto OTA ×2 con
  `main_mismatch` byte-idéntico al real, 1 POST
  `/v1/desktop/ui-updates` → 200 con el body real (`app_version`
  **3.5.4**), 1 POST `/v1/access/status` → 200, 48 B exactos,
  silencio en toda la ventana de observación.
- **(b) CON `DEXTER_CLON_API_KEY` = clave real** (solo en memoria/entorno
  del proceso, extraída del `main.js` 3.5.4 con el método de v20–v37,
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
`63cfb238a8d29f490ca858a88c2b3e8c` (igual al inicio, al arrancar cada
pasada y al final).

**AutoBlur en frío: el cliente 3.5.4 NO intenta nada.** Cero
`auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas pasadas),
cero `/v1/auto-blur/*` en los logs del clon de ambas pasadas (ventana de sesión y log completo, salvo mis 6 sondas post-sesión en (b)), cero filas nuevas en BD.
La rama 404 NestJS deliberada del clon **no llega a ejercitarse por el
cliente** — pero se re-verificó por sonda directa (§3.9): B265–B268 →
404 NestJS exacto con la clave 3.5.4, shas idénticos a v20–v37
(`939e19a6`, `49f86dea`, `99284e92`, `49cc7f60`). B269
`POST /v1/billing/blur-hours` → 404 NestJS 94 B sha `00c4992f`;
C07 `GET /v1/commerce/products` → 404 NestJS 92 B sha `5f82b1bb`.

**Gap: clasificación v19 CONFIRMADA, no se reabre.** Gap (a) 18,741 s,
gap (b) **18,054 s** — ambos > 17,5 s, y el mínimo de la serie sigue
siendo 17,539 s (v24a). La 2ª consulta absoluta cae en +26,994 s
(a) / +25,933 s (b) (ver §3.5: ambas dentro de la banda 25,34–30,00 s).
Criterio aplicado: el gap es el criterio principal y único
(decisión v24, `criterios-sesion-v24.md`).

**Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS con DUR=195 (ver §3.2).**
El método fin.txt − último POST da **(a) [203,922, 204,922] s** y
**(b) [204,310, 205,310] s** — ambos por encima de 189 s con más
de 14 s de margen. Decimocuarta versión consecutiva (v25, v26, v27,
v28, v29, v30, v31, v32, v33, v34, v35, v36, v37, v38) en que el literal
se establece en las dos pasadas. El invariante de ventana (cero
peticiones tras el último POST, Electron vivo en los 14 muestreos) se
mantiene. Novedad de harness: el primer intento de (a) falló por
`cp -a` incompleto de `packed/` (ver §0.2); la pasada válida es el
re-lanzamiento.

**Observación de seguimiento (§3.12): el `device_id` / `install_id`
se MANTIENE en `27af5841…`** en ambas pasadas — 7ª/8ª pasada
consecutiva con el nuevo valor establecido en v35 (primer cambio
desde v30). Causa del cambio de v35 sigue NO VERIFICADA (ver §3.12).

**Sondas previas: (b) 13/13 byte-idénticas** a la verificación
v18–v37 del coordinador (shas incluidos, §1b).
Sondas (a): 12/12 con los valores de v37 (salvo la cabecera de
versión v36→v37).

## 0. Montaje

- **Packed** `sesion-v38/packed/` (318 MB): copia de
  `sesion-v37/packed/` completada con `rsync -a --no-owner
  --no-group` (binario `Dexter` Electron 30.5.1 + asar 3.5.4 md5
  `a33e5397c9acb2d3104e779c8694d2d7`, 56.256.975 B; binario Dexter md5
  `272f33ab818d012fe1ca0bfafb8f1a8a`, igual que en v37).
  `sesion-v37/` NO se tocó (0 ficheros modificados desde el inicio
  de v38; ver §6).
- **Clon v37** en **18087**, `server.py` md5 `63cfb238…` (verificado al
  arrancar cada pasada y al final, **sin editar**), `VERSION
  dexter-clon-backend-v37`, router 305/305. DBs propias por pasada:
  `clon-sesion-v38.db` (a) y `clon-sesion-v38b.db` (b); no se tocó
  ninguna DB anterior. Logs con timestamps de ms.
- **Puertos:** el clon va en **18087** (libre, verificado con `ss`
  antes de arrancar) y el **proxy queda en 18084** porque el asar
  3.5.4 lleva esa base fijada en código; el proxy apunta al clon en
  18087 (`--upstream-port 18087`). Xvfb :99 reutilizado (libre).
  Ningún choque en ninguna pasada.
- **Ventana 195 s (mantenido de v25–v37):** `DUR=195` en ambos
  `run-sesion-v38*.sh`. Con DUR=195 el bucle de muestreo llega a t+205
  (14 muestreos); fin − proxy_start medido [212,753, 213,753] s (a) /
  [212,791, 213,791] s (b).
- **Clon arrancado en primer plano de `muse.exec`** (sesiones
  `proc_a16476a872f2` y `proc_f84069b8b0ac`), sin `nohup … &`;
  parado al final **por PID exacto** (18280 (a), 19382 (b)) — sin
  `pkill -f` en ningún script de v38. El PID real del python se
  verificó con `ss -ltnp` (18280 / 19382, proceso `python3`
  directo, sin subshell).
- **Proxy** `sesion-v3/proxy.py` en 18084, escenario `passthrough.json`
  (`{"access": []}`), sin shim. Xvfb :99. userData fresco
  (`~/.config/Dexter` borrado antes de cada run; copia previa en
  `logs/V38-passthrough/userdata-prev/` y `logs/V38b-passthrough/userdata-prev/`).
- **`run-sesion-v38.sh` / `run-sesion-v38b.sh` hacen `cd` a `sesion-v38`**
  antes de lanzar Electron (lección v10): `main.js` resolvió
  `.env.local` respecto a `sesion-v38/`. `NOMBRE="V38-passthrough"` /
  `"V38b-passthrough"`, directorios de logs `logs/V38-passthrough/` y
  `logs/V38b-passthrough/`.
- **`app-update.yml`** cambiado a `http://127.0.0.1:18087/prod` para las
  dos sesiones y **restaurado después** (`diff` contra
  `app-update.yml.v38-backup`, que fija `http://127.0.0.1:18087/updater`,
  limpio, ver §6). **Lección v31–v37 APLICADA: el cambio a `.../prod` se
  hizo ANTES de arrancar la primera pasada** (al copiar `packed/` de
  `sesion-v37`); el primer `ui-updates` de la pasada (a) llevó
  `channel: "prod"` y la línea `[ota]` fue `reason: 'main_mismatch'`
  desde el primer intento — sin repetición necesaria en v38.
- **Pasada (b), lanzador**: `arranca-clon-v38b.py` extrae la clave real
  del `main.js` **3.5.4** con el método de v20–v37 (ver §0.1),
  sha256[:8] `933ad702` (verificado en el log de arranque).

### 0.1 La clave real (solo en memoria)

`arranca-clon-v38b.py` extrae la clave fallback del `main.js` 3.5.4
con el método de v20: busca `-----BEGIN PUBLIC KEY-----`, toma el
segmento de 2.000 caracteres y casa `Y1 = "<clave>"`. El log de
arranque registra solo `sha256[:8]=933ad702 == 933ad702 esperado:
True` y `longitud=14`; **el valor NUNCA se imprime ni se escribe en
ningún fichero** (misma regla que en v20–v37; es la clave compartida
embebida en el cliente, no una credencial de javier).

### 0.2 Incidencia: `cp -a` incompleto de `packed/` (lección v38)

El primer `cp -a sesion-v37 sesion-v38` copió solo
`packed/resources/` (56 MB de 318 MB) y se detuvo sin error visible
— faltaban el binario `Dexter`, las librerías y el resto de
`packed/` (también faltó `packed/resources/app-update.yml`). El
primer intento de la pasada (a) falló: Electron murió antes de 10 s
(`packed/Dexter: No such file or directory`, 1 línea en
electron.log, 1 evento en proxy). Los logs del intento fallido se
preservan en `logs/V38-passthrough-FALLIDO-cp-incompleto/`. Se
completó `packed/` con `rsync -a --no-owner --no-group` (diff de
`find` idéntico a v37, 318 MB) y se re-lanzó la pasada (a) limpia
(21:53:06–21:56:39 UTC). Además, la primera copia de los scripts
destruyó `analiza-sesion.py` y `normaliza-electron.py` por una
redirección `sed ... > mismo-fichero`; se restauraron desde
`sesion-v37` con `sed` a fichero temporal. **Lección v38 (harness):
tras copiar `packed/`, verificar la lista de ficheros con `diff`
de `find` (o usar `rsync -a`) antes de lanzar la sesión; y nunca
`sed -i` ni `sed > mismo-fichero` sobre los scripts de sesión.**

## 1. Sondas previas a las sesiones

### 1a. Sondas (a) — 12/12 idénticas a v37 (salvo versión)

`probes-v38.sh` contra el clon v37 (puerto 18087, PID 18280),
salida en `logs/probes-v38.txt`. Diff contra `logs/probes-v37.txt`
(ignorando timestamps e ids de petición): **idéntico salvo las 12
líneas `X-Dexter-Clon: dexter-clon-backend-v36` → `v37`**. Manifiesto
65.621 B md5 `236079a2…`, `latest.yml` 357 B md5 `be883356…`.

### 1b. Sondas (b) — 13/13 byte-idénticas a v37b

`probes-v38b.py` contra el clon v37 CON clave (PID 19382), salida
en `logs/probes-v38b.txt`. Diff contra `logs/probes-v37b.txt`:
**idéntico** (verificado por el coordinador: "SONDAS-B IDENTICAS a
v37b"). Clave sha `933ad702` ✓. Valores: 0a/0b 401 38 B
`MISSING_API_KEY` (sha `d0161c4b`); 0c 401 38 B `INVALID_API_KEY`
(sha `cdf0999b`); 0d 404 72 B NestJS (sha `91d4e3c2`); 0e B01 sin
auth 200 24 B (sha `eb034864`); manifiesto 65.621 B sha `8015aa08`;
access/status cuerpo inválido 400 31 B `bad_body`; latest.yml 357 B
sha `dcee3111`; ui-updates `{}` 400 1.167 B; OPTIONS 400 25 B
`Invalid Preflight Request`; screen-watchtest 404 92 B NestJS;
Sentry envelope 200 2 B `{}`; access/status válido CHUNKED 200 48 B
sha `a57ba66f`.

## 2. Sesiones — cronología (195 s cada una, feed `.../prod`)

Electron vivo en los 14 muestreos de cada pasada; fin limpio (exit 0).
Proxy: 7 eventos en ambas. Clon: 5 líneas en la ventana de cada sesión.

### Pasada (a) — 21:53:06–21:56:39 UTC

| Evento | Hora UTC (ms) | Desde proxy_start | Observación |
|---|---|---|---|
| proxy_start (`t_mono` 0) | 21:53:06.247 | 0,000 s | — |
| Electron spawn (pid 18675) | ~21:53:10 | ~+3,5 s | precisión de segundo en `run.log` |
| **1ª consulta manifiesto** | **21:53:14.500** | +8,253 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B (log del clon) |
| `POST ui-updates` → 200 | 21:53:14.534 (clon) | +8,287 s | clon 21:53:14.534; dur 154,0 ms (ver §3.6) |
| `POST access/status` → 200 | 21:53:15.078 (clon) | +8,831 s | dur 167,7 ms; OPTIONS 204 previo (2,5 ms) |
| **2ª consulta manifiesto** | **21:53:33.241** | +26,994 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B (log del clon) |
| **Gap 1ª → 2ª** | | | **18,741 s** |
| Fin de sesión | 21:56:39 | +212,753 s | silencio desde 21:53:15.078 (**[203,922, 204,922] s** desde el último POST por fin.txt, §3.2; [185,759, 186,759] s desde la última petición) |

### Pasada (b) — 21:57:44–22:01:17 UTC

| Evento | Hora UTC (ms) | Desde proxy_start | Observación |
|---|---|---|---|
| proxy_start (`t_mono` 0) | 21:57:44.209 | 0,000 s | — |
| Electron spawn (pid 19523) | ~21:57:48 | ~+3,5 s | precisión de segundo en `run.log` |
| **1ª consulta manifiesto** | **21:57:52.088** | +7,879 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B (log del clon) |
| `POST ui-updates` → 200 | 21:57:52.128 (clon) | +7,919 s | clon 21:57:52.128; dur 551,8 ms |
| `POST access/status` → 200 | 21:57:52.690 (clon) | +8,481 s | dur 105,7 ms; OPTIONS 204 previo (1,8 ms) |
| **2ª consulta manifiesto** | **21:58:10.142** | +25,933 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B (log del clon) |
| **Gap 1ª → 2ª** | | | **18,054 s** |
| Fin de sesión | 22:01:17 | +212,791 s | silencio desde 21:57:52.690 (**[204,310, 205,310] s** desde el último POST por fin.txt, §3.2; [186,858, 187,858] s desde la última petición) |

### Serie completa (55 sesiones con patrón ×2)

| Sesión | Gap 1ª → 2ª |
|---|---|
| Run real (captura total) | 19,5 s |
| P1 / R1 / R3 (v3, feed `.../updater`) | 19,15 s / 18,27 s |
| P2 / P2b (shim, feed `.../prod`) | 18,76 s / 18,79 s |
| P1-repeat / R3b / R3c / R5 (v3) | 18,84 s / 18,93 s / 18,73 s / 19,04 s |
| V4-trigger (v3, feed `.../prod`) | 19,147 s |
| V10-passthrough (v8, feed `.../prod`) | 18,603 s |
| V12-passthrough (v11, feed `.../prod`) | 18,470 s |
| V15-passthrough (v14, feed `.../prod`) | 18,780 s |
| V18-passthrough (v17, sin variable) (a) | 18,381 s |
| V18b-passthrough (v17, CON clave) (b) | 18,202 s |
| V19-passthrough (v18, sin variable) (a) | 18,423 s |
| V19b-passthrough (v18, CON clave) (b) | 17,568 s |
| V20-passthrough (v19, 3.5.4, sin variable) (a) | 18,887 s |
| V20b-passthrough (v19, 3.5.4, CON clave) (b) | 18,943 s |
| V21-passthrough (v20, 3.5.4, sin variable) (a) | 18,642 s |
| V21b-passthrough (v20, 3.5.4, CON clave) (b) | 17,852 s |
| V22-passthrough (v21, 3.5.4, sin variable) (a) | 18,669 s |
| V22b-passthrough (v21, 3.5.4, CON clave) (b) | 18,730 s |
| V23-passthrough (v22, 3.5.4, sin variable) (a) | 18,560 s |
| V23b-passthrough (v22, 3.5.4, CON clave) (b) | 18,582 s |
| V24-passthrough (v23, 3.5.4, sin variable) (a) | 17,539 s |
| V24b-passthrough (v23, 3.5.4, CON clave) (b) | 18,218 s |
| V25-passthrough (v24, 3.5.4, sin variable) (a) | 18,635 s |
| V25b-passthrough (v24, 3.5.4, CON clave) (b) | 17,850 s |
| V26-passthrough (v25, 3.5.4, sin variable) (a) | 18,617 s |
| V26b-passthrough (v25, 3.5.4, CON clave) (b) | 18,909 s |
| V27-passthrough (v26, 3.5.4, sin variable) (a) | 18,265 s |
| V27b-passthrough (v26, 3.5.4, CON clave) (b) | 18,870 s |
| V28-passthrough (v27, 3.5.4, sin variable) (a) | 18,346 s |
| V28b-passthrough (v27, 3.5.4, CON clave) (b) | 18,460 s |
| V29-passthrough (v28, 3.5.4, sin variable) (a) | 18,893 s |
| V29b-passthrough (v28, 3.5.4, CON clave) (b) | 18,576 s |
| V30-passthrough (v29, 3.5.4, sin variable) (a) | 17,980 s |
| V30b-passthrough (v29, 3.5.4, CON clave) (b) | 18,740 s |
| V31-passthrough (v30, 3.5.4, sin variable) (a) | 18,853 s |
| V31b-passthrough (v30, 3.5.4, CON clave) (b) | 18,786 s |
| V32-passthrough (v31, 3.5.4, sin variable) (a) | 18,665 s |
| V32b-passthrough (v31, 3.5.4, CON clave) (b) | 17,627 s |
| V33-passthrough (v32, 3.5.4, sin variable) (a) | 18,891 s |
| V33b-passthrough (v32, 3.5.4, CON clave) (b) | 18,860 s |
| V34-passthrough (v33, 3.5.4, sin variable) (a) | 18,691 s |
| V34b-passthrough (v33, 3.5.4, CON clave) (b) | 18,716 s |
| V35-passthrough (v34, 3.5.4, sin variable) (a) | 18,738 s |
| V35b-passthrough (v34, 3.5.4, CON clave) (b) | 19,046 s |
| V36-passthrough (v35, 3.5.4, sin variable) (a) | 18,953 s |
| V36b-passthrough (v35, 3.5.4, CON clave) (b) | 18,755 s |
| V37-passthrough (v36, 3.5.4, sin variable) (a) | 18,623 s |
| V37b-passthrough (v36, 3.5.4, CON clave) (b) | 18,334 s |
| **V38-passthrough (v37, 3.5.4, sin variable) (a)** | **18,741 s** |
| **V38b-passthrough (v37, 3.5.4, CON clave) (b)** | **18,054 s** |

## 3. Verificaciones pedidas (una por una, ambas pasadas)

### 3.1 Manifiesto OTA ×2 + `main_mismatch` idéntico al real — SÍ (a y b)

- 2 consultas por pasada, ambas `GET /prod/renderer/manifest.json` →
  200, 65.621 B (md5 `236079a2…` = sobre real; sha `8015aa08…`).
- `electron.log`, única línea `[ota]` en cada pasada:
  `[ota] UI update doesn't fit this app { id: 'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }` —
  **byte a byte idéntico al run contra el backend real** y a
  P2/P2b/V4/V10/V12/V15/V18/V19/V20/V21/V22/V23/V24/V25/V26/V27/V28/V29/V30/V31/V32/V33/V34/V35/V36/V37. La 2ª consulta no
  re-loguea (dedup por `release.id:event`, v4 §2).

### 3.2 Silencio ≥189 s — ESTABLECIDO en ambas (decimocuarta vez)

- (a) fin.txt 21:56:39 − último POST 21:53:15.078 = **[203,922,
  204,922] s**; (b) fin.txt 22:01:17 − último POST 21:57:52.690 =
  **[204,310, 205,310] s**. Método fin.txt − último POST (clon),
  intervalo por la precisión de segundo de fin.txt.
- Cero peticiones tras el último POST en ambas ventanas; Electron
  vivo en los 14 muestreos de cada pasada.

### 3.3 Gap 1ª → 2ª consulta manifiesto — en rango, sin aviso

- (a) 18,741 s; (b) 18,054 s. Criterio v24 (gap principal y único):
  ambos > 17,5 s; mínimo de la serie sigue 17,539 s (v24a). No se
  reabre la clasificación v19.

### 3.4 Segundas consultas absolutas — en banda

- (a) +26,994 s; (b) +25,933 s. Ambas dentro de la banda
  25,34–30,00 s (solo observaciones, decisión v24).

### 3.5 `ui-updates` 200 con body real — SÍ (a y b)

- 1 POST por pasada → 200. Body registrado en BD: `app_version`
  3.5.4, `channel: "prod"`, `events[0].reason: "main_mismatch"`,
  364 ficheros, 52.408.703 B. `install_id`/`device_id` `27af5841…`
  en ambas.

### 3.6 Latencias — sin outlier con efecto

- ui-updates 154,0/551,8 ms, access/status 167,7/105,7 ms, OPTIONS
  2,5/1,8 ms. El máximo de la serie para ui-updates pasa a 551,8 ms
  (b) (antes 222,4 ms de v37a) — solo latencia, sin efecto; el
  máximo de la serie access/status sigue 318,9 ms de v32b; el máximo
  OPTIONS sigue 27,0 ms de v36b.

### 3.7 `access/status` 200, 48 B exactos — SÍ (a y b)

- `{"ok":true,"unlocked":true,"gate_enabled":false}` (48 B, sha
  `a57ba66f` en sondas). 1 POST por pasada + OPTIONS 204 previo.
  0 401s en sesión.

### 3.8 `electron.log` 94 líneas, `proxy.ndjson` 7 eventos — SÍ

- 94 líneas ambas (92 no vacías), 26 ERROR, 0 sentry, `music
  warmup skipped` 1 línea ambas. Multiset (a) vs (b) 0 líneas; vs
  V37/V37b idéntico salvo las 4 líneas de ruta (con `LC_ALL=C
  sort`, lección v37).
- Proxy: 7 eventos en ambas (proxy_start + ui-updates req/resp +
  OPTIONS req/resp + access/status req/resp). Sin ninguna línea de
  manifiesto en `proxy.ndjson` en v38 **y en v37/v36/v35/v34**
  (comportamiento establecido: el manifiesto va fuera del proxy).

### 3.9 AutoBlur en frío — 0 intentos (a y b) + sondas 6/6

- Cero `auto-blur`/`autoblur` en `electron.log` (0 líneas ambas),
  cero `/v1/auto-blur/*` en los logs del clon (ventana y log
  completo, salvo las 6 sondas post-sesión en (b)), cero filas
  nuevas en BD.
- Sondas post-sesión en (b) (`probes-autoblur-v38b.py`): B265–B268
  → 404 NestJS exacto, shas idénticos a v20–v37 (`939e19a6`,
  `49f86dea`, `99284e92`, `49cc7f60`); B269 404 NestJS 94 B sha
  `00c4992f`; C07 404 NestJS 92 B sha `5f82b1bb`.

### 3.10 `state.json` final — SÍ

- Ambas pasadas:
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`.

### 3.11 Sondas previas — 12/12 y 13/13 (§1)

- (a) 12/12 idénticas a v37 (salvo versión); (b) 13/13
  byte-idénticas a v37b.

### 3.12 `device_id` / `install_id` — SE MANTIENE en `27af5841…`

- Fila `sesion_acceso` de la sesión (la otra fila es la de las
  sondas previas, `device_id` `07d4b22b…`): (a) `27af5841…`
  21:53:15.076Z; (b) `27af5841…` 21:57:52.689Z. `ui-updates` registra
  el mismo `install_id` en ambas. **7ª/8ª pasada consecutiva** con
  el valor establecido en v35. Causa del cambio de v35 sigue NO
  VERIFICADA.

## 4. Tiempos de arranque y limpieza

- Clon (a) PID 18280, arranque 21:51:44 (primera línea del log),
  parado tras la sesión por PID exacto; clon (b) PID 19382,
  arranque 21:57:12, parado tras las sondas post-sesión (última
  línea de log 22:02:32) por PID exacto. Puerto 18087 libre al
  final en ambos casos; `ss` verificado.
- Proxy 18084: 0 en escucha tras cada pasada. Xvfb :99 parado tras
  cada pasada. userData fresco antes de cada run; copia previa en
  `logs/*/userdata-prev/`.
- `server.py` md5 intacto antes del parche v38 (`63cfb238…`).

## 5. Parche propuesto desde este bloque

**Ninguno.** Sin regresión, sin comportamiento nuevo observado en
la sesión. (Los parches de v38 vienen de los bloques 2–4:
feed/Clerk, mi-uso y directo — ver `informe-v38.md`.)

## 6. Verificado por el coordinador

- `sesion-v37/` intacta (0 ficheros modificados). `server.py` md5
  intacto antes del parche v38 (`63cfb238…`).
- `app-update.yml` restaurado (diff limpio contra
  `app-update.yml.v38-backup`, que fija `.../updater`).
- Asar md5 `a33e5397…` idéntico a v37; binario Dexter md5
  `272f33ab…` idéntico a v37; `packed/` 318 MB, lista de ficheros
  idéntica a v37 (diff de `find` limpio tras el `rsync`).
- El intento fallido de (a) por `cp -a` incompleto está
  documentado en §0.2 y sus logs preservados en
  `logs/V38-passthrough-FALLIDO-cp-incompleto/` (no se reutiliza
  como pasada válida).
