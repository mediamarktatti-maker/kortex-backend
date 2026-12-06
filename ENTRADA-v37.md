# ENTRADA-v37 — siguiente bloque del clon Dexter (orden de javier: nunca parar hasta el clon idéntico)

Fecha: 2026-12-06. Estado: **v36 entregada y verificada** (116/116 tests;
router 305/305; 0 endpoints nuevos; silencio ≥189 s ESTABLECIDO EN
AMBAS pasadas con DUR=195, duodécima vez consecutiva: (a) [203,288,
204,288] s / (b) [205,711, 206,711] s; gap 18,953/18,755 s — en rango,
sin aviso; el mínimo de la serie sigue 17,539 s de v24a);
**el `device_id` / `install_id` se MANTIENE en `27af5841…`** (3ª/4ª
pasada consecutiva con el nuevo valor establecido en v35; causa del
cambio sigue NO VERIFICADA);
**release `/health` sigue `fc04fdd`** (verificado en vivo 20:44:57
UTC, uptime 24555 s, 71 B; sin redespliegue desde v35);
**NOVEDAD: cabecera nueva `X-Clerk-Cell: cell_01`** en 5 respuestas
Clerk (K01/K02/K07/K08/K09; K03 sin ella; cuerpos sin cambio, sin
parche); **redacción `Authorization:` aplicada por 3ª vez** (K07, 1
línea; 0 `Authorization:` con valor en ningún fichero);
feed + Clerk 20ª ventana sin cambios reales de cuerpo, JWKS 21ª
ventana sin rotación; K07 `/v1/client` solo cambia el id de cliente
anónimo efímero + timestamps (normalizado byte-idéntico); LM K01
11:48:28 GMT (ATL, nueva generación), K02 nueva LM 20:53:57 GMT
(DFW, EXPIRED); **el `.mitm` con tráfico Pro SIGUE SIN LLEGAR**
(comprobado al arrancar v36 y antes de empaquetar, 21:04:18 UTC);
replay strict 272/0/6/18 sin cambios, dev 114/0/164/18; Docker sigue
bloqueado; **lección v36 (docs): el contador del script de
redacción no distingue "cabecera redactada" de "nombre mencionado"
— verificar el contenido real con `grep -c` antes de escribir el
informe; lección v36 (harness): ni los cuerpos pequeños de sonda van
a `/tmp`**).
`server.py` md5 `4dfd4058…`, sha256 `66420a9d…`, VERSION
`dexter-clon-backend-v36`.
Leer antes: `informe-v36.md` entero, `silencio-189-v36.md`,
`k07-efimero-v36.md`, `release-fc04fdd-widgets-v33.md`,
`captura-navegador-v33.md`, `cliente-local/sesion-v36/informe-sesion-v36.md`,
`feed-clerk-v36/informe-feed-clerk-v36.md`.

## NOVEDAD 21:32 / 21:37 CET (2026-12-06) — captura mitmproxy GRABANDO + control remoto de la app

La captura autenticada Pro YA ESTÁ GRABANDO en su PC (mitmproxy
12.3.1 vía pip; CA en LocalMachine\Root, thumbprint `533BE360…`,
BORRAR al terminar; mitmdump detached pid 4732 en 0.0.0.0:8080;
archivo `C:\Users\jhons\dexter-captura-pro.mitm`, 363.960 B a las
21:32, 9 procesos Dexter; proxy del sistema WinINET 127.0.0.1:8080
recogido por Dexter sin relanzar; filtro al guardar: solo hosts
Dexter). **21:37 CET: javier eligió que el coordinador controle la
app a distancia** (capturas de pantalla + clic; solo navegación,
prohibido comprar/iniciar sesión de AutoBlur/desloguear) para abrir
AutoBlur, plantillas y facturación. Es trabajo de otra vía; **no
hacer ningún acceso SSH en v37 salvo que javier lo pida**. Si esa
vía trae el `.mitm` con tráfico Pro antes o durante v37, el bloque
4 pasa a ser implementable: B265–B269 + C07 + B178 con cuerpos,
status y cabeceras reales (sin inventar nada). La ruta del navegador
sigue AGOTADA (cloud 20:13 CET y Chrome device 20:16 CET).

## Orden de impacto (atacar en este orden; si un bloque se cierra como imposible, documentarlo con evidencia y pasar al siguiente)

### 1. Sesión del cliente 3.5.4 contra el clon v36, con DUR=195 (regresión de integración)
Como V18–V36: feed `.../prod`, sin login.
**Novedad v36: sin cambio de comportamiento (VERSION + gate +
literales count=15 + test_64 + docs).**
Dos pasadas (sin y con clave). Verificar: AutoBlur en frío
sigue en 0 intentos, `access/status` 48 B, manifiesto OTA ×2,
`ui-updates` 200 (body con `app_version` 3.5.4), `electron.log` 94
líneas, `proxy.ndjson` 7 eventos; **vigilar el gap** (la
clasificación v19 se reabre solo si gap < 17,5 s; los gaps de v36
fueron 18,953/18,755 s — en rango, sin aviso; el mínimo de la serie
sigue 17,539 s de v24a). **Vigilar también el `device_id`**: ¿se
mantiene `27af5841…` (5ª/6ª pasada) o cambia de nuevo? Anotar
el valor truncado (8 hex) en el informe, sin más. Lección
v20/v22: la variable de la clave en 3.5.4 es `Y1` (no `e1`);
re-localizar junto a la PUBLIC KEY y verificar por sha
(`933ad702`).
**Lección v22/v23/v24/v25/v26/v27/v28/v29/v30/v31/v32/v33/v34/v35/v36: NUNCA inspeccionar el asar con
herramientas que vuelquen contenido en bruto** — verificar
literales solo con `grep -c` o `cut` parcial.
**Lección v29: NUNCA `| tee log | head -5` en el arranque del clon**
(el pipe roto deja el servidor sin responder, rc=52); **las esperas
de sesión se hacen con `exec` + `sleep`, no con `process.poll`**
(retardo aparente ~190 s). **Lección v30: un reinicio del servicio
puede matar una sesión a mitad de ventana** — si ocurre, preservar el
intento como `V37-passthrough-int1` + log del clon, y repetir la
pasada entera desde cero (sondas incluidas, DB limpiada).
**Lección v31/v32/v33/v34/v35/v36: al copiar `packed/` de la versión anterior, cambiar
`app-update.yml` a `.../prod` ANTES de arrancar la primera pasada**
(el backup fija `.../updater`); verificar el canal en el primer
`ui-updates` (debe ser `prod` con `reason: 'main_mismatch'`).
**Matiz v32/v33/v34/v35/v36:** los scripts copiados por `sed` pueden conservar el
texto `clon v34` en las líneas `say` (corregido a `clon v35` en los
scripts de v36 tras las sesiones; verificar al copiar a v37).
**Lección v33/v34/v35/v36 (sondas): `server.py` no acepta el puerto como
argumento posicional — usar `--port N`; el servidor tarda >6 s en
arrancar (esperar ~10 s antes de la primera sonda). Al parar un
servidor arrancado con `&`, el PID guardado puede ser el del
subshell; verificar el puerto con `ss` y cerrar con `fuser -k` si
sigue escuchando.**
**Lección v35/v36 (harness): `normaliza-electron.py` vuelca a stdout;
siempre con redirección `>`, nunca con segundo argumento. La DB de
sonda va bajo el workspace, nunca en `/tmp`. Ni los cuerpos pequeños
de sonda van a `/tmp` (lección v36).**

### 2. Vigesimoprimera ventana feed + Clerk
Re-fetch de `latest.yml` / `latest-mac.yml` / manifiesto OTA +
K01/K02/K03/K07/K08/K09. ¿Sigue la 3.5.4? ¿Hay 3.5.5? ¿JWKS sin
rotación (22ª ventana)? ¿K07 estable (normalizar id efímero +
timestamps antes de comparar)? **Anotar LM + PoP de
K01/K02** (el LM NO es un observable estable: varias generaciones
en caché a la vez, una por PoP; un LM antiguo —o que retrocede,
como en v27/v28/v32/v33— o nuevo —como en v29/v30/v31— no es señal de nada mientras el cuerpo sea
byte-idéntico; en v36 K01 pasó a 11:48:28 GMT (ATL, HIT) y K02 a
20:53:57 GMT (DFW, EXPIRED)). **Vigilar `X-Clerk-Cell`**: ¿se
mantiene `cell_01` en las 5 respuestas? ¿aparece en K03?
**Lección de redacción de
v25/v26/v27/v28/v29/v30/v31/v32/v33/v34/v35/v36**: redactar solo con regex anclada a `report/v4?s=` (la regex
genérica `s=[^"}\]]+` truncó la cola de 4 ficheros en v25) +
`set-cookie:` + **`^Authorization:\s*\S+` → `Authorization:
<redacted>` (lección v33, aplicada en v34/v35/v36: verificar que el script
sigue redactando el JWT de K07)**. **Lección v36 (docs): el contador
que imprime el script de redacción no distingue "cabecera
redactada" de "nombre mencionado": verificar el contenido real de
los ficheros con `grep -c` antes de escribir el informe** (en v36
solo K07 devolvía `Authorization:` con valor). **Lección v35/v36 (harness):
`compara-clon-vNN.py` NO arranca el clon: verificar el puerto 18097
en escucha antes de ejecutarlo.** Si algo cambia, parchear el clon.

### 3. Verificación en vivo de `/health` (release) antes de parchear nada
Antes de cada versión, re-verificar con curl `GET /health` del
backend real: si el release vuelve a cambiar (el backend se
redesplegó ~13:55 UTC 2026-12-06, `8effdc3` → `fc04fdd`; en v36
sigue `fc04fdd`, verificado 20:44:57 UTC), el clon queda
desactualizado hasta la siguiente verificación. Anotar release +
uptime + tamaño en el informe de la versión. Si el release sigue
`fc04fdd`, sin parche en ese punto.

### 4. Datos autenticados reales PRO — solo vía la captura mitmproxy (pendiente del `.mitm`)
Objetivos: AutoBlur (`session/start`, `session/end`, `status`,
`notice` + relay de detección), billing (`blur-hours`,
`change-preview`), entitlements, `access/account`,
`access/redeem`, `templates`, `/v1/me`, `GET
/v1/commerce/products` (C07) y los 7 sub-paths `/screen-watch/*`
(B178): implementar B265–B269 + C07 + B178 con los cuerpos,
status y cabeceras reales (sin inventar nada; lo que no se cubra
queda `sin_implementar` con evidencia). **Novedad: la captura
mitmproxy GRABANDO desde 21:32 CET** (ver § NOVEDAD); el
coordinador de control remoto (21:37 CET) abre AutoBlur,
plantillas y facturación por capturas + clic. **No hacer
ningún acceso SSH en v37 salvo que javier lo pida.** NUNCA usar
credenciales que no haya dado él; NUNCA imprimir valores de
secretos/tokens/keys. Si el `.mitm` no llega en v37, el bloque
sigue `sin_implementar` con evidencia y se pasa al siguiente.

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
parchear solo con evidencia. Pistas abiertas de v36: el gap
(¿cae < 17,5 s?); el `device_id` (¿se mantiene `27af5841…`?);
el `Last-Modified` de K01/K02 (¿qué generaciones aparecen?); la
cabecera `X-Clerk-Cell` (¿se mantiene `cell_01`? ¿llega a K03?);
la estabilidad temporal de K03/K07/K08/K09 y de la 3.5.4; la
latencia de `access/status` (máximo de la serie 318,9 ms en
v32b — ¿se repite?; OPTIONS 27,0 ms en v36b, nuevo máximo para
OPTIONS — ¿se repite?); el release de `/health` (¿sigue `fc04fdd`
o el backend se redespliega de nuevo?); el `.mitm` con tráfico
Pro (¿llega en v37?).

## Reglas duras
- /tmp es un tmpfs de 512 MB: NUNCA extraer ni verificar ahí.
  Todo bajo `~/workspace/dexter-clon/`. ZIPs con `zipfile` en
  memoria. Primer plano en `muse.exec`, servidores locales con
  PID guardado (parar por PID exacto, NUNCA `pkill -f` con un
  patrón que coincida con la propia sesión), SE PARAN al final,
  puertos libres confirmados. **Lección v27/v28/v29/v30/v31/v32/v33/v34/v35/v36: el clon de
  comparación también se arranca en primer plano de `muse.exec`
  (el `&` dejó el `clon.pid` en el shell envoltorio, no en el
  python). NUNCA `| tee log | head -5` (lección v29). Las esperas
  de sesión se hacen con `exec` + `sleep`, no con `process.poll`.**
  **Lección v33/v34/v35/v36 (sondas): `server.py` no acepta el puerto como
  argumento posicional — usar `--port N`. Al parar un servidor
  arrancado con `&`, el PID guardado puede ser el del subshell;
  verificar el puerto con `ss` y cerrar con `fuser -k` si sigue
  escuchando. El servidor tarda >6 s en arrancar.**
  **Lección v35/v36 (harness): la DB de sonda va bajo el workspace,
  nunca en `/tmp`. `normaliza-electron.py` vuelca a stdout
  (redirección `>`). `compara-clon-vNN.py` NO arranca el clon.
  Ni los cuerpos pequeños de sonda van a `/tmp` (lección v36).**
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
  emiten como `r"""..."""`; el `swap_doc` debe casar
  `= r"""` (no `= """`).
- **Lección v34 (generadores):** al contar ocurrencias de un
  literal que es prefijo de una cadena larga, contar sin las
  comillas de cierre (el nuevo del párrafo no lleva cierre tras el
  punto); y revisar que el ancla de un párrafo no deje fuera su
  prefijo (`**vNN establece`).
- **Lección v35 (generadores):** nunca emitir rutas Windows con
  barras invertidas en un script generado: usar barras normales
  (`C:/...`) o construirlas con `chr(92)`; verificar el nivel de
  barras con `repr()` antes de ejecutar el generado.
- **Lección v36 (generadores):** el conteo de literales de
  cabecera en `test_server.py` crece con cada test nuevo: en v36
  es 15 (test_49..test_63), no 14 — verificar con `grep -c` antes
  de fijar el `count=` del parche.
- **Lección v36 (docs):** el contador que imprime el script de
  redacción no distingue "cabecera redactada" de "nombre
  mencionado": verificar el contenido real de los ficheros con
  `grep -c` antes de escribir el informe.
- Al terminar la v37: `informe-v37.md`, `ENTRADA-v38.md`, README
  actualizado, ZIP `dexter-clon-backend-v37-20261206.zip` en
  `~/workspace/your_files/` con `unzip -t` limpio + md5, y
  v1–v36 intactos (md5 re-verificados).
