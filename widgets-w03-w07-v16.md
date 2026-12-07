# v16 bloque 1 — Sondeo en vivo de W03, W04, W07 (widgets)

Fecha: 2026-12-06, 13:00–13:02 CET (relojes del servidor: Sun 06 Dec 2026
12:00–12:01 GMT). Trabajador del bloque 1 de `ENTRADA-v16.md`.
**`server.py` NO tocado** (md5 `f73f9fb49934fa6a0d972e8b5a6b2048`,
VERSION `dexter-clon-backend-v14`, verificado antes y después).

## 0. Aclaración previa: qué significa "sin sondeo" aquí

W03/W04/W07 **sí fueron probados por HTTP en el sondeo original**
(`sondeo_extra.py`, fase 2; `resultados_extra.json`, 31 filas: W03a/W03b,
W04a/W04b, W07a–W07d, H05/H06). Lo que `informe-v15.md` lista como
"15 endpoints sin sondeo" es que el clon **no los compara ni los
replaya**: en `endpoints-estado.json` los tres figuran como
`externo_501`, sin `local_path` (el clon no sirve rutas de YouTube,
Deezer ni del host de widgets). Este bloque es, por tanto, la
**segunda ventana de observación** de esos endpoints, con réplica
exacta del sondeo original, más la comparación con lo que el clon
sirve hoy en sus rutas equivalentes.

## 1. Método (réplica exacta del sondeo original)

- Script: `widgets-w03-w07-v16/sonda-w03-w07-v16.py` (curl, no urllib:
  el informe-sondeo §10 documenta que urllib trunca ~57 endpoints).
- Cabeceras `H_NOKEY` del original: `Accept: application/json`,
  `User-Agent: Dexter/3.5.3 (Electron 30.5.1; Linux x86_64)`.
  **Sin Bearer, sin X-API-Key** (estos externos no las llevan en el
  cliente). Sin secretos en ningún fichero.
- GET, sin cuerpo. 1 req/s entre sondas, `--max-time 15` (como el
  re-sondeo curl v9/v14). Parser con la corrección v9/v10: **última**
  línea HTTP (proxy CONNECT + respuesta real).
- 11 sondas: H05, H06 (controles health) + W03a, W03b, W03c (nuevo),
  W04a, W04b, W07a–W07d. W03c es nuevo en v16, fundado en el tráfico
  v3 (spec W03, `observado_trafico_v3`): `GET
  https://www.youtube-nocookie.com/embed/` (sin videoId) dio 200,
  148.422 B en v3.
- Evidencia por sonda: `<slug>.curl-body` / `.curl-headers` /
  `.curl-meta` en `widgets-w03-w07-v16/`, más `resultados-v16.json`
  (11 entradas).

## 2. Resultados en vivo vs sondeo original (2026-12-06 ~00:24 CET)

| ID | URL | Sondeo | v16 | Veredicto |
|---|---|---|---|---|
| H05 | `dexter.up.railway.app/health` | 200, 81 B | 200, 81 B | ESTABLE (sha difiere solo por `timestamp`, esperado) |
| H06 | `widgets.up.railway.app/health` | 200, 81 B | 200, 81 B | ESTABLE (idem) |
| W03a | `youtube-nocookie.com/embed/dQw4w9WgXcQ` | 200, 139.234 B | 200, **139.670 B** (+436) | ESTABLE (ver §2.1) |
| W03b | `i.ytimg.com/vi/dQw4w9WgXcQ/hqdefault.jpg` | 200, 21.011 B | 200, 21.011 B | **ESTABLE, sha byte-idéntico** (`2fc77b4a…`) |
| W03c | `youtube-nocookie.com/embed/` (nuevo) | tráfico v3: 200, 148.422 B | 200, **140.241 B** | ESTABLE en status; tamaño distinto al tráfico v3 (ver §2.1) |
| W04a | `api.deezer.com/playlist/1` | 403, 378 B | 403, **382 B** | ESTABLE (ver §2.2) |
| W04b | `api.deezer.com/album/1` | 403, 379 B | 403, 379 B | ESTABLE (sha difiere solo por nº de referencia Akamai) |
| W07a | `dexter.up.railway.app/` | 200, 497 B | 200, 497 B | **ESTABLE, sha byte-idéntico** (`136abfc3…`) |
| W07b | `dexter.up.railway.app/test` | 404, 76 B | 404, 76 B | **ESTABLE, sha byte-idéntico** (`7eb58f6c…`) |
| W07c | `widgets.up.railway.app/` | 404, 72 B | 404, 72 B | **ESTABLE, sha byte-idéntico** (`91d4e3c2…`) |
| W07d | `widgets.up.railway.app/test` | 404, 76 B | 404, 76 B | **ESTABLE, sha byte-idéntico** (`7eb58f6c…`) |

Cuerpos observados (textuales, verificados en los `.curl-body`):

- W07a (200, 497 B): landing mínima `Dexter Widgets`, `<div id="root">`,
  script `/assets/index-CGlT8oPu.js` — idéntica byte a byte al sondeo.
- W07b/W07d (404, 76 B): `{"message":"Route GET:/test not found","error":"Not Found","statusCode":404}`.
- W07c (404, 72 B): `{"message":"Route GET:/ not found","error":"Not Found","statusCode":404}`.
- W04a/W04b (403): página Akamai `Access Denied` (`Server: AkamaiGHost`,
  `You don't have permission to access "http://api.deezer.com/playlist/1"...`
  con número de referencia distinto en cada lectura).
- H05/H06 (200, 81 B): `{"status":"ok","service":"dexter-widgets","timestamp":"2026-12-06T13:00:39.727Z"}` (H05) /
  `...13:00:41.552Z` (H06). Mismo servicio en ambos hosts, como en el sondeo.
- Cabeceras reales H05/H06 y W07b–d: `Server: railway-hikari`,
  `vary: Origin`, `x-railway-request-id`, `x-railway-edge` (ord1/mia1),
  `x-hikari-trace`; **sin** `x-api-version` ni `x-request-id`
  (otro servicio, sin los `x-*` del backend — cabeceras-v6.md §1.2).

### 2.1 W03a (+436 B) y W03c (140.241 B vs 148.422 B en v3): churn dinámico, no cambio de contrato

- W03a viejo vs nuevo: misma versión de player (`player/05692067` en
  ambos), mismo `<title>YouTube</title>`, mismo nº de ocurrencias del
  videoId (`dQw4w9WgXcQ` ×5 en ambos), mismo juego de cabeceras
  (`Server: ESF`, CSP con nonce, `Transfer-Encoding: chunked` sin
  `Content-Length`). La diferencia de 436 B (+469 B tras normalizar
  nonces y números largos) es HTML dinámico del embed de YouTube, no
  un cambio de endpoint. Status 200 en ambas ventanas.
- W03c (embed sin videoId): 200 en v3 (148.422 B, captura mitmproxy
  con el reproductor del cliente) y 200 ahora (140.241 B, curl sin
  estado de reproductor). El tamaño difiere porque el HTML del embed
  depende del estado del player; el status es el mismo. No se concluye
  nada más: el cuerpo del embed es dinámico por diseño.

### 2.2 W04: el 403 es un bloqueo de Akamai a esta VM, no conducta de Dexter

W04a 382 B (vs 378 B) y W04b 379 B: la única diferencia es el número
de referencia Akamai (`Reference #18.69ec3817.1796562051.2f545404`),
distinto en cada lectura. El cliente Dexter no envía auth a
`api.deezer.com` (sin `Authorization` ni clave en el call site
`main.js:33777`), así que el 403 no distingue entre "ruta viva que
exige algo" y "bloqueo por IP": **no hay conducta de Dexter que
reproducir aquí**. El clon lo documenta correctamente como
`externo_501`.

## 3. Veredicto por endpoint

- **W03 — ESTABLE.** YouTube nocookie embed 200 + miniatura 200
  (byte-idéntica). Sin cambio de contrato. El clon no tiene ruta
  local (externo_501): correcto, el contenido es de un tercero
  dinámico y no reproducible en local.
- **W04 — ESTABLE (403 Akamai).** Mismo 403 en playlist y album.
  Bloqueo del lado Deezer/Akamai a esta VM, sin auth en el cliente.
  El clon no tiene ruta local (externo_501): correcto.
- **W07 — ESTABLE, byte-idéntico.** Los cuatro cuerpos son
  idénticos al sondeo original (sha exactos). La migración beta
  sigue vigente: `dexter.up.railway.app/` sirve la landing (200,
  497 B) y `widgets.up.railway.app/` no sirve raíz (404 NestJS,
  72 B); `/test` es 404 NestJS (76 B) en ambos hosts.

## 4. Comparación con el clon (v14, puerto 18091, 2026-12-06 13:02 CET)

Clon arrancado en primer plano con `DEXTER_CLON_PORT=18091`,
`DEXTER_CLON_DB=widgets-w03-w07-v16/clon-probe.db` (BD de sonda,
no la de producción), parado al final; puerto 18091 libre después.
Log del clon: exactamente 5 líneas para 5 peticiones (1 línea/petición).

| Ruta en el clon | Clon | Real equivalente | Comparación |
|---|---|---|---|
| `GET /widgets/health` | 200, 81 B, `{"status":"ok","service":"dexter-widgets","timestamp":...}` | H05/H06: 200, 81 B, misma forma | **IGUAL** (timestamp difiere, esperado). Sin `x-api-version`/`x-request-id` en ambos (clon: `api_headers=False`, v6) |
| `GET /` | 404, 133 B, `{"ok":false,"error":"ruta_no_encontrada","clon":"dexter-clon-backend-v14",...}` | dexter.up `/`: 200, 497 B HTML; widgets.up `/`: 404 NestJS, 72 B | **DIVERGE** (ver §5; fuera del alcance del host backend) |
| `GET /test` | 404, 133 B, mismo cuerpo genérico | ambos hosts: 404 NestJS, 76 B | **DIVERGE en cuerpo** (ver §5) |
| `GET /v1/test` (control extra) | 404, 79 B, `{"message":"Route GET:/v1/test not found",...}` | forma NestJS exacta (cf. W07b, 76 B, ruta distinta) | **IGUAL en forma** (el clon ya usa `_ruta_no_existe` bajo `/v1/`) |
| `GET /v1/designer/a/test-id-0001?w=800` (W01, control) | 404, **0 B** | W01 real: 404, 0 B | **IGUAL, byte-exacto** |

Cabeceras del clon (globales, conocidas, no específicas de widgets):
`Server: DexterClon/1.0 Python/3.12.3`, `X-Dexter-Clon:
dexter-clon-backend-v14 reconstruido`, CORS `Access-Control-Allow-Origin:
*` — frente a `Server: railway-hikari`, `x-railway-*` en el real.
El clon añade `x-api-version`/`x-request-id` en sus 404 genéricos
(visible en `clon-test.headers`); el host real de widgets no los lleva
en ningún caso. Divergencia global ya documentada en v6, no de este bloque.

## 5. Parche propuesto: NINGUNO

La evidencia **no sostiene** un parche de código para W03/W04/W07:

1. **W03/W04 son terceros.** YouTube y Deezer sirven su propio
   contenido (HTML dinámico / bloqueo Akamai). El clon no puede
   reproducirlo en local y su `externo_501` documentado es la
   respuesta correcta. Ningún cuerpo observado es un cuerpo Dexter.
2. **W07 pertenece a otro host.** El clon emula el host del backend
   (`dexter-backend-prod.up.railway.app`), no el host de widgets.
   La única superficie widgets que el clon reclama es
   `/widgets/health`, y **coincide exactamente** (200, 81 B, misma
   forma, sin `x-*`). W01, el otro widget con ruta local, también
   coincide byte a byte (404, 0 B).
3. **El delta de `/` y `/test` no es resoluble en el clon.** En `/`
   los dos hosts reales se contradicen: dexter.up devuelve la landing
   (200, 497 B) y widgets.up devuelve 404 NestJS (72 B). El clon no
   puede servir ambas conductas en la misma ruta sin inventarse una
   identidad de host que no tiene. Y la conducta de la raíz del host
   **del backend** (`GET /` en `dexter-backend-prod.up.railway.app`)
   **no está sondada** (NO VERIFICADO): cambiar el catch-all genérico
   (133 B, `ruta_no_encontrada`, afirmado por `tests/test_server.py:202`
   y usado por `test_14`) por el 404 NestJS sería inventar conducta
   del backend a partir de otro host.
4. Por tanto: el delta de `/` y `/test` se documenta como
   **divergencia conocida fuera de alcance**, no como defecto a
   parchear en v16.

**Seguimiento propuesto (no parche):** sondar `GET /` y `GET /test`
en el host real del backend (`dexter-backend-prod.up.railway.app`)
en una ventana futura. Solo si el backend real devuelve ahí el 404
NestJS (o la landing) habría evidencia para tocar el catch-all
genérico del clon; si devuelve otra cosa, el 133 B actual quedaría
como la conducta documentada del clon para rutas fuera de contrato.

## 6. NO VERIFICADO

- `https://s.ytimg.com/{ruta}` (W03, tercer host del contrato): sin
  ruta concreta en el contrato ni en el tráfico v3; no se inventó
  ninguna URL. Solo consta en la CSP del cliente.
- `GET /` y `GET /test` en el host real del backend (ver §5).
- Comportamiento de W04 con una IP no bloqueada por Akamai, o con
  un `playlist/album` distinto de `1`: el 403 impide ver el cuerpo
  real de Deezer desde esta VM; no se probó otro id para no
  multiplicar peticiones a un tercero bloqueado.
- `Transfer-Encoding: chunked` en W03a (YouTube responde chunked sin
  `Content-Length`; `completo_segun_content_length=False` es
  artefacto del chunked, no truncado: curl recibió el cuerpo íntegro,
  139.670 B).

## 7. Evidencia entregada

Todo en `~/workspace/dexter-clon/widgets-w03-w07-v16/`:

- `sonda-w03-w07-v16.py` — script reproducible (curl, H_NOKEY, 1 req/s).
- `resultados-v16.json` — tabla de las 11 sondas (status, bytes, ms,
  sha256, resumen).
- `<slug>.curl-body` / `.curl-headers` / `.curl-meta` por sonda
  (33 ficheros; W03a/W03c en chunked, sin `Content-Length`).
- `clon-widgets-health.{body,headers}`, `clon-.body/headers` (`GET /`),
  `clon-test.{body,headers}`, `clon-v1-test.{body,headers}`,
  `clon-v1-designer-a-test-id-0001-w-800.{body,headers}` — sondas al
  clon local (puerto 18091, ya parado; puerto libre verificado).
- `clon-stderr.log` (5 líneas, 1/petición), `clon-probe.db` (BD de
  sonda, 233.472 B, no la de producción).
- Este informe: `~/workspace/dexter-clon/widgets-w03-w07-v16.md`.
- **Sin fichero `.patch`**: no hay parche que proponer (ver §5).

## 8. Cierre

- Sondeo en vivo: 11/11 con respuesta; 0 timeouts; 0 bloqueos 429.
- Estabilidad: W03b y W07a–W07d byte-idénticos al sondeo original;
  H05/H06, W03a, W04a/W04b estables en status y forma (diferencias
  solo dinámicas: timestamp, nonce/HTML de YouTube, nº de referencia
  Akamai).
- Clon: `/widgets/health` y W01 exactos; `/` y `/test` divergen del
  host de widgets pero fuera del alcance del host backend —
  **sin parche**.
- `server.py` intacto: md5 `f73f9fb49934fa6a0d972e8b5a6b2048`
  (antes y después), VERSION `dexter-clon-backend-v14`.
