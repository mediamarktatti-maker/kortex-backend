# ENTRADA-v42 — siguiente bloque del clon Dexter

Versión de trabajo: **dexter-clon-backend-v42** (base v41 entregada).
Fecha de la entrada: 2026-12-06 23:41 UTC.

## Estado al arrancar v42 (heredado de v41)

- Router **308/308** (locales 285, sin_local 23, 501_sin_clave 4,
  sin_implementar 5). Tests **122/122 PASS** (`python3 tests/run_tests.py`).
  Replay strict 270/8/18, dev 112/166/18 (idéntico a v40).
- **Clerk completo en v41**: secret key llegó (chat 00:29 CET +
  `clerk.txt` 283 líneas, md5 `fcf3fe6b…`, misma clave en `.env.clerk`,
  NO una rotación) y se verificó en vivo contra la Backend API
  (`GET /v1/instance` → 200, instancia `ins_3N719aulnRvgItgvm0SCtAG6WaR`,
  `development`, `max_allowed_users: 100`). Publishable key
  `pk_test_…` confirmada (misma que `clerk.txt`, app
  `app_3N719bM3IxLlBwCaod23BVg2qfc`, desarrollo). **PENDIENTE de javier:
  rotar la secret key en el Dashboard de Clerk por haber pasado por el
  chat y enviar la nueva como archivo** (cuando llegue, re-verificar la
  Backend API en v42). **REGLA DURA: ningún valor secreto (keys, client
  secrets, tokens, base64) se copia en el clon, en informes ni en ZIPs
  — solo nombres de variables de entorno.**
- **OpenAI y xAI siguen sin llegar** (re-comprobado al empaquetar v41:
  ninguna variable OPENAI/XAI en el entorno; solo el falso positivo
  `JARVIS_TRACE_CONTEXT`). **Cuando lleguen (por variables de entorno /
  Secure Vault, nunca por chat): cablear y probar en vivo** — STT
  (gpt-4o-transcribe), realtime xAI, login Clerk real contra el clon.
  Sin ellas, modo local con mocks documentados.
- Sesión 3.5.4 vs v40, DUR=195: sin regresión, silencio ≥189 s en ambas
  pasadas (**17ª vez consecutiva**; (a) [203,951, 204,951] s, gap
  19,092 s; (b) [204,286, 205,286] s, gap 18,634 s; 2ª absoluta (b)
  +26,766 s, en la banda 25,34–30,00 s). **device_id se MANTIENE en
  `987207e7…` (5ª/6ª pasada)**; mínimo de la serie sigue 17,539 s
  (v24a). Feed + Clerk, 25ª ventana: sin cambios reales de cuerpo
  (3.5.4; JWKS **26ª ventana sin rotación**); **X-Clerk-Cell sigue
  AUSENTE (4ª ventana consecutiva)**. `/health` en vivo sigue `fc04fdd`
  (23:18:29 UTC, uptime 33.766 s, 71 B). Comparación clon 16/16.
- B271/B272 implementados en v41 (`501_sin_clave`, canje real tras
  clave, sin persistencia de tokens); `TWITCH_SCOPES_UNION` 35 scopes
  (+ 2 opcionales de polls). El canje real **no se ha ejercitado** (sin
  client secrets en el entorno del clon + redirect URIs propias sin
  registrar).

## Bloque 1 — claves y conexiones (prioridad máxima CUANDO lleguen)

1. **Clerk**: rotación de la secret key pendiente (javier). Cuando
   llegue la nueva como archivo: guardar como `.env.clerk` (modo 600),
   re-verificar `GET /v1/instance` solo con lectura (sin volcar el
   valor), actualizar `verificacion-clerk-v41.md` → versión v42.
   **Decisión pendiente de javier**: ¿el clon sirve la Frontend API de
   Kortex (`CLERK_PUBLISHABLE_KEY`/`CLERK_APP_ID` ya cableadas como
   presencia en `/__clon/info`) o sigue sirviendo el Clerk capturado
   de Dexter? Sin su decisión, no cambiar el comportamiento.
2. **OpenAI + xAI cuando lleguen**: `OPENAI_API_KEY` (STT
   gpt-4o-transcribe + realtime) y `XAI_API_KEY` (realtime) como
   variables de entorno; probar STT/TTS/realtime reales contra el clon
   (voz Mark, `inworld-tts-1.5-mini`).
3. **Inworld**: clave verificada en vivo por el analizador
   (`GET /tts/v1/voices` 200, 447 voces) pero **no puesta en el
   entorno del clon**. Probar TTS real contra el clon en v42
   exportando `INWORLD_API_KEY` (solo en el entorno, nunca en código
   ni ZIPs).
4. **Discord/Twitch/Kick/Telegram**: client secrets verificados en
   vivo, pero no en el entorno del clon. Con ellos: canje real B271/
   B272 (exportar `DISCORD_CLIENT_SECRET`/`TWITCH_CLIENT_SECRET` +
   IDs y redirect URIs propias registradas). Registrar las redirect
   URIs del clon en Discord/Twitch/Kick (pendiente de javier).
   Confirmar que el Client ID de Twitch es el de la app de Kortex
   (el archivo no trae el nombre); Discord: faltan scopes OAuth y bot
   token.
5. Si nada llega antes de empaquetar v42, no bloquear: documentar el
   estado y dejarlo para v43.

## Bloque 2 — sesión cliente 3.5.4 contra el clon v41 (DUR=195)

- Vigilar gap mínimo (17,539 s de v24a; v41: 19,092/18,634 s) y
  **device_id: ¿se mantiene `987207e7…` 7ª/8ª pasada?** (causa del
  cambio de v39 sigue NO VERIFICADA). Vigilar si la 2ª absoluta (b)
  se mantiene en la banda 25,34–30,00 s (v41b: +26,766 s).
- Silencio ≥189 s: **18ª vez consecutiva** si se establece en ambas
  pasadas.
- Montaje: `rsync -a --no-owner --no-group` (lección v38), `sed -i`,
  `app-update.yml` a `.../prod` ANTES de la primera pasada y
  restaurado a `.../updater` después de la (b). Parar clones por PID
  exacto; puertos libres al final.

## Bloque 3 — feed R2 + Clerk, vigesimosexta ventana

- ¿Sigue 3.5.4? ¿Hay 3.5.5? JWKS **27ª ventana sin rotación**; K01/K02
  LM + PoP; K07 normalizar id efímero + timestamps; **vigilar si
  `X-Clerk-Cell` vuelve** (ausente 4ª ventana consecutiva en v41;
  v37 la tenía en 5). Comparación clon 16/16.

## Bloque 4 — `/health` en vivo

Release (¿sigue `fc04fdd`?) + uptime + tamaño, antes de parchear nada.
El real mide 71 B con uptime de 5 dígitos; el clon sirve 72 B por
diseño (uptime de 6 dígitos) — documentado en `health_body()`.

## Bloque 5 — leftovers del directo (sin evidencia nueva, documentar)

B73 contenido real no reproducible; B91 demo vs vacío (divergencia
confirmada; mantener demo, no romper test_17); B48 `expected_revision`
distinto (¿409?); B146 ambigüedad id-vs-auth; B57 umbrales; B104 no
acumula el thread; B196 cuerpo de Pro de pago sigue inferido (todo lo
observado es TRIAL). AutoBlur sigue 0 en 3 capturas (vía
cuenta/backend, no el directo; siguiente prueba sería Pro de pago +
horas compradas — decisión y gasto de javier). device_id sigue sin
verificar su origen; voz audio/WSS no capturable vía proxy WinINET
(con las claves del bloque 1, probar STT/TTS/realtime reales contra
el clon). Callbacks B271/B272: canje real no ejercitado (falta la
clave en el entorno + redirect URI propia).

## Bloque 6 — limpieza pendiente

Deriva U01 preexistente (`inferido` en endpoints.json, `observado` en
endpoints-estado.json): documentar, no tocar sin evidencia.

## Bloque 7 — Docker

Bloqueado en esta VM (dockerd arranca, `docker run` falla setns).
Documentado; no reintentarlo sin cambio de entorno.

## Lecciones de harness (de v30–v41, no repetir)

- `rsync -a --no-owner --no-group` para copiar `packed/` (el `cp -a`
  puede detenerse en silencio a mitad de copia); verificar la lista de
  ficheros. Nunca `sed > mismo-fichero` (usar `.tmp` o `sed -i`).
- `server.py` no acepta el puerto como argumento posicional — usar
  `--port N`. Tarda >6 s en arrancar (esperar ~10 s). Parar servidores
  por PID exacto (vía `ss -ltnp`), nunca `pkill -f` ni `ps aux | grep`
  con el patrón en la misma línea. Todo en PRIMER PLANO de `muse.exec`
  (nunca `setsid nohup … &`); NUNCA `| tee log | head -5` en el pipe
  del clon (lo rompe, rc=52 — v29); long waits con `exec` + `sleep`,
  no `process.poll` largo.
- `normaliza-electron.py` vuelca a stdout (siempre con redirección `>`).
  La DB de sonda va bajo el workspace, nunca en `/tmp`.
  `compara-clon-vNN.py` NO arranca el clon: verificar el puerto 18097
  en escucha antes. Ordenar multisets con `LC_ALL=C`.
- Generador: al sustituir texto viejo extraído por `span`, el texto
  nuevo debe terminar exactamente igual que el viejo (con o sin `\n`
  final); el ancla de fin debe ser un comentario único posterior, no una
  línea `assertEqual` repetida. Verificar conteos de literales con
  `grep -c` antes de fijar `count=`. Al añadir un id a un set
  `ESPECIAL_*`, verificar que también esté en `ESPECIAL`. El contador
  de docs no distingue "cabecera redactada" de "nombre mencionado":
  verificar con `grep -c`. Al hacer `replace` sobre un gate-comment
  acumulado, el argumento viejo es la línea NUEVA del parche anterior.
  Nunca emitir rutas Windows con barras invertidas en un script
  generado.
- **Lección v39: `span_replace` conserva el ancla de inicio — el bloque
  nuevo NO debe re-incluirla; si el bloque nuevo necesita cambiar la
  primera línea, sustituirla antes con un `replace()` aparte.**
- **Lección v41: `grep -c` cuenta LÍNEAS, no ocurrencias.** El ancla
  "Tests 121/121, router 308/308." aparece 2 veces en la MISMA línea
  del README (inicio y fin del párrafo v40) y `grep -c` devolvió 1.
  Antes de fijar un ancla, verificar con `count()` en Python
  (p. ej. `open(f).read().count(ancla)`) o con `grep -o`.
- Si un reinicio del servicio mata una pasada a mitad de ventana,
  preservar el intento y repetir la pasada entera desde cero.
- Criterios de sesión (decisión v24): el gap 1ª→2ª consulta de
  manifiesto es el criterio principal y único; reapertura solo si gap
  < 17,5 s. Las absolutas son solo observaciones (banda 25,34–30,00 s).
  Mínimo de la serie: 17,539 s (v24a). DUR=195, silencio ≥189 s.
- **El `informe-vNN.md` debe estar COMPLETO (sin placeholders) ANTES de
  empaquetar (lección v37). El tamaño/md5 del propio ZIP no van en el
  informe (autorrefencia: el informe va dentro del ZIP) — constan en el
  informe de entrega del coordinador. Y `ENTRADA-vN+1.md` debe quedar
  DENTRO del ZIP (lección v40: en v40 faltó).**
- `/tmp` es un tmpfs de 512 MB: **NUNCA extraer ni verificar ahí**. Todo
  bajo `~/workspace/dexter-clon/`. Verificar ZIPs con `zipfile` en
  memoria.
- `aplicar-parche-v39.py`/`aplicar-parche-v40.py`/`aplicar-parche-v41.py`
  se escribieron directamente (no derivados del generador de 1.271
  líneas `tools/gen-parche-v38.py`): el alcance era pequeño y el script
  es reproducible y autónomo. Si el parche de v42 es pequeño, el mismo
  enfoque vale; si es grande, derivar del generador.
- **Lección v40: `k07-efimero-vNN.md` vive en la RAÍZ de `dexter-clon/`,
  no en `feed-clerk-vNN/`** (el empaquetador lo espera en raíz; en v40
  el primer empaquetado falló por eso y hubo que moverlo).
- **Lección v40: el clon de comparación 18097 se arranca a mano** (no hay
  `start-clon` para ese puerto): parar por el PID del proceso `python3`
  (vía `ss -ltnp`), no por el PID del envoltorio bash.
- **Lección v40 (empaquetador): el ancla de cola del párrafo de
  integración del INDICE comparte texto con la nota de
  `informe-vNN.md`** — distinguirla por el cierre `",` (INDICE) frente
  a `"),` (nota FILES).
- **Lección v41 (verificación Clerk): `urllib` agota el timeout (20 s)
  contra el proxy al llamar a `api.clerk.com`** (misma incidencia que
  el analizador en los POST a Discord/Twitch/Kick/Inworld). Usar
  `curl -K -` con la clave solo por stdin del config, nunca en disco,
  argv ni salida; la llamada pasa en <1 s.
- LEGIONS + heartbeat pausados desde 2026-12-06 00:22 CET por orden de
  javier (100% Dexter); no es cancelación, reactivar solo cuando él lo
  diga.

## Empaquetar

`~/workspace/your_files/dexter-clon-backend-v42-20261207.zip` con:
server.py actualizado, tests/ ampliados (RESULTADOS.md),
`informe-v42.md` **COMPLETO (sin placeholders)**, `INDICE.md`,
MD5SUMS.txt, **`ENTRADA-v43.md` DENTRO del ZIP**. Verificar: `unzip -t`
limpio + md5 **+ que el `informe-v42.md` dentro del ZIP sea el completo
(sin placeholders, byte-idéntico al de disco) y que `ENTRADA-v43.md`
esté dentro**. Trabajo en `~/workspace/dexter-clon/`. v1–v41 y
captura-total intactos (md5 re-verificados).

## Reglas duras

- **/tmp es un tmpfs de 512 MB: NUNCA extraigas ni verifiques ahí.**
  Todo bajo `~/workspace/dexter-clon/`. Verificar ZIPs con `zipfile`
  en memoria.
- Precisión total: cada cifra verificada con la tool real. Lo no
  verificado se marca NO VERIFICADO, nunca se inventa. Verifica
  colisiones de IDs antes de asignar (máx. B=272, C=6 en v39; B273 y
  C08 libres en v42).
- Sin credenciales de javier, sin su cuenta, sin logins, sin datos
  personales. NUNCA imprimir valores de secretos/tokens/keys.
- Al terminar la v42, NO te detengas: deja `ENTRADA-v43.md` con el
  siguiente bloque y sigue con la v43 en el mismo trabajo si el handoff
  lo permite; si no, lo arranco yo al recibir tu informe. El trabajo
  solo termina con el clon idéntico en todo lo verificable sin la
  cuenta de javier.

## Entrega

Informe final a mí con: endpoints, tests, sesiones del cliente contra
el clon, qué quedó NO VERIFICADO, y tamaño/md5 del ZIP. Nada a javier
directamente.
