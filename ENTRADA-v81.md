# ENTRADA v81 — plan del coordinador (dexter-clon)

Fecha: 2026-12-07. Base: **v80 en empaquetado** (ZIP
`~/workspace/your_files/dexter-clon-backend-v80-20261207.zip`,
tests 131/131 PASS, router 308/308, `server.py` md5
`7d7fbb7e00eac5639dc154be369edcb2`, 3.009 líneas). Orden
permanente de javier (2026-12-06 10:22 CET): **"nunca te pares
hasta tener el clon idéntico"**. Trabajo en
`~/workspace/dexter-clon/`. Al terminar, informe + ZIP a mí (el
padre), NADA a javier directamente.

## Estado v80 (verificado)

- Router 308/308 (locales 285, sin_local 23, `501_sin_clave` 2,
  `sin_implementar` 5); tests 131/131 PASS (79 servidor + 28
  realtime + 24 STRICT_AUTH; **sin test nuevo en v80**; test_78
  y test_79 de v76 siguen pinnando: OpenAI 429 → 502, xAI 403
  → 502); replay strict 273/5/18, dev 115/163/18 (0 cambios de
  clase vs v79; 50 filas difieren solo en `sha_clon` — **49 en
  modo dev + H01 en strict**; H01 en strict tiene sha DISTINTO
  (`70c92308…` en v80 vs `f7b2d78f…` en v79 — distinto segundo
  de `uptime_s`); **1 strict sha-only (H01, DIVERGENTE por
  release, no entre las filas EXACTO**; la lista de ids es la de
  v79 — H01 en dev sigue difiriendo; 5 divergencias strict
  confirmadas/correctas: H01, H05, H06, T04, U01a; 0 gaps
  reales).
- **§ GAPS A CERO delta v80: cerrados 0, nuevos 0; quedan 18 de 25.**
- **Sin créditos nuevos en v80 — no se re-midió el realtime**
  (BLOQUE 1 de ENTRADA-v80.md: el 429 fue de facturación, no de
  rate-limit — no es un stop, pero no gastar llamadas de pago sin
  necesidad). El cableado realtime **medido en vivo en v76**
  (clon v76 puerto 18098, claves reales,
  `keys-check-v76/NOTA-cableado-v76.md`, NUNCA en el ZIP la
  carpeta `keys-check-v76/` con respuestas crudas) sigue
  vigente: B108 STT → **502, upstream 429**
  `insufficient_quota` (OpenAI sin créditos); B111 visión →
  **502, 429**; B97 voice-turn → **502, upstream 404** "Invalid
  URL (POST /v1/realtime/transcription_sessions)"; B109 xAI →
  **502, upstream 403** `permission-denied` (team sin créditos
  ni licencias); B109 purpose `transcri` → **502, 404** mismo
  "Invalid URL". **Hallazgo de v76 (sigue vigente):** las rutas
  realtime REST devuelven 404 para este equipo — probado directo
  con curl con la clave real sin header beta, con
  `OpenAI-Beta: realtime=v1` y con `OpenAI-Beta: assistants=v2`
  (siempre 404); las rutas son las correctas según la referencia
  oficial de OpenAI; el cliente real no las llama desde `main.js`
  (0 ocurrencias) — el canje de la efímera es trabajo del
  backend, por eso existen B97/B109. El 404 es gating de la
  cuenta (equipo recién creado, sin créditos ni licencias), no
  una URL equivocada del clon: el clon propaga el estado del
  upstream tal cual (502 con `status_upstream`). Puter realtime
  sigue NO APTO por plan de pago (medido en v66). G-06/G-07
  siguen cerrados por el puente Puter (STT y visión). Rotación
  de ambas claves (pasaron por el chat): recomendarla en el
  informe, no hacerla yo.
- Sesión 3.5.4 vs clon v79, DUR=195, sin regresión: gaps
  18,577/18,719 s; silencio ≥189 s 56ª vez consecutiva
  ([203,570, 204,570] / [204,783, 205,783] s); 2ª absoluta (a)
  +26,775 s EN BANDA (a 1,435 s del borde inferior); (b)
  +25,770 s EN BANDA (a 0,430 s del borde inferior — **se
  mantiene en banda** tras volver en v79b). `device_id`
  **SE MANTIENE en v80 en `f51f922c…` 5ª/6ª pasada** (sin reinicio
  nuevo de la VM en v80; `/etc/machine-id` mtime 14:13:14, mismo
  valor `b31d1327…`; uptime 61 min a las 15:14:49 UTC; causa
  VERIFICADA por 5ª vez en v78; derivación exacta sin
  verificar). Sondas (b) en UNA sola ejecución (lección v66; RL
  599/60); clon (a) 19 líneas, clon (b) 28 líneas (27 + 1 sonda
  manual GET /health previa, 15:10:24.648, mía); DB 2/1/0 en
  ambas. AutoBlur post-sesión 6/6 (shas idénticos a v20–v79).
  Texto heredado "(clon v78, …)" CORREGIDO a "(clon v79, …)".
  `app-update.yml` restaurado a `.../updater` (`diff` limpio).
- Feed + Clerk, 64ª ventana (15:08:17–15:08:34 UTC), 11/11 sin
  cambios reales: sigue 3.5.4; JWKS 65ª ventana sin rotación
  (cuerpo `5d8dd15b`); K01 NUEVA generación Sun, 06 Dec 2026
  15:18:50 GMT (SEA, HIT, Age 91278 — 34 líneas); K02 NUEVA
  generación Mon, 07 Dec 2026 15:08:27 GMT (SEA, HIT, sin Age —
  34 líneas, cuerpo redactado diff 0); K03 24 líneas (con
  `Expires:`, forma oscilante); K07 normalizado byte-idéntico
  sha `7838f44486fed793` (nuevo id efímero
  `client_3N9P3T2fnJjTLeEp2UTIQrF6Y2P`); `X-Clerk-Cell`
  AUSENTE 43ª ventana consecutiva; redacción `Authorization:`
  47ª vez; comparación clon 16/16 (PID 11945, DB en workspace,
  nunca /tmp).
- `/health` en vivo sigue `fc04fdd` (15:04:38 UTC, uptime
  108.129 s, 72 B); `/widgets/health` 401, 38 B.
- Rotación de la secret key de Clerk sigue pendiente
  (`clerk.txt` 283 líneas, md5 `fcf3fe6b…` sin cambio;
  re-verificado en v80). Token de Puter en
  `docs-servicios/.env.puter` (modo 600, 381 B) — NUNCA
  reproducir su valor; como pasó por el chat, conviene
  revocarlo/regenerarlo en el dashboard de Puter cuando javier
  pueda (avisar en el informe, no hacerlo). G-23 (JWT en modo
  dev) y Frontend API de Kortex sin decisión de javier: sin
  decisión, no cambiar el comportamiento.
- **Sin novedad de montaje en v80:** `sesion-v80` se montó directa
  desde `sesion-v79`, sin intento abortado ni reinicio de la VM;
  las cifras de v80 son todas medidas en mi ejecución.
- Lección v80: el `device_id` SE MANTIENE en v80 (sin reinicio
  nuevo de la VM en v80; machine-id `b31d1327…` desde 14:13:14
  UTC) — el Seguimiento del veredicto, §3.11 y §3.12 llevan el
  mantenimiento explícito en `deriva-informe-v80.py` (no
  desplazar "5ª/6ª pasada" a "7ª/8ª" sin el cambio de valor); la
  (b) SE MANTIENE EN BANDA en v80b (a 0,430 s del borde inferior)
  tras volver en v79b — el veredicto Gap y §3.4 llevan el texto
  explícito; el log del clon (b) tiene 28 líneas CON sonda manual
  GET /health previa (15:10:24.648, mía — no asumir 27); K02 HIT
  sin `Age` mantiene el fichero de cabeceras en 34 líneas (no
  asumir 35); K03 en la forma de 24 líneas con `Expires:` (no
  asumir 23); el replay trae 50 filas sha-only (49 en dev + H01
  en strict; H01 en strict con sha DISTINTO `70c92308…` vs
  `f7b2d78f…` en v79 — la lista de ids es la de v79; H01 en dev
  sigue difiriendo); las cabeceras §2a/§2b del informe de sesión
  de v79 llevaban las horas y PID reales de v79 (la lección v79
  se aplicó — no se repitió el defecto de v75); las filas G-13
  de §2.1/§2.2 se arreglan con reps de FILA COMPLETA;
  **las cabeceras §2a/§2b del informe de sesión: escribir las
  horas y PID reales de v81** (lección v76/v77/v78/v79/v80).
  "lección v66"–"lección v79" deben protegerse del desplazamiento
  (siguen siendo v66/v67/v68/v69/v70/v71/v72/v73/v74/v75/v76/v77/v78/v79).
- Lección v79: el `device_id` SE MANTIENE en v79 (sin reinicio
  nuevo de la VM en v79; machine-id `b31d1327…` desde 14:13:14
  UTC) — el Seguimiento del veredicto, §3.11 y §3.12 llevan el
  mantenimiento explícito en `deriva-informe-v79.py` (no
  desplazar "3ª/4ª pasada" a "5ª/6ª" sin el cambio de valor); la
  (b) VUELVE A LA BANDA en v79b (a 1,014 s del borde inferior)
  tras caer por debajo por 0,414 s en v78b — el veredicto Gap y
  §3.4 llevan el texto explícito; el log del clon (b) tiene 28
  líneas CON sonda manual GET /health previa (14:46:20.815,
  mía — no asumir 27); K02 HIT sin `Age` mantiene el fichero de
  cabeceras en 34 líneas (no asumir 35); el replay trae 50 filas
  sha-only (49 en dev + H01 en strict; H01 en strict con sha
  DISTINTO `f7b2d78f…` vs `28008f48…` en v78 — la lista de ids es
  la de v78; H01 en dev sigue difiriendo); las cabeceras §2a/§2b
  del informe de sesión de v78 llevaban las horas y PID reales
  de v78 (la lección v78 se aplicó — no se repitió el defecto de
  v75); las filas G-13 de §2.1/§2.2 se arreglan con reps de FILA
  COMPLETA; **las cabeceras §2a/§2b del informe de sesión:
  escribir las horas y PID reales de v80** (lección v76/v77/v78).
  "lección v66"–"lección v78" deben protegerse del desplazamiento
  (siguen siendo v66/v67/v68/v69/v70/v71/v72/v73/v74/v75/v76/v77/v78).
- Lección v78: el `device_id` CAMBIA en v78 (reinicio nuevo de la
  VM; machine-id `b31d1327…` desde 14:13:14 UTC) — el Seguimiento
  del veredicto, §3.11 y §3.12 llevan el cambio explícito en
  `deriva-informe-v78.py` (no desplazar "1ª/2ª pasada" a "3ª/4ª"
  sin el cambio de valor); la (b) CAE POR DEBAJO de la banda en
  v78b (por 0,414 s — 5ª vez en la serie tras v39b, v52b, v72b y
  v75b) — el veredicto Gap y §3.4 llevan el texto explícito; el
  log del clon (b) tiene 28 líneas CON sonda manual GET /health
  previa (14:20:59.995, mía — no asumir 27); K02 EXPIRED sin
  `Age` mantiene el fichero de cabeceras en 34 líneas (no asumir
  35); el replay trae 50 filas sha-only (49 en dev + H01 en
  strict; H01 en dev vuelve a diferir); las cabeceras §2a/§2b del
  informe de sesión de v77 llevaban las horas y PID reales de
  v77 (la lección v77 se aplicó — no se repitió el defecto de
  v75); las filas G-13 de §2.1/§2.2 se arreglan con reps de FILA
  COMPLETA; **las cabeceras §2a/§2b del informe de sesión:
  escribir las horas y PID reales de v79** (lección v76/v77/v78).
  "lección v66"–"lección v77" deben protegerse del desplazamiento
  (siguen siendo v66/v67/v68/v69/v70/v71/v72/v73/v74/v75/v76/v77).
- Lección v77: el `device_id` SE MANTIENE en v77; (b) SE MANTIENE
  EN BANDA en v77b (a 0,803 s) tras volver en v76b; el log del
  clon (b) tiene 28 líneas CON sonda manual GET /health previa
  (13:47:19.809, mía — no asumir 27); K02 HIT sin `Age` mantiene
  el fichero de cabeceras en 34 líneas (no asumir 35); el replay
  trae 49 filas sha-only (48 en dev + H01 en strict; H01 en dev
  ya NO difiere); las cabeceras §2a/§2b del informe de sesión de
  v76 llevaban las horas y PID reales de v76 (la lección v76 se
  aplicó — no se repitió el defecto de v75); las filas G-13 de
  §2.1/§2.2 se arreglan con reps de FILA COMPLETA; **hallazgo 404
  realtime:** las rutas `/v1/realtime/sessions` y
  `/v1/realtime/transcription_sessions` son las correctas según
  la referencia oficial de OpenAI y el cliente real no las llama
  desde `main.js` (0 ocurrencias) — el 404 es gating de la
  cuenta, no una URL equivocada del clon; **trampa de inversión
  en la cadena principal** (lección v75): los reps de fragmento
  cuyo OLD es el SEGUNDO argumento de un rep no hacen nada o
  saltan versiones — reescribirlos como reemplazos de LLAMADA
  COMPLETA; el rep del print de restantes es especial: su primer
  argumento se queda en el par VIEJO (v72/v71 → segundo argumento
  v73/v72 en v75; v73/v72 → v74/v73 en v76) — desplazar el primer
  argumento también hace que el rep no case (count=0, lo caza el
  assert en runtime). Los asserts de count del `rep()` fallan en
  voz alta ante un desajuste — esa es la red de seguridad.
  "lección v66"–"lección v76" deben protegerse del desplazamiento.
- Lección v76: el `device_id` SE MANTIENE en v76; (b) VUELVE A LA
  BANDA en v76b (a 0,970 s) tras caer por debajo por 0,053 s en
  v75b; las cabeceras §2a/§2b del informe de sesión de v75
  llevaban las horas y PID de v74 porque el par SPECIFIC del
  deriva no casó tras el desplazamiento genérico (su OLD decía
  "clon v73" cuando el texto ya era "clon v74") — en v76 las
  cabeceras llevan las horas y PID reales.
- Lección v75: el `device_id` SE MANTIENE en v75; (b) CAE POR
  DEBAJO de la banda por 0,053 s en v75b — 4ª vez tras v39b, v52b
  y v72b. Lección v74: el `device_id` SE MANTIENE en v74; (b) SE
  MANTIENE EN BANDA en v74b (a 0,734 s). Lección v73: el
  `device_id` SE MANTIENE en v73; (b) VUELVE A LA BANDA en v73b
  (a 0,711 s) tras caer por debajo por 0,232 s en v72b. Lección
  v72: el `device_id` SE MANTIENE en v72; (b) POR DEBAJO de la
  banda por 0,232 s es la 3ª vez (tras v39b y v52b). Lección v71:
  el `device_id` SE MANTIENE en v71; K02 MISS sin `Age` mantiene
  34 líneas. Lección v70: el `device_id` CAMBIA en v70 (reinicio
  VM 09:35:59 UTC, 4ª verificación de la causa G-13). Lección
  v69: reps del Seguimiento y de la lista encadenada de §3.1
  llegan con el texto v68 MAL en deriva-informe-v68.py —
  parchear a mano con OLD = texto REAL de informe-sesion-v68.md.
  Lección v68: los `col_offset`/`end_col_offset` del AST son
  offsets en BYTES UTF-8 — cortar las líneas como bytes; un cambio
  de versión genérico colapsa las listas encadenadas y desplaza
  hechos históricos fijos — corregir a mano. Lección v67: la ancla
  del historial de `server.py` es el final de la ÚLTIMA entrada
  (la v79 termina en `...sin cambio):`) — verificar el final real
  antes de escribir el parche.

## BLOQUE 1 — Re-medición realtime si llegan créditos; canje real B271/B272
1. **Si javier añade créditos en OpenAI (billing) / compra
   créditos-licencias xAI para ese equipo antes de empaquetar
   v81, re-medir en vivo B108/B111/B97/B109 contra el clon v81**
   y cerrar los gaps que pasen: B108/B111 deberían pasar a 200
   con el cableado ya hecho; B97/B109 deberían acuñar la efímera
   (o dar 429 si el 429 es lo que toca — el 404 "Invalid URL"
   medido en v76 era gating de la cuenta, no una URL
   equivocada). **Si no llegan créditos, no re-probar los
   endpoints de pago sin cambio** (el 429 fue de facturación, no
   de rate-limit: no es un stop, pero no gastar llamadas de pago
   sin necesidad); documentar el bloqueo y dejar para v82.
2. **Canje real B271/B272** con client secrets + redirect URIs
   propias registradas + `code` real (G-08/G-09). Si nada llega,
   documentar y dejar para v82.
3. G-06/G-07 siguen cerrados por el puente Puter (STT y visión).
   **Puter ya no es vía para el realtime** (NO APTO por plan de
   pago, medido en v66 — no re-probar el WS beta sin cambio de
   plan; solo re-verificar si javier contrata el plan de pago).
   Rotación de ambas claves (pasaron por el chat): recomendarla
   en el informe, no hacerla yo.

## Alcance v81 (resto, en orden de impacto)
1. Sesión cliente 3.5.4 contra el clon **v80**, DUR=195: vigilar
   gap mínimo (17,539 s de v24a; v80: 18,577/18,719 s) y
   `device_id`: ¿se mantiene `f51f922c…` 7ª/8ª pasada? Vigilar
   la 2ª absoluta (a) (+26,775 s, a 1,435 s del borde inferior;
   banda 25,34–30,00 s) y la (b) (v80: +25,770 s EN BANDA, a
   0,430 s — ¿se mantiene en banda tras volver en v79b?).
   Silencio ≥189 s: 57ª vez consecutiva si se establece en ambas
   pasadas. Textos de sesión ya dicen "(clon v79, …)" en v80 —
   en v81 el clon real es v80: corregir con el sed adicional
   `s/clon v79/clon v80/g` al derivar los scripts (lección v64;
   el segundo sed "Clon v79 propio" → "Clon v80 propio" es
   aparte porque el primero es case-sensitive). **Cabeceras
   §2a/§2b del informe de sesión: escribir las horas y PID reales
   de v81** (lección v76: en v75 quedaron con horas/PID de v74
   por el SPECIFIC no casado). **Nunca redirigir la salida de
   `probes-v81b.py`** (lección v66: el script escribe su propio
   fichero vía `OUT`; invocar con `python3` directamente).
2. Feed R2 + Clerk, 65ª ventana: ¿sigue 3.5.4? ¿Hay 3.5.5? JWKS
   66ª ventana sin rotación; K01/K02 LM + PoP; K07 normalizar id
   efímero + timestamps (usar `client_<ID>` para el sha
   normalizado, lección v51); vigilar si `X-Clerk-Cell` vuelve
   (ausente 43ª ventana consecutiva en v80). Comparación clon
   16/16. Vigilar la forma de cabeceras de K03 (24 líneas con
   `Expires:` en v80 — la forma oscila ventana a ventana).
3. `/health` en vivo: release (¿sigue `fc04fdd`?) + uptime +
   tamaño, antes de parchear nada.
4. Decisión pendiente G-23 (JWT en modo dev) y Frontend API de
   Kortex: sin decisión de javier, no cambiar el comportamiento.
5. Leftovers del directo (sin evidencia nueva, documentar): B73,
   B48 `expected_revision`, B146, B57, B104, B196 (Pro de pago
   inferido, todo lo observado es TRIAL). AutoBlur sigue 0 en 3
   capturas.
6. Limpieza: deriva U01 preexistente (inferido en
   `endpoints.json`, observado en `endpoints-estado.json`):
   documentar, no tocar sin evidencia.
7. Docker: bloqueado en esta VM (dockerd arranca, `docker run`
   falla setns). Documentado; no reintentarlo sin cambio de
   entorno.
8. § GAPS A CERO en `informe-v81.md` con el delta v81
   (cerrados, nuevos, total restante). La lista debe encoger
   versión a versión; lo bloqueado por falta de cuenta/claves
   queda en la lista como bloqueado con su evidencia (no se borra
   ni se da por cerrado). No se da por terminado hasta 100%
   verificado en todo lo verificable sin su cuenta.

## Empaquetar
`~/workspace/your_files/dexter-clon-backend-v81-20261207.zip` con:
`server.py` actualizado, tests/ ampliados (`RESULTADOS.md`),
`informe-v81.md` COMPLETO sin placeholders ANTES de empaquetar,
`INDICE.md`, `ENTRADA-v82.md` DENTRO del ZIP, `MD5SUMS.txt`.
Verificar: `unzip -t` limpio + md5 + `zipfile` en memoria +
`MD5SUMS` en memoria + `informe-v81.md` byte-idéntico a disco +
`ENTRADA-v82.md` dentro del ZIP. Trabajo en
`~/workspace/dexter-clon/`. v1–v80 y captura-total intactos (md5
re-verificados). **Cita tamaños de ENTRADA medidos con `ls`**
(lección v52/v61).

## Reglas duras
- /tmp es un tmpfs de 512 MB: NUNCA extraigas ni verifiques ahí.
  Todo bajo `~/workspace/dexter-clon/`. Verificar ZIPs con
  `zipfile` en memoria.
- Todo en PRIMER PLANO de `muse.exec` (nunca `setsid nohup … &`);
  servidores locales con PID guardado, SE PARAN al final,
  puertos libres confirmados. Parar procesos por PID exacto,
  nunca `pkill -f`. Nunca `| tee log | head -5` en el pipe del
  clon (lo rompe, rc=52 — v29); redirigir a fichero.
- Precisión total: cada cifra verificada con la tool real. Lo no
  verificado se marca NO VERIFICADO, nunca se inventa. Verifica
  colisiones de IDs antes de asignar (máx. B=272, C=6; B273 y
  C08 libres).
- `app-update.yml` a `.../prod` ANTES de la primera pasada;
  verificar el canal en el primer `ui-updates` (debe ser `prod`
  con `reason: 'main_mismatch'`); restaurar a `.../updater`
  después de la pasada (b).
- `server.py` no toma puerto posicional — usar `--port N`; tarda
  >6 s en arrancar (esperar ~10 s). El clon de comparación
  18097 se arranca a mano (sin start-clon para ese puerto): parar
  por el PID del proceso `python3`, no el del wrapper bash. La DB
  del clon de comparación va en el workspace, NUNCA en /tmp
  (lección v73).
- El ZIP nunca lleva su propio tamaño/md5 en el informe
  (autorreferecia — van en el informe de entrega del
  coordinador).
- Al terminar la v81, NO te detengas: deja `ENTRADA-v82.md` con
  el siguiente bloque y sigue con la v82 en el mismo trabajo si
  el handoff lo permite; si no, lo arranco yo al recibir tu
  informe. El trabajo solo termina con el clon idéntico en todo
  lo verificable sin la cuenta de javier.

## Entrega
Informe final a mí con: endpoints, tests, sesiones del cliente
contra el clon, qué quedó NO VERIFICADO, y tamaño/md5 del ZIP.
Nada a javier directamente.
