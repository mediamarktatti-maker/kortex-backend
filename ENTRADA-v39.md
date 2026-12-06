# ENTRADA-v39 — clon Dexter backend (siguiente bloque tras v38)

## Objetivo rector

javier (2026-12-06 22:46 CET): **CLON EXACTO 100% REAL E IDÉNTICO, backend
real y frontend iguales.** Techo honesto ya dicho: el código fuente original,
el código del backend y la DB real no existen en público y no se pueden
capturar — el clon es reconstrucción del comportamiento (respuestas exactas) +
el frontend ES el cliente real (mismo asar) apuntado al clon.

## Estado al cierre de v38 (2026-12-06 22:25 UTC)

- Router **306/306** (B270 nuevo en v38). Tests **120/120 PASS** (68 servidor
  + 28 realtime + 24 STRICT_AUTH). Replay strict 270/8/18, dev 112/166/18
  (idéntico a v37). Sesión 3.5.4 vs v37 DUR=195 sin regresión, silencio ≥189 s
  ambas pasadas (14ª consecutiva); gaps 18,741/18,054 s; device_id 27af5841…
  7ª/8ª pasada. Feed+Clerk 22ª ventana sin cambios de cuerpo; **X-Clerk-Cell
  DESAPARECIÓ** de las 5 respuestas Clerk (vigilar si vuelve). `/health`
  sigue `fc04fdd`. ZIP v38 entregado (ver informe de entrega del coordinador
  para tamaño/md5).
- Persistido 160, real_local 121, inferido 141, observado 165,
  sin_implementar 5 (B265–B269 AutoBlur). Locales 283, sin_local 23.

## Bloque 1 — claves de mañana (prioridad máxima cuando lleguen)

javier dará **mañana** las claves (OpenAI/Inworld/xAI y, si quiere login real,
su propia app Clerk). NUNCA por chat: por variables de entorno / Secure Vault.
Nunca su login de Dexter ni contraseñas. Con ellas: pruebas reales de
STT (gpt-4o-transcribe), TTS (inworld-tts-1.5-mini, voz Mark), realtime xAI y
login Clerk real contra el clon. Sin ellas, el clon sigue en modo local con
mocks documentados. **No usar credenciales que no haya dado él.**

## Bloque 2 — callbacks OAuth de Discord y Twitch (llegaron 23:21/23:26 CET)

- `GET /discord/oauth/callback` (raíz, sin /v1; params
  code/state/iss/guild_id/permissions) y `GET /auth/twitch/callback` (raíz,
  sin /v1; params code/scope/state). Los `code` son de un solo uso, caducan en
  ~10 min, necesitan el client secret de Dexter — no reutilizables, **no se
  guarda ningún valor**. En v38 quedaron documentados, fuera del router (sin
  respuesta observada).
- Decidir en v39: añadirlos al router como entradas **documentadas
  (sin_implementar, sin respuesta inventada)** → router 306→308, con el caso
  especial `/discord/` y `/auth/` en `_local_path` (como el `/public/` de
  B270), o esperar a una captura real del callback. Verificar primero si
  ENTRADA-v26-captura.md ya contiene la **lista exacta de 32 scopes de
  Twitch** (en v38 no estaba: mtime 21:13, sin "callback" ni scopes) — **no
  listar scopes que no se hayan visto**. Si la lista aparece verificada,
  integrarla en la documentación de Twitch del clon (B78/B80 login-url,
  B90/B91, B113/B114).

## Bloque 3 — sesión 3.5.4 vs clon v38 (DUR=195)

Vigilar gap mínimo (17,539 s de v24a; v38: 18,741/18,054) y device_id
(¿se mantiene 27af5841… 9ª/10ª pasada?). Silencio ≥189 s, 15ª vez
consecutiva. Lección v38: verificar la copia `cp -a`/`rsync` de `packed/`
antes de lanzar la pasada; nunca `sed > mismo-fichero`.

## Bloque 4 — feed R2 + Clerk, 23ª ventana

¿Sigue 3.5.4? ¿Hay 3.5.5? JWKS 24ª ventana sin rotación; K01/K02 LM + PoP;
K07 normalizar id efímero + timestamps; **vigilar si `X-Clerk-Cell` vuelve**
(desapareció en v38 de las 5 respuestas).

## Bloque 5 — `/health` en vivo

Release (¿sigue `fc04fdd`?) + uptime + tamaño, antes de parchear nada.

## Bloque 6 — leftovers del directo (sin evidencia nueva, documentar)

- **B73 contenido real no reproducible** (contexto largo por usuario).
- **Voz audio/WSS no capturable vía proxy WinINET** (0 flujos directos en
  3 capturas; solo el lado backend). Con las claves del bloque 1, probar
  STT/TTS/realtime reales contra el clon.
- **AutoBlur sigue 0 en 3 capturas**: vía cuenta/backend, no el directo;
  siguiente prueba sería Pro de pago + horas compradas — decisión y gasto
  de javier.
- **device_id sigue sin verificar** (0 access/status, C07, ui-updates,
  screen-watch en 3 capturas).
- **B91 demo vs vacío**: divergencia confirmada (real 0 eventos en ventana
  tranquila, también en directo); mantener demo, no romper test_17.
- **B48 expected_revision distinto** (¿409?): no observado.
- **B146 ambigüedad id-vs-auth**: no descartada la hipótesis id-existe.
- **B57 umbrales** no verificados (una sola muestra sana).
- **B104 no acumula el thread** (gap documentado).
- **B196 cuerpo de Pro de pago** sigue inferido (todo lo observado es
  TRIAL).

## Bloque 7 — limpieza pendiente

- `tests/run_tests.py` líneas 82–83: prosa obsoleta ("186/305 RECONSTRUIDAS;
  119/305 tienen base observada" + "release 8effdc3") — actualizar con las
  cifras reales de v38/v39, no recalcular en silencio.
- Deriva U01 preexistente (`inferido` en endpoints.json, `observado` en
  endpoints-estado.json): documentar, no tocar sin evidencia.

## Bloque 8 — Docker

Bloqueado en esta VM (dockerd arranca, `docker run` falla setns).
Documentado; no reintentarlo sin cambio de entorno.

## Lecciones de harness (acumuladas, no repetir)

- Al copiar `packed/`, cambiar `app-update.yml` a `.../prod` ANTES de la
  primera pasada y verificar el canal en el primer `ui-updates` (debe ser
  `prod` con `reason: 'main_mismatch'`).
- **El `cp -a` de `packed/` puede detenerse en silencio a mitad de copia**
  (v38): verificar la lista de ficheros o usar `rsync -a --no-owner
  --no-group` antes de lanzar la pasada. **Nunca `sed > mismo-fichero`**
  (usar `.tmp` intermedio).
- Parche-generador: al hacer `replace` sobre un gate-comment acumulado, el
  argumento viejo es la línea NUEVA del parche anterior — verificar
  literalmente presente antes de correr.
- Generador: al emparejar el docstring de un script con shebang, no anclar
  `^` al inicio del fichero. Al recortar un bloque viejo por ancla, el fin
  debe buscarse DESPUÉS del ancla completa, nunca desde el inicio del
  ancla. Un cambio del propio script generado es `rep()` del generador,
  nunca `pN()` del parche. Los docs embebidos se emiten como `r"""..."""`;
  el `swap_doc` debe casar `= r"""`.
- Generador: al contar ocurrencias de un literal que es prefijo de una
  cadena larga, contar sin las comillas de cierre; revisar que el ancla de
  un párrafo no deje fuera su prefijo (`**vNN establece`).
- Generador: **nunca emitir rutas Windows con barras invertidas en un
  script generado: usar barras normales (`C:/...`) o construirlas con
  `chr(92)`; verificar el nivel de barras con `repr()` antes de ejecutar.**
- Generador: **el conteo de literales de cabecera en `test_server.py`
  crece con cada test nuevo: en v38 es 17 (test_49..test_65) — verificar
  con `grep -c` antes de fijar el `count=` del parche.**
- Generador: **al sustituir un texto viejo extraído por `span`, el texto
  nuevo debe terminar exactamente igual que el viejo (con o sin `\n`
  final); verificarlo en los 3 casos (línea sola, bloque con ancla de fin,
  bloque con comentario de cierre).** (v37: dos reemplazos sin `\n` +
  un `span` que se comía el comentario `# -- updater OTA`; v38: lo mismo
  en test_17.)
- Generador (v38): **al añadir un id a un set ESPECIAL_*, verificar que
  también esté en ESPECIAL** — el despacho `_especial` solo se alcanza si
  el id está en ESPECIAL (B165 cayó en `_generico` por esto). Añadir
  verificación automática tras aplicar el parche.
- Generador (v38): el span de fin de un bloque debe anclarse en un
  comentario único posterior (p. ej. el comentario B246), no en una línea
  `assertEqual` que se repite (test_66).
- Docs: el contador que imprime el script de redacción no distingue
  "cabecera redactada" de "nombre mencionado": verificar el contenido real
  de los ficheros con `grep -c` antes de escribir el informe.
- Sondas: `server.py` no acepta el puerto como argumento posicional —
  usar `--port N`. El servidor tarda >6 s en arrancar (esperar ~10 s antes
  de la primera sonda). Al parar un servidor arrancado con `&`, el PID
  guardado puede ser el del subshell; verificar el puerto con `ss` y
  cerrar con `fuser -k` si sigue escuchando.
- Harness: `normaliza-electron.py` vuelca a stdout; siempre con
  redirección `>`, nunca con segundo argumento. La DB de sonda va bajo el
  workspace, nunca en `/tmp`. Ni los cuerpos pequeños de sonda van a `/tmp`.
  `compara-clon-vNN.py` NO arranca el clon: verificar el puerto 18097 en
  escucha antes de ejecutarlo.
- Harness: parar servidores por el PID guardado, nunca por
  `ps aux | grep` con el patrón en la misma línea (el `grep` casa con el
  propio shell y lo mata con SIGTERM).
- Sesión: ordenar multisets con `LC_ALL=C` al comparar entre versiones.
- Todo en PRIMER PLANO de `muse.exec` (nunca `setsid nohup … &`);
  servidores locales con PID guardado, SE PARAN al final, puertos libres
  confirmados. Parar procesos por PID exacto, nunca `pkill -f`. NUNCA
  `| tee log | head -5` en el pipe del clon (lo rompe, rc=52 — v29); long
  waits con `exec` + `sleep`, no long-timeout `process.poll`; si un
  reinicio del servicio mata una pasada a mitad de ventana, preservar el
  intento como evidencia y repetir la pasada entera desde cero (v30).
- **Empaquetado (v37, no repetir): el ZIP entregado contenía
  `informe-v37.md` con placeholders en §§11–12; la versión completa solo
  estaba en disco. En v38 se completaron TODAS las secciones ANTES de
  empaquetar, y el tamaño/md5 del propio ZIP no se escriben en el informe
  (autorrefencia: el informe va dentro del ZIP) — constan en el informe de
  entrega del coordinador. Mantener esta regla en v39.**

## Reglas duras

- **/tmp es un tmpfs de 512 MB: NUNCA extraigas ni verifiques ahí.** Todo
  bajo `~/workspace/dexter-clon/`. Verificar ZIPs con `zipfile` en memoria.
- Precisión total: cada cifra verificada con la tool real. Lo no verificado
  se marca NO VERIFICADO, nunca se inventa. Verificar colisiones de IDs
  antes de asignar (máx. B=270, C=6 en v38; B271 y C08 libres en v39).
- Sin credenciales de javier, sin su cuenta, sin logins, sin datos
  personales. NUNCA imprimir valores de secretos/tokens/keys.
- Al terminar v39, NO detenerse: dejar `ENTRADA-v40.md` y seguir con la
  v40 si el handoff lo permite. El trabajo solo termina con el clon
  idéntico en todo lo verificable sin la cuenta de javier.
