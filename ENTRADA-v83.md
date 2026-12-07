# ENTRADA v83 — plan del coordinador (dexter-clon)

Fecha: 2026-12-07. Base: **v82 en empaquetado** (ZIP
`~/workspace/your_files/dexter-clon-backend-v82-20261207.zip`,
tests 131/131 PASS, router 308/308, `server.py` md5
`eaf47449cd92928499f1dcd84fdd20f4`, 3.009 líneas, 186.084 B).
Orden permanente de javier (2026-12-06 10:22 CET): **"nunca te
pares hasta tener el clon idéntico"**. Trabajo en
`~/workspace/dexter-clon/`. Al terminar, informe + ZIP a mí (el
padre), NADA a javier directamente.

## Estado v82 (verificado)

- Router 308/308 (locales 285, sin_local 23, `501_sin_clave` 2,
  `sin_implementar` 5); tests 131/131 PASS (79 servidor + 28
  realtime + 24 STRICT_AUTH; **sin test nuevo en v82**; test_78
  y test_79 de v76 siguen pinnando: OpenAI 429 → 502, xAI 403
  → 502); replay strict 273/5/18, dev 115/163/18 (0 cambios de
  clase vs v81; 50 filas difieren solo en `sha_clon` — **49 en
  modo dev + H01 en strict**; H01 en strict tiene sha DISTINTO
  (`467187cb…` en v82 vs `af33a74d…` en v81 — distinto segundo
  de `uptime_s`); **1 strict sha-only (H01, DIVERGENTE por
  release, no entre las filas EXACTO**; la lista de ids es la de
  v81 — H01 en dev sigue difiriendo; 5 divergencias strict
  confirmadas/correctas: H01, H05, H06, T04, U01a; 0 gaps
  reales).
- **§ GAPS A CERO delta v82: cerrados 0, nuevos 0; quedan 18 de 25.**
- **Sin créditos nuevos en v82 — no se re-midió el realtime**
  (BLOQUE 1 de ENTRADA-v82.md: el 429 fue de facturación, no de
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
- Sesión 3.5.4 vs clon v81, DUR=195, **sin regresión de
  comportamiento**: gaps 17,511/17,302 s — **(b) POR DEBAJO de
  17,5 s por primera vez (nuevo mínimo de la serie; la
  clasificación v19 se REABRE en v82b y se re-examina en §3.3
  de la sesión: timing de foco del cliente bajo Xvfb, NO
  desviación del clon, sin parche)**; (a) 17,511 s es nuevo
  mínimo por encima de 17,5 s por 0,011 s; silencio ≥189 s 58ª
  vez consecutiva ([203,596, 204,596] / [203,495, 204,495] s);
  2ª absoluta (a) +25,901 s EN BANDA (a 0,561 s del borde
  inferior); (b) +25,400 s EN BANDA (a 0,060 s del borde
  inferior — **segunda más ajustada de la serie** tras v55b
  +25,360 s; **se mantiene en banda** tras volver en v79b).
  `device_id` **SE MANTIENE en v82 en `f51f922c…` 9ª/10ª
  pasada** (sin reinicio nuevo de la VM en v82;
  `/etc/machine-id` mtime 14:13:14, mismo valor `b31d1327…`;
  uptime 115 min a las 16:08:02 UTC; causa VERIFICADA por 5ª
  vez en v78; derivación exacta sin verificar). Latencia
  ui-updates (b) 753,8 ms — outlier sin efecto (supera el
  máximo de la serie 551,8 ms de v38b). Sondas (b) en UNA sola
  ejecución (lección v66; RL 599/60); clon (a) 19 líneas, clon
  (b) 28 líneas (2 [key] + 1 arranque + 1 sonda manual GET
  /health previa, 16:03:01.732, mía); DB 2/1/0 en ambas.
  AutoBlur post-sesión 6/6 (shas idénticos a v20–v81). Texto
  heredado "(clon v80, …)" CORREGIDO a "(clon v81, …)".
  `app-update.yml` restaurado a `.../updater` (`diff` limpio).
- Feed + Clerk, 66ª ventana (16:01:16–16:01:34 UTC), 11/11 sin
  cambios reales: sigue 3.5.4; JWKS 67ª ventana sin rotación
  (cuerpo `5d8dd15b`); K01 NUEVA generación Sun, 06 Dec 2026
  14:31:04 GMT (ORD, HIT, Age 101576 — 34 líneas); K02 NUEVA
  generación Mon, 07 Dec 2026 16:01:26 GMT (SJC, EXPIRED, sin
  Age — 34 líneas, cuerpo redactado diff 0); K03 23 líneas
  (sin `Expires:`, con `s-maxage` e `immutable`, forma
  oscilante); K07 normalizado byte-idéntico
  sha `7838f44486fed793` (nuevo id efímero
  `client_3N9VVApJ8px8cTJNjGUbVjUyhdG`); `X-Clerk-Cell`
  AUSENTE 45ª ventana consecutiva; redacción `Authorization:`
  49ª vez; comparación clon 16/16 (PID 20484, DB en workspace,
  nunca /tmp).
- `/health` en vivo sigue `fc04fdd` (16:15:52 UTC, uptime
  112.404 s, 72 B); `/widgets/health` 401, 38 B.
- Rotación de la secret key de Clerk sigue pendiente
  (`clerk.txt` 283 líneas, md5 `fcf3fe6b…` sin cambio;
  re-verificado en v82). Token de Puter en
  `docs-servicios/.env.puter` (modo 600, 381 B) — NUNCA
  reproducir su valor; como pasó por el chat, conviene
  revocarlo/regenerarlo en el dashboard de Puter cuando javier
  pueda (avisar en el informe, no hacerlo). G-23 (JWT en modo
  dev) y Frontend API de Kortex sin decisión de javier: sin
  decisión, no cambiar el comportamiento.
- **Sin novedad de montaje en v82:** `sesion-v82` se montó directa
  desde `sesion-v81`, sin intento abortado ni reinicio de la VM;
  las cifras de v82 son todas medidas en mi ejecución.
- Lección v82: el `device_id` SE MANTIENE en v82 (sin reinicio
  nuevo de la VM en v82; machine-id `b31d1327…` desde 14:13:14
  UTC) — el Seguimiento del veredicto, §3.11 y §3.12 llevan el
  mantenimiento explícito en `deriva-informe-v82.py` (no
  desplazar "9ª/10ª pasada" a "11ª/12ª" sin el cambio de valor);
  el log del clon (b) tiene 28 líneas CON sonda manual GET
  /health previa (16:03:01.732, mía — no asumir 27) y el
  desglose es 2 [key] + 1 arranque + 1 sonda manual + 13 sondas
  + 5 sesión + 6 AutoBlur; K02 EXPIRED sin `Age` vuelve el
  fichero de cabeceras a 34 líneas (no asumir 35); K03 en la
  forma de 23 líneas sin `Expires:` (no asumir 24); la (b) SE
  MANTIENE EN BANDA en v82b (a 0,060 s del borde inferior —
  segunda más ajustada de la serie tras v55b) tras volver en
  v79b — el veredicto Gap y §3.4 llevan el texto explícito;
  **el gap (b) 17,302 s cae POR DEBAJO de 17,5 s por primera
  vez — la clasificación v19 se REABRE en v82b y se re-examina
  en §3.3 de la sesión (no escribir "CONFIRMADA, no se
  reabre")**; el gap (a) 17,511 s es nuevo mínimo por encima de
  17,5 s por 0,011 s; la latencia ui-updates (b) 753,8 ms
  supera el máximo de la serie (551,8 ms de v38b) — outlier sin
  efecto; el multiset (a)/(b) vs v81 difiere en 4 líneas de
  ruta (no 2); las filas G-13 de §2.1/§2.2 se arreglan con reps
  de FILA COMPLETA; las cabeceras §2a/§2b del informe de sesión
  de v81 llevaban las horas y PID reales de v81 (la lección v81
  se aplicó — no se repitió el defecto de v75);
  **las cabeceras §2a/§2b del informe de sesión: escribir las
  horas y PID reales de v83** (lección v76/v77/v78/v79/v80/v81/
  v82). **CORRECCIONES v82:** ninguna de cabeceras obsoletas —
  las cabeceras §3.1 y §4 del informe v81 ya llevaban los
  valores reales de v81 (verificado: §3.1 "+27,051/+26,526",
  §4 "sexagésima quinta ventana (44ª ventana)"); lo único que
  se actualiza por rango es "v42–v80"→"v42–v81" (§7/§8).
  "lección v66"–"lección v81" deben protegerse del
  desplazamiento (siguen siendo v66/v67/v68/v69/v70/v71/v72/v73/
  v74/v75/v76/v77/v78/v79/v80/v81).
- Lección v81: el `device_id` SE MANTIENE en v81 (sin reinicio
  nuevo de la VM en v81; machine-id `b31d1327…` desde 14:13:14
  UTC) — el Seguimiento del veredicto, §3.11 y §3.12 llevan el
  mantenimiento explícito en `deriva-informe-v81.py` (no
  desplazar "7ª/8ª pasada" a "9ª/10ª" sin el cambio de valor); la
  (b) SE MANTIENE EN BANDA en v81b (a 1,186 s del borde inferior)
  tras volver en v79b — el veredicto Gap y §3.4 llevan el texto
  explícito; el log del clon (b) tiene 28 líneas CON sonda manual
  GET /health previa (15:36:00.439, mía — no asumir 27); K02 HIT
  con `Age: 3328` pasa el fichero de cabeceras a 35 líneas (no
  asumir 34); K03 en la forma de 23 líneas sin `Expires:` (no
  asumir 24); el replay trae 50 filas sha-only (49 en dev + H01
  en strict; H01 en strict con sha DISTINTO `af33a74d…` vs
  `70c92308…` en v80 — la lista de ids es la de v80; H01 en dev
  sigue difiriendo); las cabeceras §2a/§2b del informe de sesión
  de v80 llevaban las horas y PID reales de v80 (la lección v80
  se aplicó — no se repitió el defecto de v75); las filas G-13
  de §2.1/§2.2 se arreglan con reps de FILA COMPLETA;
  **las cabeceras §2a/§2b del informe de sesión: escribir las
  horas y PID reales de v82** (lección v76/v77/v78/v79/v80/v81).
  **CORRECCIONES v81:** las cabeceras §3.1 y §4 del informe v80
  estaban obsoletas (citaban valores de v79) — en v81 llevan los
  valores reales de v81; también se corrigieron "Gaps cerrados
  en v79"→v81, "verificado en v79"→v81 (H01), "feed v79"→v81
  (U01a), "sin novedad en v79"→v81 (§6) y "v42–v79"→"v42–v80"
  (§7/§8). "lección v66"–"lección v80" deben protegerse del
  desplazamiento (siguen siendo v66/v67/v68/v69/v70/v71/v72/v73/
  v74/v75/v76/v77/v78/v79/v80).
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
  de §2.1/§2.2 se arreglan con reps de FILA COMPLETA.
  "lección v66"–"lección v79" deben protegerse del desplazamiento
  (siguen siendo v66/v67/v68/v69/v70/v71/v72/v73/v74/v75/v76/v77/v78/v79).
- Lección v79: el `device_id` SE MANTIENE en v79; (b) VUELVE A LA
  BANDA en v79b (a 1,014 s) tras caer por debajo por 0,414 s en
  v78b. Lección v78: el `device_id` CAMBIA en v78 (reinicio nuevo
  de la VM; machine-id `b31d1327…` desde 14:13:14 UTC) — 5ª
  verificación de la causa G-13; la (b) CAE POR DEBAJO de la banda
  en v78b (por 0,414 s — 5ª vez en la serie tras v39b, v52b, v72b
  y v75b). Lección v77: el `device_id` SE MANTIENE en v77; (b) SE
  MANTIENE EN BANDA en v77b (a 0,803 s) tras volver en v76b.
  Lección v76: el `device_id` SE MANTIENE en v76; (b) VUELVE A LA
  BANDA en v76b (a 0,970 s) tras caer por debajo por 0,053 s en
  v75b. Lección v75: el `device_id` SE MANTIENE en v75; (b) CAE
  POR DEBAJO de la banda por 0,053 s en v75b — 4ª vez tras v39b,
  v52b y v72b. Lección v74: el `device_id` SE MANTIENE en v74;
  (b) SE MANTIENE EN BANDA en v74b (a 0,734 s). Lección v73: el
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
  (la v81 termina en `...sin cambio):`) — verificar el final real
  antes de escribir el parche.

## BLOQUE 1 — Re-medición realtime si llegan créditos; canje real B271/B272
1. **Si javier añade créditos en OpenAI (billing) / compra
   créditos-licencias xAI para ese equipo antes de empaquetar
   v83, re-medir en vivo B108/B111/B97/B109 contra el clon v83**
   y cerrar los gaps que pasen: B108/B111 deberían pasar a 200
   con el cableado ya hecho; B97/B109 deberían acuñar la efímera
   (o dar 429 si el 429 es lo que toca — el 404 "Invalid URL"
   medido en v76 era gating de la cuenta, no una URL
   equivocada). **Si no llegan créditos, no re-probar los
   endpoints de pago sin cambio** (el 429 fue de facturación, no
   de rate-limit — no es un stop, pero no gastar llamadas de pago
   sin necesidad); documentar el bloqueo y dejar para v84.
2. **Canje real B271/B272** con client secrets + redirect URIs
   propias registradas + `code` real (G-08/G-09). Si nada llega,
   documentar y dejar para v84.
3. G-06/G-07 siguen cerrados por el puente Puter (STT y visión).
   **Puter ya no es vía para el realtime** (NO APTO por plan de
   pago, medido en v66 — no re-probar el WS beta sin cambio de
   plan; solo re-verificar si javier contrata el plan de pago).
   Rotación de ambas claves (pasaron por el chat): recomendarla
   en el informe, no hacerla yo.

## Alcance v83 (resto, en orden de impacto)
1. Sesión cliente 3.5.4 contra el clon **v82**, DUR=195: vigilar
   gap mínimo (nuevo mínimo 17,302 s de v82b; v82: 17,511/
   17,302 s — ¿otro gap por debajo de 17,5 s? **si cae, re-
   examinar con el método de v19 §3.6, como en v82b**) y
   `device_id`: ¿se mantiene `f51f922c…` 11ª/12ª pasada? Vigilar
   la 2ª absoluta (a) (+25,901 s, a 0,561 s del borde inferior;
   banda 25,34–30,00 s) y la (b) (v82: +25,400 s EN BANDA, a
   0,060 s — **segunda más ajustada de la serie** tras v55b —
   ¿se mantiene en banda tras volver en v79b?). Silencio ≥189 s:
   59ª vez consecutiva si se establece en ambas pasadas.
   Textos de sesión ya dicen "(clon v81, …)" en v82 — en v83 el
   clon real es v82: corregir con el sed adicional
   `s/clon v81/clon v82/g` al derivar los scripts (lección v64;
   el segundo sed "Clon v81 propio" → "Clon v82 propio" es
   aparte porque el primero es case-sensitive). **Cabeceras
   §2a/§2b del informe de sesión: escribir las horas y PID reales
   de v83** (lección v76: en v75 quedaron con horas/PID de v74
   por el SPECIFIC no casado). **Nunca redirigir la salida de
   `probes-v83b.py`** (lección v66: el script escribe su propio
   fichero vía `OUT`; invocar con `python3` directamente).
2. Feed R2 + Clerk, 67ª ventana: ¿sigue 3.5.4? ¿Hay 3.5.5? JWKS
   68ª ventana sin rotación; K01/K02 LM + PoP; K07 normalizar id
   efímero + timestamps (usar `client_<ID>` para el sha
   normalizado, lección v51); vigilar si `X-Clerk-Cell` vuelve
   (ausente 45ª ventana consecutiva en v82). Comparación clon
   16/16. Vigilar la forma de cabeceras de K03 (23 líneas sin
   `Expires:` en v82 — la forma oscila ventana a ventana) y de
   K02 (EXPIRED sin `Age` en v82 — 34 líneas).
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
8. § GAPS A CERO en `informe-v83.md` con el delta v83
   (cerrados, nuevos, total restante). La lista debe encoger
   versión a versión; lo bloqueado por falta de cuenta/claves
   queda en la lista como bloqueado con su evidencia (no se borra
   ni se da por cerrado). No se da por terminado hasta 100%
   verificado en todo lo verificable sin su cuenta.

## Empaquetar
`~/workspace/your_files/dexter-clon-backend-v83-20261207.zip` con:
`server.py` actualizado, tests/ ampliados (`RESULTADOS.md`),
`informe-v83.md` COMPLETO sin placeholders ANTES de empaquetar,
`INDICE.md`, `ENTRADA-v84.md` DENTRO del ZIP, `MD5SUMS.txt`.
Verificar: `unzip -t` limpio + md5 + `zipfile` en memoria +
`MD5SUMS` en memoria + `informe-v83.md` byte-idéntico a disco +
`ENTRADA-v84.md` dentro del ZIP. Trabajo en
`~/workspace/dexter-clon/`. v1–v82 y captura-total intactos (md5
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
- Al terminar la v83, NO te detengas: deja `ENTRADA-v84.md` con
  el siguiente bloque y sigue con la v84 en el mismo trabajo si
  el handoff lo permite; si no, lo arranco yo al recibir tu
  informe. El trabajo solo termina con el clon idéntico en todo
  lo verificable sin la cuenta de javier.

## Entrega
Informe final a mí con: endpoints, tests, sesiones del cliente
contra el clon, qué quedó NO VERIFICADO, y tamaño/md5 del ZIP.
Nada a javier directamente.
