# Dexter clon backend — v16 (2026-12-06)

**RECONSTRUIDO, no el backend real.** v16 es verificación sin
cambios de código: widgets W03/W04/W07 (segunda ventana), S200
cuarta ventana, 429 segundo intento. Base: v15 (299 endpoints,
97/97).
**Tests: 97/97 PASS, 0 FAIL** (re-ejecución, sin cambios).
`server.py` SIN CAMBIOS desde v14 (md5
**`f73f9fb49934fa6a0d972e8b5a6b2048`**); `VERSION` sigue
`dexter-clon-backend-v14` (precedente v4/v5/v9/v10/v12/v15).

## Bloque 1 — Widgets W03/W04/W07: segunda ventana ESTABLE, sin parche

Informe del trabajador: `widgets-w03-w07-v16.md`. Aclaración
previa: W03/W04/W07 **sí** fueron probados por HTTP en el sondeo
original (fase extra, `sondeo_extra.py`, 31 filas); lo "sin
sondeo" de v15 es que el clon no los replaya (`externo_501`, sin
`local_path`). Este bloque es la segunda ventana de observación,
con réplica exacta (curl, cabeceras `H_NOKEY` Dexter/3.5.3, sin
Bearer, 1 req/s, parser de última línea HTTP). 11 sondas en vivo
(H05, H06 controles + W03a/b, W03c nuevo, W04a/b, W07a–d),
2026-12-06 13:00–13:02 CET, 11/11 con respuesta, 0 timeouts,
0 bloqueos 429.

- **W03 — ESTABLE.** Embed nocookie 200 (139.670 B, +436 B vs
  sondeo por churn dinámico de YouTube: misma versión de player
  `05692067`, mismo título, videoId ×5) y miniatura `i.ytimg.com`
  200, 21.011 B, **sha byte-idéntico** al sondeo (`2fc77b4a…`).
  Sonda nueva W03c (embed sin videoId, réplica del tráfico v3):
  200, 140.241 B (v3: 148.422 B; el HTML del embed es dinámico
  por estado del player).
- **W04 — ESTABLE (403 Akamai).** Playlist y album → 403 `Access
  Denied` (382/379 B; solo cambia el nº de referencia Akamai).
  Bloqueo de Akamai a esta VM, no conducta de Dexter; el cliente
  no envía auth a Deezer.
- **W07 — ESTABLE, byte-idéntico.** Los 4 cuerpos son sha-exactos
  al sondeo original: dexter.up `/` → 200, 497 B landing;
  widgets.up `/` → 404 NestJS, 72 B; `/test` → 404 NestJS, 76 B
  en ambos hosts. Controles H05/H06: 200, 81 B en ambos hosts (sha
  difiere solo por `timestamp`).

Comparación con el clon (v14, puerto 18091): `GET
/widgets/health` → 200, 81 B, forma exacta al real, sin `x-*` en
ambos — **IGUAL**. `GET /v1/designer/a/test-id-0001?w=800` (W01)
→ 404, 0 B — **IGUAL, byte-exacto**. `GET /` y `GET /test` →
404, 133 B, cuerpo genérico `ruta_no_encontrada` — **DIVERGE**
del host de widgets, pero fuera de alcance: en `/` los dos hosts
reales se contradicen (landing 200 vs 404) y la raíz del host del
backend real está NO VERIFICADA, por lo que cambiar el catch-all
genérico (afirmado por tests) sería inventar conducta. **Parche:
ninguno.** Seguimiento propuesto: sondar `GET /` y `GET /test`
en `dexter-backend-prod.up.railway.app` en una ventana futura
(bloque 1 de ENTRADA-v17).

Verificado por el coordinador: 47 ficheros de evidencia; W07a–d
y W03b sha-idénticos al sondeo original (comparados contra
`captura-total/sondeo-backend/resultados_extra.json`); W03a
+436 B, W04a 378→382 B, H05/H06 81 B con sha distinto por
timestamp — todo como informó el trabajador; clon en vivo: health
200/81 B, `/` y `/test` 404/133 B `ruta_no_encontrada`, W01
404/0 B; `server.py` intacto; puerto 18091 libre.

## Bloque 2 — S200: cuarta ventana ESTABLE, sin parche

Informe del trabajador: `s200-cuarta-ventana-v16.md`. Re-sondeo
de los 31 (27 S200 + 4 controles) a 1 req/s contra
`https://dexter-backend-prod.up.railway.app`, sin Bearer, mismas
cabeceras/cuerpos Dexter/3.5.3, parser de última línea HTTP,
2026-12-06 12:59:38–13:00:43 UTC, 31/31 completas, 0 reintentos.
**27/27 S200 siguen en 200 + cuerpo exacto de 40 B**
`{"ok":false,"error":"Not authenticated"}`, sha256 `6a18b1b89775…`.
**4/4 controles idénticos**: B01 200/24 B, B89 200/48 B, B77
200/22 B, B146 500/37 B `INTERNAL_ERROR`. Comparación campo a
campo contra el JSON de v14: **0 diferencias**; status re-derivado
de los 31 `.headers`: 31/31; sha256 re-derivado de los 31 `.body`:
31/31. B146 testigo del bug: `.headers` con `200 Connection
Established` + `500 Internal Server Error`, registrado 500.
Cuarta ventana consecutiva sin cambios (sondeo → v9 11:30 UTC →
v14 12:36 UTC → v16 12:59–13:00 UTC). Incidental: B150 6,5 s y
B152 11,5 s de latencia (dentro de `--max-time 15`, cuerpos
completos); `x-ratelimit-limit: 600` sigue presente (B146:
remaining 599, reset 60). **Parche: ninguno.**

Verificado por el coordinador: 95 ficheros; 31 entradas, 30×200
(27 S200 + B01 + B77 + B89), 27 con sha `6a18b1b89775`; 0
diferencias vs v14 (status/bytes/sha); B07 sha `6a18b1b897759a4d`
40 B, B146 sha `8838c910…` 37 B, B01 24 B; B146 `.headers` con las
dos líneas HTTP y status registrado 500; `server.py` intacto.

## Bloque 3 — 429 real: segundo intento, NO OBSERVADA

Informe del trabajador: `429-real-v16.md`. Ráfaga de **40
peticiones** a B113 `POST /v1/stream-manager/scan` (límite 6),
2026-12-06 12:59:24–12:59:43 UTC (18,985 s), sin reintentos, tope
de 40 respetado. **36×401** (40 B, sha256 `6a18b1b8…` idéntico al
sondeo/v9) + **4×sin respuesta TCP** (req 8, 9, 11, 13,
`RemoteDisconnected`, agrupadas como en v9). 6×401 con cuerpo 0 B
pese a `Content-Length: 40` (artefacto de transporte, cabeceras
intactas). Límite 6 re-confirmado en las 36 respuestas;
`remaining` mínimo **0 en la req 35** (`mia1.nv6z`, reset 44) —
primera vez que un bucket toca 0 — pero devolvió 401, y ninguna
petición posterior (36–40) volvió a golpear ese trace, así que el
comportamiento "siguiente hit tras remaining 0" sigue sin dato.
Distribución por edge (6 edges, nuevo `sjc1`): mia1 8, lax1 8,
jfk1 8, ord1 6, sjc1 6; 15 traces distintos; `remaining` no
monótono en el mismo trace (5,5,3,2,**4**,0) — más de un bucket por
trace. Ventanas fijas de 60 s por bucket (reset 60 en 13
respuestas; en `nv6z` desciende 60→44 anclado a fin de ventana
13:00:25). Acumulado contra el backend real: **0/346** (296
sondeo + 10 v9 + 40 v16). **Parche: ninguno** — sin 429 observada
no hay umbral ni cuerpo que implementar; la decisión v8 se
mantiene. Recomendación del trabajador (anotada para ENTRADA-v17):
**cerrar la línea de observación del 429** — la ráfaga ciega tocó
techo (ni 10 ni 40 fuerzan el re-golpe del bucket drenado; no hay
cabecera de afinidad observada); un tercer intento sufriría el
mismo problema salvo que se encuentre un modo de fijar instancia
o se acepte un volumen mucho mayor.

Verificado por el coordinador: 162 ficheros; 36×401 + 4×SIN_RESPUESTA;
30 cuerpos 40 B con sha `6a18b1b897759a4d`, 10 cuerpos 0 B (4 sin
respuesta + 6 truncados); req35 con `x-ratelimit-limit: 6` y
`x-ratelimit-remaining: 0`; edges mia1 8, lax1 8, ord1 6, jfk1 8,
sjc1 6; `server.py` intacto.

## Cambios de código v16

Ninguno. `server.py`, `schema.sql`, `endpoints-estado.json`,
`auth/`, `realtime/`, `datos/` sin cambios.

## Tests: 97/97 PASS, 0 FAIL

Suite completa re-ejecutada sin cambios. Salida real en
`tests/RESULTADOS.md`.

## Qué sigue NO VERIFICADO (lista honesta, acumulada)

- **429 real**: 0/346 en total. Forma `retry_after_ms`/`reason`
  inferida del cliente, NO VERIFICADA. Recomendación v16: cerrar
  la línea (ver bloque 3); la divergencia conocida del clon (un
  solo proceso = un solo bucket por patrón; el real reparte) sigue
  anotada desde v9.
- Docker `compose up` (terminal en esta VM: `setns` bloqueado).
- Voz/STT/TTS real contra proveedores (solo con claves de javier)
  y B109 de punta a punta con el cliente packed.
- Login Clerk real (solo con la cuenta de javier); con él: B90 con
  Bearer válido, los 27 S200 con sesión (rama incondicional del
  clon: divergencia potencial anotada en v7), `POST /v1/events/ticket`
  con Bearer válido en strict, SSE 200 con ticket válido
  (cabeceras del stream, extrapoladas en v6/v8).
- Manifiesto que encaje + descarga `SNe` de los 364 archivos y
  eventos `downloaded`/`applied`/`started` (imposible sin la clave
  privada Ed25519 de Dexter).
- Forma `{value, expires_at}` de la efímera xAI en vivo (nunca se
  llamó a `api.x.ai`).
- Token Clerk real de punta a punta (no existe sesión real en el
  material).
- CORS con `Origin` (el sondeo se hizo sin `Origin`; H07 solo cubre
  el caso sin `Origin`).
- Estabilidad temporal de los 27 S200 a largo plazo (cuatro
  ventanas: sondeo, v9, v14, v16 — todas 27/27).
- Clave exacta del bucket RL: por patrón (H1) vs por (patrón, edge)
  (H1b); ventana fija vs deslizante; reparto multi-instancia (el
  clon es un solo bucket por patrón).
- Límites de rutas sin RL observado.
- Los 12 endpoints del contrato sin sondeo que quedan (R01, R02,
  C01, C02, C04, C05, C06, T02, U01, U02, U04, U05 — W03/W04/W07
  ya tienen segunda ventana en v16; U01/U02/U04/U05 ya se cubren
  en los checks del feed R2) y los 18 NO_COMPARABLE del replay
  (hosts externos, timeouts, WS OBS).
- `remaining`/`reset` exactos bajo tráfico real (comparación solo
  de presencia+límite, por diseño del replay).
- Comportamiento con sesión real (Bearer Clerk válido): el replay
  es sin Bearer, como el sondeo.
- B187: entrada de `resultados.json` mezcla dos intentos (ver
  informe-v11 §1).
- Si algún cliente usa chunked contra el backend real: sin dato
  real. Comportamiento del backend real ante chunked malformado o
  TE+CL: nunca sondado; el parche v14 elige el comportamiento
  RFC/Node más estándar, no una respuesta observada.
- `Transfer-Encoding` con codificaciones distintas de chunked
  (p. ej. solo `gzip`): fuera de alcance.
- Chunked en SSE y en el feed OTA: no ejercitado (el parche v14 es
  genérico, pero no hay sonda específica).
- HEAD/TRACE y líneas malformadas loguean 0 líneas tras el parche
  de log v13 (pérdida menor de observabilidad, fuera del contrato).
- `GET /` y `GET /test` en el host real del backend (bloque 1 de
  ENTRADA-v17); `https://s.ytimg.com/{ruta}` (W03, sin ruta
  concreta en el contrato).

## Verificación del paquete

- ZIP: `~/workspace/your_files/dexter-clon-backend-v16-20261206.zip`
  (tamaño y md5 exactos en el informe de entrega al agente padre;
  no se imprimen aquí para no auto-referenciar el ZIP).
- `unzip -t` limpio + `zipfile` en memoria (sin extraer en /tmp).
- v1–v15 y captura-total re-verificados intactos por md5.
