# v17 bloque 2 — Endpoints Clerk públicos (C01, C02, C04, C05, C06): segunda ventana

Fecha: **2026-12-06, 13:07–13:08 UTC** (14:07–14:08 CET). Trabajador del
bloque 2 de `ENTRADA-v17.md`.
**`server.py` NO editado por este trabajador.** Ver §6: el md5 cambió
durante esta tarea por el parche del bloque 1 aplicado por el coordinador
(ver `raiz-backend-v17.md`); este bloque solo propone, no aplica.

## 0. Qué son C01–C06 (contrato v8, `spec/` + `endpoints-estado.json`)

`{frontendApi}` = `clerk.dexterai.org` (derivado de la clave publicable por
el SDK; confirmado en vivo). SDK `@clerk/clerk-js` **5.125.12** por defecto
en el bundle (`index-DPvWmDWj.js:11632`, `sxe = (e, t = "5.125.12")`).
Call sites en el cliente (ver `dexter-forense/backend-hunt/clerk-supabase/clerk.md`):

| ID | Método | Ruta (contrato) | Call site / rol |
|---|---|---|---|
| C01 | GET | `https://{frontendApi}/npm/@clerk/clerk-js@{version}/dist/clerk.{variante}browser.js` | Carga del SDK (`index-DPvWmDWj.js:11750`, `pxe`); variante vacía → `clerk.browser.js` |
| C02 | POST | `https://{frontendApi}/v1/client/sync?redirect_url={urlActual}` | Sincronización de cliente en flujos con redirect (`index-DPvWmDWj.js:206107-206113`); `redirect_url` real de la app: `dexter://sso-callback` |
| C03 | GET | `https://accounts.dexterai.org/user` | **Fuera de este bloque** (no es C01/C02/C04/C05/C06); páginas alojadas Clerk, no visitado |
| C04 | POST | `https://{frontendApi}/v1/verify` \| `https://{frontendApi}/v1/tickets/accept` | Verificación de factores / aceptación de ticket (flujo sign-in) |
| C05 | IPC | `clerk-oauth:open \| clerk-oauth:ready \| clerk-oauth:callback \| clerk-token:get \| clerk-token:set` | IPC main↔renderer (`src-main/main.js:77190-77154`); **no HTTP, no sondeable por red** |
| C06 | GET/POST | `https://{frontendApi}/v1/client/* \| /me/* \| /sign-in \| /sign-up \| /oauth/authorize \| /verify/* \| /factor-one \| /factor-two \| ...` | Superficie genérica de la Frontend API Clerk |

Estado en `endpoints-estado.json`: los 6 `inferido`, `externo_501`
(C05 `no_http`), `local: false`. El clon no sirve rutas Clerk
(`server.py:484-486`: grupo `clerk` → `_local_path` None, salvo W01).

## 1. Método (réplica de v16)

- Script: `clerk-publico-v17/sonda-clerk-v17.py` (curl, no urllib).
- Cabeceras `H_NOKEY` del sondeo: `Accept: application/json`,
  `User-Agent: Dexter/3.5.3 (Electron 30.5.1; Linux x86_64)`.
  **Sin Bearer, sin X-API-Key, sin login, sin tocar cuentas.**
- 1 req/s entre sondas, `--max-time 15`, parser de **última línea HTTP**
  (corrección v9/v10: línea `HTTP/1.1 200 Connection Established` del
  proxy + respuesta real).
- 9 sondas: K01–K09. Evidencia por sonda: `<slug>.curl-body` /
  `.curl-headers` / `.curl-meta` en `clerk-publico-v17/`, más
  `resultados-v17.json`.
- Redacciones (precedente caza del backend, 2026-12-05): en los
  `.curl-headers` se sustituyeron los tokens NEL de Cloudflare
  (`s=…`) y los valores de `set-cookie` por marcadores; en el cuerpo
  de K02 se redactaron `captcha_public_key`,
  `captcha_public_key_invisible`, `google_one_tap_client_id` y las
  URLs firmadas `img.clerk.com`. El sha256/tamaño del cuerpo **crudo**
  se registra en cada `.curl-meta` y en `resultados-v17.json`; ningún
  valor secreto se imprime en este informe. Verificación: 0 ocurrencias
  de `pk_live`/`sk_live` en los cuerpos guardados.

## 2. Resultados en vivo (6/9 con respuesta; 3/9 bloqueadas, ver §2.1)

| Sonda | Endpoint | Vivo v17 | Primera ventana (caza, 2026-12-05) | Veredicto |
|---|---|---|---|---|
| K01 | GET `/.well-known/jwks.json` | **200, 450 B**, sha `5d8dd15b38f6…` | 450 B, sha `5d8dd15b…` (v5/v11) | **ESTABLE, byte-idéntico** (3ª ventana: v5 10:41 UTC, v11 11:48 UTC, v17 13:07 UTC) |
| K02 | GET `/v1/environment` | **200, 9.510 B** crudo, sha `17a4a5089352…` | 200, 9.510 B | **ESTABLE, byte-idéntico tras redactar** (sha redactado `c67d22d60e4b…` = caza 2026-12-05) |
| K03 | GET `/npm/@clerk/clerk-js@5.125.12/dist/clerk.browser.js` (C01) | **200, 320.433 B**, sha `905c8681d8ec…` | Sin dato previo (solo versión en código) | **NUEVO, verificado** |
| K04 | POST `/v1/client/sync?redirect_url=dexter://sso-callback` (C02) | **SIN RESPUESTA — no ejecutada** | Sin dato | **NO VERIFICADO** (ver §2.1) |
| K05 | POST `/v1/verify` (C04a) | **SIN RESPUESTA — no ejecutada** | Sin dato | **NO VERIFICADO** (ver §2.1) |
| K06 | POST `/v1/tickets/accept` (C04b) | **SIN RESPUESTA — no ejecutada** | Sin dato | **NO VERIFICADO** (ver §2.1) |
| K07 | GET `/v1/client` (C06a) | **200, 300 B**, sha `14dc2c36f65c…` | Sin dato | **NUEVO, verificado** |
| K08 | GET `/sign-in` (C06b) | **404, 19 B**, sha `b16e15764b8b…` | Sin dato | **NUEVO, verificado** |
| K09 | GET `/oauth/authorize` (C06c) | **302, 74 B**, sha `15591e667f7c…` | Sin dato | **NUEVO, verificado** |

### 2.1 K04/K05/K06 — POSTs no ejecutados: aprobación requerida expirada

Las tres sondas POST fallaron antes de llegar al servidor: los ficheros
`.curl-headers` contienen solo la línea `HTTP/1.1 200 Connection
Established` del proxy (39 B), sin respuesta real, y `resultados-v17.json`
registra `FileNotFoundError(2)` en las tres. La ejecución solicitó una
aprobación que **expiró sin respuesta** (timeout), y la parte no aprobada
no se realizó. **No se reintentan en este bloque**: los POST a un servicio
externo requieren aprobación expresa vigente. Quedan como **NO VERIFICADO**,
pendientes de una ventana con aprobación concedida (o de orden expresa del
coordinador/javier). Lo que sí consta: C02/C04 son endpoints públicos sin
Bearer según el contrato y el código del cliente; su status/cuerpo sin
sesión sigue sin dato observado.

### 2.2 Detalle por sonda GET (cuerpos verificados en los `.curl-body`)

- **K01 JWKS (200, 450 B).** `cmp` byte-idéntico contra
  `auth/jwks-observado.json` (sha `5d8dd15b38f621635578ae578e68059768723bd22a72f5c6718f6f0d6acfc8a4`).
  1 clave RSA RS256, `kid ins_3F404ppXJ8eLkm7OVzoOnssJjwQ`, `e AQAB`.
  Cabeceras: `CF-Cache-Status: HIT`, `Cache-Control: public, max-age=14400`,
  `clerk-api-version: 2025-11-10`, `x-clerk-instance-id:
  ins_3F404ppXJ8eLkm7OVzoOnssJjwQ`. **Sin rotación desde al menos el
  2026-11-06 (30 días, 3 ventanas).** `auth/jwks-observado.json` sigue
  vigente; no se actualiza nada.
- **K02 environment (200, 9.510 B crudo).** `cmp` del cuerpo redactado
  contra `clerk-supabase/clerk-environment-redacted.json` de la caza:
  **byte-idéntico** (sha `c67d22d60e4b52a3b5b3d83e60716b6d8f5bdd112b0228b8dc9140000c782b5e`).
  Claves raíz: `auth_config, display_config, user_settings,
  organization_settings, fraud_settings, commerce_settings,
  api_keys_settings, maintenance_mode, client_debug_mode,
  partitioned_cookies, native_app_settings`. Valores confirmados
  (idénticos a la caza): `application_name Dexter`,
  `instance_environment_type production`, `test_mode false`,
  `maintenance_mode false`, `clerk_js_version "5"`, estrategias
  `oauth_discord/oauth_google/oauth_twitch`, primeros factores
  `google_one_tap, oauth_discord, oauth_google, oauth_twitch, password,
  ticket`, segundos factores `[]`, `single_session_mode true`,
  captcha Turnstile `smart`, `sign_in_url
  https://accounts.dexterai.org/sign-in`, organizaciones `enabled false`.
  Cabeceras: `Cache-Control: no-store`, `clerk-api-version: 2025-11-10`,
  `CF-Cache-Status: EXPIRED`.
- **K03 clerk-js (200, 320.433 B).** Bundle UMD real de Clerk.
  Cabeceras: `Content-Type: application/javascript; charset=utf-8`,
  `x-jsd-version: 5.125.12` (confirma la versión del bundle del cliente),
  `Cache-Control: public, max-age=31536000, s-maxage=31536000, immutable`,
  `ETag: W/"1218d-47c6c05ddc6d9c4e"`. Cuerpo: `!function(e,t){…}` UMD,
  `webpackChunk_clerk_clerk_js` al final; 2 ocurrencias del literal
  `5.125.12`. No se guarda versión distinta: el clon no sirve este
  fichero (host externo, CDN jsDelivr vía Clerk).
- **K07 /v1/client (200, 300 B).** Sin sesión ni cookies previas, Clerk
  acuña un cliente nuevo y lo devuelve:
  `{"response":{"object":"client","id":"client_…","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796562519574,"updated_at":1796562519574},"client":null}`
  (id de cliente efímero de esta sonda, no una credencial; no se
  reproduce íntegro). Respuesta con `set-cookie` (2, valores redactados
  en el fichero guardado) y `Cache-Control: no-store`. Es el
  comportamiento público sin sesión del FAPI: 200 con cliente vacío, no
  401.
- **K08 /sign-in (404, 19 B).** Cuerpo textual `404 page not found\n`
  (`Content-Type: text/plain; charset=utf-8`). Las páginas alojadas
  viven en `accounts.dexterai.org`, no en la Frontend API: en
  `clerk.dexterai.org/sign-in` no hay nada.
- **K09 /oauth/authorize (302, 74 B).** Cuerpo
  `<a href="https://clerk.dexterai.org/oauth/authorize/continue">Found</a>.`
  con `Location: https://clerk.dexterai.org/oauth/authorize/continue`
  (`Content-Type: text/html; charset=utf-8`). Sin parámetros, Clerk
  redirige al paso `continue` en vez de devolver 400.

## 3. Comparación con el clon (v14 + parche v17-bloque-1 aplicado durante la tarea)

El clon se levantó en el puerto 18091 (dos veces, parado al final;
puerto libre confirmado). Probado con y sin `X-API-Key`:

| Ruta equivalente en el clon | Clon sin clave | Clon con `X-API-Key: test` | Real (Clerk FAPI) | Veredicto |
|---|---|---|---|---|
| GET `/.well-known/jwks.json` | 401, 38 B `MISSING_API_KEY` | 404, 93 B `{"message":"Route GET:/.well-known/jwks.json not found","error":"Not Found","statusCode":404}` | 200, 450 B JWKS | **DIVERGE** (esperado: host distinto) |
| GET `/v1/environment` | 401, 38 B | 404, 86 B NestJS exacto | 200, 9.510 B | **DIVERGE** (esperado) |
| GET `/npm/@clerk/clerk-js@5.125.12/dist/clerk.browser.js` | 401, 38 B | 404, 122 B NestJS exacto | 200, 320.433 B JS | **DIVERGE** (esperado) |
| GET `/v1/client` | 401, 38 B | 404, 81 B NestJS exacto | 200, 300 B cliente vacío | **DIVERGE** (esperado) |
| POST `/v1/client/sync` | 401, 38 B | 404, 87 B NestJS exacto | NO VERIFICADO | **NO COMPARABLE** |
| GET `/sign-in` | 401, 38 B | 404, 79 B NestJS exacto | 404, 19 B `404 page not found` | **DIVERGE en forma** (NestJS vs texto plano Clerk) |
| GET `/oauth/authorize` | 401, 38 B | 404, 87 B NestJS exacto | 302, 74 B → `/oauth/authorize/continue` | **DIVERGE** (esperado) |

Lectura:

- **La divergencia es estructural, no un bug.** Clerk es otro host
  (`clerk.dexterai.org`, servicio Clerk/Cloudflare) y el clon emula el
  host del backend (`dexter-backend-prod.up.railway.app`, NestJS). En el
  backend real esas rutas tampoco existen: con clave válida el clon
  devuelve el 404 NestJS exacto observado en el backend real (B178,
  `/` 72 B, `/test` 76 B), que es la conducta correcta *para ese host*.
  Servir el JWKS, el environment o el bundle Clerk en el host del
  backend sería **inventar conducta en el host equivocado**.
- **STRICT_AUTH no necesita estas rutas.** Verifica JWT con el JWKS
  observado en fichero (`auth/jwks-observado.json`, byte-idéntico en
  esta 3ª ventana) y el issuer `https://clerk.dexterai.org`
  (`auth/auth_strict.py:59-61`). Nada de lo observado contradice esa
  configuración: misma `kid`, mismo issuer, `clerk_js_version 5`,
  instancia `production`.
- **K08 es el único caso de "misma forma, distinto cuerpo":** ambos
  lados dan 404, pero el clon da el JSON NestJS (79 B) y Clerk da texto
  plano (19 B). No es corregible en el clon sin romper su identidad de
  host: el 404 NestJS es lo que el backend real sirve en rutas
  desconocidas; el texto plano es propio del FAPI Clerk.
- **C05 (IPC):** sin equivalente HTTP. El clon lo tiene como `no_http`
  en el contrato; nada que comparar por red. El flujo SSO de escritorio
  (`dexter://sso-callback`, `clerk-token:get/set`, persistencia en
  `clerk-client-jwt.txt`) sigue sin implementación local, como está
  documentado desde v2.

## 4. Parche propuesto

**Ninguno para `server.py`.** Justificación con evidencia:

1. Todas las rutas Clerk son de otro host; el clon las trata
   correctamente como fuera de contrato (`externo_501`, 404 NestJS con
   clave / 401 `MISSING_API_KEY` sin clave tras el parche del bloque 1).
2. El JWKS observado sigue byte-idéntico: no hay rotación que propagar
   a `auth/`.
3. El environment confirma los parámetros que `auth_strict.py` ya asume
   (issuer, instancia, versión del SDK): sin cambios.
4. Reproducir cuerpos Clerk (JWKS 450 B, environment 9.510 B, bundle
   320.433 B, cliente vacío 300 B) dentro del clon exigiría servirlos en
   el host del backend, donde el real no los sirve. Sería fidelidad al
   host equivocado.

Lo que sí se propone (sin tocar código):

- **P1 (datos, no código):** conservar `clerk-publico-v17/` como
  segunda ventana: `K02-environment.curl-body` (redactado,
  byte-idéntico a la caza) es el fixture canónico del environment para
  futuros tests de integración; `K03-clerk-js.curl-body` (320.433 B)
  fija el bundle exacto del SDK 5.125.12.
- **P2 (seguimiento):** re-sondear K04/K05/K06 (POST C02/C04) en una
  ventana con aprobación vigente; sin ese dato, C02/C04 siguen
  `inferido` sin observación, como antes.
- **P3 (seguimiento):** si algún día se hace integración cliente↔clon
  con login real, la vía correcta es redirigir `clerk.dexterai.org` a
  nivel de hosts/DNS hacia un shim Clerk separado, nunca mezclar el
  FAPI en `server.py` del backend.

```diff
--- a/server.py
+++ b/server.py
@@
-# (sin cambios: el clon no sirve rutas Clerk; host externo, externo_501)
+# (sin cambios propuestos en este bloque)
```

## 5. Evidencia (25 ficheros en `clerk-publico-v17/`)

- `sonda-clerk-v17.py` (script de sonda, curl, H_NOKEY, 1 req/s).
- `resultados-v17.json` (9 entradas; 6 con status, 3 con error).
- Por sonda GET (6): `<slug>.curl-body` / `.curl-headers` (NEL y
  cookies redactados) / `.curl-meta` (status, bytes crudos, sha256
  crudo, duración, `curl_exit`).
- K04/K05/K06: solo `.curl-headers` (39 B, línea CONNECT del proxy) y
  su entrada de error en `resultados-v17.json` (sin `.curl-body` ni
  `.curl-meta`: la petición no llegó a ejecutarse).
- `clon-18091.log` (log del clon durante la comparación) y
  `clon-18091.pid` (PID usado para pararlo; proceso terminado, puerto
  18091 libre verificado).

## 6. Integridad de `server.py` — CAMBIÓ DURANTE ESTA TAREA (no por este trabajador)

- Al inicio del bloque (verificación previa a las sondas):
  md5 **`f73f9fb49934fa6a0d972e8b5a6b2048`**, VERSION
  `dexter-clon-backend-v14` (coincide con v16).
- Al final del bloque: md5 **`621bbd05035a38f5253b557aed24a7f0`**,
  mtime **2026-12-06 13:19:56 UTC**, tamaño 106.591 B, VERSION ya
  `dexter-clon-backend-v17` (`server.py:84`). Es un **segundo cambio
  durante la tarea** (el primero, 13:14:55 UTC, md5 `55d11a51…`,
  106.200 B): el coordinador sigue aplicando parches v17 en paralelo
  (esta segunda versión añade, entre otros, la exención SSE de
  `/v1/events`, `server.py:1053`). Este trabajador **no editó
  `server.py`** en ningún momento.
- Consecuencia para la comparación: las sondas al clon del §3 se hicieron
  **con la versión intermedia** (md5 `55d11a51…`, 13:14:55 UTC: 401 sin
  clave; 404 NestJS con clave), no con el v14 puro ni con la versión
  final 13:19:56 UTC. La comparación contra v14 puro (404, 133 B
  `ruta_no_encontrada` en `/` y `/test`, informe-v16 §1) queda
  sustituida por el nuevo comportamiento documentado arriba; la
  diferencia entre la versión intermedia y la final (exención SSE y
  resto) **no afecta a las rutas Clerk** del §3, pero el coordinador
  debe re-verificarlo al cerrar v17.
- `MD5SUMS.txt` sigue listando `f73f9fb4…` para `server.py`: **quedó
  obsoleto** con el parche del bloque 1 (lo debe actualizar el
  coordinador al cerrar v17).

## 7. Qué sigue NO VERIFICADO (este bloque)

- C02 (`POST /v1/client/sync`) y C04 (`POST /v1/verify`,
  `POST /v1/tickets/accept`) sin sesión: **sin dato** — las sondas no
  se ejecutaron por aprobación expirada (ver §2.1). Requiere ventana
  con aprobación vigente.
- C05 (IPC Clerk): no sondeable por HTTP por diseño.
- C03 (`accounts.dexterai.org/user`): fuera de este bloque; no visitado
  (prohibido login/formularios).
- Comportamiento de C02/C04 **con** sesión/ticket real: solo con la
  cuenta de javier (bloque 3 de ENTRADA-v17).
- Estabilidad temporal de K03/K07/K08/K09: primera observación en esta
  ventana; sin segunda ventana aún.
