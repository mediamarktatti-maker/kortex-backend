# POST /v1/events/ticket sin sesión — bloque 1 v7

**Trabajador v7-bloque-1 · 2026-12-06 · RECONSTRUIDO, no el backend real.**
**Conclusión en una línea: con `STRICT_AUTH=1` el clon YA devuelve 401 en B90
— no hace falta ningún parche en el dispatch de `server.py`.** Lo único
real que falta es byte-exactitud: el cuerpo 401 del clon lleva las claves
en orden inverso al real (`error` antes que `ok`), porque las 4 variantes
de `auth/401-observados.json` están guardadas `error`-first mientras el
real emite siempre `ok` primero. El parche es reordenar ese JSON, no tocar
`server.py`. En modo dev (sin flag) el clon sigue emitiendo tickets
locales sin sesión: divergencia deliberada, documentada abajo, que NO se
propone cambiar (los tests 14/17 y el SSE local dependen de ella).

Fuentes leídas: `informe-v6.md`, `ENTRADA-v7.md`, `server.py` (1.827 líneas),
`auth/auth_strict.py` (244 líneas), `auth/401-observados.json`,
`spec/endpoints.json` (B90), contrato v8
(`../dexter-forense/v8-work/contrato/contrato.json`, B90),
`../dexter-forense/captura-total/sondeo-backend/` (`resultados.json`,
`reprobe_curl.json`, `informe-sondeo.md` §7 y §10, `respuestas/backend/B90-*`,
`respuestas/sse/B91a|B91b-*`). Nada modificado: v1–v6 y captura-total
intactos (ZIP v6 re-verificado: md5 `1473e6314a92d25c15b43b18cc498ba5`).

---

## 1. Comportamiento real observado (backend real, sin Bearer)

### B90 — `POST https://dexter-backend-prod.up.railway.app/v1/events/ticket`

| Campo | Valor observado |
|---|---|
| Status | **401 Unauthorized** |
| Cuerpo | `{"ok":false,"error":"Not authenticated"}` — **40 B exactos** |
| sha256 del cuerpo | `6a18b1b897759a4df3c5fceb7005bffc8ebdebb8c9cddc0c6d5ce90d60581bfe` |
| `Content-Type` | `application/json; charset=utf-8` |
| `Content-Length` | `40` |
| Cabeceras (reprobe curl, 2026-12-05 23:45:39 GMT) | `x-api-version: v1`, `x-request-id: 9d7a29d2-a7be-4203-8925-e7b13ed0ff51` (UUIDv4), `Server: railway-hikari`, `access-control-allow-credentials: true`, `access-control-expose-headers: X-Request-Id, X-API-Version`, `vary: Origin`, `x-railway-request-id`, `x-railway-edge: lax1`, `x-hikari-trace: lax1.z1hw`, `x-ratelimit-limit: 600`, `x-ratelimit-remaining: 598`, `x-ratelimit-reset: 42` |

Evidencia (3 lecturas concordantes):

- `resultados.json` (B90): `"status": 401, "bytes": 40`,
  `"resumen": "{\"ok\":false,\"error\":\"Not authenticated\"}"`,
  `"body_sha256": "6a18b1b8…"`, nota: *"Corregido con curl (urllib
  truncaba/cerraba la conexion; cuerpo completo verificado vs
  Content-Length)"*.
- `respuestas/backend/B90-*.curl-body` (40 B, contenido exacto arriba) y
  `B90-*.curl-headers` (status real 401 tras el `200 Connection
  Established` del proxy; `reprobe_curl.json` B90: `status_curl_real: 401`
  — el `status_curl: 200` que figura ahí es la línea del proxy, no la
  respuesta real).
- `informe-sondeo.md` §7: *"`POST /v1/events/ticket` (B90, sin Bearer) →
  401 `Not authenticated` vía curl (en el barrido urllib cerró la
  conexión; artefacto del cliente, ver §10)"*. El `.body`/`.status`
  urllib (`NO_RESPUESTA`, `RemoteDisconnected`, 0 B, 683 ms) es un
  artefacto del cliente urllib, NO el comportamiento del backend.
- `resultados_backend.json` / `resultados_extra.json`: mismo 401/40 B.

### Contrato v8 (B90) — `../dexter-forense/v8-work/contrato/contrato.json`

- Estado: **inferido** (no observado en tráfico v3: `observado_trafico_v3: null`).
- El cliente llama con `Authorization: Bearer <token de sesión Clerk, via
  getToken()>` + `X-API-Key` + `X-Client-Timezone` + `Content-Type:
  application/json`; cuerpo `{}`; lee `ticket` (string) y lo usa como
  query de `GET /events`.
- Tratamiento de errores del cliente (`index-DPvWmDWj.js:24264`, `nCe`):
  `!ok` → registra `ticket_failed {status}` y devuelve null (reintento
  del SSE); sin token → `ticket_no_token`; excepción → `ticket_error`.
  Sin ticket no hay stream. **El contrato v8 NO documenta el 401 de B90
  como tal** (es inferido del cliente); el 401/40 B viene del sondeo,
  no del contrato.

### Contexto B91 — `GET /v1/events?ticket=` (ya reproducido en el clon)

- Ticket inventado → **401, 0 B** (B91a, `respuestas/sse/B91a-*.status`).
- Sin ticket → **400, 234 B**, `VALIDATION_FAILED /ticket` (B91b).
- Stream 200 real con ticket válido: **NO VERIFICADO** (requiere sesión Clerk).

### NO VERIFICADO (real, sin sesión no se puede saber más)

- Qué devuelve el real con Bearer válido + cuerpo inválido (¿400? ¿200 con
  ticket?): sin sondeo con sesión, imposible. El handler del clon no
  valida el body en absoluto (ver §2); eso es una reconstrucción, no un
  hecho observado.
- Si el real exige `device_id` en el body de B90: el cliente envía `{}`.

---

## 2. Comportamiento actual del clon (verificado EN VIVO hoy, 2026-12-06)

Sonda propia con `muse.exec` en primer plano: `server.py` arrancado dos
veces con DB temporal en `/tmp` (`/tmp/b90-dev.db`, `/tmp/b90-strict.db`,
borradas tras la sonda), puertos 18191 (dev) y 18192 (strict),
`--ota-dir datos/ota`. Ambos servidores **parados al final** (`rc=-15`
tras `terminate()`); puertos 18191/18192 confirmados libres; 0 procesos
`server.py` restantes.

### 2a. Modo dev (sin `STRICT_AUTH`) — emite ticket sin sesión

```
POST /v1/events/ticket {}            → 200, 55 B, {"ok":true,"ticket":"a3ffeaff0f3af49a70ba8c2ccf1a5def"}
POST /v1/events/ticket {} + Bearer falso → 200, 55 B, {"ok":true,"ticket":"cf7820e5044e8491024eb304c7bf7e96"}
POST /v1/events/ticket (sin body)    → 200, 55 B, {"ok":true,"ticket":"3f5464095e22101533fe0b2724564e8d"}
```

- Handler `server.py:1183-1191` (en `_especial`, eid `B90`):
  `payload, _ = self._read_json()` (el resultado se ignora salvo
  `device_id` opcional), `ticket = secrets.token_hex(16)` (32 hex),
  `INSERT INTO tickets_sse(ticket, device_id)`, `_send_json(200,
  {"ok": True, "ticket": ticket})`. **No valida nada**: ni Bearer, ni
  body, ni `device_id`. El ticket queda persistido y abre el SSE local
  (`GET /v1/events?ticket=…` → 200 `text/event-stream`, test_17).
- Cabeceras dev: `x-api-version: v1` + `x-request-id` presentes (v6).

### 2b. Modo `STRICT_AUTH=1` — YA devuelve 401 (verificado en vivo)

```
POST /v1/events/ticket {}            → 401, 40 B, {"error":"Not authenticated","ok":false}
POST /v1/events/ticket {} + Bearer falso → 401, 40 B, {"error":"Not authenticated","ok":false}
POST /v1/events/ticket (sin body)    → 401, 40 B, {"error":"Not authenticated","ok":false}
```

- El gate ya existe y B90 ya está cubierto, sin que este bloque tenga que
  añadir nada:
  - `server.py:841-850` — el check STRICT_AUTH corre **antes que nada**
    (antes de validación y de `_especial`): `strict.check(eid,
    self.headers.get("Authorization"))` → si no es `None`, `_send_json(r[0],
    r[1])` y `return`. Comentario en el código: *"sin Bearer valido estos
    158 endpoints devuelven 401 sea cual sea el body"*.
  - `auth/401-observados.json:156` — `"B90": "not_authenticated"`,
    variante `{"error": "Not authenticated", "ok": false}` (líneas 174-177).
    Tabla: 158 ids (109 `not_authenticated`, 40 `not_auth_caps_msg`, 8
    `unauthorized`, 1 `not_auth_caps`); B91 excluido a propósito (el SSE
    ya gestiona su 401 0 B en `server.py:1425`).
  - `auth/auth_strict.py:check()` — exige JWT Clerk RS256 válido
    (`verificar_jwt`: `alg` RS256, `kid` en JWKS observado, firma
    PKCS#1 v1.5, `exp` obligatorio, `iss == https://clerk.dexterai.org`);
    sin token / malformado / firma inválida / expirado / `iss` distinto
    → `(401, cuerpo_de_la_tabla)`.
- **Diferencia restante (byte-level, no semántica)**: el cuerpo del clon
  es `{"error":"Not authenticated","ok":false}` — mismo objeto JSON,
  misma longitud (40 B), **distinto orden de claves** que el real
  (`{"ok":false,"error":"Not authenticated"}`). sha256 clon
  `7593f8da58cacc334ec9873c052a707823d3ce2d57a43b13cd67e5f3000fb0c9`
  ≠ real `6a18b1b8…`. Causa: las 4 variantes de `401-observados.json`
  (líneas 164-182) están guardadas `error`-first; `_send_json`
  (`server.py:677-680`) serializa con `json.dumps(…, separators=(",", ":"))`
  en orden de inserción del dict, así que emite `error` primero.
  - Alcance: NO es solo B90. Muestreo de los `.curl-body` reales:
    **33/33** ficheros con variante de la tabla difieren SOLO en el
    orden de claves (25 `not_authenticated`, 8 `not_auth_caps_msg`, 0
    `error`-first); `resultados.json` confirma `ok`-first también para
    `unauthorized` (`{"ok":false,"error":"UNAUTHORIZED"}`) y
    `not_auth_caps` (B259). El real emite **siempre `ok` primero**.
  - La propia doc del clon ya lo describe `ok`-first
    (`auth/README-auth.md:31`: `` `{"ok":false,"error":"Not authenticated"}` ``)
    — el JSON contradice la doc.
- Cabeceras del 401 strict del clon: `x-api-version: v1`,
  `x-request-id` UUIDv4 (v6), `Content-Type: application/json;
  charset=utf-8`, `Content-Length: 40`. Divergencias deliberadas que se
  mantienen (v6): `Server: DexterClon/1.0` (no impersonar
  `railway-hikari`), cabecera extra `X-Dexter-Clon`, sin `x-ratelimit-*`
  (causa NO VERIFICADA), sin `x-railway-*`/`x-hikari-trace` (plataforma).
  El `x-ratelimit-limit: 600 / remaining: 598 / reset: 42` del real en
  B90 NO se propone reproducir (bloque 4 de ENTRADA-v7, aún abierto).

### 2c. Con Bearer válido — NO VERIFICADO en vivo

- Recorrido de código: con JWT válido `check()` devuelve `None` y la
  request sigue a `_especial` → B90 emite el ticket local (mismo
  comportamiento dev). No se pudo probar en vivo: no hay JWT Clerk real
  (sin cuenta de javier; el JWKS observado solo verifica, no firma).
- El token dev de `/__clon/dev-login` (`dev-<hex>`) **NO** pasa el gate
  strict: `check()` solo acepta JWT RS256 verificable contra el JWKS
  Clerk; no hay bypass para dev-tokens. (Consecuencia para el test
  propuesto: en strict no se puede obtener un "Bearer válido" sin firmar
  un JWT de prueba; ver §4.)

### 2d. Divergencia deliberada en modo dev (se mantiene, no se parchea)

Sin flag, B90 emite tickets sin sesión. Es el diseño documentado desde
v3 (`auth/auth_strict.py` docstring: *"Sin `STRICT_AUTH=1`… el clon se
comporta exactamente como en v2 (modo desarrollo, sin verificación
JWT)"*), y es **necesario** para el uso local: `test_14` (B90 con
`{"device_id": "e"*32}` espera ruta reconocida) y `test_17` (SSE con
ticket: POST ticket → 200 → `GET /events?ticket=` → 200) dependen de
emitir tickets sin auth en la suite principal. Cambiar el modo dev
rompería ambos y dejaría el SSE local sin forma de probarse. Por eso el
parche propuesto (§3) NO toca el comportamiento dev.

---

## 3. Parche propuesto

### 3a. Único cambio necesario: reordenar las 4 variantes de `auth/401-observados.json`

**No hay parche de `server.py` que proponer**: el dispatch ya aplica el
gate strict a B90 ( §2b). El cambio es solo de datos, en
`auth/401-observados.json`, líneas 164-182. Tras él, `_send_json`
emitirá byte-exactos los 401 strict de los 158 endpoints, incluido B90
(sha256 `6a18b1b8…`).

```diff
--- a/auth/401-observados.json
+++ b/auth/401-observados.json
@@ -164,22 +164,22 @@
  "variantes": {
   "not_auth_caps": {
-   "error": "NOT_AUTHENTICATED",
-   "ok": false
+   "ok": false,
+   "error": "NOT_AUTHENTICATED"
   },
   "not_auth_caps_msg": {
-   "error": "NOT_AUTHENTICATED",
+   "ok": false,
+   "error": "NOT_AUTHENTICATED",
-   "message": "NOT_AUTHENTICATED",
-   "ok": false
+   "message": "NOT_AUTHENTICATED"
   },
   "not_authenticated": {
-   "error": "Not authenticated",
-   "ok": false
+   "ok": false,
+   "error": "Not authenticated"
   },
   "unauthorized": {
-   "error": "UNAUTHORIZED",
-   "ok": false
+   "ok": false,
+   "error": "UNAUTHORIZED"
   }
  }
 }
```

Efecto verificado por razonamiento (no aplicado, lo aplica el coordinador):

- B90 strict sin Bearer → `401`, cuerpo byte-exacto
  `{"ok":false,"error":"Not authenticated"}` (40 B, sha256 `6a18b1b8…`).
- Mismo efecto para los otros 157 ids de la tabla (mismo orden `ok`
  primero en el real para las 4 variantes).
- Sin riesgo de regresión en los tests existentes: `test_35`
  (`tests/test_server.py:717-795`) y `test_ejemplos_puntuales`
  (`auth/test_auth_strict.py:230-235`) comparan **dicts** (orden
  insensible); `test_variantes_reparto`
  (`auth/test_auth_strict.py:219-228`) usa `json.dumps(v, sort_keys=True)`
  (orden insensible). Ningún test compara bytes crudos de un 401 strict.
- No toca `server.py`, ni `auth_strict.py`, ni la tabla de 158 ids, ni
  el modo dev.

### 3b. Lo que NO se propone (y por qué)

- **Ningún cambio en el dispatch de `server.py:841-850` ni en el
  handler B90 (`server.py:1183-1191`)**: el gate ya cubre B90 con el
  cuerpo exacto (salvo orden de claves, §3a).
- **No forzar 401 en modo dev**: rompería `test_14`/`test_17` y el SSE
  local; la divergencia dev es deliberada y documentada (§2d).
- **No añadir `x-ratelimit-*` al 401 de B90**: causa NO VERIFICADA
  (bloque 4 de ENTRADA-v7); el real lo emite en B90 (`limit: 600`),
  pero sin regla reproducible no se inventa.
- **No validar el body de B90 con Bearer válido**: sin sondeo con
  sesión, cualquier 400 sería inventado.

---

## 4. Test que lo cubriría (propuesto, no escrito)

Nuevo `test_40_b90_ticket_strict_401_byte_exacto` en
`tests/test_server.py`, siguiendo el patrón de `test_35` (servidor
aparte con `STRICT_AUTH=1`, DB temporal, puerto libre, `terminate()` al
final):

1. **Strict, sin Bearer**: `POST /v1/events/ticket {}` →
   `status == 401`, `raw == b'{"ok":false,"error":"Not authenticated"}'`
   (comparación de **bytes**, no de dict), `len(raw) == 40`,
   `hashlib.sha256(raw).hexdigest() ==
   "6a18b1b897759a4df3c5fceb7005bffc8ebdebb8c9cddc0c6d5ce90d60581bfe"`,
   `x-api-version == "v1"`, `x-request-id` con formato UUIDv4.
2. **Strict, Bearer falso** (`Bearer falso.falso.falso`): mismo 401
   byte-exacto (cubre "sin Bearer válido", no solo "sin Bearer").
3. **Dev (suite principal), sin Bearer**: `POST /v1/events/ticket
   {"device_id": "e"*32}` → `200`, `ticket` de 32 caracteres hex
   (documenta la divergencia deliberada dev; ya cubierto en parte por
   `test_14`/`test_17`, pero sin aserción de forma del ticket en
   `test_14`).
4. **Opcional (solo si el coordinador quiere cubrir el orden en toda la
   tabla)**: barrido strict de 1 endpoint por variante (`not_authenticated`
   → B90, `not_auth_caps_msg` → B100, `unauthorized` → B03,
   `not_auth_caps` → B259) con comparación de bytes contra los cuerpos
   reales del sondeo. No barrer los 158 en este test (lento; el reparto
   ya lo cubre `test_variantes_reparto` a nivel dict).
5. **NO incluible**: strict con Bearer **válido** → 200 con ticket.
   Imposible sin firmar un JWT RS256 con la clave privada de Clerk (que
   no existe en el material) o sin un JWT real de javier. Queda como
   NO VERIFICADO; el recorrido de código (§2c) es la única garantía.

Tras aplicar §3a, la suite esperada sigue siendo 91/91 + `test_40`
(92/91 en el conteo viejo; el coordinador renumera). `test_35` debe
seguir en verde sin cambios.

---

## 5. Resumen para el coordinador

| Pregunta | Respuesta |
|---|---|
| ¿El real devuelve 401 sin Bearer en B90? | Sí: **401, 40 B, `{"ok":false,"error":"Not authenticated"}`**, sha256 `6a18b1b8…` (curl-reprobe; el `NO_RESPUESTA` urllib es artefacto del cliente). |
| ¿El clon con `STRICT_AUTH=1` ya lo hace? | Sí, verificado en vivo: **401, 40 B**, mismo objeto JSON. Falta solo el orden de claves (byte-exactitud). |
| ¿El clon en dev lo hace? | No: **200, 55 B, ticket local** — divergencia deliberada, se mantiene (tests 14/17 + SSE local). |
| ¿Parche en `server.py`? | **Ninguno necesario.** El gate strict (`server.py:841-850`) ya cubre B90; B90 ya está en la tabla 401 (`401-observados.json:156`). |
| ¿Parche propuesto? | Reordenar las 4 variantes de `auth/401-observados.json:164-182` a `ok`-first (diff en §3a). Cubre los 158 endpoints strict, no solo B90. |
| ¿Test? | `test_40` (§4): strict 401 **byte-exacto** + Bearer falso + dev 200 documentado. Bearer válido strict: NO VERIFICABLE sin JWT real. |
