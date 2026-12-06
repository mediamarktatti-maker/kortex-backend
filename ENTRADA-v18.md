# ENTRADA-v18 — siguiente bloque del clon Dexter (orden de javier: nunca parar hasta el clon idéntico)

Fecha: 2026-12-06. Estado: **v17 entregada y verificada** (98/98 tests;
puerta global X-API-Key + catch-all NestJS + exención SSE; replay
strict 273/3/2/18 sin regresión; Clerk públicos segunda ventana:
JWKS sin rotación, environment byte-idéntico, bundle 5.125.12).
`server.py` md5 `621bbd05…`, VERSION `dexter-clon-backend-v17`.
Leer antes: `informe-v17.md` entero, `raiz-backend-v17.md`,
`clerk-publico-v17.md`.

## Orden de impacto (atacar en este orden; si un bloque se cierra como imposible, documentarlo con evidencia y pasar al siguiente)

### 1. Sesión del cliente packed contra el clon v17 (puerta de clave, regresión de integración)
Como V10/V12/V15: 180 s, feed `.../prod`, sin login. **Novedad
v17: el clon ahora tiene puerta de clave.** Dos pasadas:
(a) sin `DEXTER_CLON_API_KEY` (presencia basta: el cliente envía
su clave fallback embebida y debe pasar igual que en V15);
(b) con `DEXTER_CLON_API_KEY` = clave real cargada **solo en
memoria/entorno del proceso** vía el helper del sondeo
(`get_api_key()` de `dexter-forense/captura-total/sondeo-backend/sondeo.py`;
valor nunca impreso ni escrito en ningún fichero): el cliente debe
pasar la validación exacta y reproducir el patrón conocido
(manifiesto OTA ×2 con `main_mismatch`, 1 access/status 48 B,
silencio ≥179 s, 1 ui-updates 200). Verificar además que el log del
clon sigue siendo 1 línea por petición y que no aparece ningún 401
`MISSING_API_KEY`/`INVALID_API_KEY` en la sesión. Si hay
desviación, proponer parche (sin aplicar: lo aplica el
coordinador). Lecciones: arrancar el clon en primer plano de
`muse.exec` (nunca `nohup … &`); el run-sesion hace `cd` al
directorio de v3 para que la ruta de `.env.local` no varíe;
renombrar `NOMBRE="V12-passthrough"` a `V18-passthrough` al
adaptar el script (cosmética heredada en v15).

### 2. Auditoría de los endpoints sin sondeo que quedan (R01, R02, T02, U01, U02, U04, U05)
Leer primero qué son en el contrato v8 (`spec/` y
`endpoints-estado.json`): método, ruta, call site en el cliente.
U01/U02/U04/U05 ya se cubren en los checks del feed R2 (verificar
que siguen cubiertos, no re-sondear sin necesidad). R01/R02 son
realtime WS (hosts externos OpenAI/xAI; sin claves no hay sesión):
documentar qué handshake se puede observar sin clave y qué no, sin
inventar. T02 (telemetría): si es un GET/POST público sondeable sin
sesión, sondarlo con el método del sondeo; si exige sesión, dejarlo
documentado. Si algo es reproducible en local con evidencia,
proponer parche (sin aplicar). C02/C04 (POST Clerk) quedan
**bloqueados por aprobación expirada** (ver informe-v17 §bloque 2):
no reintentarlo en este bloque salvo ventana con aprobación
vigente; solo registrar el bloqueo.

### 3. Clerk login real (solo con la cuenta de javier)
Sin su cuenta no se puede avanzar. Cuando la tenga: verificar el flujo
Clerk completo contra el clon en modo STRICT_AUTH (token real →
endpoints protegidos con datos del clon; nunca datos reales del
usuario). Con él se cierran de golpe: B90 con Bearer válido, los 27
S200 con sesión (rama incondicional del clon: divergencia potencial
anotada en v7), `POST /v1/events/ticket` con Bearer válido en strict,
SSE 200 con ticket válido (cabeceras del stream, extrapoladas en v6/v8),
token Clerk real de punta a punta.

### 4. Docker `compose up` en máquina con Docker funcional
En esta VM es terminal (`setns` bloqueado; evidencia en
`docker/README-docker.md`). En una máquina con Docker: `docker compose
up`, healthcheck, persistencia SQLite y suite completa contra el
contenedor. Actualizar `docker-compose.yml` solo si el test real lo
exige.

### 5. Voz/STT/TTS real (solo con claves de javier)
Cuando ponga `OPENAI_API_KEY` / `INWORLD_API_KEY` / `XAI_API_KEY`: probar
el puente `realtime/` contra los proveedores reales (handshake WSS,
`session.updated`, audio PCM 24 kHz, NDJSON Inworld), B109 de punta a
punta con el cliente packed (acuñación real + WS con la efímera →
`session.created`), y el turno B97 completo. Con la clave xAI real se
cierra también la forma `{value, expires_at}` de la efímera (nunca se
llamó a `api.x.ai`).

## Nota: línea 429 CERRADA (recomendación v16)
No se lanza un tercer intento de observación del 429 salvo orden
expresa de javier de escalar el volumen o de encontrar un modo de
fijar instancia. La forma inferida del cliente
(`retry_after_ms`/`reason`) queda NO VERIFICADA y la divergencia
conocida del clon (un solo bucket por patrón) sigue anotada desde v9.

## Reglas (las de siempre)
- `/tmp` es tmpfs de 512 MB: NUNCA extraer ni verificar ZIPs ahí.
- Todo en primer plano de `muse.exec` (nunca `setsid nohup … &`); servidores con PID guardado, SE PARAN
  al final, puertos libres confirmados. En sesiones de cliente: el
  `run-sesion` hace `cd` al directorio de v3 para que la ruta de
  `.env.local` no varíe entre sesiones (lección v10).
- Precisión total; lo no verificado se marca NO VERIFICADO, nunca se inventa.
- Nunca imprimir valores de secretos/tokens/keys. La clave fallback
  real solo existe en memoria (helper del sondeo) o en el entorno del
  proceso que la usa; nunca en ficheros, informes ni chat.
- `tools/build.py` NO se ejecuta sin revisar: regenera `endpoints-estado.json`
  desde `spec/` (estado v1, obsoleto); el estado v2+ se mantiene a mano.
- NO editar el mismo archivo en paralelo entre dos trabajadores (lección
  v6: dos ediciones paralelas a `realtime.py` se pisaron y hubo que
  re-aplicar una). Un archivo, un editor a la vez.
- Los trabajadores PROPONEN el parche (informe + diff); lo aplica el
  coordinador. Nunca dos trabajadores editando `server.py` a la vez.
- Verificar con `grep` la unicidad del ancla antes de editar bloques
  repetidos (lección v8: un edit con old_text duplicado cayó en
  `do_OPTIONS` en vez de en el SSE-200).
- Una marca interna en una tabla de datos que se serializa al cable
  debe filtrarse al emitir (lección v11: `"ausente": true` salió en
  el cuerpo de B44 hasta que `_validar()` lo filtró). Y una
  simulación solo valida los cuerpos que ejercita: un parche de
  validación debe pasar también los tests con otros cuerpos
  (lección v11: el parche amplio P1 rompió test_18/test_30).
- Un fix de ruido de log NO debe cambiar el cable: verificar con la
  suite completa y con una sonda en cable antes y después (lección v12).
- Un drenaje de cuerpo no leído NO cambia el cable (solo consume
  bytes ya enviados); cerrar la conexión sí lo haría (lección v13).
- Una puerta global no es universal: las rutas con auth propia en la
  query (SSE/ticket) pueden estar exentas; verificar cada familia
  contra el sondeo antes de cerrar la lista de exenciones (lección v17:
  el primer parche sin exención SSE rompió B91a/B91b en el replay).
- Al terminar v18: `informe-v18.md`, `ENTRADA-v19.md`, ZIP
  `~/workspace/your_files/dexter-clon-backend-v18-20261206.zip` verificado
  (`unzip -t` + md5, `zipfile` en memoria), v1–v17 y captura-total intactos
  (salvo correcciones de datos documentadas como en v10/v11/v12).
