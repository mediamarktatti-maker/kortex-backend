# ENTRADA v38 — clon Dexter backend

**RECONSTRUIDO, no el backend real.** Orden permanente de javier
(2026-12-06 10:22 CET): "nunca te pares hasta tener el clon
idéntico". Base: v37 entregada
(`~/workspace/your_files/dexter-clon-backend-v37-20261206.zip`,
tests 118/118 PASS, router 305/305, server.py md5 `63cfb238…`,
sha256 `c12c39fe…`). Leer `informe-v37.md` entero +
`captura-pro-implementacion-v37.md` antes de empezar.

## Estado al arrancar v38

- v37 implementó los cuerpos autenticados reales de la primera
  captura Pro (1.196 flujos): ~30 endpoints a `real_local`
  (persistido 179, real_local 101, inferido 158, observado 147).
  Puerta por `Authorization` en B01/B07/B08/B37/B142/B152/B217/B221.
  B47/B48 con estado persistido. B246 con los 9 previews reales.
  B196 cuerpo trial Pro. B90 `expires_in: 60`. B91 401 con cuerpo
  real (37 B). B109 sin propósito → xAI. N06 `too_new`.
- Sesión 3.5.4 vs v36 DUR=195 sin regresión: silencio ≥189 s 13ª
  vez consecutiva ((a) [204,201, 205,201] s / (b) [202,864,
  203,864] s); gaps 18,623/18,334 s (mínimo de la serie sigue
  17,539 s de v24a); `device_id`/`install_id` se MANTIENE en
  `27af5841…` (5ª/6ª pasada consecutiva; causa del cambio de v35
  NO VERIFICADA).
- Feed + Clerk 21ª ventana sin cambios reales de cuerpo (3.5.4
  sigue, JWKS 22ª ventana sin rotación; K07 `cf71b1a6beb1`;
  `X-Clerk-Cell: cell_01` se mantiene en las 5 respuestas Clerk).
- Release `/health` sigue `fc04fdd` (verificado en vivo 21:06:36
  UTC, uptime 25861 s).
- **Captura del DIRECTO GRABANDO en su PC desde 22:27 CET**
  (mitmdump pid 12112, `C:\Users\jhons\dexter-directo.mitm`,
  filtro Dexter; CA thumbprint `533BE360…`, BORRAR al cerrar).
  Comprobado antes de empaquetar v37 (21:42:52 UTC): **el `.mitm`
  del directo AÚN NO HA LLEGADO**.
- Segunda captura (mi-uso, sin filtro) CERRADA y analizada 22:24
  CET: `captura-pro/mi-uso-trafico.mitm`, 13.886.835 B, md5
  `a51ee93f…`, 1.132 flujos, ~336 s. Material para v38 (ver §4).

## Bloques v38 (orden de impacto)

1. **Sesión del cliente 3.5.4 contra el clon v37 con DUR=195** +
   vigilar gap mínimo (17,539 s; v37 gaps 18,623/18,334) y el
   `device_id` (¿se mantiene `27af5841…` 7ª/8ª pasada o cambia de
   nuevo?).
2. **Vigesimosegunda ventana feed + Clerk** (¿sigue 3.5.4? ¿hay
   3.5.5? JWKS 23ª ventana; K01/K02 LM + PoP; K07 normalizar id
   efímero + timestamps; verificar que el script sigue redactando
   el JWT de K07). **Vigilar `X-Clerk-Cell`:** ¿se mantiene
   `cell_01` en las 5 respuestas? ¿aparece en K03?
3. **Verificación en vivo de `GET /health` (release) antes de
   parchear nada:** si el release vuelve a cambiar, el clon queda
   desactualizado hasta la siguiente verificación; anotar release +
   uptime + tamaño. Si sigue `fc04fdd`, sin parche en ese punto.
4. **Datos reales del DIRECTO + mi-uso — solo vía las capturas
   mitmproxy, prioridad máxima:**
   - **Al arrancar, comprobar PRIMERO si el `.mitm` del directo
     (`dexter-directo.mitm`) ya llegó** (buscar en
     `~/workspace/dexter-clon/captura-pro/` o un handoff del
     coordinador padre). **Si llegó: implementarlo con evidencia
     ANTES que el resto** — AutoBlur (`session/start`,
     `session/end`, `status`, `notice` + relay de detección),
     los 7 sub-paths `/screen-watch/*` (B178), voz en vivo
     (OpenAI/Inworld/xAI: STT/TTS/realtime), `access/status` con
     `device_id` real (¡por fin verificable si la app vuelve a
     desbloquear la puerta en vivo!), `ui-updates` en directo.
     Implementar B265–B269 + B178 + C07 con los cuerpos, status y
     cabeceras reales, sin inventar nada; lo que el `.mitm` no
     cubra queda `sin_implementar` con evidencia.
   - **Segunda captura mi-uso (ya en disco):** B198
     `billing/portal` 409 para trial sin suscripción (5×, cuerpo
     por verificar); workflows PUT 409 (1×) + 200 (1×); Clerk POST
     `/v1/client/sessions/{id}/tokens` (11×) + `/touch` (9×)
     (Clerk, no backend — documentar, no en el router); PATCH
     `/v1/chat-assist/reading` YA implementado como B48 en v37
     (verificar contra la muestra de mi-uso: enabled=true,
     revision 1, status "unavailable"). Añadir tests con los
     cuerpos reales redactados (sin emails, nombres, ids
     personales ni tokens — solo formas, campos, status, tamaños
     y shas).
   - **Si el `.mitm` del directo NO llegó todavía: NO bloquear
     v38** — ejecutar los bloques 1–3 y 5–6 y, ANTES de
     empaquetar, volver a comprobar si llegó (una llegada tardía
     aún entra en v38); si sigue sin llegar, documentar el estado
     y dejar la implementación para v39. NUNCA uses credenciales
     que no haya dado él. **No hacer ningún acceso SSH en v38
     salvo que javier lo pida** (la captura del directo la cierra
     la otra vía).
5. **B91 stream 200:** el real no envía eventos en una ventana en
   reposo (v37 mantuvo los eventos demo). Decidir con evidencia
   del directo: si el directo muestra eventos reales de
   ejecución/orquestador, modelarlos; si el stream real es vacío
   en reposo, documentar y mantener el demo (no romper el test
   SSE sin evidencia).
6. **B48 follow-ups:** ¿qué pasa con `generation` al parchear?
   ¿status con twitch conectado (no observable: twitch siempre
   desconectado en lo capturado)? ¿`expected_revision` distinto
   de 0 (409?)? Solo con evidencia nueva.
7. Docker (bloqueado en esta VM: dockerd arranca, docker run falla
   setns — documenta, no pierdas tiempo reintentándolo sin cambio
   de entorno).
8. Todo lo demás que acerque al original, en orden de impacto. Si
   un bloque se cierra como imposible, documentarlo con evidencia
   y pasar al siguiente.

## Lecciones de harness (de v30–v37, no repetir)

- Al copiar `packed/`, cambiar `app-update.yml` a `.../prod`
  ANTES de la primera pasada y verificar el canal en el primer
  `ui-updates` (debe ser `prod` con `reason: 'main_mismatch'`).
- Parche-generador (v31): al hacer `replace` sobre un gate-comment
  acumulado, el argumento viejo es la línea NUEVA del parche
  anterior, no la vieja — verificar literalmente presente antes de
  correr.
- Generador (v32): al emparejar el docstring de un script con
  shebang, no anclar `^` al inicio del fichero.
- Generador (v33): al recortar un bloque viejo por ancla, el fin
  debe buscarse DESPUÉS del ancla completa (o del cierre de la
  llamada), nunca desde el inicio del ancla. Un cambio del propio
  script generado (p. ej. el sufijo de backup `.vNN`) es `rep()`
  del generador, nunca `pN()` del parche. Los docs embebidos se
  emiten como `r"""..."""`; el `swap_doc` debe casar `= r"""`
  (no `= """`).
- Generador (v34): al contar ocurrencias de un literal que es
  prefijo de una cadena larga, contar sin las comillas de cierre
  (el nuevo del párrafo no lleva cierre tras el punto); y revisar
  que el ancla de un párrafo no deje fuera su prefijo
  (`**vNN establece`).
- Generador (v35): **nunca emitir rutas Windows con barras
  invertidas en un script generado: usar barras normales
  (`C:/...`) o construirlas con `chr(92)`; verificar el nivel de
  barras con `repr()` antes de ejecutar el generado.**
- Generador (v36): **el conteo de literales de cabecera en
  `test_server.py` crece con cada test nuevo: en v37 es 16
  (test_49..test_64) — verificar con `grep -c` antes de fijar el
  `count=` del parche.**
- Generador (v37): **al sustituir un texto viejo extraído por
  `span`, el texto nuevo debe terminar exactamente igual que el
  viejo (con o sin `\n` final); verificarlo en los 3 casos (línea
  sola, bloque con ancla de fin, bloque con comentario de cierre).
  La primera aplicación de v37 dejó `SyntaxError` por dos
  reemplazos de una sola línea sin `\n` + un `span` que se comía
  el comentario `# -- updater OTA`; se restauró desde los backups
  `.v36` y se reaplicó limpio.**
- Docs (v36): **el contador que imprime el script de redacción no
  distingue "cabecera redactada" de "nombre mencionado": verificar
  el contenido real de los ficheros con `grep -c` antes de
  escribir el informe.**
- **Sondas (v33–v36): `server.py` no acepta el puerto como
  argumento posicional — usar `--port N`. El servidor tarda >6 s
  en arrancar (esperar ~10 s antes de la primera sonda).** Al parar
  un servidor arrancado con `&`, el PID guardado puede ser el del
  subshell; verificar el puerto con `ss` y cerrar con `fuser -k`
  si sigue escuchando.
- **Harness (v35/v36): `normaliza-electron.py` vuelca a stdout;
  siempre con redirección `>`, nunca con segundo argumento. La DB
  de sonda va bajo el workspace, nunca en `/tmp`. Ni los cuerpos
  pequeños de sonda van a `/tmp` (lección v36).
  `compara-clon-vNN.py` NO arranca el clon: verificar el puerto
  18097 en escucha antes de ejecutarlo.**
- **Harness (v37): parar servidores por el PID guardado, nunca
  por `ps aux | grep` con el patrón en la misma línea de comandos
  (el `grep` casa con el propio shell y lo mata con SIGTERM).**
- **Sesión (v37): ordenar multisets con `LC_ALL=C` al comparar
  entre versiones (la locale por defecto cambia el orden).**
- Todo en PRIMER PLANO de `muse.exec` (nunca
  `setsid nohup … &`); servidores locales con PID guardado, SE
  PARAN al final, puertos libres confirmados. Parar procesos por
  PID exacto, nunca `pkill -f`. NUNCA `| tee log | head -5` en el
  pipe del clon (lo rompe, rc=52 — v29); long waits con `exec` +
  `sleep`, not long-timeout `process.poll` (apparent ~190 s delay
  — v29); si un reinicio del servicio mata una pasada a mitad de
  ventana, preservar el intento como evidencia y repetir la pasada
  entera desde cero (v30).

## Empaquetar

`~/workspace/your_files/dexter-clon-backend-v38-20261206.zip` con:
server.py actualizado, tests/ ampliados (RESULTADOS.md),
`informe-v38.md`, `INDICE.md`, MD5SUMS.txt. Verificar: `unzip -t`
limpio + md5. Trabajo en `~/workspace/dexter-clon/`. v1–v37 y
captura-total intactos (md5 re-verificados).

## Reglas duras

- **/tmp es un tmpfs de 512 MB: NUNCA extraigas ni verifiques
  ahí.** Todo bajo `~/workspace/dexter-clon/`. Verificar ZIPs con
  `zipfile` en memoria.
- Precisión total: cada cifra verificada con la tool real. Lo no
  verificado se marca NO VERIFICADO, nunca se inventa. Verifica
  colisiones de IDs antes de asignar (máx. B=268, C=6 en v20; B270
  y C08 libres en v21–v37).
- Usa cualquier tool necesaria: mitmproxy, Ghidra, rea,
  onnxruntime, Docker, lo que haga falta.
- Al terminar la v38, NO te detengas: deja `ENTRADA-v39.md` con el
  siguiente bloque y sigue con la v39 en el mismo trabajo si el
  handoff lo permite; si no, lo arranco yo al recibir tu informe.
  El trabajo solo termina con el clon idéntico en todo lo
  verificable sin la cuenta de javier.
