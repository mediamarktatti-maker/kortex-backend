# Sesión v3 — ADENDA (trabajador 1, instancia de reposición)

Fecha: 2026-12-06, 09:59–10:14 UTC (10:59–11:14 CET).
Alcance: esta adenda **no sustituye** `informe-sesion-v3.md` (escrito por
la otra instancia del trabajador 1 a las 10:00 UTC, que cubre P1, P2,
P2b, R1–R4). Añade lo que esa instancia no llegó a cubrir y lo que se
verificó después de las 09:59: **P1-repeat** (cierre del P1
interrumpido), **R3b** (repetición de R3), **R3c** (desambiguación del
reintento a 1 ms), **R5-outer** (ciclo externo completo) y las **sondas
OTA en vivo** contra el clon. Donde un dato coincide con el informe
principal, se cita como confirmación; donde difiere, se marca.

## 0. Nota de coordinación (leer primero): dos instancias del trabajador 1

La tarea de reposición se creó a las 09:40:17 UTC porque se creía que
la instancia anterior había muerto en el reinicio del runtime. **No
había muerto**: esa instancia siguió viva y ejecutó R1 (09:45:15),
R2, R3, R4 (hasta 09:55:02) y escribió `informe-sesion-v3.md` a las
10:00. Yo (instancia de reposición) la detecté a las 09:46:40 UTC por
`ps` (sesión R1 en curso, pid 3714) y **no lancé ninguna sesión en
paralelo**: todas mis sesiones se lanzaron solo tras verificar con
`ps` que no había ninguna sesión activa (P1-repeat 09:59:25, R3b
10:03:45, R3c 10:07:38, R5 10:11:07). No hubo colisiones de puertos,
Xvfb, userData ni BD. Atribución de sesiones:

| Sesión | Quién la ejecutó |
|---|---|
| P1, P2, P2b, R1, R2, R3, R4 | instancia original (informe principal) |
| P1-repeat, R3b-fail3-repeat, R3c-close2, R5-outer | esta instancia (esta adenda) |
| Sondas OTA 09:58:12 UTC | esta instancia (sin sesión activa) |

El clon en 18083 lo arrancó la instancia original a las 09:40:51
(pid 2528); lo paró ella misma antes de las 09:57:49 (o murió con su
limpieza). Yo lo rearranqué a las 09:58:05 para las sondas (pid 5944,
parado tras sondar) y a las 09:59:22 para mis sesiones (pid 6102;
ver §7 limpieza).

## 1. P1-repeat — passthrough vs clon, 180 s COMPLETOS (cierra §5 P1 del informe principal)

- 09:59:25–10:02:45 UTC, Electron vivo en los 12 muestreos, fin limpio
  (`SESION P1-repeat TERMINADA`, puertos libres).
- Proxy (5 eventos): 1 OPTIONS + 1 POST `access/status` a las
  09:59:33.856 → **200 en 210,5 ms** → unlocked → **silencio total
  los 175 s restantes**.
- Clon: manifiesto OTA ×2 — 09:59:33.139 y 09:59:51.978 (separación
  18,84 s) — ambos `GET /updater/renderer/manifest.json` → 404
  (ver §5 sondas). Sin línea `[ota]` en Electron (112 líneas, solo
  `[updater] checking (startup)`), sin `UI_UPDATE`, estado final
  `renderer-ota/state.json = {"bad":[]}`, 0 `ui-updates`.
- Fila DB `sesion_acceso` nº 11 (09:59:33.867Z, `device_id 07d4b22b…`,
  mismo id que P2b–R5).
- **P1 queda cerrado**: el silencio ≥180 s y el salto de manifiesto
  quedan confirmados a ventana completa, no solo ≥126 s.

## 2. R3b-fail3-repeat — repetición exacta de R3 (120 s)

- 10:03:45–10:06:04 UTC, fin limpio. Escenario idéntico a R3
  (500, 500, close).
- Proxy (13 eventos), tiempos `t_mono`:

| Intento | Hora (UTC) | Gap | Resultado |
|---|---|---|---|
| POST #1 | 10:03:53.653 | — | 500 inyectado |
| POST #2 | 10:03:55.666 | **2,013 s** | 500 inyectado |
| OPTIONS | 10:03:59.674 | — | 204 (preflight caducado) |
| POST #3 | 10:03:59.678 | **4,012 s** | conexión cerrada |
| POST #4 | 10:03:59.679 | **0,001 s** | 200 en 154,4 ms → unlocked |

- **La anomalía de R3 se reproduce al milisegundo**: mismo gap
  2,01 / 4,01 / 0,001 s, mismo nº de POSTs (4), misma ausencia de 5º
  POST en 120 s, 2 errores CORS en Electron (uno por cada 500
  inyectado), 0 líneas `[ota]`. Fila DB nº 12 (solo #4 llegó al clon).
- El manifiesto se pidió ×2 (10:03:52.568, 10:04:11.500; 18,93 s).

## 3. R3c-close2 — desambiguación del reintento a 1 ms (120 s)

Escenario nuevo `escenarios/r3c-close2.json`: 500, 500, close, close
(luego forward). Pregunta: tras un cierre, ¿el reintento inmediato se
repite (bucle que salta el backoff tras cada cierre) o es un evento
único?

- 10:07:38–10:09:58 UTC, fin limpio. Proxy (17 eventos):

| Intento | Hora (UTC) | Gap | Resultado |
|---|---|---|---|
| POST #1 | 10:07:47.806 | — | 500 |
| POST #2 | 10:07:49.817 | **2,011 s** | 500 |
| POST #3 | 10:07:53.835 | **4,018 s** | conexión cerrada |
| POST #4 | 10:07:53.836 | **0,001 s** | conexión cerrada |
| POST #5 | 10:07:59.846 | **6,010 s** | 200 en 224,5 ms → unlocked |

- **Resultado**: el reintento inmediato ocurre UNA sola vez. Tras el
  segundo cierre (#4), el cliente espera los **6,010 s exactos de
  `f7e(3)`** antes de #5. El bucle JS queda intacto: gaps 2,011 /
  4,018 / 6,010 s = `m7e` al milisegundo.
- Interpretación (la misma del informe principal, §4 R3, ahora con
  evidencia de 3 reproducciones): el POST a 1 ms es el **reintento
  automático de Chromium a nivel de transporte** cuando el servidor
  cierra la conexión sin responder (una sola vez por petición; el
  `fetch` de #3 se reintentó en una conexión nueva). El bucle JS solo
  ve el resultado del `NS()` (el del reintento) y su cadencia no se
  altera. Consecuencia de método: **el conteo del proxy (5 POSTs) ≠
  intentos JS (4 llamadas `NS()` en R3c; 3 en R3/R3b)**; la BD solo
  registra los 200 reenviados (1 fila por sesión: nº 13 en R3c).
- Manifiesto ×2 (10:07:46.670, 10:08:05.398; 18,73 s). 2 errores CORS.
  Sin `[ota]`, estado final `{"bad":[]}`.

## 4. R5-outer — ciclo externo completo BY=[5, 10, 20, 30] s (150 s)

Escenario nuevo `escenarios/r5-outer.json`: **500 ×9** (luego
forward). Cierra el ítem "ciclo externo más allá de 10 s" del §5 del
informe principal.

- 10:11:07–10:13:56 UTC, fin limpio. Proxy (41 eventos):

| Intento | Hora (UTC) | Gap | Resultado |
|---|---|---|---|
| POST #1 | 10:11:15.177 | — | 500 |
| POST #2 | 10:11:17.202 | **2,025 s** | 500 |
| POST #3 | 10:11:21.212 | **4,010 s** | 500 |
| POST #4 | 10:11:27.220 | **6,008 s** | 500 → bucle interno agotado → `"unreachable"` |
| GET /health | 10:11:27.239 | +19 ms | diagnóstico `net:diagnose` (vía proxy) |
| POST #5 | 10:11:32.240 | **5,020 s** | 500 (ciclo externo `BY[0]`) |
| POST #6 | 10:11:42.251 | **10,011 s** | 500 (`BY[1]`) |
| POST #7 | 10:12:02.261 | **20,010 s** | 500 (`BY[2]`) |
| POST #8 | 10:12:32.271 | **30,010 s** | 500 (`BY[3]`) |
| POST #9 | 10:13:02.307 | **30,036 s** | 500 (`BY[3]` repetido) |
| POST #10 | 10:13:32.359 | **30,052 s** | 200 en 125,1 ms → unlocked (`BY[3]` repetido) |

- **Ciclo externo VERIFICADO por completo**: `BY=[5 s, 10 s, 20 s,
  30 s]` con tope de 30 s y **repetición indefinida a 30 s** (tres
  gaps consecutivos de ~30 s). 9 errores CORS en Electron (uno por
  cada 500 inyectado). Sin `[ota]`; estado final `{"bad":[]}`.
  Fila DB nº 14 (solo #10 llegó al clon).
- Cada POST a partir de #3 llevó su propio preflight OPTIONS (gaps
  >5 s superan la caché de preflight de Chromium); solo #2 reutilizó
  el de #1 (gap 2 s). El manifiesto se pidió ×2 (10:11:14.074,
  10:11:33.113; 19,04 s).

## 5. Sondas OTA en vivo contra el clon (09:58:12 UTC, sin sesión activa)

`logs/sondas-ota-clon.txt`. Clon v2 (md5 server.py
`9c7abb7145e5c26dd866fc8383f6b399`, sin tocar), puerto 18083:

| GET | Status | Bytes | Cuerpo (resumen) |
|---|---|---|---|
| `/updater/renderer/manifest.json` | **404** | 132 | `{"ok":false,"error":"ruta_no_encontrada",...}` |
| `/updater/latest.yml` | 200 | 292 | yaml reconstruido, version 3.3.7 |
| `/updater/ota-manifest.json` | 200 | 61.538 | payload manifiesto (schema 1, app 3.3.7, 364 ficheros) |
| `/updater/renderer/files/<main_hash a3fe…>` | **404** | 132 | `ruta_no_encontrada` |
| `/updater/files/<main_hash a3fe…>` | 404 | 97 | `recurso_no_encontrado` (el main_hash no es un fichero del manifiesto) |
| `/updater/ota-files.json` | 404 | 98 | `recurso_no_encontrado` |

Confirma en vivo lo que el informe principal dedujo por código y por
logs: **la ruta que pide el cliente no existe en el clon**. El
manifiesto existe, pero en otra ruta (`/updater/ota-manifest.json`) y
con otros bytes (payload 61.538 B, no el sobre firmado de 65.621 B).

## 6. Totales actualizados (11 runs v3: 9 completos + P1/P2 parciales)

- POST `/v1/access/status` en proxies: **37** (P1 1, P2 1, P2b 1, R1 2,
  R2 2, R3 4, R4 6, P1-repeat 1, R3b 4, R3c 5, R5 10). Llamadas JS
  `NS()` reales: **34** (R3/R3b cuentan 3, no 4; R3c cuenta 4, no 5 —
  el resto del POST extra es el reintento de transporte).
- Filas `sesion_acceso` en `clon-sesion-v3.db`: **14** (2 de
  validación + 12 del cliente). `evento_telemetria`: **2** (solo
  P2/P2b; en las 7 sesiones contra el clon el outbox estuvo vacío).
- Manifiesto OTA ×2 por arranque verificado en **9 sesiones**
  (P1, P2, P2b, R1, R3, P1-repeat, R3b, R3c, R5); separaciones
  18,27–19,15 s. En R2/R4 el conteo no se contrastó en el log del
  clon (log truncado, ver §7).
- `device_id`: `07d4b22b…` estable en P2b→R5 (7 sesiones); `39301e84…`
  en P1/P2 (coincide con la atribución del informe principal:
  cambió con el reinicio del runtime).

## 7. Incidentes de esta instancia

1. **Truncado del log compartido del clon por mi reinicio.**
   `start-clon.sh` usa `tee` (no `tee -a`): al rearrancar el clon a
   las 09:58:05 para las sondas, el fichero
   `logs/clon-sesion-v3.log` perdió su historial 09:40:52–09:53:17
   (ventanas R1–R4). El contenido por sesión **no** se perdió: los
   `proxy.ndjson`/`shim.ndjson`/`electron.log` de cada sesión están
   intactos, y yo había leído y citado las líneas del log del clon de
   R1/R3/R4 antes del truncado (constan en mi informe al
   coordinador). Respaldo del log con las sondas en
   `logs/clon-sesion-v3-sondas.log`. Recomendación: `start-clon.sh`
   debería usar `tee -a` o rotar el log por instancia.
2. **GET /health 10:00:01.244 directo al clon, sin atribuir.**
   Aparece en el log del clon durante P1-repeat; no pasó por el proxy
   (no está en `proxy.ndjson`) y no corresponde al diagnóstico de
   `net:diagnose` (el gate no llegó a `"unreachable"`). No se repitió
   en R3b, R3c ni R5. Hipótesis más probable: comprobación manual de
   la otra instancia (su informe es de las 10:00). Sin impacto en
   ningún veredicto; queda como no atribuido.
3. **Nota de método (CORS en respuestas inyectadas).** El proxy
   responde los 500 inyectados **sin** cabeceras CORS, así que el
   navegador los bloquea y el cliente los ve como errores de red
   (`why:"network"`), no como `http_500`. La cadencia de reintentos
   no se ve afectada (cualquier `"error"` reintenta igual), pero el
   `why` observado difiere del de un 500 real (que llevaría cabeceras
   CORS y se vería como `http_500`). Propuesta: que `proxy.py` añada
   `Access-Control-Allow-Origin: *` (y `Access-Control-Allow-Headers`)
   a las respuestas inyectadas; no afecta a las ya observadas.
4. **Línea `GET /health` 10:11:07.218** en el log del clon: es mi
   curl de readiness antes de lanzar R5 (no tráfico del cliente).

## 8. Qué queda NO VERIFICADO (actualizado)

- Manifiesto OTA que ENCAJE (`main_hash` igual + `created_at` mayor)
  y descarga `SNe` de 364 ficheros: imposible sin la clave privada
  Ed25519 (sin cambios).
- `electron-updater` en Linux: sin discrepancia (no se consulta el
  `latest.yml` ni en real ni en clon; ver informe principal §2).
- Login Clerk, voz realtime/STT/TTS: sin cambios respecto a v2.
- Disparador exacto del 2º manifiesto (~19 s): sigue sin
  identificarse en código (observado en 9 sesiones).
- **Cerrados por esta adenda**: P1 a 180 s; ciclo externo BY
  completo (5/10/20/30 s + repetición a 30 s); reproducción ×2 y
  desambiguación del reintento de transporte tras cierre; 404 del
  manifiesto verificado en vivo.

## 9. Propuestas para el clon (sin cambios aplicados)

Se mantienen P-A…P-E del informe principal (no se repiten). Añado:

- **P-F — `proxy.py`: cabeceras CORS en respuestas inyectadas.**
  Añadir `Access-Control-Allow-Origin: *` a las respuestas de la
  acción `status` (y al 502 de `upstream_error`) para que el cliente
  vea un `http_500` real en vez de un error de red por CORS. Solo
  afecta a la fidelidad del `why`; la cadencia ya es correcta.
- **P-G — `start-clon.sh`: no truncar el log.** Usar `tee -a` o un
  fichero por instancia (`clon-sesion-v3-<ts>.log`) para no perder el
  historial al rearrancar el clon entre sesiones.

## 10. Artefactos nuevos de esta instancia

- `logs/P1-repeat/` — run completo 180 s (electron.log 112 líneas,
  proxy.ndjson 5 eventos, run.log, xvfb.log, userdata-prev/).
- `logs/R3b-fail3-repeat/` — 120 s (electron.log 114 líneas,
  proxy.ndjson 13 eventos).
- `logs/R3c-close2/` — 120 s (electron.log 114 líneas, proxy.ndjson
  17 eventos).
- `logs/R5-outer/` — 150 s (electron.log 126 líneas, proxy.ndjson
  41 eventos).
- `escenarios/r3c-close2.json`, `escenarios/r5-outer.json`.
- `logs/sondas-ota-clon.txt`, `logs/clon-sesion-v3-sondas.log`.
- `informe-sesion-v3-adenda.md` (este archivo).
- `clon-sesion-v3.db`: 14 `sesion_acceso`, 2 `evento_telemetria`
  (estado al final de R5, 10:13:56 UTC).
