# Dexter clon backend — v15 (2026-12-06)

**RECONSTRUIDO, no el backend real.** v15 es verificación sin
cambios de código: sesión del cliente packed contra el clon v14
(sin regresión). Base: v14 (299 endpoints, 97/97).
**Tests: 97/97 PASS, 0 FAIL** (re-ejecución, sin cambios).
`server.py` SIN CAMBIOS desde v14 (md5
**`f73f9fb49934fa6a0d972e8b5a6b2048`**); `VERSION` sigue
`dexter-clon-backend-v14` (precedente v4/v5/v9/v10/v12: las
versiones sin cambios en el servidor no suben VERSION).

## Bloque 1 — Sesión del cliente packed contra el clon v14: VERIFICADA, sin regresión

Informe del trabajador:
`cliente-local/sesion-v15/informe-sesion-v15.md`. Sesión
V15-passthrough, 180 s (2026-12-06 12:53:16–12:56:36 UTC), feed
`.../prod`, sin login, sin Clerk. **Sin regresión**: manifiesto
OTA ×2 (12:53:25.899 y 12:53:44.679 UTC, gap **18,780 s**, rango
de las 13 sesiones 18,27–19,50 s; modelo v4 confirmado exacto:
foco−`INe` = 1,220 s, en [0,85, 1,73]; gap predicho = medido
exacto), ambos → 200, 65.621 B; `main_mismatch` byte-idéntico al
real (`prod-20261121T053940Z-ef84e45`); `POST /v1/access/status`:
1× → 200, 48 B exactos, silencio ≥189 s; `POST
/v1/desktop/ui-updates`: 1× → 200 (224,8 ms) con el body real
completo (6 campos + `seen`/`main_mismatch`, 364 ficheros,
52.408.703 B) persistido en BD. `electron.log`: 113 líneas,
multiset idéntico a V4 y V12 (diff ordenado 0 líneas; vs V10 solo
la cosmética conocida de `.env.local`, ya cerrada en v12).
`proxy.ndjson`: 7 eventos, misma secuencia que V4/V10/V12. Cero
nuevas peticiones, cero nuevos errores, cero `GET /latest.yml` y
cero `GET /health` en la sesión. Sondas previas: manifiesto
65.621 B md5 `236079a2…`, `latest.yml` 357 B md5 `6295a226…`,
`access/status` inválido → 400 `bad_body` 31 B con RL 600/598/50,
`ui-updates {}` → 400 `VALIDATION_FAILED` 1.167 B sin RL,
OPTIONS sin `Origin` → 400, 404 NestJS 92 B — todas como en v12.
**Cambios v13/v14 verificados en vivo:** la sonda 404 NestJS dejó
1 línea en el log del clon (en v12 dejaba 3) — fix de log v13
confirmado; sonda nueva con cuerpo **chunked** a
`/v1/access/status` → 200, 48 B — `_read_body` v14 decodifica
chunked correctamente. Log del clon en la ventana de la sesión:
exactamente 5 líneas para 5 peticiones (1 línea/petición).
`renderer-ota/state.json` final idéntico a V4/V10/V12.

Verificado por el coordinador: `server.py` md5 intacto;
`electron.log` 113 líneas; `proxy.ndjson` 7 eventos;
`main_mismatch` presente (1 línea `[ota]`); BD de la sesión 1
`sesion_acceso` + 1 `evento_telemetria`; puertos 18083–86 libres.
**Parche: ninguno.** Nota de método (cosmética): el `sed` no
renombró el literal `NOMBRE="V12-passthrough"`, así que el
directorio de logs de esta sesión es `logs/V12-passthrough/`
dentro de `sesion-v15/`; para v16 renombrar a `V16-passthrough`
al adaptar el script (anotado en ENTRADA-v16).

## Cambios de código v15

Ninguno. `server.py`, `schema.sql`, `endpoints-estado.json`,
`auth/`, `realtime/`, `datos/` sin cambios.

## Tests: 97/97 PASS, 0 FAIL

Suite completa re-ejecutada sin cambios. Salida real en
`tests/RESULTADOS.md`.

## Qué sigue NO VERIFICADO (lista honesta, acumulada)

- **429 real**: no observada con 10 peticiones (límite 6 por bucket
  de instancia). Forma `retry_after_ms`/`reason` inferida del
  cliente, NO VERIFICADA. (Candidato v16: intento con más
  peticiones, tope 40, sin reintentos.)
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
- Estabilidad temporal de los 27 S200 a largo plazo (tres ventanas:
  sondeo, v9, v14 — todas 27/27).
- Clave exacta del bucket RL: por patrón (H1) vs por (patrón, edge)
  (H1b); ventana fija vs deslizante; reparto multi-instancia (el
  clon es un solo bucket por patrón).
- Límites de rutas sin RL observado.
- Los 15 endpoints del contrato sin sondeo (R01, R02, C01, C02,
  C04, C05, C06, T02, U01, U02, U04, U05, W03, W04, W07) y los 18
  NO_COMPARABLE del replay (hosts externos, timeouts, WS OBS).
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

## Verificación del paquete

- ZIP: `~/workspace/your_files/dexter-clon-backend-v15-20261206.zip`
  (tamaño y md5 exactos en el informe de entrega al agente padre;
  no se imprimen aquí para no auto-referenciar el ZIP).
- `unzip -t` limpio + `zipfile` en memoria (sin extraer en /tmp).
- v1–v14 y captura-total re-verificados intactos por md5.
