# ENTRADA-v33 — siguiente bloque del clon Dexter (orden de javier: nunca parar hasta el clon idéntico)

Fecha: 2026-12-06. Estado: **v32 entregada y verificada** (112/112 tests;
router 305/305; 0 endpoints nuevos; silencio ≥189 s ESTABLECIDO EN
AMBAS pasadas con DUR=195, octava vez consecutiva: (a) [203,034,
204,034] s / (b) [202,843, 203,843] s; gap 18,665/17,627 s — el (b)
segundo más bajo de la serie de 43 sesiones, a 0,127 s del umbral
(mínimo de la serie sigue 17,539 s de v24a); **`device_id` SE
MANTIENE en `6ef83b0d…`** (6ª/7ª pasada consecutiva; causa del cambio
de v30 sigue NO VERIFICADA); lección v31 APLICADA (cambio a
`.../prod` ANTES de la primera pasada, sin incidencia ni repetición);
`access/status` (b) 318,9 ms, nuevo máximo de la serie (observación,
no regresión); feed + Clerk 16ª ventana sin cambios reales, JWKS
17ª ventana sin rotación; hallazgo: LM de K01 RETROCEDE a una sexta
generación distinta (16:25:11 GMT, DEN), K02 nueva LM 19:02:08 GMT
(ATL); K07 `/v1/client` solo cambia el id de cliente anónimo
efímero + timestamps (normalizado byte-idéntico); comparación clon
sin incidencia, a la primera; replay strict 272/3/3/18 sin regresión;
Docker sigue bloqueado).
`server.py` md5 `64de57e8…`, sha256 `476e8530…`, VERSION
`dexter-clon-backend-v32`.
Leer antes: `informe-v32.md` entero, `silencio-189-v32.md`,
`k07-efimero-v32.md`, `cliente-local/sesion-v32/informe-sesion-v32.md`,
`feed-clerk-v32/informe-feed-clerk-v32.md`.

## NOVEDAD 20:08 CET (2026-12-06) — javier LOGUEADO en Dexter vía Google en el navegador cloud

javier se logueó él mismo (con takeover; ningún agente vio su
contraseña). Cloudflare bloqueó el cloud 1 (Turnstile en bucle, ~9
intentos); el cloud 2 abrió `accounts.dexterai.org/sign-in` sin
bloqueo. **El login web NO loguea la app de escritorio: la sesión
vive en ese navegador.** Siguiente paso en marcha (agente con
navegador): leer desde ese navegador las respuestas reales
autenticadas (`GET /v1/me`, `POST /v1/access/status`, templates,
`/auto-blur/status`, billing) para el clon — solo lectura, token
nunca fuera del navegador. La captura del tráfico de la app de
escritorio sigue necesitando Tailscale+SSH en su PC o la app
logueada allí. **El bloque 1 de v33 tiene por fin una vía
concreta** (ver §1): si el agente con navegador entrega los cuerpos
reales autenticados, implementarlos en el clon con evidencia; si no
llegan, documentar el estado y seguir con el resto.

**Actualización 20:13 CET (del padre): la captura desde el
navegador cloud FRACASÓ** — el navegador cloud no puede ejecutar
JavaScript en la página (sin DevTools, sin consola, teclado solo
llega a la página), así que el token Clerk es inalcanzable y ninguna
llamada autenticada pudo hacerse. La tarea se movió a su Chrome
(device) donde sí hay consola DevTools: javier tiene que loguearse
otra vez allí para intentar la captura. Datos útiles rescatados por
navegación directa (20:13 CET): `GET /health` →
`{"status":"ok","api_version":"v1","uptime_s":19049,"release":"fc04fdd"}`
(**release NUEVO, distinto de 8effdc3 — el backend real ha cambiado
desde la captura total**); `GET /widgets/health` →
`{"ok":false,"error":"MISSING_API_KEY"}`. Perfil Clerk de javier:
solo Google conectada, sin teléfono, sin contraseña.

## Orden de impacto (atacar en este orden; si un bloque se cierra como imposible, documentarlo con evidencia y pasar al siguiente)

### 1. Datos autenticados reales PRO — captura del navegador cloud (BLOQUE 1, prioridad máxima)
**Actualización del coordinador padre (20:10 CET):** javier se logueó él mismo en Dexter vía Google en el navegador cloud (ningún agente vio su contraseña) y tiene **PLAN PRO**. Un agente con navegador está capturando el máximo posible de respuestas reales autenticadas **en solo lectura** (GETs + `access/status` + `ui-updates` vacío; nada que cambie estado; datos personales redactados; el token de sesión nunca sale de ese navegador) para alimentar el clon. El padre pasará el informe del navegador cuando llegue.
**Al arrancar v33, comprobar PRIMERO si el informe ya llegó** (buscar en `~/workspace/dexter-clon/` un fichero o informe de captura autenticada, o un handoff del padre con los cuerpos). **Si llegó: implementarlo con evidencia ANTES que el resto** — objetivos: AutoBlur (`session/start`, `session/end`, `status`, `notice` + relay de detección), billing (`blur-hours`, `change-preview`), entitlements, `access/account`, `access/redeem`, `templates`, `/v1/me`, `GET /v1/commerce/products` (C07) y los 7 sub-paths `/screen-watch/*` (B178): implementar B265–B269 + C07 + B178 con los cuerpos, status y cabeceras reales (sin inventar nada; lo que el informe no cubra queda `sin_implementar` con evidencia). Añadir tests con los cuerpos reales (redactados: sin emails, nombres, ids personales ni tokens — solo formas, campos, status, tamaños y shas). **Si NO llegó todavía: NO bloquear v33** — ejecutar los bloques 2–5 y, ANTES de empaquetar, volver a comprobar si el informe llegó (una llegada tardía aún entra en v33); si sigue sin llegar, documentar el estado (qué se pidió, qué llegó, qué falta) y dejar la implementación para v34. **Sub-bloque 1b — datos rescatados 20:13 CET (verificables sin cuenta):** verificar en vivo con curl `GET /health` del backend real (¿release sigue `fc04fdd`?) y `GET /widgets/health` sin clave (¿`{"ok":false,"error":"MISSING_API_KEY"}`?); si se confirman, parchear el clon con evidencia: release de `/health` `8effdc3` → `fc04fdd` (+ test) y comportamiento de `/widgets/health` sin clave. La captura del tráfico de la app de escritorio sigue necesitando Tailscale+SSH en su PC o la app logueada allí (no es parte de v33 salvo que javier lo pida). NUNCA usar credenciales que no haya dado él; NUNCA imprimir valores de secretos/tokens/keys.

### 2. Sesión del cliente 3.5.4 contra el clon v32, con DUR=195 (regresión de integración)
Como V18/V19/V20/V21/V22/V23/V24/V25/V26/V27/V28/V29/V30/V31/V32: feed `.../prod`, sin login.
**Novedad v32: ninguna de comportamiento (solo VERSION + 2 docs).
Novedad del harness: ninguna (DUR=195 mantenido por octava vez consecutiva).**
Dos pasadas (sin y con clave). Verificar: AutoBlur en frío
sigue en 0 intentos, `access/status` 48 B, manifiesto OTA ×2,
`ui-updates` 200 (body con `app_version` 3.5.4), `electron.log` 94
líneas, `proxy.ndjson` 7 eventos; **vigilar el gap** (la clasificación
v19 se reabre solo si gap < 17,5 s; los gaps de v32 fueron 18,665/
17,627 s — el (b) segundo más bajo de la serie, a 0,127 s del
umbral). **Vigilar también el `device_id`**: ¿se mantiene `6ef83b0d…` (8ª/9ª pasada) o cambia
de nuevo? Anotar el valor truncado (8 hex) en el informe, sin más. Lección
v20/v22: la variable de la clave en 3.5.4 es `Y1` (no `e1`);
re-localizar junto a la PUBLIC KEY y verificar por sha
(`933ad702`).
**Lección v22/v23/v24/v25/v26/v27/v28/v29/v30/v31/v32: NUNCA inspeccionar el asar con
herramientas que vuelquen contenido en bruto** — verificar
literales solo con `grep -c` o `cut` parcial.
**Lección v29: NUNCA `| tee log | head -5` en el arranque del clon**
(el pipe roto deja el servidor sin responder, rc=52); **las esperas
de sesión se hacen con `exec` + `sleep`, no con `process.poll`**
(retardo aparente ~190 s). **Lección v30: un reinicio del servicio
puede matar una sesión a mitad de ventana** — si ocurre, preservar el
intento como `V33-passthrough-int1` + log del clon, y repetir la
pasada entera desde cero (sondas incluidas, DB limpiada).
**Lección v31/v32: al copiar `packed/` de la versión anterior, cambiar
`app-update.yml` a `.../prod` ANTES de arrancar la primera pasada**
(el backup fija `.../updater`); verificar el canal en el primer
`ui-updates` (debe ser `prod` con `reason: 'main_mismatch'`, no
`updater`/`other_channel`) antes de dar la pasada por válida.
**Matiz v32:** los scripts copiados por `sed` pueden conservar el
texto `clon v31` en las líneas `say` (corregido a `clon v32` en los
scripts de v32 tras las sesiones; verificar al copiar a v33).

### 3. Decimoséptima ventana feed + Clerk
Re-fetch de `latest.yml` / `latest-mac.yml` / manifiesto OTA +
K01/K02/K03/K07/K08/K09. ¿Sigue la 3.5.4? ¿Hay 3.5.5? ¿JWKS sin
rotación (18ª ventana)? ¿K07 estable (normalizar id efímero +
timestamps antes de comparar)? **Anotar LM + PoP de
K01/K02** (el LM NO es un observable estable: varias generaciones
en caché a la vez, una por PoP; un LM antiguo —o que retrocede,
como en v27/v28/v32— o nuevo —como en v29/v30/v31— no es señal de nada mientras el cuerpo sea
byte-idéntico; en v32 K01 retrocedió a 16:25:11 GMT (DEN), sexta LM
distinta en seis ventanas, y K02 pasó a 19:02:08 GMT (ATL)).
**Lección de redacción de
v25/v26/v27/v28/v29/v30/v31/v32**: redactar solo con regex anclada a `report/v4?s=` (la regex
genérica `s=[^"}\]]+` truncó la cola de 4 ficheros en v25). Si algo
cambia, parchear el clon.

### (fusionado en el bloque 1)
El contenido de este bloque (AutoBlur / B269 / C07 / screen-watch por la vía del navegador cloud) es ahora el **bloque 1** de v33 — ver arriba. No duplicar el trabajo.

### 4. Bloques permanentes (documentados como bloqueados)
- **Clerk login real en la app de escritorio**: solo con la app
  logueada en su PC (el login web no la loguea).
- **Docker**: `compose up` imposible en esta VM (setns
  bloqueado); ver `docker/README-docker.md` y
  `revision-v20/informe-revision-v20.md` §5 (re-probado en v20).
- **Voz real STT/TTS** (OpenAI/Inworld/xAI): solo con sus
  claves por variables de entorno.
- **Línea 429**: CERRADA en v16 (no tercer intento sin orden
  expresa de javier de escalar volumen o fijar una instancia).
- **C02/C04**: aprobación expirada desde v17/v18; no reintentar
  sin aprobación nueva.
- **Firma macOS 3.5.4**: sin `codesign` en esta VM; solo con un
  Mac real o `stapler validate`.

### 5. Todo lo demás que acerque al original, en orden de impacto
Cualquier endpoint, cabecera o comportamiento nuevo que aparezca
en el cliente 3.5.4 o en el feed: verificar con la tool real y
parchear solo con evidencia. Pistas abiertas de v32: el gap
(¿cae < 17,5 s? — el (b) de v32 quedó a 0,127 s); el `device_id`
(¿se mantiene `6ef83b0d…`?); el `Last-Modified` de K01/K02 (¿qué
generaciones aparecen?); la estabilidad temporal de K03/K07/K08/K09
y de la 3.5.4; la latencia de `access/status` (318,9 ms en v32b,
nuevo máximo de la serie — ¿se repite?).

## Reglas duras
- /tmp es un tmpfs de 512 MB: NUNCA extraer ni verificar ahí.
  Todo bajo `~/workspace/dexter-clon/`. ZIPs con `zipfile` en
  memoria. Primer plano en `muse.exec`, servidores locales con
  PID guardado (parar por PID exacto, NUNCA `pkill -f` con un
  patrón que coincida con la propia sesión), SE PARAN al final,
  puertos libres confirmados. **Lección v27/v28/v29/v30/v31/v32: el clon de
  comparación también se arranca en primer plano de `muse.exec`
  (el `&` dejó el `clon.pid` en el shell envoltorio, no en el
  python). NUNCA `| tee log | head -5` (lección v29). Las esperas
  de sesión se hacen con `exec` + `sleep`, no con `process.poll`.**
- Precisión total: cada cifra verificada con la tool real. Lo no
  verificado se marca NO VERIFICADO, nunca se inventa.
- NUNCA imprimir valores de secretos/tokens/keys (ni la clave
  fallback X-API-Key, ni la `pk_live_` de Clerk, ni el Cartesia,
  ni ningún token de sesión del navegador cloud). Al verificar
  literales con grep, usar patrones que no impriman el valor
  (p. ej. `grep -c` o `cut` parcial); si una salida muestra un
  valor, no copiarlo a ningún fichero ni informe.
- **Lección v31 (generadores de parche):** al generar un parche
  desde el anterior, el argumento viejo de un `replace` de
  comentario acumulado es la línea del argumento NUEVO del parche
  anterior, no la del viejo.
- **Lección v32 (generadores):** al casar el docstring de un
  script con shebang, no anclar a `^` al inicio del fichero (el
  shebang precede al docstring).
- Al terminar la v33: `informe-v33.md`, `ENTRADA-v34.md`, README
  actualizado, ZIP `dexter-clon-backend-v33-20261206.zip` en
  `~/workspace/your_files/` con `unzip -t` limpio + md5, y
  v1–v32 intactos (md5 re-verificados).
