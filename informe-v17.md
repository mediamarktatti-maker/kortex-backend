# Dexter clon backend — v17 (2026-12-06)

**RECONSTRUIDO, no el backend real.** v17 cierra el mayor hallazgo
de fidelidad desde v8: el backend real tiene una **puerta global de
`X-API-Key` previa al router**. Base: v16 (299 endpoints, 97/97).
**Tests: 98/98 PASS, 0 FAIL** (46 servidor + 28 realtime + 24
STRICT_AUTH; nuevos `test_46` y `test_10`/`test_14` actualizados).
`server.py` md5 **`621bbd05035a38f5253b557aed24a7f0`** (sha256
`23ac7655…`); `VERSION` = `dexter-clon-backend-v17`.

## Bloque 1 — Raíz del backend real: DIVERGE con evidencia, parche APLICADO

Informe del trabajador: `raiz-backend-v17.md`. Verificado en vivo
por el coordinador antes de parchear (6/6 casos, byte a byte).

La raíz del host real (`dexter-backend-prod.up.railway.app`) no da
ni el 404 NestJS ni la landing: hay una **puerta global de
`X-API-Key` previa al router** (y al método):

- **Sin clave**: `GET /` y `GET /test` → **401, 38 B,
  `{"ok":false,"error":"MISSING_API_KEY"}`**, sha `d0161c4b…` —
  igual en rutas existentes (controles B01 `/v1/me`, B89
  `/v1/access/status`) que inexistentes.
- **Clave inválida** (`X-API-Key: test`): **401, 38 B,
  `{"ok":false,"error":"INVALID_API_KEY"}`**, sha `cdf0999b…`.
- **Con la clave fallback real** (solo en memoria vía el helper del
  sondeo, valor nunca impreso ni escrito): `GET /` → **404 NestJS
  72 B, sha `91d4e3c2…` (byte-idéntico a W07c)**; `GET /test` →
  **404 NestJS 76 B, sha `7eb58f6c…` (byte-idéntico a W07b/W07d)**;
  `GET /no-existe` → **404 NestJS 81 B, sha `6ff7b741…`** —
  generaliza a toda ruta desconocida.
- **`/health` es EXENTO**: 200, 72 B sin clave, mismo
  `release: 8effdc3` que sirve el clon.

Verificación del coordinador (curl, 6 casos, clave real solo en
memoria): `/` sin clave 401/38 B `d0161c4b`; `/` con `test`
401/38 B `cdf0999b`; `/health` sin clave 200/72 B; `/` con clave
real 404/72 B `91d4e3c2`; `/test` con clave real 404/76 B
`7eb58f6c`; `/no-existe` con clave real 404/81 B `6ff7b741` —
**6/6 byte-idénticos** al informe del trabajador.

### Parche aplicado (P1 + P2, propuesto por el trabajador)

- **P1 — Puerta `X-API-Key` global al inicio de
  `_dispatch_inner`**, antes de `_route()`: sin cabecera (o vacía)
  → 401 `MISSING_API_KEY` (38 B), con `x-api-version` +
  `x-request-id` y `ratelimit=False` (sin `x-ratelimit-*`, como el
  real). Con cabecera y `DEXTER_CLON_API_KEY` definida en entorno,
  si no coincide (`hmac.compare_digest`) → 401 `INVALID_API_KEY`
  (38 B). La validez **solo** se comprueba si la variable está
  definida: el valor real nunca se escribe en ficheros (mismo
  patrón que `OPENAI_API_KEY`/`INWORLD_API_KEY`/`XAI_API_KEY`).
  Sin ella, solo se exige presencia; la rama `INVALID_API_KEY`
  queda inactiva hasta que el operador la defina. Exenciones:
  `/health` (observado), `/widgets/health`, feed R2 (`/updater/*`,
  `/prod/*`), superficies locales (`/__clon/*`, `/v1/local/*`);
  `do_OPTIONS` no pasa por `_dispatch_inner` (preflight sin
  puerta: NO VERIFICADO en el real).
- **P2 — Catch-all raíz → 404 NestJS**: la rama `else` de ruta no
  encontrada fuera de `/v1/` usa ahora `_ruta_no_existe` (misma
  llamada que la rama `/v1/`). `_not_found()` (133 B
  `ruta_no_encontrada`) queda solo para las superficies locales.
- **Corrección del coordinador — `/v1/events` exento**: el primer
  replay tras el parche cayó de 273 a 271 EXACTO (B91a/B91b). Causa:
  la sonda SSE original no enviaba `X-API-Key` (EventSource no
  puede enviar cabeceras propias) y el real devolvió 401 0 B
  (ticket malo) y 400 234 B (sin ticket), no `MISSING_API_KEY`.
  El ticket de la query es la autenticación del SSE. Se añadió
  `/v1/events` a las exenciones; el replay volvió a **273 EXACTO /
  3 CLASE / 2 DIVERGENTE (T01, T04) / 18 NO_COMPARABLE** (dev
  115/3/160/18) — idéntico a v11/v13/v14/v15/v16, sin regresión.
  Lección registrada en ENTRADA-v18: una puerta global no es
  universal — las rutas con auth propia en la query (SSE/ticket)
  pueden estar exentas; verificar cada familia contra el sondeo
  antes de cerrar la lista de exenciones.

### Impacto en tests (resuelto al aplicar)

- `req()`/`jreq()`: cabecera por defecto `X-API-Key: test`
  (parámetro `con_clave=False` para omitirla); los helpers locales
  de test_35 (`q`), test_38 (`q`), test_40 (`raw_post`) y test_42
  (`req`) también la envían (corregidos antes de la primera pasada
  de la suite, por eso no figuran entre los 3 fallos de esa pasada).
- `test_10`: `/no-existe` → 404 NestJS 81 B exacto.
- `test_14`: la guarda de fall-through pasa de
  `error == "ruta_no_encontrada"` a mensaje `Route …` de
  `_ruta_no_existe`, con whitelist de los 6 router-404
  documentados (B09/B61/B209/B186/B121/B178), que lo devuelven por
  call site explícito en `_especial` porque el backend real
  tampoco los tiene. (Sin la whitelist, test_14 fallaba con esos 6.)
- `test_44`/`test_45`: las peticiones crudas (http.client, socket)
  envían `X-API-Key: test`.
- Nuevo `test_46` (puerta): sin clave → 401 `MISSING_API_KEY`
  38 B en `/no-existe` y `/v1/me`, sin RL; `/health` exento sin
  clave → 200/72 B; `/v1/events` exento sin clave → 400/234 B y
  401/0 B con ticket malo; con clave → 404 NestJS 72 B en `/`;
  servidor aparte con `DEXTER_CLON_API_KEY=clave-de-prueba-v17`:
  sin clave → `MISSING_API_KEY`, clave `test` → `INVALID_API_KEY`
  38 B, clave correcta → 404 NestJS 72 B.
- `run_tests.py:71` y la docstring de test_14 actualizadas
  (`ruta_no_encontrada` → catch-all NestJS).

### Verificación del parche en cable (coordinador, 12/12)

Clon v17 con `DEXTER_CLON_API_KEY` = clave real (solo entorno del
proceso, nunca a fichero): `/` sin clave 401/38 B `d0161c4b`;
`/test` sin clave 401/38 B; `/v1/me` sin clave 401/38 B; `/` con
`test` 401/38 B `cdf0999b`; `/` con clave real 404/72 B `91d4e3c2`;
`/test` con clave real 404/76 B `7eb58f6c`; `/no-existe` con clave
real 404/81 B `6ff7b741`; `/health` sin clave 200/72 B; `/v1/me`
con clave real 200/24 B `eb034864`; `/widgets/health` sin clave
200/81 B; `/v1/events` sin clave 400/234 B `a552f2c7`;
`/v1/events?ticket=test-ticket-0001` sin clave 401/0 B `e3b0c442`.
**12/12 byte-idénticos al real.**

## Bloque 2 — Endpoints Clerk públicos (C01–C06): segunda ventana, sin parche

Informe del trabajador: `clerk-publico-v17.md`. 9 sondas GET/POST
contra `clerk.dexterai.org`, sin Bearer, sin login, 1 req/s.

- **K01 JWKS: 200, 450 B, sha `5d8dd15b…` byte-idéntico** a
  `auth/jwks-observado.json` (3ª ventana: v5, v11, v17). **Sin
  rotación desde al menos el 2026-11-06.**
- **K02 environment: 200, 9.510 B crudo**, cuerpo redactado
  byte-idéntico al fixture de la caza (`c67d22d60e4b…`).
  `application_name Dexter`, producción, `test_mode false`,
  estrategias oauth Discord/Google/Twitch, `single_session_mode
  true`, Turnstile smart.
- **K03 clerk-js (C01): NUEVO, 200, 320.433 B**, bundle UMD real,
  versión **5.125.12** confirmada (`x-jsd-version`).
- **K07 /v1/client (C06): NUEVO, 200, 300 B** — Clerk acuña un
  cliente vacío sin sesión (no 401).
- **K08 /sign-in: NUEVO, 404, 19 B** texto plano (las páginas
  alojadas viven en `accounts.dexterai.org`).
- **K09 /oauth/authorize: NUEVO, 302, 74 B** → `continue`.
- **K04/K05/K06 (POST C02/C04): NO EJECUTADOS** — la aprobación
  requerida expiró antes de llegar al servidor (`.curl-headers`
  con solo la línea CONNECT del proxy; `FileNotFoundError` en
  `resultados-v17.json`). Quedan **NO VERIFICADO**, pendientes de
  una ventana con aprobación vigente. No se reintentaron en este
  bloque.
- **Parche: ninguno.** Clerk es otro host; el clon las trata
  correctamente como fuera de contrato (`externo_501`, 404 NestJS
  con clave / 401 `MISSING_API_KEY` sin clave tras el parche del
  bloque 1). Servir JWKS/environment/bundle en el host del backend
  sería fidelidad al host equivocado. STRICT_AUTH no necesita estas
  rutas (verifica JWT con el JWKS observado en fichero).

Verificado por el coordinador: 25 ficheros; 9 entradas (6 con
status, 3 con error); K01 450 B byte-idéntico a
`auth/jwks-observado.json`; K02 redactado 11.376 B sha `c67d22d60e4b`
byte-idéntico al fixture de la caza; K03 320.433 B, K07 300 B, K08
19 B, K09 74 B; comparación con el clon re-verificada contra el
`server.py` FINAL (md5 `621bbd05…`): jwks sin clave 401/38 B, con
clave 404/93 B; environment 404/86 B; `/v1/client` 404/81 B;
`/sign-in` 404/79 B — todo como informó el trabajador.
**Corrección a una afirmación del informe:** "0 ocurrencias de
`pk_live`/`sk_live`" es impreciso — el bundle K03 (SDK público de
Clerk) contiene 2 literales `pk_live` en código (`let
a="pk_live_";`, `e.startsWith("pk_live_")`), pero **0 valores de
clave reales** (ningún `pk_live_` + base64). No es una filtración;
son literales del SDK público.

## Cambios de código v17

- `server.py` md5 **`621bbd05035a38f5253b557aed24a7f0`**;
  `VERSION` = `dexter-clon-backend-v17`.
- P1 puerta `X-API-Key` + P2 catch-all NestJS + exención SSE
  `/v1/events`.
- `tests/test_server.py`: `req()`/`jreq()` con clave por defecto +
  `con_clave`; test_10, test_14 (guarda + whitelist 6 router-404),
  test_44, test_45 actualizados; nuevo test_46; helpers de
  test_35/38/40/42 con clave; docstring actualizada.
- `tests/run_tests.py`: texto del check de test_14 actualizado.
- Sin cambios en `schema.sql`, `endpoints-estado.json`, `auth/`
  (JWKS sin rotación), `realtime/`, `datos/`.

## Tests: 98/98 PASS, 0 FAIL

Suite completa tras aplicar el parche. Salida real en
`tests/RESULTADOS.md`. Incidentes durante la aplicación (todos
resueltos con evidencia): primera pasada 95/98 (test_14 por la
guarda demasiado estricta sin whitelist de los 6 router-404;
test_44/test_45 por peticiones crudas sin clave); replay
271/2→273/2 tras la exención SSE.

## Qué sigue NO VERIFICADO (lista honesta, acumulada)

- **429 real**: 0/346 en total; línea cerrada por recomendación v16
  (ver informe-v16). Forma `retry_after_ms`/`reason` inferida del
  cliente, NO VERIFICADA.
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
  el caso sin `Origin`). Comportamiento de la puerta ante `OPTIONS`
  con `Origin` (preflight): el real no se sondó con `Origin`; el
  parche deja `do_OPTIONS` fuera.
- Comportamiento de la puerta en rutas del feed R2 (`/updater/*`,
  `/prod/*`) y `/widgets/health` **en el host del backend**: son
  otros hosts/servicios; el parche las exime por ser otro servicio,
  no por sonda en este host.
- `GET /health` **con** clave válida: no sondado (exento en ambos
  casos por la evidencia sin clave).
- Validez de claves distintas de la fallback (p. ej. claves por
  cliente): el real distingue válida/inválida, pero qué valores son
  válidos más allá de la fallback es NO VERIFICADO.
- Rate-limit bajo la puerta: los 401/404 observados no llevan
  `x-ratelimit-*`; si la puerta consume bucket o no, NO VERIFICADO.
- Estabilidad temporal de los 27 S200 a largo plazo (cuatro
  ventanas: sondeo, v9, v14, v16 — todas 27/27).
- Clave exacta del bucket RL: por patrón (H1) vs por (patrón, edge)
  (H1b); ventana fija vs deslizante; reparto multi-instancia (el
  clon es un solo bucket por patrón).
- Límites de rutas sin RL observado.
- Los 9 endpoints del contrato sin sondeo que quedan (R01, R02,
  C02, C04, T02, U01, U02, U04, U05 — C01/C06 ya tienen segunda
  ventana en v17; C05 es IPC no HTTP; U01/U02/U04/U05 se cubren en
  los checks del feed R2) y los 18 NO_COMPARABLE del replay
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
- `GET /` y `GET /test` en el host real del backend: **CERRADO en
  v17** (puerta + 404 NestJS con clave). `s.ytimg.com/{ruta}`
  (W03, sin ruta concreta en el contrato).
- C02 (`POST /v1/client/sync`) y C04 (`POST /v1/verify`,
  `POST /v1/tickets/accept`) sin sesión: sin dato (aprobación
  expirada en v17; requieren ventana con aprobación vigente).
- C05 (IPC Clerk): no sondeable por HTTP por diseño. C03
  (`accounts.dexterai.org/user`): fuera de alcance (login).
- Estabilidad temporal de K03/K07/K08/K09: primera observación en
  v17; sin segunda ventana aún.

## Verificación del paquete

- ZIP: `~/workspace/your_files/dexter-clon-backend-v17-20261206.zip`
  (tamaño y md5 exactos en el informe de entrega al agente padre;
  no se imprimen aquí para no auto-referenciar el ZIP).
- `unzip -t` limpio + `zipfile` en memoria (sin extraer en /tmp).
- v1–v16 y captura-total re-verificados intactos por md5.
