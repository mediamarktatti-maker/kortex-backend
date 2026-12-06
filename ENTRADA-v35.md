# ENTRADA-v35 — siguiente bloque del clon Dexter (orden de javier: nunca parar hasta el clon idéntico)

Fecha: 2026-12-06. Estado: **v34 entregada y verificada** (114/114 tests;
router 305/305; 0 endpoints nuevos; silencio ≥189 s ESTABLECIDO EN
AMBAS pasadas con DUR=195, décima vez consecutiva: (a) [204,055,
205,055] s / (b) [204,222, 205,222] s; gap 18,691/18,716 s — en rango,
sin aviso; el mínimo de la serie sigue 17,539 s de v24a);
**`device_id` SE MANTIENE en `6ef83b0d…`** (10ª/11ª pasada
consecutiva; causa del cambio de v30 sigue NO VERIFICADA);
**release `/health` sigue `fc04fdd`** (verificado en vivo 19:53:32
UTC, uptime 21470 s, 71 B; sin redespliegue desde v33);
**lección v33 APLICADA: la cabecera `Authorization:` ya la redacta
el script de feed** (K07, 1 línea; 0 con valor en ningún fichero);
**SSH a su PC por Tailscale VERIFICADO 21:04 CET**
(jhons@100.119.235.93, EA666EALN) — la captura autenticada Pro queda
pendiente de que javier se loguee en la app de su PC sin proxy;
feed + Clerk 18ª ventana sin cambios reales, JWKS 19ª ventana sin
rotación; hallazgo: LM de K01 vuelve a la generación de v31
(18:39:38 GMT, LAX), K02 nueva LM 19:53:57 GMT (ATL, HIT); K07
`/v1/client` solo cambia el id de cliente anónimo efímero +
timestamps (normalizado byte-idéntico); replay strict 272/0/6/18
sin cambios, dev 114/0/164/18; literal "realtime 28 tests"
corregido en `run_tests.py`; Docker sigue bloqueado).
`server.py` md5 `90399aca…`, sha256 `3192d7dd…`, VERSION
`dexter-clon-backend-v34`.
Leer antes: `informe-v34.md` entero, `silencio-189-v34.md`,
`k07-efimero-v34.md`, `release-fc04fdd-widgets-v33.md`,
`captura-navegador-v33.md`, `cliente-local/sesion-v34/informe-sesion-v34.md`,
`feed-clerk-v34/informe-feed-clerk-v34.md`.

## NOVEDAD 21:04 CET (2026-12-06) — SSH por Tailscale VERIFICADO

SSH a su PC por Tailscale VERIFICADO (jhons@100.119.235.93,
`hostname` → EA666EALN, EXIT=0 en 2,8 s, sin espera de aprobación).
sshd como servicio manual (OpenSSH MSI v10.4.0.0). Helper de túnel en
`~/workspace/tools/tailscale-connect.py`. **Siguiente paso
(pendiente de javier): él se loguea en la app Dexter de su PC SIN
proxy primero (Clerk falla bajo MITM), luego instalar mitmproxy +
certificado y capturar.** Es la vía para las respuestas autenticadas
Pro (AutoBlur, billing, entitlements, templates, `/v1/me`, C07,
screen-watch). No hacer ningún acceso SSH en v35 salvo que javier
lo pida. La ruta del navegador sigue AGOTADA (cloud 20:13 CET y
Chrome device 20:16 CET).

## Orden de impacto (atacar en este orden; si un bloque se cierra como imposible, documentarlo con evidencia y pasar al siguiente)

### 1. Sesión del cliente 3.5.4 contra el clon v34, con DUR=195 (regresión de integración)
Como V18–V34: feed `.../prod`, sin login.
**Novedad v34: sin cambio de comportamiento (VERSION + gate +
literales + test_62).**
Dos pasadas (sin y con clave). Verificar: AutoBlur en frío
sigue en 0 intentos, `access/status` 48 B, manifiesto OTA ×2,
`ui-updates` 200 (body con `app_version` 3.5.4), `electron.log` 94
líneas, `proxy.ndjson` 7 eventos; **vigilar el gap** (la
clasificación v19 se reabre solo si gap < 17,5 s; los gaps de v34
fueron 18,691/18,716 s — en rango, sin aviso; el mínimo de la serie
sigue 17,539 s de v24a). **Vigilar también el `device_id`**: ¿se
mantiene `6ef83b0d…` (12ª/13ª pasada) o cambia de nuevo? Anotar
el valor truncado (8 hex) en el informe, sin más. Lección
v20/v22: la variable de la clave en 3.5.4 es `Y1` (no `e1`);
re-localizar junto a la PUBLIC KEY y verificar por sha
(`933ad702`).
**Lección v22/v23/v24/v25/v26/v27/v28/v29/v30/v31/v32/v33/v34: NUNCA inspeccionar el asar con
herramientas que vuelquen contenido en bruto** — verificar
literales solo con `grep -c` o `cut` parcial.
**Lección v29: NUNCA `| tee log | head -5` en el arranque del clon**
(el pipe roto deja el servidor sin responder, rc=52); **las esperas
de sesión se hacen con `exec` + `sleep`, no con `process.poll`**
(retardo aparente ~190 s). **Lección v30: un reinicio del servicio
puede matar una sesión a mitad de ventana** — si ocurre, preservar el
intento como `V35-passthrough-int1` + log del clon, y repetir la
pasada entera desde cero (sondas incluidas, DB limpiada).
**Lección v31/v32/v33/v34: al copiar `packed/` de la versión anterior, cambiar
`app-update.yml` a `.../prod` ANTES de arrancar la primera pasada**
(el backup fija `.../updater`); verificar el canal en el primer
`ui-updates` (debe ser `prod` con `reason: 'main_mismatch'`, no
`updater`/`other_channel`) antes de dar la pasada por válida.
**Matiz v32/v33/v34:** los scripts copiados por `sed` pueden conservar el
texto `clon v33` en las líneas `say` (corregido a `clon v34` en los
scripts de v34 tras las sesiones; verificar al copiar a v35).
**Lección v33/v34 (sondas): `server.py` no acepta el puerto como
argumento posicional — usar `--port N`; el servidor tarda >6 s en
arrancar (esperar ~10 s antes de la primera sonda). Al parar un
servidor arrancado con `&`, el PID guardado puede ser el del
subshell; verificar el puerto con `ss` y cerrar con `fuser -k` si
sigue escuchando.**

### 2. Decimonovena ventana feed + Clerk
Re-fetch de `latest.yml` / `latest-mac.yml` / manifiesto OTA +
K01/K02/K03/K07/K08/K09. ¿Sigue la 3.5.4? ¿Hay 3.5.5? ¿JWKS sin
rotación (20ª ventana)? ¿K07 estable (normalizar id efímero +
timestamps antes de comparar)? **Anotar LM + PoP de
K01/K02** (el LM NO es un observable estable: varias generaciones
en caché a la vez, una por PoP; un LM antiguo —o que retrocede,
como en v27/v28/v32/v33— o nuevo —como en v29/v30/v31— no es señal de nada mientras el cuerpo sea
byte-idéntico; en v34 K01 volvió a la generación de v31 (18:39:38
GMT, LAX) y K02 pasó a 19:53:57 GMT (ATL, HIT)).
**Lección de redacción de
v25/v26/v27/v28/v29/v30/v31/v32/v33/v34**: redactar solo con regex anclada a `report/v4?s=` (la regex
genérica `s=[^"}\]]+` truncó la cola de 4 ficheros en v25) +
`set-cookie:` + **`^Authorization:\s*\S+` → `Authorization:
<redacted>` (lección v33, aplicada en v34: verificar que el script
sigue redactando el JWT de K07)**. Si algo cambia, parchear el clon.

### 3. Verificación en vivo de `/health` (release) antes de parchear nada
Antes de cada versión, re-verificar con curl `GET /health` del
backend real: si el release vuelve a cambiar (el backend se
redesplegó ~13:55 UTC 2026-12-06, `8effdc3` → `fc04fdd`; en v34
sigue `fc04fdd`, verificado 19:53:32 UTC), el clon queda
desactualizado hasta la siguiente verificación. Anotar release +
uptime + tamaño en el informe de la versión. Si el release sigue
`fc04fdd`, sin parche en ese punto.

### 4. Datos autenticados reales PRO — solo vía Tailscale+SSH (pendiente de javier)
Objetivos: AutoBlur (`session/start`, `session/end`, `status`,
`notice` + relay de detección), billing (`blur-hours`,
`change-preview`), entitlements, `access/account`,
`access/redeem`, `templates`, `/v1/me`, `GET
/v1/commerce/products` (C07) y los 7 sub-paths `/screen-watch/*`
(B178): implementar B265–B269 + C07 + B178 con los cuerpos,
status y cabeceras reales (sin inventar nada; lo que no se cubra
queda `sin_implementar` con evidencia). **Novedad: SSH por
Tailscale VERIFICADO 21:04 CET** (ver § NOVEDAD); el siguiente paso
es que javier se loguee en la app de su PC sin proxy. **No hacer
ningún acceso SSH en v35 salvo que javier lo pida.** NUNCA usar
credenciales que no haya dado él; NUNCA imprimir valores de
secretos/tokens/keys.

### 5. Bloques permanentes (documentados como bloqueados)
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

### 6. Todo lo demás que acerque al original, en orden de impacto
Cualquier endpoint, cabecera o comportamiento nuevo que aparezca
en el cliente 3.5.4 o en el feed: verificar con la tool real y
parchear solo con evidencia. Pistas abiertas de v34: el gap
(¿cae < 17,5 s?); el `device_id` (¿se mantiene `6ef83b0d…`?);
el `Last-Modified` de K01/K02 (¿qué generaciones aparecen?); la
estabilidad temporal de K03/K07/K08/K09 y de la 3.5.4; la
latencia de `access/status` (máximo de la serie 318,9 ms en
v32b — ¿se repite?); el release de `/health` (¿sigue `fc04fdd`
o el backend se redespliega de nuevo?). **Matiz cosmético
pendiente (fuera del alcance de v34):** `realtime/README-realtime.md:202`
dice "26 tests" (la suite tiene 28 métodos); solo se corrigió el
literal de `tests/run_tests.py` en v34.

## Reglas duras
- /tmp es un tmpfs de 512 MB: NUNCA extraer ni verificar ahí.
  Todo bajo `~/workspace/dexter-clon/`. ZIPs con `zipfile` en
  memoria. Primer plano en `muse.exec`, servidores locales con
  PID guardado (parar por PID exacto, NUNCA `pkill -f` con un
  patrón que coincida con la propia sesión), SE PARAN al final,
  puertos libres confirmados. **Lección v27/v28/v29/v30/v31/v32/v33/v34: el clon de
  comparación también se arranca en primer plano de `muse.exec`
  (el `&` dejó el `clon.pid` en el shell envoltorio, no en el
  python). NUNCA `| tee log | head -5` (lección v29). Las esperas
  de sesión se hacen con `exec` + `sleep`, no con `process.poll`.**
  **Lección v33/v34 (sondas): `server.py` no acepta el puerto como
  argumento posicional — usar `--port N`. Al parar un servidor
  arrancado con `&`, el PID guardado puede ser el del subshell;
  verificar el puerto con `ss` y cerrar con `fuser -k` si sigue
  escuchando. El servidor tarda >6 s en arrancar.**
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
- **Lección v33 (generadores):** al recortar un bloque viejo por
  ancla, el fin debe buscarse **después** del ancla completa (o
  del cierre de la llamada), nunca desde el inicio del ancla
  (`find("\n", pos)` cae en el salto de la primera línea de una
  llamada multilínea; y un `find` de `'''\n` puede casar la
  propia apertura `test_NN = '''`). Un cambio del propio script
  generado (p. ej. el sufijo de backup `.vNN`) es `rep()` del
  generador, nunca `pN()` del parche. Los docs embebidos se
  emiten como `r"""..."""`; el `swap_doc` de v34 debe casar
  `= r"""` (no `= """`).
- **Lección v34 (generadores):** al contar ocurrencias de un
  literal que es prefijo de una cadena larga, contar sin las
  comillas de cierre (el nuevo del párrafo no lleva cierre tras
  el punto); y revisar que el ancla de un párrafo no deje fuera
  su prefijo (`**vNN establece`).
- Al terminar la v35: `informe-v35.md`, `ENTRADA-v36.md`, README
  actualizado, ZIP `dexter-clon-backend-v35-20261206.zip` en
  `~/workspace/your_files/` con `unzip -t` limpio + md5, y
  v1–v34 intactos (md5 re-verificados).
