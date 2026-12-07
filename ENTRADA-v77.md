# ENTRADA v77 — plan del coordinador (dexter-clon)

Fecha: 2026-12-07. Base: **v76 entregada** (ZIP
`~/workspace/your_files/dexter-clon-backend-v76-20261207.zip`,
tests 131/131 PASS, router 308/308). Orden permanente de javier
(2026-12-06 10:22 CET): **"nunca te pares hasta tener el clon
idéntico"**. Trabajo en `~/workspace/dexter-clon/`. Al terminar,
informe + ZIP a mí (el padre), NADA a javier directamente.

## Estado v76 (verificado)

- Router 308/308 (locales 285, sin_local 23, `501_sin_clave` 2,
  `sin_implementar` 5); tests 131/131 PASS (79 servidor + 28
  realtime + 24 STRICT_AUTH; test_78 y test_79 NUEVOS en v76:
  OpenAI 429 → 502, xAI 403 → 502); replay strict 273/5/18, dev
  115/163/18 (0 cambios de clase vs v75; 50 filas difieren solo
  en `sha_clon` — **49 en modo dev + H01 en strict**; H01 en
  strict tiene sha DISTINTO (`28008f48…` en v76 vs `2fd81a3d…`
  en v75 — distinto segundo de `uptime_s`);
  **1 strict sha-only (H01, DIVERGENTE por release, no entre las
  filas EXACTO**; la lista de ids es la misma que en v75;
  5 divergencias strict confirmadas/correctas: H01, H05, H06,
  T04, U01a; 0 gaps reales).
- **§ GAPS A CERO delta v76: cerrados 0, nuevos 0; quedan 18 de 25.**
- **Cableado realtime MEDIDO EN VIVO en v76** (clon v76 puerto
  18098, claves reales, `keys-check-v76/NOTA-cableado-v76.md`,
  NUNCA en el ZIP la carpeta `keys-check-v76/` con respuestas
  crudas): B108 STT → **502, upstream 429** `insufficient_quota`
  (OpenAI sin créditos); B111 visión → **502, 429**; B97
  voice-turn → **502, upstream 404** "Invalid URL (POST
  /v1/realtime/transcription_sessions)"; B109 xAI → **502,
  upstream 403** `permission-denied` (team sin créditos ni
  licencias); B109 purpose `transcri` → **502, 404** mismo
  "Invalid URL". **Hallazgo nuevo v76:** las rutas realtime REST
  (`/v1/realtime/sessions`, `/v1/realtime/transcription_sessions`)
  devuelven 404 para este equipo — probado directo con curl con
  la clave real sin header beta, con `OpenAI-Beta: realtime=v1`
  y con `OpenAI-Beta: assistants=v2` (siempre 404); las rutas
  son las correctas según la referencia oficial de OpenAI; el
  cliente real no las llama desde `main.js` (0 ocurrencias de
  `transcription_sessions`, `realtime/sessions` y `OpenAI-Beta` —
  el canje de la efímera es trabajo del backend, por eso existen
  B97/B109). El 404 es gating de la cuenta (equipo recién
  creado, sin créditos ni licencias), no una URL equivocada del
  clon: el clon propaga el estado del upstream tal cual (502 con
  `status_upstream`). Puter realtime sigue NO APTO por plan de
  pago (medido en v66). G-06/G-07 siguen cerrados por el puente
  Puter (STT y visión). Rotación de ambas claves (pasaron por el
  chat): recomendarla en el informe, no hacerla yo.
- Sesión 3.5.4 vs clon v75, DUR=195, sin regresión: gaps
  18,820/18,904 s; silencio ≥189 s 52ª vez consecutiva
  ([204,026, 205,026] / [204,437, 205,437] s); **2ª absoluta (a)
  +26,594 s en banda** (a 1,254 s del borde inferior); **(b)
  +26,310 s EN BANDA** (a 0,970 s del borde inferior — **vuelve
  a la banda** tras caer por debajo por 0,053 s en v75b; solo
  observación, decisión v24).
  **`device_id` SE MANTIENE en `e4c16dfd…` 13ª/14ª pasada** (sin
  reinicio nuevo en v76, `/etc/machine-id` con mtime 09:35:59,
  mismo valor `6d09508d…`; uptime 3 h 45 min a las 13:21:18 UTC;
  causa VERIFICADA por 4ª vez en v70; derivación exacta sigue sin
  verificar). Sondas (b) en UNA sola ejecución (lección v66
  aplicada: sin redirigir; RL 599/60, bucket fresco); clon (a)
  19 líneas, clon (b) 28 líneas (27 + 1 sonda manual GET /health
  previa, 13:17:18.937, mía); DB 2/1/0 en ambas. AutoBlur
  post-sesión 6/6 (shas idénticos a v20–v75). Texto heredado
  "(clon v74, …)" CORREGIDO a "(clon v75, …)" con el sed
  adicional (lección v64; segundo sed "Clon v74 propio" →
  "Clon v75 propio" aparte porque el primero es case-sensitive).
- Feed + Clerk, 60ª ventana (13:21:56–13:22:12 UTC), 11/11 sin
  cambios reales de cuerpo: sigue 3.5.4; JWKS 61ª ventana sin
  rotación (cuerpo `5d8dd15b`); K01 NUEVA generación Sun, 06 Dec
  2026 16:53:06 GMT (PoP IAD, HIT, Age 92015 — 34 líneas, cuerpo
  byte-idéntico); K02 NUEVA generación Mon, 07 Dec 2026
  13:22:06 GMT (PoP IAD, EXPIRED, sin Age — 34 líneas, cuerpo
  redactado con diff 0 contra v75); K03 23 líneas; K07
  normalizado byte-idéntico sha `7838f44486fed793` (nuevo id
  efímero `client_3N9C7bWyzVzrB2lk4S6BCJonugp`, ts
  1796649729269); **`X-Clerk-Cell` AUSENTE 39ª ventana
  consecutiva**; redacción `Authorization:` aplicada por 43ª
  vez (K07, 1 línea; 0 con valor); comparación clon 16/16
  (PID 35734, DB en workspace, nunca /tmp).
- `/health` en vivo sigue `fc04fdd` (13:10:53 UTC, uptime
  101.303 s, 72 B); `/widgets/health` 401, 38 B.
- Rotación de la secret key de Clerk sigue pendiente
  (`clerk.txt` 283 líneas, md5 `fcf3fe6be55bb82100fcb1a3fa62f253`
  sin cambio; re-verificado en v76). Token de Puter en
  `docs-servicios/.env.puter` (modo 600, 381 B) — **NUNCA
  reproducir su valor; como pasó por el chat, conviene
  revocarlo/regenerarlo en el dashboard de Puter cuando javier
  pueda (avisar en el informe, no hacerlo)**. G-23 (JWT en modo
  dev) y Frontend API de Kortex sin decisión de javier: sin
  decisión, no cambiar el comportamiento.
- Lección v76: el `device_id` SE MANTIENE en v76 (sin reinicio
  nuevo; machine-id `6d09508d…` desde 09:35:59 UTC) — el
  Seguimiento del veredicto, §3.11 y §3.12 llevan el
  mantenimiento explícito en deriva-informe-v76.py (no desplazar
  "13ª/14ª pasada" a "15ª/16ª" sin el cambio de valor); el log
  del clon (b) tiene 28 líneas CON sonda manual GET /health
  previa (13:17:18.937, mía — no asumir 27); K02 EXPIRED sin
  `Age` mantiene el fichero de cabeceras en 34 líneas (no asumir
  35); la (b) VUELVE A LA BANDA en v76b (a 0,970 s del borde
  inferior) tras caer por debajo por 0,053 s en v75b — el
  veredicto Gap y §3.4 llevan el texto explícito; las filas G-13
  de §2.1/§2.2 se arreglan con reps de FILA COMPLETA (el valor NO
  CAMBIÓ en v76: no valen los fragmentos "11ª/12ª pasada"→"13ª/14ª
  pasada" porque también cambian la causa, el machine-id y el
  uptime); **las cabeceras §2a/§2b del informe de sesión de v75
  llevaban las horas y PID de v74** porque el par SPECIFIC del
  deriva no casó tras el desplazamiento genérico (su OLD decía
  "clon v73" cuando el texto ya era "clon v74") — en v76 las
  cabeceras llevan las horas y PID reales; **hallazgo 404
  realtime:** las rutas `/v1/realtime/sessions` y
  `/v1/realtime/transcription_sessions` son las correctas según
  la referencia oficial de OpenAI y el cliente real no las llama
  desde `main.js` (0 ocurrencias) — el 404 es gating de la
  cuenta, no una URL equivocada del clon; **trampa de inversión
  en la cadena principal** (misma que en sesión y feed, lección
  v75): los reps de fragmento cuyo OLD es el SEGUNDO argumento
  de un rep (marcadores SECTIONS, pares shift(), asserts del pie)
  no hacen nada o saltan versiones — reescribirlos como
  reemplazos de LLAMADA COMPLETA (OLD = la llamada v75 exacta,
  NEW = la llamada v76); el rep del print de restantes es
  especial: su primer argumento se queda en el par VIEJO
  (v72/v71 → segundo argumento v73/v72 en v75; v73/v72 →
  v74/v73 en v76) — desplazar el primer argumento también hace
  que el rep no case (count=0, lo caza el assert en runtime). Los
  asserts de count del `rep()` fallan en voz alta ante un
  desajuste — esa es la red de seguridad. "lección v66",
  "lección v67", "lección v68", "lección v69", "lección v70",
  "lección v71", "lección v72", "lección v73", "lección v74" y
  "lección v75" deben protegerse del desplazamiento (siguen
  siendo v66/v67/v68/v69/v70/v71/v72/v73/v74/v75).
- Lección v75: el `device_id` SE MANTIENE en v75 (sin reinicio
  nuevo; machine-id `6d09508d…` desde 09:35:59 UTC) — el
  Seguimiento del veredicto, §3.11 y §3.12 llevan el
  mantenimiento explícito en deriva-informe-v75.py (no desplazar
  "11ª/12ª pasada" a "13ª/14ª" sin el cambio de valor); la (b)
  CAE POR DEBAJO de la banda por 0,053 s en v75b — 4ª vez tras
  v39b, v52b y v72b (solo observación, decisión v24); el replay
  tiene 50 filas sha-only (49 dev + H01 strict; la lista dev es
  la de v74 MÁS H01 en dev); las claves llegaron durante v75 con
  el parche ya cerrado — el cableado pasa a v76, no se reabre
  v75. **Trampa de inversión en la cadena principal** (misma
  que en sesión y feed, lección v75): los reps de fragmento cuyo
  OLD es el SEGUNDO argumento de un rep (marcadores SECTIONS,
  pares shift(), asserts del pie) no hacen nada o saltan
  versiones — reescribirlos como reemplazos de LLAMADA
  COMPLETA (OLD = la llamada v74 exacta, NEW = la llamada v75);
  el rep del print de restantes es especial: su primer argumento
  se queda en el par VIEJO (v71/v70 → segundo argumento v72/v71
  en v74; v72/v71 → v73/v72 en v75) — desplazar el primer
  argumento también hace que el rep no case (count=0, lo caza el
  assert en runtime). Los asserts de count del `rep()` fallan
  en voz alta ante un desajuste — esa es la red de seguridad.
  "lección v66", "lección v67", "lección v68", "lección v69",
  "lección v70", "lección v71", "lección v72", "lección v73" y
  "lección v74" deben protegerse del desplazamiento (siguen
  siendo v66/v67/v68/v69/v70/v71/v72/v73/v74).
- Lección v74: el `device_id` SE MANTIENE en v74 (sin reinicio
  nuevo; machine-id `6d09508d…` desde 09:35:59 UTC) — el
  Seguimiento del veredicto, §3.11 y §3.12 llevan el
  mantenimiento explícito en deriva-informe-v74.py (no desplazar
  "9ª/10ª pasada" a "11ª/12ª" sin el cambio de valor); el log del
  clon (b) tiene 27 líneas sin sonda manual GET /health previa
  (no asumir 28); K02 EXPIRED sin `Age` mantiene el fichero de
  cabeceras en 34 líneas (no asumir 35); la (b) SE MANTIENE EN
  BANDA en v74b (a 0,734 s del borde inferior) tras volver en
  v73b — el veredicto Gap y §3.4 llevan el texto explícito; las
  filas G-13 de §2.1/§2.2 se arreglan con reps de FILA COMPLETA
  (el valor NO CAMBIÓ en v74: no valen los fragmentos "7ª/8ª
  pasada"→"9ª/10ª pasada" porque también cambian la causa, el
  machine-id y el uptime). "lección v66", "lección v67",
  "lección v68", "lección v69", "lección v70", "lección v71",
  "lección v72" y "lección v73" deben protegerse del
  desplazamiento (siguen siendo v66/v67/v68/v69/v70/v71/v72/v73).
- Lección v73: el `device_id` SE MANTIENE en v73 (sin reinicio
  nuevo; machine-id `6d09508d…` desde 09:35:59 UTC) — el
  Seguimiento del veredicto, §3.11 y §3.12 llevan el
  mantenimiento explícito en deriva-informe-v73.py (no desplazar
  "7ª/8ª pasada" a "9ª/10ª" sin el cambio de valor); el log del
  clon (b) tiene 27 líneas sin sonda manual GET /health previa
  (no asumir 28); K02 HIT sin `Age` mantiene el fichero de
  cabeceras en 34 líneas (no asumir 35); la (b) VUELVE A LA BANDA
  en v73b (a 0,711 s del borde inferior) tras caer por debajo por
  0,232 s en v72b — el veredicto Gap y §3.4 llevan el texto
  explícito; las filas G-13 de §2.1/§2.2 se arreglan con reps de
  FILA COMPLETA (el valor NO CAMBIÓ en v73: no valen los
  fragmentos "5ª/6ª pasada"→"7ª/8ª pasada" porque también
  cambian la causa, el machine-id y el uptime). "lección v66",
  "lección v67", "lección v68", "lección v69", "lección v70",
  "lección v71" y "lección v72" deben protegerse del
  desplazamiento (siguen siendo v66/v67/v68/v69/v70/v71/v72).
- Lección v72: el `device_id` SE MANTIENE en v72 (sin reinicio
  nuevo; machine-id `6d09508d…` desde 09:35:59 UTC) — el
  Seguimiento del veredicto, §3.11 y §3.12 llevan el
  mantenimiento explícito en deriva-informe-v72.py (no desplazar
  "5ª/6ª pasada" a "7ª/8ª" sin el cambio de valor); el log del
  clon (b) tiene 27 líneas sin sonda manual GET /health previa
  (no asumir 28); K02 HIT sin `Age` mantiene el fichero de
  cabeceras en 34 líneas (no asumir 35); la (b) POR DEBAJO de la
  banda por 0,232 s es la 3ª vez (tras v39b y v52b) — el veredicto
  Gap y §3.4 llevan el texto explícito; las filas G-13 de
  §2.1/§2.2 se arreglan con reps de FILA COMPLETA (el valor NO
  CAMBIÓ en v72: no valen los fragmentos "3ª/4ª pasada"→"5ª/6ª
  pasada" porque también cambian la causa, el machine-id y el
  uptime). "lección v66", "lección v67", "lección v68",
  "lección v69", "lección v70" y "lección v71" deben protegerse
  del desplazamiento (siguen siendo v66/v67/v68/v69/v70/v71).
- Lección v71: el `device_id` SE MANTIENE en v71 (sin reinicio
  nuevo; machine-id `6d09508d…` desde 09:35:59 UTC) — el
  Seguimiento del veredicto, §3.11 y §3.12 llevan el
  mantenimiento explícito en deriva-informe-v71.py (no desplazar
  "3ª/4ª pasada" a "5ª/6ª" sin el cambio de valor); el log del
  clon (b) tiene 27 líneas sin sonda manual GET /health previa
  (no asumir 28); K02 MISS sin `Age` mantiene el fichero de
  cabeceras en 34 líneas (no asumir 35); las filas G-13 de
  §2.1/§2.2 se arreglan con reps de FILA COMPLETA (el valor NO
  CAMBIÓ en v71: no valen los fragmentos "1ª/2ª pasada"→"3ª/4ª
  pasada" porque también cambian la causa, el machine-id y el
  uptime). "lección v66", "lección v67", "lección v68",
  "lección v69" y "lección v70" deben protegerse del
  desplazamiento (siguen siendo v66/v67/v68/v69/v70).
- Lección v70: el `device_id` CAMBIA en v70 (reinicio VM
  09:35:59 UTC, 4ª verificación de la causa G-13) — el
  Seguimiento del veredicto, §3.11 y §3.12 llevan el cambio
  explícito en deriva-informe-v70.py (no desplazar "1ª/2ª
  pasada" a "3ª/4ª" sin el cambio de valor); el log del clon (b)
  tiene 27 líneas sin sonda manual GET /health previa (no asumir
  28); K02 EXPIRED sin `Age` baja el fichero de cabeceras a 34
  líneas (no asumir 35); las filas G-13 de §2.1/§2.2 se arreglan
  con reps de FILA COMPLETA (el valor CAMBIÓ: no valen los
  fragmentos "8ª/9ª pasada"→"1ª/2ª pasada"). "lección v66",
  "lección v67", "lección v68" y "lección v69" deben protegerse
  del desplazamiento (siguen siendo v66/v67/v68/v69).
- Lección v69: el rep del Seguimiento del veredicto y el de la
  lista encadenada de §3.1 llegan con el texto v68 MAL en
  deriva-informe-v68.py (v66b/v66a/"reinicio de v66" en el
  Seguimiento; lista colapsada sin v65 en §3.1) — el informe v68
  en disco se corrigió a mano en v68 pero el .py no; en
  deriva-informe-v69.py se parchearon a mano ambos reps (OLD =
  texto REAL de informe-sesion-v68.md; NEW = texto v69 con los
  mismos hechos fijos). "lección v66" y "lección v67" deben
  protegerse del desplazamiento (siguen siendo v66/v67).
- Lección v68: los `col_offset`/`end_col_offset` del AST son
  offsets en BYTES UTF-8 — al derivar informes, cortar las líneas
  como bytes o se corrompen los cierres `)`; un cambio de versión
  genérico colapsa las listas encadenadas ("v66/v65/v64" pierde
  v65) y desplaza hechos históricos fijos ("1ª pasada en v65b",
  "el mismo reinicio de v65") — corregir a mano; "lección v66"
  debe protegerse del desplazamiento (sigue siendo v66).
- Lección v67: la ancla del historial de `server.py` es el final
  de la ÚLTIMA entrada (la v74 termina en `...sin cambio):`) —
  verificar el final real de la línea antes de escribir el parche.


## BLOQUE 1 — Re-medición realtime si llegan créditos; canje real B271/B272

1. **Si javier añade créditos en OpenAI (billing) / compra
   créditos-licencias xAI para ese equipo antes de empaquetar
   v77, re-medir en vivo B108/B111/B97/B109 contra el clon v77**
   y cerrar los gaps que pasen: B108/B111 deberían pasar a 200
   con el cableado ya hecho; B97/B109 deberían acuñar la efímera
   (o dar 429 si el 429 es lo que toca — el 404 "Invalid URL"
   medido en v76 era gating de la cuenta sin créditos, no una
   URL equivocada). **Si no llegan créditos, no re-probar los
   endpoints de pago sin cambio** (el 429 fue de facturación,
   no de rate-limit: no es un stop, pero no gastar llamadas de
   pago sin necesidad); documentar el bloqueo y dejar para v78.
2. **Canje real B271/B272** con client secrets + redirect URIs
   propias registradas + `code` real (G-08/G-09). Si nada llega,
   documentar y dejar para v78.
3. G-06/G-07 siguen cerrados por el puente Puter (STT y visión).
   **Puter ya no es vía para el realtime** (NO APTO por plan de
   pago, medido en v66 — no re-probar el WS beta sin cambio de
   plan; solo re-verificar si javier contrata el plan de pago).
   Rotación de ambas claves (pasaron por el chat): recomendarla
   en el informe, no hacerla yo.

## Alcance v77 (resto, en orden de impacto)

1. Sesión cliente 3.5.4 contra el clon **v76**, DUR=195: vigilar
   gap mínimo (17,539 s de v24a; v76: 18,820/18,904 s) y
   `device_id`: ¿se mantiene `e4c16dfd…` 15ª/16ª pasada? Vigilar
   la 2ª absoluta (a) (+26,594 s, a 1,254 s del borde inferior;
   banda 25,34–30,00 s) y la (b) (v76: +26,310 s EN BANDA, a
   0,970 s — ¿se mantiene en banda tras volver en v76b?).
   Silencio ≥189 s: 53ª vez consecutiva si se establece en ambas
   pasadas. Textos de sesión ya dicen "(clon v75, …)" en v76 —
   en v77 el clon real es v76: corregir con el sed adicional
   `s/clon v75/clon v76/g` al derivar los scripts (lección v64;
   el segundo sed "Clon v75 propio" → "Clon v76 propio" es
   aparte porque el primero es case-sensitive). **Cabeceras
   §2a/§2b del informe de sesión: escribir las horas y PID
   reales de v77** (lección v76: en v75 quedaron con horas/PID
   de v74 por el SPECIFIC no casado).
   **Nunca redirigir la salida de `probes-v77b.py`** (lección v66:
   el script escribe su propio fichero vía `OUT`; invocar con
   `python3` directamente).
2. Feed R2 + Clerk, 61ª ventana: ¿sigue 3.5.4? ¿Hay 3.5.5? JWKS
   62ª ventana sin rotación; K01/K02 LM + PoP; K07 normalizar id
   efímero + timestamps (usar `client_<ID>` para el sha
   normalizado, lección v51); vigilar si `X-Clerk-Cell` vuelve
   (ausente 39ª ventana consecutiva en v76). Comparación clon
   16/16.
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
8. § GAPS A CERO en `informe-v77.md` con el delta v77
   (cerrados, nuevos, total restante). La lista debe encoger
   versión a versión; lo bloqueado por falta de cuenta/claves
   queda en la lista como bloqueado con su evidencia (no se
   borra ni se da por cerrado). No se da por terminado hasta
   100% verificado en todo lo verificable sin su cuenta.

## Empaquetar

`~/workspace/your_files/dexter-clon-backend-v77-20261207.zip` con:
`server.py` actualizado, tests/ ampliados (`RESULTADOS.md`),
`informe-v77.md` COMPLETO sin placeholders ANTES de empaquetar,
`INDICE.md`, `ENTRADA-v78.md` DENTRO del ZIP, `MD5SUMS.txt`.
Verificar: `unzip -t` limpio + md5 + `zipfile` en memoria +
`MD5SUMS` en memoria + `informe-v77.md` byte-idéntico a disco +
`ENTRADA-v78.md` dentro del ZIP. Trabajo en
`~/workspace/dexter-clon/`. v1–v76 y captura-total intactos
(md5 re-verificados). **Cita tamaños de ENTRADA medidos con
`ls`** (lección v52/v61).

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
  18097 se arranca a mano (sin start-clon para ese puerto):
  parar por el PID del proceso `python3`, no el del wrapper
  bash.
- El ZIP nunca lleva su propio tamaño/md5 en el informe
  (autorreferecia — van en el informe de entrega del coordinador).
- Al terminar la v77, NO te detengas: deja `ENTRADA-v78.md` con
  el siguiente bloque y sigue con la v78 en el mismo trabajo si
  el handoff lo permite; si no, lo arranco yo al recibir tu
  informe. El trabajo solo termina con el clon idéntico en todo
  lo verificable sin la cuenta de javier.

## Entrega

Informe final a mí con: endpoints, tests, sesiones del cliente
contra el clon, qué quedó NO VERIFICADO, y tamaño/md5 del ZIP.
Nada a javier directamente.
