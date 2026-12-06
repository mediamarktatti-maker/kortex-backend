# ENTRADA-v19 — siguiente bloque del clon Dexter (orden de javier: nunca parar hasta el clon idéntico)

Fecha: 2026-12-06. Estado: **v18 entregada y verificada** (98/98 tests;
feed R2 actualizado a Dexter 3.5.4 + intake Sentry `200 {}` como el
real; sesión packed vs v17 sin regresión en dos pasadas; auditoría
sin sondeo cerrada: T02 sondado, R01/R02 documentados sin clave,
U04 cubierto, U05 sin URL; replay strict 272/3/3/18 — U01a diverge
solo porque la referencia del sondeo es 3.5.3 desactualizada).
`server.py` md5 `1ec336af…`, VERSION `dexter-clon-backend-v18`.
Leer antes: `informe-v18.md` entero, `sin-sondeo-v18.md`,
`feed-r2-v18.md`, `cliente-local/sesion-v18/informe-sesion-v18.md`.

## Orden de impacto (atacar en este orden; si un bloque se cierra como imposible, documentarlo con evidencia y pasar al siguiente)

### 1. Sesión del cliente packed contra el clon v18 (regresión de integración)
Como V10/V12/V15/V18: 180 s, feed `.../prod`, sin login. **Novedad
v18: el clon sirve el feed 3.5.4 y el intake Sentry responde
`200 {}`.** El cliente es 3.5.3: contra el feed real hoy recibiría
`update-available` (3.5.4) — en Linux sin AppImage no pide
`latest.yml`, así que la sesión debe seguir igual (manifiesto OTA
×2 con `main_mismatch`, 1 access/status 48 B, silencio ≥179 s,
1 ui-updates 200). Verificar que no aparece ningún comportamiento
nuevo por el cambio de feed y que el log del clon sigue siendo 1
línea por petición. Si hay desviación, proponer parche (sin
aplicar: lo aplica el coordinador). Lección: arrancar el clon en
primer plano de `muse.exec` (nunca `nohup … &`).

### 2. Cliente Dexter 3.5.4 (NUEVO — el binario cambió hoy)
El feed publicó 3.5.4 el 2026-12-06 12:29 UTC (instalador Windows
115.048.880 B, ETag `"47d05d177b6f2041a5e370ee07a53707-14"`; Mac
x64/arm64 zip+dmg). **Descargar el instalador Windows 3.5.4 y el
DMG x64, verificar sha512 contra los yml, extraer y comparar su
`main.js` con el 3.5.3**: call sites de R01/R02/T02/U01–U04,
endpoints nuevos/eliminados, cambios en `access/status`,
`ui-updates`, puerta X-API-Key y updater. Si cambia el contrato,
actualizar `spec/` + `endpoints-estado.json` a mano (nunca
`tools/build.py` sin revisar) y proponer los parches. El
manifiesto OTA sigue en 3.3.7 (verificado en v18), así que el
renderer no cambia — solo el binario. Si la descarga no es
posible desde esta VM, documentarlo con evidencia y pasar al
siguiente bloque.

### 3. Estabilidad temporal de la 3.5.4 + segunda ventana Clerk (K03/K07/K08/K09)
Re-sondear el feed R2 (latest.yml, latest-mac.yml, manifiesto,
3.5.5 si aparece, latest-linux.yml) y los endpoints Clerk
públicos de v17 (JWKS, environment, bundle 5.125.12, /v1/client,
/sign-in, /oauth/authorize) en una segunda ventana. C02/C04
(POST Clerk) siguen **bloqueados por aprobación expirada**: no
reintentarlo salvo ventana con aprobación vigente; solo registrar
el bloqueo.

### 4. Clerk login real (solo con la cuenta de javier)
Sin su cuenta no se puede avanzar. Cuando la tenga: verificar el flujo
Clerk completo contra el clon en modo STRICT_AUTH (token real →
endpoints protegidos con datos del clon; nunca datos reales del
usuario). Con él se cierran de golpe: B90 con Bearer válido, los 27
S200 con sesión (rama incondicional del clon: divergencia potencial
anotada en v7), `POST /v1/events/ticket` con Bearer válido en strict,
SSE 200 con ticket válido (cabeceras del stream, extrapoladas en v6/v8),
token Clerk real de punta a punta.

### 5. Docker `compose up` en máquina con Docker funcional
En esta VM es terminal (`setns` bloqueado; evidencia en
`docker/README-docker.md`). En una máquina con Docker: `docker compose
up`, healthcheck, persistencia SQLite y suite completa contra el
contenedor. Actualizar `docker-compose.yml` solo si el test real lo
exige.

### 6. Voz/STT/TTS real (solo con claves de javier)
Cuando ponga `OPENAI_API_KEY` / `INWORLD_API_KEY` / `XAI_API_KEY`: probar
el puente `realtime/` contra los proveedores reales (handshake WSS,
`session.updated`, audio PCM 24 kHz, NDJSON Inworld), B109 de punta a
punta con el cliente packed (acuñación real + WS con la efímera →
`session.created`), y el turno B97 completo. Con la clave xAI real se
cierra también la forma `{value, expires_at}` de la efímera (nunca se
llamó a `api.x.ai`). Con la clave OpenAI real se cierra el handshake
R01 (`101`, `session.created`, deltas de transcripción); con la efímera
xAI real, el R02.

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
- **Lección v18**: un replay contra datos de referencia antiguos
  diverge cuando el real se mueve (U01a: el clon sirve la 3.5.4
  real actual y el sondeo guarda la 3.5.3). Antes de llamar
  "regresión" a un DIVERGENTE nuevo del replay, comprobar si la
  referencia es la desactualizada y verificar el real en vivo.
- **Lección v18**: al citar un flujo de tráfico, verificar el
  índice contra el fichero (el flujo Sentry es `flows.json` idx
  50, no 49; el fichero de respuesta `0049-resp.bin` tiene su
  propia numeración).
- Al terminar v19: `informe-v19.md`, `ENTRADA-v20.md`, ZIP
  `~/workspace/your_files/dexter-clon-backend-v19-20261206.zip` verificado
  (`unzip -t` + md5, `zipfile` en memoria), v1–v18 y captura-total intactos
  (salvo correcciones de datos documentadas como en v10/v11/v12).
