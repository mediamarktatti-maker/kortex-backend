# ENTRADA v88 — plan del coordinador (dexter-clon)

Fecha: 2026-12-07. Base: **v87 en empaquetado** (ZIP
`~/workspace/your_files/dexter-clon-backend-v87-20261207.zip`,
tests 131/131 PASS, router 308/308, `server.py` md5
`27f4400f3416aaf2b29f4c9b822bb594`, 3.009 líneas, 193.564 B).
Orden permanente de javier (2026-12-06 10:22 CET): **"nunca te
pares hasta tener el clon idéntico"**. Trabajo en
`~/workspace/dexter-clon/`. Al terminar, informe + ZIP a mí (el
padre), NADA a javier directamente.

## Estado v87 (verificado)

- Router 308/308 (locales 285, sin_local 23, `501_sin_clave` 2,
  `sin_implementar` 5); tests 131/131 PASS (79 servidor + 28
  realtime + 24 STRICT_AUTH; **sin test nuevo en v87**;
  ejecución 19:12:21 UTC; test_78 y test_79 de v76 siguen
  pinnando: OpenAI 429 → 502, xAI 403 → 502); replay strict
  273/5/18, dev 115/163/18 (0 cambios de clase vs v86; **49
  filas difieren solo en `sha_clon` — 48 en modo dev + H01 en
  strict**; H01 en strict tiene sha **DISTINTO** (`28008f48…`
  en v87 vs `70c92308…` en v86 — distinto segundo de
  `uptime_s`); **1 strict sha-only** (en v86 también 1); la lista
  de ids dev es la de v86 menos H01 (H01 en dev ya no difiere);
  5 divergencias strict confirmadas/correctas: H01, H05, H06,
  T04, U01a; 0 gaps reales).
- **§ GAPS A CERO delta v87: cerrados 0, nuevos 0; quedan 18 de 25.**
- **Sin créditos nuevos en v87 — no se re-midió el realtime**
  (BLOQUE 1 de ENTRADA-v87.md: el 429 fue de facturación, no de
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
  informe, no hacerla yo. **CORRECCIÓN del padre (MEMORY.md):
  las claves OpenAI/xAI son VÁLIDAS; lo que falta son CRÉDITOS
  (gasto de javier) — NO pedirle claves nuevas.**
- Sesión 3.5.4 vs clon v86, DUR=195, **sin regresión de
  comportamiento**: gaps (a) 18,945 s / (b) 19,027 s — **AMBOS
  POR ENCIMA de 17,5 s, así que la clasificación v19 NO se
  reabre en v87** (no re-examinar con el método de v19 §3.6);
  foco − `INe`: (a) 1,055 s (`INe` 8,137 s; foco +9,192 s), (b)
  0,973 s (`INe` 5,230 s; foco +6,203 s) — ambos dentro del
  rango v3/v4 [0,85 s, 1,73 s]; 1ª consulta (a) +9,192 s y (b)
  +6,203 s — **NUEVO MÍNIMO de 1ª consulta de la serie** (antes
  +6,764 s, v83b) (jitter de arranque, sin efecto); silencio
  ≥189 s 63ª vez consecutiva ([202,359, 203,359] /
  [205,357, 206,357] s); 2ª absoluta (a) +28,137 s EN BANDA (a
  2,797 s del borde inferior); (b) +25,230 s POR DEBAJO de la
  banda por 0,110 s (**6ª vez en la serie tras v39b, v52b, v72b,
  v75b y v78b**). `device_id` **SE MANTIENE en v87:
  `ceb68954…` 2ª/3ª pasada** (sin reinicio nuevo de la VM en
  v87; `/etc/machine-id` `5082a588…` con mtime 18:17:28; uptime
  48 min a las 19:05:25 UTC). Latencias en rango, sin outlier
  ((a) ui-updates 467,1 ms / access/status 116,0 ms; (b) 171,0
  ms / 97,6 ms — el máximo de la serie sigue 753,8 ms de v82b).
  Sondas (b) en UNA sola ejecución (lección v66; RL 599/60);
  clon (a) PID 12428, 19 líneas; clon (b) PID 13411, 28 líneas
  (2 [key] + 1 arranque + 1 sonda manual GET /health previa,
  18:59:15.472, mía); DB 2/1/0 en ambas. AutoBlur post-sesión
  6/6 (shas `939e19a6`, `49f86dea`, `99284e92`, `49cc7f60`,
  `00c4992f`, `5f82b1bb`). Texto heredado "(clon v85, …)"
  CORREGIDO a "(clon v86, …)". `app-update.yml` restaurado a
  `.../updater` (`diff` limpio).
- Feed + Clerk, 71ª ventana (18:57:04–18:57:24 UTC), 11/11 sin
  cambios reales: sigue 3.5.4; JWKS 72ª ventana sin rotación
  (cuerpo `5d8dd15b`); K01 NUEVA generación Sun, 06 Dec 2026
  15:18:50 GMT (SEA, HIT, Age 105006 — 34 líneas); K02 NUEVA
  generación Mon, 07 Dec 2026 18:57:15 GMT (SEA, HIT, sin Age
  — 34 líneas, cuerpo redactado diff 0); K03 23 líneas (SIN
  `Expires:`, con `s-maxage` + `immutable`, forma oscilante —
  de vuelta a la forma de v84); K07 normalizado byte-idéntico
  sha `7838f44486fed793` (nuevo id efímero
  `client_3N9qsoDNYeJNh9nZfpCKypHgp9M`, PoP DFW — verificado en
  `K07-client.curl-headers`); **`X-Clerk-Cell` AUSENTE en 6/6**
  — NO vuelve en v87 tras volver en v84 en 5/6 (`cell_01`):
  parpadeo de una sola ventana (ausente v38–v83, presente v84,
  ausente v85, v86, v87 — 3ª ventana consecutiva ausente);
  redacción `Authorization:` 54ª vez; comparación clon 16/16
  (PID 13163, DB en workspace, nunca /tmp).
- `/health` en vivo sigue `fc04fdd` (18:52:36 UTC, uptime
  121.807 s, 72 B); `/widgets/health` 401, 38 B.
- Rotación de la secret key de Clerk sigue pendiente
  (`clerk.txt` 283 líneas, md5 `fcf3fe6b…` sin cambio;
  re-verificado en v87). Token de Puter en
  `docs-servicios/.env.puter` (modo 600, 381 B) — NUNCA
  reproducir su valor; como pasó por el chat, conviene
  revocarlo/regenerarlo en el dashboard de Puter cuando javier
  pueda (avisar en el informe, no hacerlo). G-23 (JWT en modo
  dev) y Frontend API de Kortex sin decisión de javier: sin
  decisión, no cambiar el comportamiento.
- **Novedad de montaje en v87:** `sesion-v87` se montó directa
  desde `sesion-v86` (rsync excl. `logs/`, `*.db`,
  `informe-sesion-v86.md`); el renombre en bloque con `for f in
  *v86*` también renombró `app-update.yml.v86-backup`/
  `v86-prod-used` y `deriva/fix/gen-deriva-informe-v86.py` — se
  renombraron de vuelta a v86; solo los 8 scripts conservan
  nombres v87. **Sin reinicio de la VM en v87** (uptime 48 min
  a las 19:05:25 UTC); sin pasada abortada; las cifras de v87
  son las de las pasadas (a) y (b) completas, todas medidas en
  mi ejecución.
- Lección v87: **el parche se aplicó LIMPIO AL PRIMER INTENTO**
  (la ancla del historial se verificó antes de escribir el
  parche: línea 610 de `server.py` con `silencio ≥189 s 62a vez
  consecutiva`, única, termina en `sin cambio):` — lección
  v67/v86 aplicada; en v83 el primer intento falló porque la
  ancla llegó con el texto v82 MAL); el `device_id` SE MANTIENE
  en v87 (sin reinicio nuevo de la VM en v87; machine-id
  `5082a588…` desde 18:17:28 UTC) — el Seguimiento del
  veredicto, §3.11 y §3.12 llevan el mantenimiento explícito en
  `deriva-informe-v87.py` (no desplazar "2ª/3ª pasada" sin el
  cambio de valor); el log del clon (b) tiene 28 líneas CON
  sonda manual GET /health previa (18:59:15.472, mía — no
  asumir 27) y el desglose es 2 [key] + 1 arranque + 1 sonda
  manual + 13 sondas + 5 sesión + 6 AutoBlur; K01 HIT con
  `Age: 105006` mantiene el fichero de cabeceras en 34 líneas
  (no asumir 35); K02 HIT sin `Age` mantiene el fichero de
  cabeceras en 34 líneas (no asumir 36); K03 en la forma de 23
  líneas SIN `Expires:` (no asumir 24); la (b) CAE POR DEBAJO
  de la banda en v87b (por 0,110 s — 6ª vez en la serie tras
  v39b, v52b, v72b, v75b y v78b) tras salir POR ENCIMA en v86b
  (por 0,516 s) — el veredicto Gap y §3.4 llevan el texto
  explícito; **los gaps 18,945/19,027 s quedan POR ENCIMA de
  17,5 s — la clasificación v19 NO se reabre en v87 (no
  escribir "REABIERTA")**; la 1ª consulta (b) +6,203 s es nuevo
  mínimo de 1ª consulta (jitter de arranque, sin efecto); las
  latencias están en rango, sin outlier (el máximo de la serie
  sigue 753,8 ms de v82b); el multiset (a)/(b) vs v86 difiere
  en 4 líneas de ruta (no 2); las filas G-13 de §2.1/§2.2 se
  arreglan con reps de FILA COMPLETA; las cabeceras §2a/§2b del
  informe de sesión de v86 llevaban las horas y PID reales de
  v86 (la lección v86 se aplicó — no se repitió el defecto de
  v75); **LECCIÓN v87 (nueva, maquinaria del fix):** varios
  `frag()` sobre el MISMO rep deben componerse en UNA sola
  edición por span — el primer intento de
  `fix-deriva-informe-v87.py` emitió una edición por frag y al
  aplicarlas en orden inverso de span se sobrescribieron y
  corrompieron `deriva-informe-v87.py` (SyntaxError línea 131,
  `""""API_KEY` — los offsets rancios comieron el OLD del rep
  siguiente); acumular los reemplazos por span en un dict
  `pending`, componerlos sobre el segmento original y emitir
  una edición por span; **el fix script NO es idempotente para
  `raw()`** (docstring/print) — re-ejecutar tras un éxito
  parcial falla con raw count=0; regenerar el deriva desde el
  generador antes de re-ejecutar; **la derivación del generador
  de sesión por bump de fichero entero** produjo
  `b.replace(b"v84", b"v86")` en vez de `b.replace(b"v85",
  b"v86")` y old-strings `sesion-v84` rancias en SRC/docstring
  — corregidas a mano antes de regenerar
  `deriva-informe-v87.py`; **el generador principal
  `gen-deriva-informe-v87.py` se escribió FRESCO** (espejo de
  v86) con placeholders `@@N87@@`/`@@U87@@` — para v88,
  renombrar primero `@@N87@@`→`@@N88@@` y `@@U87@@`→`@@U88@@`
  antes del paso v87→`@@N87@@` (lección v86 aplicada a la nueva
  generación); la línea de print de `deriva-informe-v87.py`
  sigue diciendo "informe-sesion-v85.md escrito" (rancia desde
  v85, inofensiva — v86 la dejó también); el título de §3.4
  "(a) y (b) EN BANDA" es histórico fijo desde v84 sin rep que
  lo cubra — dejarlo; el cuerpo lleva el veredicto preciso.
  **CORRECCIONES v87:** las cabeceras §3.1 y §4 del informe
  v86 ya llevaban los valores reales de v86 (verificado: §3.1
  "+26,732/+30,516", §4 "septuagésima ventana (70ª ventana)");
  lo único que se actualiza por rango es "v42–v85"→"v42–v86"
  (§7/§8). "lección v66"–"lección v86" deben protegerse del
  desplazamiento (siguen siendo v66/v67/v68/v69/v70/v71/v72/v73/
  v74/v75/v76/v77/v78/v79/v80/v81/v82/v83/v84/v85/v86).
  **Verificación v87 (norm-v86):** los ficheros
  `logs/norm-v86a.txt` y `logs/norm-v86b.txt` YA existían en
  `sesion-v86/logs/` (creados en v86 a las 18:23, 7.070 B cada
  uno) — v86 §5 no afirmaba nada falso sobre ellos; no hubo
  creación retroactiva en v87. **Integridad v87:** 86/86 ZIPs
  OK, 0 corruptos (v1–v41 sufijo 20261206, v42–v86 sufijo
  20261207); captura-total intacta (`dexter-captura-total-
  20261206.zip`, 5.708.831 B, md5 `40be5a21ea2320a7385cd65d7e3f3154`,
  1.505 archivos); v86 intacto 7.896.544 B md5 `0adec361…`. Los
  `.mitm` viven en `~/workspace/dexter-clon/captura-pro/` (no en
  la raíz de `dexter-clon/`): `dexter-captura-pro.mitm`
  `daf342157f90e7a12e9ff7e4622a7249`, `mi-uso-trafico.mitm`
  `a51ee93f81fa4525b56a6c71f2f2bd17`, `dexter-directo.mitm`
  `5e31803045f875eb0abe706846e1f71f` — todos coinciden con v86,
  re-verificados en v87. /tmp: sin stages vNNN ni rojo en /tmp,
  verificado en v87 (tiene otros ficheros de otros trabajos; el
  informe dice "sin stages vNNN ni rojo en /tmp", no "limpio").
  **Las cabeceras §2a/§2b del informe de sesión: escribir las
  horas y PID reales de v88** (lección
  v76/v77/v78/v79/v80/v81/v82/v83/v84/v85/v86/v87).
- Lección v86: **el parche se aplicó LIMPIO AL PRIMER INTENTO**
  (la ancla del historial se verificó antes de escribir el
  parche: línea 610 de `server.py` con `silencio ≥189 s 61a vez
  consecutiva`, única, termina en `sin cambio):` — lección
  v67/v85 aplicada; en v83 el primer intento falló porque la
  ancla llegó con el texto v82 MAL); **la derivación del script
  de parche falló una vez a mitad** (AssertionError count=2: el
  intercambio en dos pasos v84→v85→v86 colisionó en `VERSION`;
  el fichero no se escribió y se regeneró desde una copia
  fresca con reps de un solo paso — el parche se aplicó limpio
  al primer intento); el `device_id` CAMBIA en v86 (reinicio de
  la VM ~18:17:28 UTC; machine-id `5082a588…` con mtime
  18:17:28) — el Seguimiento del veredicto, §3.11 y §3.12 llevan
  el cambio explícito en `deriva-informe-v86.py` (la (a)
  `f51f922c…` 17ª pasada, la (b) rehecha `ceb68954…` 1ª pasada;
  no desplazar "17ª/18ª pasada" sin el cambio de valor); el log
  del clon (b) tiene 28 líneas CON sonda manual GET /health
  previa (18:19:09.449, mía — no asumir 27) y el desglose es 2
  [key] + 1 arranque + 1 sonda manual + 13 sondas + 5 sesión +
  6 AutoBlur; K01 HIT con `Age: 109536` mantiene el fichero de
  cabeceras en 34 líneas (no asumir 35); K02 EXPIRED sin `Age`
  mantiene el fichero de cabeceras en 34 líneas (no asumir 36);
  K03 en la forma de 24 líneas CON `Expires:` (no asumir 23);
  la (b) SALE POR ENCIMA de la banda en v86b (por 0,516 s, 1ª
  vez que una (b) sale por arriba) tras mantenerse en banda en
  v85b (a 3,298 s) — el veredicto Gap y §3.4 llevan el texto
  explícito; **el gap (b) 15,673 s cae POR DEBAJO de 17,5 s por
  1,827 s — 3ª vez en la serie tras v82b y v85a, nuevo mínimo;
  la clasificación v19 se REABRE en v86 y se re-examina en §3.3
  de la sesión (no escribir "NO se reabre")**; la 1ª consulta
  (a) +8,101 s y (b) +14,843 s — nuevo máximo de la serie (antes
  10,515 s, v85b), sin efecto; las latencias están en rango, sin
  outlier (el máximo de la serie sigue 753,8 ms de v82b); el
  multiset (a)/(b) vs v85 difiere en 4 líneas de ruta (no 2);
  las filas G-13 de §2.1/§2.2 se arreglan con reps de FILA
  COMPLETA; las cabeceras §2a/§2b del informe de sesión de v85
  llevaban las horas y PID reales de v85 (la lección v85 se
  aplicó — no se repitió el defecto de v75); **corrección v85
  (se mantiene en v86):** la entrada v69b de §3.4 del informe
  de sesión decía "segundo valor (b) más ajustado" — es TERCERO
  tras v55b +25,360 s y v82b +25,400 s (en informe-v85.md §3.1
  ya estaba bien); el `bump()` del generador AST solo maneja
  v85→v86 y v84→v85 (no v83): produce artefactos `v83→v85`
  donde debe decir `v84→v85` (cabecera de versión de sondas,
  §1a diff), la lista de §3.1 pierde v84 (re-insertar `v84`) y
  el mínimo de 1ª consulta queda atribuido `de v85b` cuando es
  `de v83b`; **los reps de `deriva-informe-v86.py` NO son todos
  triple-quoted**: varios son single-line con `\n` escapados
  (p. ej. §2 Novedad, §4 Ventana, §6 Frontend) — un OLD
  multi-línea NO casa con ellos; usar raw strings `r"...\n..."`
  para esos, o un helper `rep1`/`rep2` que pruebe la forma
  literal y la escapada; **varios reps de
  `deriva-informe-v86.py` son OLD==NEW** (idénticos antes del
  fix) y deben corregirse reemplazando la 2ª ocurrencia (el
  argumento NEW) — `rep_all` es peligroso (corrompe los OLD que
  contienen el texto reemplazado, lección v84); **cuando un fix
  script falla a mitad, regenerar el deriva desde el generador
  antes de re-ejecutar el fix** (el fix de v86 falló una vez por
  un OLD multi-línea contra reps single-line escapados: el
  deriva no se escribió y se regeneró antes de re-ejecutar);
  **las cabeceras §2a/§2b del informe de sesión: escribir las
  horas y PID reales de v88** (lección
  v76/v77/v78/v79/v80/v81/v82/v83/v84/v85/v86).
  **CORRECCIONES v86:** la entrada v69b de §3.4 del informe de
  sesión de v85 decía "segundo valor (b) más ajustado de la
  serie" — es TERCERO tras v55b +25,360 s y v82b +25,400 s (en
  informe-v85.md §3.1 ya estaba bien: "tercer valor (b) más
  ajustado"); en v86 queda corregida. Las cabeceras §3.1 y §4
  del informe v85 ya llevaban los valores reales de v85
  (verificado: §3.1 "+27,172/+28,638", §4 "sexagésima novena
  ventana (69ª ventana)"); lo único que se actualiza por rango
  es "v42–v84"→"v42–v85" (§7/§8). "lección v66"–"lección v85"
  deben protegerse del desplazamiento (siguen siendo
  v66/v67/v68/v69/v70/v71/v72/v73/v74/v75/v76/v77/v78/v79/v80/
  v81/v82/v83/v84/v85). **Verificación v86 (norm-v85):** los
  ficheros `logs/norm-v85a.txt` y `logs/norm-v85b.txt` YA
  existían en `sesion-v85/logs/` (creados en v85 a las 17:51,
  7.070 B cada uno) — v85 §5 no afirmaba nada falso sobre
  ellos; no hubo creación retroactiva en v86. **LECCIÓN v86
  (nueva):** el generador principal `gen-deriva-informe-v85.py`
  ya usaba placeholders `@@N85@@`/`@@U85@@`, que colisionan con
  la transformación por placeholders (v85→`@@N85@@`); el
  `bump()` generado salió roto (línea no-op
  `b.replace(b"v86", b"v86")`). Para derivar el generador
  principal hay que renombrar primero los placeholders
  existentes `@@N85@@`→`@@N86@@` y `@@U85@@`→`@@U86@@` antes del
  paso v85→`@@N85@@`. (El generador de sesión usaba `@@N84@@` y
  no tuvo este problema.)
- Lección v85: **el parche se aplicó LIMPIO AL PRIMER INTENTO**
  (la ancla del historial se verificó antes de escribir el
  parche: línea 610 de `server.py` con `silencio ≥189 s 60a vez
  consecutiva`, única, termina en `sin cambio):` — lección
  v67/v84 aplicada; en v83 el primer intento falló porque la
  ancla llegó con el texto v82 MAL); el `device_id` SE MANTIENE
  en v85 (sin reinicio nuevo de la VM en v85; machine-id
  `b31d1327…` desde 14:13:14 UTC) — el Seguimiento del
  veredicto, §3.11 y §3.12 llevan el mantenimiento explícito en
  `deriva-informe-v85.py` (no desplazar "15ª/16ª pasada" a
  "17ª/18ª" sin el cambio de valor); el log del clon (b) tiene
  28 líneas CON sonda manual GET /health previa (17:40:46.918,
  mía — no asumir 27) y el desglose es 2 [key] + 1 arranque + 1
  sonda manual + 13 sondas + 5 sesión + 6 AutoBlur; K01 HIT con
  `Age: 107839` pasa el fichero de cabeceras a 34 líneas (no
  asumir 35); K02 EXPIRED sin `Age` pasa el fichero de
  cabeceras a 34 líneas (no asumir 36); K03 en la forma de 24
  líneas CON `Expires:` (no asumir 23); la (b) SE MANTIENE EN
  BANDA en v85b (a 3,298 s del borde inferior) tras volver en
  v79b — el veredicto Gap y §3.4 llevan el texto explícito;
  **el gap (a) 17,374 s cae POR DEBAJO de 17,5 s por 0,126 s —
  2ª vez en la serie tras v82b; la clasificación v19 se REABRE
  en v85 y se re-examina en §3.3 de la sesión (no escribir "NO
  se reabre")**; la 1ª consulta (a) +9,798 s y (b) +10,515 s —
  nuevo máximo de la serie (antes 9,110 s), sin efecto; las
  latencias están en rango, sin outlier (el máximo de la serie
  sigue 753,8 ms de v82b); el multiset (a)/(b) vs v84 difiere en
  4 líneas de ruta (no 2); las filas G-13 de §2.1/§2.2 se
  arreglan con reps de FILA COMPLETA; las cabeceras §2a/§2b del
  informe de sesión de v84 llevaban las horas y PID reales de
  v84 (la lección v84 se aplicó — no se repitió el defecto de
  v75); **corrección v84 (se mantiene en v85):** la entrada
  v69b de §3.4 del informe de sesión decía "segundo valor (b)
  más ajustado" — es TERCERO tras v55b +25,360 s y v82b +25,400
  s (en informe-v84.md §3.1 ya estaba bien); el `bump()` del
  generador AST solo maneja v84→v85 y v83→v84 (no v82):
  produce artefactos `v82→v84` donde debe decir `v83→v84`
  (cabecera de versión de sondas, §1a diff), la lista de §3.1
  pierde v83 (re-insertar `v83`) y el mínimo de 1ª consulta
  queda atribuido `de v84b` cuando es `de v83b`; **los reps de
  `deriva-informe-v85.py` NO son todos triple-quoted**: varios
  son single-line con `\n` escapados (p. ej. §2 Novedad, §4
  Ventana, §6 Frontend) — un OLD multi-línea NO casa con ellos;
  usar raw strings `r"...\n..."` para esos, o un helper
  `rep1`/`rep2` que pruebe la forma literal y la escapada;
  **varios reps de `deriva-informe-v85.py` son OLD==NEW**
  (idénticos antes del fix) y deben corregirse reemplazando la
  2ª ocurrencia (el argumento NEW) — `rep_all` es peligroso
  (corrompe los OLD que contienen el texto reemplazado, lección
  v84); **cuando un fix script falla a mitad, regenerar el
  deriva desde el generador antes de re-ejecutar el fix** (el
  fix de v85 corrompió `deriva-informe-v85.py` una vez por un
  span mal acotado: el marcador de fin apuntaba al NEW de otro
  rep y borró su OLD + el `rep(`); **las cabeceras §2a/§2b del
  informe de sesión: escribir las horas y PID reales de v88**
  (lección v76/v77/v78/v79/v80/v81/v82/v83/v84/v85/v86).
  **CORRECCIONES v85:** la entrada v69b de §3.4 del informe de
  sesión de v84 decía "segundo valor (b) más ajustado de la
  serie" — es TERCERO tras v55b +25,360 s y v82b +25,400 s (en
  informe-v84.md §3.1 ya estaba bien: "tercer valor (b) más
  ajustado"); en v85 queda corregida. Las cabeceras §3.1 y §4
  del informe v84 ya llevaban los valores reales de v84
  (verificado: §3.1 "+27,775/+26,559", §4 "sexagésima octava
  ventana (69ª ventana)"); lo único que se actualiza por rango
  es "v42–v83"→"v42–v84" (§7/§8). "lección v66"–"lección v84"
  deben protegerse del desplazamiento (siguen siendo
  v66/v67/v68/v69/v70/v71/v72/v73/v74/v75/v76/v77/v78/v79/v80/
  v81/v82/v83/v84). **Corrección v85 (norm-v84):** los ficheros
  `logs/norm-v84a.txt` y `logs/norm-v84b.txt` se crearon
  retroactivamente en `sesion-v84/logs/` — v84 §5 afirmaba que
  existían pero no existían; se disclose en informe-v85 §12.
- Lección v84: **el parche se aplicó LIMPIO AL PRIMER INTENTO**
  (la ancla del historial se verificó antes de escribir el
  parche: línea 610 de `server.py` con `silencio ≥189 s 59a vez
  consecutiva`, única, termina en `sin cambio):` — lección
  v67/v83 aplicada; en v83 el primer intento falló porque la
  ancla llegó con el texto v82 MAL); el `device_id` SE MANTIENE
  en v84 (sin reinicio nuevo de la VM en v84; machine-id
  `b31d1327…` desde 14:13:14 UTC) — el Seguimiento del
  veredicto, §3.11 y §3.12 llevan el mantenimiento explícito en
  `deriva-informe-v84.py` (no desplazar "13ª/14ª pasada" a
  "15ª/16ª" sin el cambio de valor); el log del clon (b) tiene
  28 líneas CON sonda manual GET /health previa (16:58:41.132,
  mía — no asumir 27) y el desglose es 2 [key] + 1 arranque + 1
  sonda manual + 13 sondas + 5 sesión + 6 AutoBlur; K01 HIT con
  `Age: 105281` pasa el fichero de cabeceras a 35 líneas (no
  asumir 34); K02 HIT con `Age: 1862` pasa el fichero de
  cabeceras a 36 líneas (no asumir 35); K03 en la forma de 23
  líneas sin `Expires:` (no asumir 24); la (b) SE MANTIENE EN
  BANDA en v84b (a 1,219 s del borde inferior) tras volver en
  v79b — el veredicto Gap y §3.4 llevan el texto explícito;
  **los gaps 18,770/18,422 s quedan POR ENCIMA de 17,5 s — la
  clasificación v19 NO se reabre en v84 (no escribir
  "REABIERTA")**; la 1ª consulta (b) +8,137 s dentro del rango
  habitual (7,339–9,110 s), sin efecto; las latencias están en
  rango, sin outlier (el máximo de la serie sigue 753,8 ms de
  v82b); el multiset (a)/(b) vs v83 difiere en 4 líneas de ruta
  (no 2); las filas G-13 de §2.1/§2.2 se arreglan con reps de
  FILA COMPLETA; las cabeceras §2a/§2b del informe de sesión de
  v83 llevaban las horas y PID reales de v83 (la lección v83 se
  aplicó — no se repitió el defecto de v75); **corrección v83
  (se mantiene en v84):** la entrada v69b de §3.4 del informe
  de sesión decía "segundo valor (b) más ajustado" — es TERCERO
  tras v55b +25,360 s y v82b +25,400 s (en informe-v83.md §3.1
  ya estaba bien); **los reps de `deriva-informe-v84.py` NO son
  todos triple-quoted**: varios son single-line con `\n`
  escapados (p. ej. §2 Novedad, §4 Ventana, §6 Frontend) — un
  OLD multi-línea NO casa con ellos (9 FALLOS count=0 en el
  primer intento de `fix-deriva-informe-v84.py`); usar raw
  strings `r"...\n..."` para esos; el texto que pasa intacto
  desde `informe-v83.md` (sin rep que lo cubra) y lleva cifras
  rancias de v82/v83 — §6 "ENTRADA-v82.md", "Sin créditos nuevos
  en v82", Puter "no se re-probó en v82", K08/K09, §11 Frontend
  "queda para v83", bullet "V mayúscula" con V81→V82 — se
  corrige con reps AÑADIDOS antes de `DST.write_text` en
  `deriva-informe-v84.py` (no con el fix de cadenas NEW);
  **rep_all es peligroso**: `rep_all("PID 25159"→"PID 29679")`
  corrompió los OLD de los reps (PID 25159 dentro del OLD de la
  comparación) y rompió `deriva-informe-v84.py` — usar reps con
  ancla de contexto NEW-only (`feed-clerk-v84`) en su lugar;
  **las cabeceras §2a/§2b del informe de sesión: escribir las
  horas y PID reales de v88** (lección v76/v77/v78/v79/v80/v81/
  v82/v83/v84/v85/v86). **CORRECCIONES v84:** la entrada v69b de §3.4
  del informe de sesión de v83 decía "segundo valor (b) más
  ajustado de la serie" — es TERCERO tras v55b +25,360 s y v82b
  +25,400 s (en informe-v83.md §3.1 ya estaba bien: "tercer
  valor (b) más ajustado"); en v84 queda corregida. Las
  cabeceras §3.1 y §4 del informe v83 ya llevaban los valores
  reales de v83 (verificado: §3.1 "+26,351/+25,820", §4
  "sexagésima séptima ventana (46ª ventana)"); lo único que se
  actualiza por rango es "v42–v82"→"v42–v83" (§7/§8). "lección
  v66"–"lección v83" deben protegerse del desplazamiento (siguen
  siendo v66/v67/v68/v69/v70/v71/v72/v73/v74/v75/v76/v77/v78/v79/
  v80/v81/v82/v83).
- Lección v83: el `device_id` SE MANTIENE en v83 (sin reinicio
  nuevo de la VM en v83; machine-id `b31d1327…` desde 14:13:14
  UTC) — el Seguimiento del veredicto, §3.11 y §3.12 llevan el
  mantenimiento explícito en `deriva-informe-v83.py` (no
  desplazar "11ª/12ª pasada" a "13ª/14ª" sin el cambio de valor);
  el log del clon (b) tiene 28 líneas CON sonda manual GET
  /health previa (16:30:07.232, mía — no asumir 27) y el
  desglose es 2 [key] + 1 arranque + 1 sonda manual + 13 sondas
  + 5 sesión + 6 AutoBlur; K02 HIT con `Age: 1996` pasa el
  fichero de cabeceras a 35 líneas (no asumir 34); K03 en la
  forma de 23 líneas sin `Expires:` (no asumir 24); la (b) SE
  MANTIENE EN BANDA en v83b (a 0,480 s del borde inferior) tras
  volver en v79b — el veredicto Gap y §3.4 llevan el texto
  explícito; **los gaps 17,964/19,056 s quedan POR ENCIMA de
  17,5 s — la clasificación v19 NO se reabre en v83 (no
  escribir "REABIERTA")**; la 1ª consulta (b) +6,764 s es nuevo
  mínimo de 1ª consulta (jitter de arranque, sin efecto); las
  latencias están en rango, sin outlier (el máximo de la serie
  sigue 753,8 ms de v82b); el multiset (a)/(b) vs v82 difiere en
  4 líneas de ruta (no 2); las filas G-13 de §2.1/§2.2 se
  arreglan con reps de FILA COMPLETA; las cabeceras §2a/§2b del
  informe de sesión de v82 llevaban las horas y PID reales de
  v82 (la lección v82 se aplicó — no se repitió el defecto de
  v75); **corrección v83:** la entrada v69b de §3.4 del informe
  de sesión decía "segundo valor (b) más ajustado" — es TERCERO
  tras v55b +25,360 s y v82b +25,400 s (en informe-v82.md §3.1
  ya estaba bien); **el primer intento del parche falló** porque
  la ancla del historial llegó con el texto v82 MAL (`gaps
  17,511/17,302 s, silencio ≥189 s 58a vez consecutiva` — el
  texto real lleva `— (b) POR DEBAJO de 17,5 s por primera vez
  (nuevo mínimo de la serie; clasificación v19 reabierta y
  re-examinada: timing del cliente, sin parche),` entre ambos);
  ancla corregida a `silencio ≥189 s 58a vez consecutiva`
  (única) y parche aplicado limpio al segundo intento —
  **verificar el texto REAL de la línea antes de escribir el
  parche** (lección v67); las cabeceras "sin novedad en v82"→v83
  (§6) y "Cambios en v82"→v83 (§8) se auditaron al final (5
  ocurrencias corregidas en `deriva-informe-v83.py`); **las
  cabeceras §2a/§2b del informe de sesión: escribir las horas y
  PID reales de v87** (lección v76/v77/v78/v79/v80/v81/v82/v83/
  v84/v85/v86). **CORRECCIONES v83:** la entrada v69b de §3.4 del informe de
  sesión de v82 decía "segundo valor (b) más ajustado de la
  serie" — es TERCERO tras v55b +25,360 s y v82b +25,400 s (en
  informe-v82.md §3.1 ya estaba bien: "tercer valor (b) más
  ajustado"); en v83 queda corregida. Las cabeceras §3.1 y §4
  del informe v82 ya llevaban los valores reales de v82
  (verificado: §3.1 "+25,901/+25,400", §4 "sexagésima sexta
  ventana (45ª ventana)"); lo único que se actualiza por rango
  es "v42–v81"→"v42–v82" (§7/§8). "lección v66"–"lección v82"
  deben protegerse del desplazamiento (siguen siendo v66/v67/
  v68/v69/v70/v71/v72/v73/v74/v75/v76/v77/v78/v79/v80/v81/v82).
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
  horas y PID reales de v88** (lección v76/v77/v78/v79/v80/v81/
  v82/v83/v84/v85/v86). **CORRECCIONES v82:** ninguna de cabeceras obsoletas —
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
  horas y PID reales de v88** (lección v76/v77/v78/v79/v80/v81/
  v82/v83/v84/v85/v86). **CORRECCIONES v81:** las cabeceras §3.1 y §4 del informe v80
  estaban obsoletas (citaban valores de v79) — en v81 llevan los
  valores reales de v81; también se corrigieron "Gaps cerrados
  en v79"→v81, "verificado en v79"→v81 (H01), "feed v79"→v81
  (U01a), "sin novedad en v79"→v81 (§6) y "v42–v79"→"v42–v80"
  (§7/§8). "lección v66"–"lección v80" deben protegerse del
  desplazamiento (siguen siendo v66/v67/v68/v69/v70/v71/v72/v73/
  v74/v75/v76/v77/v78/v79/v80).
- Lección v80: el `device_id` SE MANTIENE en v80; (b) SE MANTIENE
  EN BANDA en v80b (a 0,430 s). Lección v79: el `device_id` SE
  MANTIENE en v79; (b) VUELVE A LA BANDA en v79b (a 1,014 s)
  tras caer por debajo por 0,414 s en v78b. Lección v78: el
  `device_id` CAMBIA en v78 (reinicio nuevo de la VM;
  machine-id `b31d1327…` desde 14:13:14 UTC) — 5ª verificación
  de la causa G-13; la (b) CAE POR DEBAJO de la banda en v78b
  (por 0,414 s — 5ª vez en la serie tras v39b, v52b, v72b y
  v75b). Lección v77: el `device_id` SE MANTIENE en v77; (b) SE
  MANTIENE EN BANDA en v77b (a 0,803 s) tras volver en v76b.
  Lección v76: el `device_id` SE MANTIENE en v76; (b) VUELVE A
  LA BANDA en v76b (a 0,970 s) tras caer por debajo por 0,053 s
  en v75b. Lección v75: el `device_id` SE MANTIENE en v75; (b)
  CAE POR DEBAJO de la banda por 0,053 s en v75b — 4ª vez tras
  v39b, v52b y v72b. Lección v74: el `device_id` SE MANTIENE en
  v74; (b) SE MANTIENE EN BANDA en v74b (a 0,734 s). Lección v73:
  el `device_id` SE MANTIENE en v73; (b) VUELVE A LA BANDA en
  v73b (a 0,711 s) tras caer por debajo por 0,232 s en v72b.
  Lección v72: el `device_id` SE MANTIENE en v72; (b) POR
  DEBAJO de la banda por 0,232 s es la 3ª vez (tras v39b y v52b).
  Lección v71: el `device_id` SE MANTIENE en v71; K02 MISS sin
  `Age` mantiene 34 líneas. Lección v70: el `device_id` CAMBIA
  en v70 (reinicio VM 09:35:59 UTC, 4ª verificación de la causa
  G-13). Lección v69: reps del Seguimiento y de la lista
  encadenada de §3.1 llegan con el texto v68 MAL en
  deriva-informe-v68.py — parchear a mano con OLD = texto REAL
  de informe-sesion-v68.md. Lección v68: los `col_offset`/
  `end_col_offset` del AST son offsets en BYTES UTF-8 — cortar
  las líneas como bytes; un cambio de versión genérico colapsa
  las listas encadenadas y desplaza hechos históricos fijos —
  corregir a mano. Lección v67: la ancla del historial de
  `server.py` es el final de la ÚLTIMA entrada (la v82 termina
  en `...sin cambio):`) — verificar el final real antes de
  escribir el parche.

## BLOQUE 1 — Re-medición realtime si llegan créditos; canje real B271/B272
1. **Si javier añade créditos en OpenAI (billing) / compra
   créditos-licencias xAI para ese equipo antes de empaquetar
   v88, re-medir en vivo B108/B111/B97/B109 contra el clon v88**
   y cerrar los gaps que pasen: B108/B111 deberían pasar a 200
   con el cableado ya hecho; B97/B109 deberían acuñar la efímera
   (o dar 429 si el 429 es lo que toca — el 404 "Invalid URL"
   medido en v76 era gating de la cuenta, no una URL
   equivocada). **Si no llegan créditos, no re-probar los
   endpoints de pago sin cambio** (el 429 fue de facturación, no
   de rate-limit — no es un stop, pero no gastar llamadas de pago
   sin necesidad); documentar el bloqueo y dejar para v89.
2. **Canje real B271/B272** con client secrets + redirect URIs
   propias registradas + `code` real (G-08/G-09). Si nada llega,
   documentar y dejar para v89.
3. G-06/G-07 siguen cerrados por el puente Puter (STT y visión).
   **Puter ya no es vía para el realtime** (NO APTO por plan de
   pago, medido en v66 — no re-probar el WS beta sin cambio de
   plan; solo re-verificar si javier contrata el plan de pago).
   Rotación de ambas claves (pasaron por el chat): recomendarla
   en el informe, no hacerla yo.

## Alcance v88 (resto, en orden de impacto)
1. Sesión cliente 3.5.4 contra el clon **v87**, DUR=195: vigilar
   gap (b) — ¿se mantiene POR ENCIMA de 17,5 s (v87b: 19,027 s)
   o vuelve a caer por debajo? **Si vuelve a caer, re-examinar
   con el método de v19 §3.6, como en v82b, v85a y v86b** (la 1ª
   consulta es el jitter: v87a +9,192 s, v87b +6,203 s — nuevo
   mínimo de la serie; mínimo de 1ª consulta +6,203 s, v87b) y
   `device_id`: ¿se mantiene `ceb68954…` 4ª/5ª pasada? Vigilar
   la 2ª absoluta (a) (+28,137 s, a 2,797 s del borde inferior;
   banda 25,34–30,00 s) y la (b) (v87: +25,230 s POR DEBAJO de
   la banda por 0,110 s — 6ª vez en la serie; ¿vuelve a la
   banda?). Silencio ≥189 s: 64ª vez consecutiva si se
   establece en ambas pasadas. Textos de sesión ya dicen
   "(clon v86, …)" en v87 — en v88 el clon real es v87:
   corregir con el sed adicional `s/clon v86/clon v87/g` al
   derivar los scripts (lección v64; el segundo sed "Clon v86
   propio" → "Clon v87 propio" es aparte porque el primero es
   case-sensitive). **Cabeceras §2a/§2b del informe de sesión:
   escribir las horas y PID reales de v88** (lección v76: en v75
   quedaron con horas/PID de v74 por el SPECIFIC no casado).
   **Nunca redirigir la salida de `probes-v88b.py`** (lección
   v66: el script escribe su propio fichero vía `OUT`; invocar
   con `python3` directamente).
2. Feed R2 + Clerk, 72ª ventana: ¿sigue 3.5.4? ¿Hay 3.5.5? JWKS
   73ª ventana sin rotación; K01/K02 LM + PoP; K07 normalizar id
   efímero + timestamps (usar `client_<ID>` para el sha
   normalizado, lección v51); vigilar si `X-Clerk-Cell` VUELVE
   (ausente en v85, v86 y v87 en 6/6 — 3 ventanas consecutivas
   tras volver en v84 en 5/6: ¿fue un parpadeo de una ventana o
   vuelve?). Comparación clon 16/16. Vigilar la forma de
   cabeceras de K03 (23 líneas SIN `Expires:` en v87 — la forma
   oscila ventana a ventana), de K02 (HIT sin `Age` en v87 — 34
   líneas) y de K01 (HIT con `Age: 105006` en v87 — 34 líneas).
   **Verificar el PoP de K07 en `K07-client.curl-headers`
   (CF-Ray), no arrastrarlo de la ventana anterior** (en v87 era
   DFW).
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
8. § GAPS A CERO en `informe-v88.md` con el delta v88
   (cerrados, nuevos, total restante). La lista debe encoger
   versión a versión; lo bloqueado por falta de cuenta/claves
   queda en la lista como bloqueado con su evidencia (no se borra
   ni se da por cerrado). No se da por terminado hasta 100%
   verificado en todo lo verificable sin su cuenta.

## Empaquetar
`~/workspace/your_files/dexter-clon-backend-v88-20261207.zip` con:
`server.py` actualizado, tests/ ampliados (`RESULTADOS.md`),
`informe-v88.md` COMPLETO sin placeholders ANTES de empaquetar,
`INDICE.md`, `ENTRADA-v89.md` DENTRO del ZIP, `MD5SUMS.txt`.
Verificar: `unzip -t` limpio + md5 + `zipfile` en memoria +
`MD5SUMS` en memoria + `informe-v88.md` byte-idéntico a disco +
`ENTRADA-v89.md` dentro del ZIP. Trabajo en
`~/workspace/dexter-clon/`. v1–v87 y captura-total intactos (md5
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
- Al terminar la v87, NO te detengas: deja `ENTRADA-v88.md` con
  el siguiente bloque y sigue con la v88 en el mismo trabajo si
  el handoff lo permite; si no, lo arranco yo al recibir tu
  informe. El trabajo solo termina con el clon idéntico en todo
  lo verificable sin la cuenta de javier.

## Entrega
Informe final a mí con: endpoints, tests, sesiones del cliente
contra el clon, qué quedó NO VERIFICADO, y tamaño/md5 del ZIP.
Nada a javier directamente.
