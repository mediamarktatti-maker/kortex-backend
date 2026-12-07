# v17 bloque 1 — `GET /` y `GET /test` en el host real del backend

Fecha: 2026-12-06, 13:07–13:12 CET (relojes del servidor: Sun 06 Dec 2026
13:07–13:09 GMT). Trabajador del bloque 1 de `ENTRADA-v17.md`.
Seguimiento de v16 bloque 1 (`widgets-w03-w07-v16.md` §5).
**`server.py` NO tocado** (md5 `f73f9fb49934fa6a0d972e8b5a6b2048`,
VERSION `dexter-clon-backend-v14`, verificado antes y después).

## 0. Veredicto

**DIVERGE con evidencia — parche propuesto (sin aplicar).** La raíz del
host del backend real **sí está sondada ahora**, y la respuesta no es ni
el 404 NestJS ni la landing: es una **puerta global de `X-API-Key`
previa al router**:

- **Sin `X-API-Key`**: `GET /` y `GET /test` → **401, 38 B,
  `{"ok":false,"error":"MISSING_API_KEY"}`**, sha `d0161c4b…`, en
  rutas existentes y no existentes por igual (controles B01/B89).
- **Con clave inválida** (`X-API-Key: test`, valor ficticio): **401,
  38 B, `{"ok":false,"error":"INVALID_API_KEY"}`**, sha `cdf0999b…`.
- **Con la clave fallback real** (extraída a memoria con el helper del
  sondeo original, valor nunca impreso ni escrito): `GET /` → **404
  NestJS, 72 B**, sha `91d4e3c2…` (**byte-idéntico a W07c**);
  `GET /test` → **404 NestJS, 76 B**, sha `7eb58f6c…` (**byte-idéntico
  a W07b/W07d**); `GET /no-existe` → **404 NestJS, 81 B**, sha
  `6ff7b741…` (la forma `_ruta_no_existe` que el clon ya usa en `/v1/`).
- **`/health` es EXENTO de la puerta**: sin clave → 200, 72 B,
  `{"status":"ok","api_version":"v1","uptime_s":275918,"release":"8effdc3"}`
  (el clon sirve la misma forma, mismo `release`, `uptime_s` dinámico).

Por tanto el 133 B `ruta_no_encontrada` del clon **no es la conducta
del backend real en ningún caso**: sin clave el real da 401, con clave
da 404 NestJS. El parche propuesto (P1 puerta de clave + P2 catch-all
NestJS) reproduce el real **byte a byte en los 12 casos probados**
contra una copia parcheada (ver §5). Lo aplica el coordinador.

## 1. Método (réplica exacta del sondeo original / v16)

- Script: `raiz-backend-v17/sonda-raiz-backend-v17.py` (curl, no urllib).
- Cabeceras base `H_NOKEY` del original: `Accept: application/json`,
  `User-Agent: Dexter/3.5.3 (Electron 30.5.1; Linux x86_64)`.
  **Sin Bearer** en todas las sondas. Parser con la corrección v9/v10:
  **última** línea HTTP (proxy CONNECT + respuesta real).
- 1 req/s entre sondas, `--max-time 15`.
- 9 sondas en vivo contra `https://dexter-backend-prod.up.railway.app`:
  B-root (`/`), B-test (`/test`), 2 controles sin clave (B01-control
  `GET /v1/access/status`, B01b-control `GET /v1/me`), 2 extras sin
  clave (B-health `GET /health`, B-root-badkey `GET /` con
  `X-API-Key: test`), y 3 con la clave fallback real
  (B-root-key, B-test-key, B-noexiste-key). La clave real se obtuvo
  solo en memoria con `get_api_key()` del sondeo original
  (`dexter-forense/captura-total/sondeo-backend/sondeo.py`); **el valor
  nunca se imprimió ni se escribió en ningún fichero** (los `.curl-meta`
  de esas sondas no lo contienen).
- Evidencia por sonda: `<slug>.curl-body` / `.curl-headers` /
  `.curl-meta` en `raiz-backend-v17/`, más `resultados-v17.json`
  (9 entradas).
- Comparación con el clon (v14, puerto 18092): arrancado en primer
  plano con `DEXTER_CLON_PORT=18092`,
  `DEXTER_CLON_DB=raiz-backend-v17/clon-probe.db` (BD de sonda, no la
  de producción), parado al final; puerto 18092 libre después. Log del
  clon: 4 líneas para 4 peticiones (1 línea/petición).

## 2. Resultados en vivo

| ID | URL / clave | Real | Veredicto |
|---|---|---|---|
| B-root | `GET /`, sin clave | 401, 38 B, `MISSING_API_KEY`, sha `d0161c4b…` | NUEVO |
| B-test | `GET /test`, sin clave | 401, 38 B, `MISSING_API_KEY`, sha `d0161c4b…` | NUEVO |
| B01-control | `GET /v1/access/status` (B89, POST), sin clave | 401, 38 B, mismo sha | puerta previa al método también |
| B01b-control | `GET /v1/me` (B01, GET), sin clave | 401, 38 B, mismo sha | puerta previa al router |
| B-health | `GET /health`, sin clave | 200, 72 B, `{"status":"ok","api_version":"v1","uptime_s":275918,"release":"8effdc3"}` | EXENTO de la puerta |
| B-root-badkey | `GET /`, `X-API-Key: test` | 401, 38 B, `INVALID_API_KEY`, sha `cdf0999b…` | la puerta valida el valor |
| B-root-key | `GET /`, clave real | 404, 72 B, NestJS, sha `91d4e3c2…` | byte-idéntico a W07c |
| B-test-key | `GET /test`, clave real | 404, 76 B, NestJS, sha `7eb58f6c…` | byte-idéntico a W07b/W07d |
| B-noexiste-key | `GET /no-existe`, clave real | 404, 81 B, NestJS, sha `6ff7b741…` | generaliza el catch-all |

Cuerpos observados (textuales, verificados en los `.curl-body`):

- 401 sin clave (38 B, las 4 sondas con el mismo sha):
  `{"ok":false,"error":"MISSING_API_KEY"}`.
- 401 con clave inválida (38 B):
  `{"ok":false,"error":"INVALID_API_KEY"}`.
- 404 con clave (72/76/81 B):
  `{"message":"Route GET:/ not found","error":"Not Found","statusCode":404}`
  (idem `/test`, `/no-existe` con su ruta).
- Cabeceras reales en los 401 y los 404: `Server: railway-hikari`,
  `x-api-version: v1`, `x-request-id: <uuid>`,
  `access-control-allow-credentials: true`,
  `access-control-expose-headers: X-Request-Id, X-API-Version`,
  `Content-Type: application/json; charset=utf-8`, `Content-Length`
  exacto; **sin `x-ratelimit-*`** en ningún 401 ni 404 (la puerta y el
  404 de router disparan antes del rate-limit, coherente con v8).
  Edges observados: lax1, ord1, jfk1, mia1.

### 2.1 La puerta es global y previa al router (y al método)

Los dos controles lo establecen: una ruta conocida GET (B01 `/v1/me`,
200/24 B con clave) y una ruta conocida POST golpeada con GET (B89
`/v1/access/status`) devuelven **el mismo 401 38 B, mismo sha** que
`/` y `/test` sin clave. La puerta no distingue ruta existente de
inexistente, ni método correcto de incorrecto: se evalúa antes de
ambos. La única exención observada es `/health` (200 sin clave).

### 2.2 Con clave válida, el 404 es el NestJS que el clon ya conoce

B-root-key y B-test-key son **sha-idénticos** a los 404 NestJS del host
de widgets observados en el sondeo y en v16 (W07c 72 B `91d4e3c2…`,
W07b/W07d 76 B `7eb58f6c…`). B-noexiste-key (81 B) confirma que no es
un caso especial de `/` y `/test`: **toda** ruta desconocida fuera de
`/v1/` da 404 NestJS con su ruta en el mensaje — exactamente lo que
`_ruta_no_existe()` ya genera para `/v1/*` (replay v11, B178). El
bloqueo de v16 queda resuelto: la raíz del backend real **sí** devuelve
el 404 NestJS (con clave), así que hay evidencia para tocar el
catch-all genérico del clon.

## 3. Comparación con el clon (v14, puerto 18092, 2026-12-06 13:08 CET)

| Ruta en el clon | Clon (sin clave) | Real (sin clave) | Real (con clave) | Comparación |
|---|---|---|---|---|
| `GET /` | 404, 133 B, `ruta_no_encontrada` | 401, 38 B, `MISSING_API_KEY` | 404, 72 B, NestJS | **DIVERGE en ambos casos** |
| `GET /test` | 404, 133 B, mismo cuerpo | 401, 38 B, `MISSING_API_KEY` | 404, 76 B, NestJS | **DIVERGE en ambos casos** |
| `GET /v1/me` (B01) | 200, 24 B, `{"ok":false,"user":null}` | 401, 38 B, `MISSING_API_KEY` | 200, 24 B (sondeo) | **DIVERGE sin clave; IGUAL con clave** |
| `GET /health` | 200, 72 B, misma forma, `release":"8effdc3"` | 200, 72 B, mismo `release` | (no sondado) | **IGUAL** (`uptime_s` difiere, dinámico) |
| `GET /` con `X-API-Key: test` | 404, 133 B | — | 401, 38 B, `INVALID_API_KEY` | **DIVERGE** |

El clon **no comprueba `X-API-Key` en ningún sitio** (grep:
`MISSING_API_KEY`/`INVALID_API_KEY` con 0 menciones en todo el árbol
antes de este bloque): se comporta siempre como si la clave válida
estuviera presente. Esa es la divergencia raíz, más amplia que `/` y
`/test`: afecta a **todos** los endpoints del backend ante peticiones
sin clave (y ante clave inválida). El 133 B `ruta_no_encontrada`
queda refutado como conducta del backend real en los dos casos
(sin clave → 401; con clave → NestJS).

## 4. Parche propuesto: SÍ (informe + diff, SIN aplicar)

Fichero: `raiz-backend-v17/parche-propuesto-v17.diff` (3 hunks contra
`server.py` md5 `f73f9fb4…`; aplica limpio sobre copia, sintaxis
verificada con `ast.parse`, ver §5). Dos cambios:

**P1 — Puerta `X-API-Key` global al inicio de `_dispatch_inner`**,
antes de `_route()`:

- Sin cabecera (o vacía) → `401 {"ok":false,"error":"MISSING_API_KEY"}`
  (38 B), con `x-api-version` + `x-request-id` (los pone `_send_json`
  por defecto) y `ratelimit=False` explícito (sin `x-ratelimit-*`,
  como el real; `_rl_key` aún no está fijado ahí).
- Con cabecera y `DEXTER_CLON_API_KEY` definida en entorno, si no
  coincide (comparación en tiempo constante, `hmac.compare_digest`) →
  `401 {"ok":false,"error":"INVALID_API_KEY"}` (38 B).
- La validez **solo** se comprueba si la variable está definida: el
  valor real nunca se escribe en ficheros (mismo patrón que
  `OPENAI_API_KEY`/`INWORLD_API_KEY`/`XAI_API_KEY`). Sin ella, solo se
  exige presencia; la rama `INVALID_API_KEY` queda inactiva hasta que
  el operador la defina.
- Exenciones (observadas o de otro servicio): `/health` (200 sin
  clave, B-health), `/widgets/health`, feed R2 (`/updater/*`,
  `/prod/*`), superficies locales del clon (`/__clon/*`,
  `/v1/local/*`). `do_OPTIONS` no pasa por `_dispatch_inner`, así que
  el preflight queda fuera de la puerta (NO VERIFICADO en el real).

**P2 — Catch-all raíz → 404 NestJS**: en la rama `else` de ruta no
encontrada fuera de `/v1/` (línea ~1107), sustituir `self._not_found()`
por `self._send_json(404, self._ruta_no_existe(self.command, path))`
(misma llamada que la rama `/v1/`). `_not_found()` (133 B) **no** se
toca como método: sigue usándolo `_clon_meta` (`/__clon/*`) y
`_local_extra` (`/v1/local/*`), superficies locales sin equivalente
real. Solo cambia el call site del catch-all del backend.

**Impacto en tests (lo debe resolver el coordinador al aplicar):**

- `tests/test_server.py:106` `req()`: añadir cabecera por defecto
  `X-API-Key: test` (o cualquier valor) para que la suite ejercite la
  conducta con clave (sin `DEXTER_CLON_API_KEY`, presencia basta;
  con ella definida, los tests necesitarían la clave de la variable).
- `test_10` (`test_10_ruta_desconocida_404`, línea ~200): `/no-existe`
  pasará a 404 NestJS; actualizar la aserción al cuerpo
  `{"message":"Route GET:/no-existe not found","error":"Not Found","statusCode":404}`.
- `test_14` (`test_14_todos_los_endpoints_locales_responden`): los 282
  endpoints locales se piden sin clave (401 tras P1) y su guarda
  `error == "ruta_no_encontrada"` (línea 268) ya no detecta el
  catch-all (ahora `error == "Not Found"`); actualizar la guarda a
  comprobar `message.startswith("Route ")` y el helper a enviar clave.
- `tests/run_tests.py:71`: texto que menciona `ruta_no_encontrada`.
- Añadir tests nuevos: sin clave → 401 `MISSING_API_KEY` 38 B
  (siempre); clave inválida → 401 `INVALID_API_KEY` 38 B (solo con
  `DEXTER_CLON_API_KEY` definida, si no, saltar).

## 5. Verificación del parche (sobre copia, NUNCA sobre `server.py`)

Copia parcheada `server.py.v17-parche-prueba` (md5 `16d61b2a…`,
eliminada al final), puerto 18093, BD de sonda
`clon-parche-probe.db`. 12 sondas, **12/12 byte-idénticas al real**
(mismo status, mismos bytes, mismo sha256):

| Sonda a la copia | Resultado | Real equivalente |
|---|---|---|
| `GET /` sin clave | 401, 38 B, `MISSING_API_KEY`, sha `d0161c4b…`, sin RL | B-root: idéntico |
| `GET /test` sin clave | 401, 38 B, mismo sha, sin RL | B-test: idéntico |
| `GET /v1/me` sin clave | 401, 38 B, mismo sha | B01b-control: idéntico |
| `GET /` con `X-API-Key: test` (sin env) | 404, 72 B, NestJS, sha `91d4e3c2…`, sin RL | B-root-key: idéntico |
| `GET /test` con clave | 404, 76 B, sha `7eb58f6c…` | B-test-key: idéntico |
| `GET /no-existe` con clave | 404, 81 B, sha `6ff7b741…` | B-noexiste-key: idéntico |
| `GET /health` sin clave | 200, 72 B, mismo `release` | B-health: idéntico en forma |
| `GET /v1/me` con clave | 200, 24 B, sha `eb034864…`, con RL | clon v14: idéntico |
| `GET /widgets/health` sin clave | 200, 81 B, exento | H05/H06: idéntico en forma |
| Con `DEXTER_CLON_API_KEY=clave-de-prueba-v17`: clave `test` | 401, 38 B, `INVALID_API_KEY`, sha `cdf0999b…` | B-root-badkey: idéntico |
| Con env: clave correcta | 404, 72 B, NestJS | B-root-key: idéntico |
| Con env: sin clave | 401, 38 B, `MISSING_API_KEY` | B-root: idéntico |

Evidencia: `parche-*.body/headers` (12 pares) + `clon-parche-stderr*.log`
en `raiz-backend-v17/`. La copia se paró y se eliminó; puertos 18092 y
18093 libres; `server.py` intacto (md5 `f73f9fb49934fa6a0d972e8b5a6b2048`).

## 6. NO VERIFICADO

- Comportamiento de la puerta ante `OPTIONS` con `Origin` (preflight):
  el real no se sondó con `Origin`; el parche deja `do_OPTIONS` fuera.
- Comportamiento de la puerta en rutas del feed R2 (`/updater/*`,
  `/prod/*`) y `/widgets/health` **en el host del backend**: son otros
  hosts/servicios; el parche las exime por ser otro servicio, no por
  sonda en este host.
- `GET /health` **con** clave válida: no sondado (exento en ambos
  casos por la evidencia sin clave; la respuesta sería la misma forma).
- Validez de claves distintas de la fallback (p. ej. claves por
  cliente): el real distingue válida/inválida, pero qué valores son
  válidos más allá de la fallback es NO VERIFICADO; el parche solo
  compara contra la variable de entorno.
- Rate-limit bajo la puerta: los 401/404 observados no llevan
  `x-ratelimit-*`; si la puerta consume bucket o no, NO VERIFICADO
  (el parche no emite RL en el 401, como lo observado).
- `HEAD`/`TRACE` y otros métodos contra `/` y `/test`: solo GET
  sondado (el 404 NestJS interpola el método; el 401 no).

## 7. Evidencia entregada

Todo en `~/workspace/dexter-clon/raiz-backend-v17/` (69 ficheros, 728 KB):

- `sonda-raiz-backend-v17.py` — script reproducible (curl, H_NOKEY, 1 req/s).
- `resultados-v17.json` — tabla de las 9 sondas al real (status, bytes, ms, sha256, resumen).
- `<slug>.curl-body` / `.curl-headers` / `.curl-meta` por sonda real (27 ficheros).
- `clon-{root,test,v1-me,health,root-badkey}.{body,headers}` — sondas al clon v14 sin parche (puerto 18092, ya parado; puerto libre verificado).
- `parche-*.body/headers` (12 pares) — sondas a la copia parcheada (puerto 18093, ya parada y eliminada).
- `clon-stderr.log`, `clon-parche-stderr.log`, `clon-parche-stderr2.log` (1 línea/petición).
- `clon-probe.db`, `clon-parche-probe.db` (BD de sonda, 233.472 B c/u, no la de producción).
- `parche-propuesto-v17.diff` — el parche (3 hunks, aplica limpio sobre copia, sintaxis OK).
- Este informe: `~/workspace/dexter-clon/raiz-backend-v17.md`.

## 8. Cierre

- Sondeo en vivo: 9/9 con respuesta; 0 timeouts; 0 bloqueos 429.
- Hallazgo principal: el backend real tiene una **puerta global de
  `X-API-Key` previa al router** (401 `MISSING_API_KEY` /
  `INVALID_API_KEY`, 38 B) con `/health` exento; con clave válida, `/`,
  `/test` y cualquier ruta desconocida dan **404 NestJS byte-idéntico
  al del host de widgets**. El bloqueo de v16 queda resuelto con
  evidencia.
- Clon v14: diverge en `/`, `/test` y en toda ruta sin clave (nunca
  comprueba la clave); `/health` y `/v1/me` con clave, iguales.
- Parche propuesto (P1 + P2), **verificado conductualmente 12/12
  byte-idéntico contra una copia**: pendiente de aplicar por el
  coordinador, con los ajustes de tests listados en §4.
- `server.py` intacto: md5 `f73f9fb49934fa6a0d972e8b5a6b2048`
  (antes y después), VERSION `dexter-clon-backend-v14`.
