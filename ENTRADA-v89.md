# ENTRADA v89 — plan del coordinador (dexter-clon)

Fecha: 2026-12-07. Base: **v88 en empaquetado** (ZIP
`~/workspace/your_files/dexter-clon-backend-v88-20261207.zip`,
tests 133/133 PASS, router 308/308, `server.py` md5
`c1f6946a7b1634ea24bc717fa969228f`, sha256
`9346a23674a2fb8140d8232242034667d4170854ad46296f006761c67a9e1c79`,
3.163 líneas).
Orden permanente de javier (2026-12-06 10:22 CET): **"nunca te
pares hasta tener el clon idéntico"**. Trabajo en
`~/workspace/dexter-clon/`. Al terminar, informe + ZIP a mí (el
padre), NADA a javier directamente.

## Estado v88 (verificado)

- Router 308/308 (locales 285, sin_local 23, `501_sin_clave` 6
  — B78, B86, B108, B111, B271, B272 —, `sin_implementar` 5);
  tests **133/133 PASS** (81 servidor + 28 realtime + 24
  STRICT_AUTH; **2 tests nuevos en v88: test_80 (B86 Discord)
  y test_81 (B78 Twitch)** pinan la authorize URL real con IDs
  falsos; ejecución 20:08:29 UTC; test_78 y test_79 de v76
  siguen pinnando: OpenAI 429 → 502, xAI 403 → 502); replay
  strict 273/5/18, dev 115/163/18 (0 cambios de clase vs v87;
  **51 filas difieren solo en `sha_clon` — 50 en modo dev + H01
  en strict**; H01 en strict tiene sha **DISTINTO**
  (`70c92308…` en v88 vs `28008f48…` en v87 — distinto segundo
  de `uptime_s`); **1 strict sha-only** (en v87 también 1); la
  lista de ids dev es la de v87 más B86 y H01 en dev (B78/B86
  cambian placeholder → URL real con state efímero, esperado);
  5 divergencias strict confirmadas/correctas: H01, H05, H06,
  T04, U01a; 0 gaps reales).
- **§ GAPS A CERO delta v88: cerrados 0, nuevos 0; quedan 18 de 25.**
- **B86/B78 IMPLEMENTADOS en v88 (no cerrados):** javier registró
  las redirect URIs de Discord y Twitch en sus portales (LISTO,
  2026-12-07): Discord
  `https://kortex-backend-production-28fa32fb.up.railway.app/discord/oauth/callback`,
  Twitch
  `https://kortex-backend-production-28fa32fb.up.railway.app/auth/twitch/callback`.
  El padre verificó en vivo contra Railway que los start
  endpoints devuelven placeholder reconstruido — **B86/B78
  estaban sin implementar**. v88 los implementa: el clon
  construye la authorize URL real desde `DISCORD_CLIENT_ID` /
  `TWITCH_CLIENT_ID` (Discord
  `https://discord.com/oauth2/authorize`, redirect URI del clon,
  `response_type=code`, scopes `identify guilds bot`; Twitch
  `https://id.twitch.tv/oauth2/authorize`, los 32 scopes de
  Dexter — NO la unión de 35 de Kortex) con un `state` aleatorio
  de 48 hex guardado en la tabla nueva `oauth_state` (TTL 600 s,
  un solo uso) y validado en el callback (sin state / state
  desconocido o caducado → 400 `bad_state`; sin CLIENT_ID → 501
  `sin_clave_configurada`). Verificado en local con IDs falsos
  (test_80/test_81): start → 200 con `url` válida. **El flujo
  completo (javier autoriza → callback con `code` real → canje
  200 con tokens) sigue pendiente de su autorización — G-08/G-09
  NO se cierran en v88.** Queda para v89 (BLOQUE 1).
- **Sin créditos nuevos en v88 — no se re-midió el realtime**
  (el 429 fue de facturación, no de rate-limit — no es un stop,
  pero no gastar llamadas de pago sin necesidad). El cableado
  realtime **medido en vivo en v76** sigue vigente: B108 STT →
  **502, upstream 429** `insufficient_quota` (OpenAI sin
  créditos); B111 visión → **502, 429**; B97 voice-turn → **502,
  upstream 404** "Invalid URL (POST
  /v1/realtime/transcription_sessions)"; B109 xAI → **502,
  upstream 403** `permission-denied` (team sin créditos ni
  licencias); B109 purpose `transcri` → **502, 404** mismo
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
- Sesión 3.5.4 vs clon v87, DUR=195, **sin regresión de
  comportamiento**: gaps (a) 18,788 s / (b) 18,378 s — **AMBOS
  POR ENCIMA de 17,5 s, así que la clasificación v19 NO se
  reabre en v88** (no re-examinar con el método de v19 §3.6);
  foco − `INe`: (a) 1,212 s (`INe` 7,158 s; foco +8,370 s),
  (b) 1,622 s (`INe` 6,637 s; foco +8,259 s) — ambos dentro del
  rango v3/v4 [0,85 s, 1,73 s]; 1ª consulta (a) +8,370 s y (b)
  +8,259 s — en rango (6,203–14,843 s); mínimo de 1ª consulta
  sigue +6,203 s (v87b); silencio ≥189 s **64ª vez
  consecutiva** ([203,478, 204,478] / [203,877, 204,877] s);
  2ª absoluta (a) +27,158 s EN BANDA (a 1,818 s del borde
  inferior); (b) +26,637 s EN BANDA (a 1,297 s del borde
  inferior) — **VUELVE A LA BANDA** tras caer por debajo por
  0,110 s en v87b (6ª vez en la serie tras v39b, v52b, v72b,
  v75b y v78b). `device_id` **SE MANTIENE en v88:
  `ceb68954…` 4ª/5ª pasada** (sin reinicio nuevo de la VM en
  v88; `/etc/machine-id` `5082a588…` con mtime 18:17:28; uptime
  1:33 a las 19:50:26 UTC). Latencias en rango, sin outlier
  ((a) ui-updates 405,0 ms / access/status 156,6 ms; (b)
  320,5 ms / 285,6 ms — el máximo de la serie sigue 753,8 ms
  de v82b). Sondas (b) en UNA sola ejecución (lección v66; RL
  599/60); clon (a) PID 18565, 19 líneas; clon (b) PID 19691,
  28 líneas (2 [key] + 1 arranque + 1 sonda manual GET /health
  previa, 19:46:21.756, mía); DB 2/1/0 en ambas. AutoBlur
  post-sesión 6/6 (shas `939e19a6`, `49f86dea`, `99284e92`,
  `49cc7f60`, `00c4992f`, `5f82b1bb`). Texto heredado "(clon
  v86, …)" CORREGIDO a "(clon v87, …)". `app-update.yml`
  restaurado a `.../updater` (`diff` limpio).
- Feed + Clerk, 72ª ventana (19:45:01–19:45:18 UTC), 11/11 sin
  cambios reales: sigue 3.5.4; JWKS 73ª ventana sin rotación
  (cuerpo `5d8dd15b`); K01 NUEVA generación Sun, 06 Dec 2026
  16:25:11 GMT (DEN, HIT, Age 107882 — 34 líneas); K02 NUEVA
  generación Mon, 07 Dec 2026 19:45:11 GMT (LAX, EXPIRED, sin
  Age — 34 líneas, cuerpo redactado diff 0); K03 23 líneas
  (SIN `Expires:`, con `s-maxage` + `immutable`, forma
  oscilante — de vuelta a la forma de v84); K07 normalizado
  byte-idéntico sha `7838f44486fed793` (nuevo id efímero
  `client_3N9wi5mSrG8ZzzONks9wyQMgjuc`, PoP DFW — verificado en
  `K07-client.curl-headers`); **`X-Clerk-Cell` AUSENTE en 6/6**
  — NO vuelve en v88 tras volver en v84 en 5/6 (`cell_01`):
  parpadeo de una sola ventana (ausente v38–v83, presente v84,
  ausente v85, v86, v87, v88 — 4ª ventana consecutiva ausente);
  redacción `Authorization:` 55ª vez; comparación clon 16/16
  (PID 19604, DB en workspace, nunca /tmp).
- `/health` en vivo sigue `fc04fdd` (19:38:40 UTC, uptime
  124.580 s, 72 B); `/widgets/health` 401, 38 B.
- Rotación de la secret key de Clerk sigue pendiente
  (`clerk.txt` 283 líneas, md5 `fcf3fe6b…` sin cambio;
  re-verificado en v88). Token de Puter en
  `docs-servicios/.env.puter` (modo 600, 381 B) — NUNCA
  reproducir su valor; como pasó por el chat, conviene
  revocarlo/regenerarlo en el dashboard de Puter cuando javier
  pueda (avisar en el informe, no hacerlo). G-23 (JWT en modo
  dev) y Frontend API de Kortex sin decisión de javier: sin
  decisión, no cambiar el comportamiento.
- **Novedad de montaje en v88:** `sesion-v88` se montó directa
  desde `sesion-v87` (rsync excl. `logs/`, `*.db`,
  `informe-sesion-v87.md`); el renombre en bloque con
  `for f in *v87*` también renombró
  `app-update.yml.v87-backup`/`v87-prod-used` y
  `deriva/fix/gen-deriva-informe-v87.py` — se renombraron de
  vuelta a v87; solo los 8 scripts conservan nombres v88.
  **Sin reinicio de la VM en v88** (uptime 1:33 a las 19:50:26
  UTC); sin pasada abortada; las cifras de v88 son las de las
  pasadas (a) y (b) completas, todas medidas en mi ejecución.
- Lección v88: **el parche NO se aplicó limpio al primer
  intento** — el primer intento escribió `server.py` /
  `schema.sql` / `endpoints-estado.json` y FALLÓ en la inserción
  de test_80/test_81 (ancla con count=0: ~25 líneas en blanco
  entre `if __name__` y `unittest.main`); se restauraron los
  tres ficheros desde los backups `.v87` verificados por md5 y
  se corrigió el ancla; el segundo intento fue limpio.
  **Verificar la ancla de inserción de tests ANTES de escribir
  el parche** (grep del texto real). El `device_id` SE MANTIENE
  en v88 (sin reinicio nuevo de la VM en v88; machine-id
  `5082a588…` desde 18:17:28 UTC) — el Seguimiento del
  veredicto, §3.11 y §3.12 llevan el mantenimiento explícito en
  `deriva-informe-v88.py` (no desplazar "4ª/5ª pasada" sin el
  cambio de valor); el log del clon (b) tiene 28 líneas CON
  sonda manual GET /health previa (19:46:21.756, mía — no
  asumir 27) y el desglose es 2 [key] + 1 arranque + 1 sonda
  manual + 13 sondas + 5 sesión + 6 AutoBlur; K01 HIT con
  `Age: 107882` mantiene el fichero de cabeceras en 34 líneas
  (no asumir 35); K02 EXPIRED sin `Age` mantiene el fichero de
  cabeceras en 34 líneas (no asumir 36); K03 en la forma de 23
  líneas SIN `Expires:` (no asumir 24); la (b) VUELVE A LA
  BANDA en v88b (a 1,297 s del borde inferior) tras caer POR
  DEBAJO en v87b (por 0,110 s — 6ª vez en la serie tras v39b,
  v52b, v72b, v75b y v78b) — el veredicto Gap y §3.4 llevan el
  texto explícito; **los gaps 18,788/18,378 s quedan POR ENCIMA
  de 17,5 s — la clasificación v19 NO se reabre en v88 (no
  escribir "REABIERTA")**; la 1ª consulta (a) +8,370 s y (b)
  +8,259 s quedan en rango; el mínimo de 1ª consulta sigue
  +6,203 s (v87b), sin nuevo mínimo ni máximo; las latencias
  están en rango, sin outlier (el máximo de la serie sigue
  753,8 ms de v82b); el multiset (a)/(b) vs v87 difiere en 4
  líneas de ruta (no 2); las filas G-13 de §2.1/§2.2 se
  arreglan con reps de FILA COMPLETA; las cabeceras §2a/§2b del
  informe de sesión de v87 llevaban las horas y PID reales de
  v87 (la lección v87 se aplicó — no se repitió el defecto de
  v75); **LECCIÓN v88 (nueva, maquinaria del fix):** el fix
  script de v88 falló varias veces por anclas con forma
  equivocada — los reps de `deriva-informe-v88.py` NO son todos
  triple-quoted: varios son single-line con `\n` escapados
  (Canje, "Sin test nuevo", §4, Frontend) y varios reps
  terminan en `""")` (NEW side, paren) no en `""",` (coma);
  un OLD multi-línea NO casa con un rep single-line; verificar
  CADA ancla contra el fichero real con un auditor AST (count
  de cada `fix()`/`span()` antes de ejecutar) — en v88 el
  auditor encontró 18 anclajes rotos antes del primer intento
  bueno; **el fix script NO es idempotente para `raw()`**
  (docstring/print) — regenerar el deriva desde el generador
  antes de re-ejecutar; **el generador principal
  `gen-deriva-informe-v88.py` se escribió FRESCO** (espejo de
  v87) con placeholders `@@N88@@`/`@@U88@@` — para v89,
  renombrar primero `@@N88@@`→`@@N89@@` y `@@U88@@`→`@@U89@@`
  antes del paso v88→`@@N88@@` (lección v87 aplicada a la nueva
  generación); la línea de print de `deriva-informe-v88.py`
  sigue diciendo "informe-v87.md escrito" (rancia desde v85,
  inofensiva — v86/v87 la dejaron también); el título de §3.4
  "(a) y (b) EN BANDA" es histórico fijo desde v84 sin rep que
  lo cubra — dejarlo; el cuerpo lleva el veredicto preciso.
  **CORRECCIONES v88:** la entrada v69b de §3.4 del informe de
  sesión decía "segundo valor (b) más ajustado" — es TERCERO
  tras v55b +25,360 s y v82b +25,400 s (en informe-v87.md §3.1
  ya estaba bien); en v88 queda corregida. Las cabeceras §3.1 y
  §4 del informe v87 ya llevaban los valores reales de v87
  (verificado: §3.1 "+28,137/+25,230", §4 "septuagésima primera
  ventana (71ª ventana)"); lo único que se actualiza por rango
  es "v42–v86"→"v42–v87" (§7/§8). "lección v66"–"lección v87"
  deben protegerse del desplazamiento (siguen siendo
  v66/v67/v68/v69/v70/v71/v72/v73/v74/v75/v76/v77/v78/v79/v80/v81/v82/v83/v84/v85/v86/v87).
  **Verificación v88 (norm-v87):** los ficheros
  `logs/norm-v87a.txt` y `logs/norm-v87b.txt` YA existían en
  `sesion-v87/logs/` (creados en v87 a las 18:58 y 19:03,
  7.070 B cada uno) — v87 §5 no afirmaba nada falso sobre
  ellos; no hubo creación retroactiva en v88. **Integridad
  v88:** 87/87 ZIPs OK, 0 corruptos (v1–v41 sufijo 20261206,
  v42–v87 sufijo 20261207); captura-total intacta
  (`dexter-captura-total-20261206.zip`, 5.708.831 B, md5
  `40be5a21ea2320a7385cd65d7e3f3154`, 1.505 archivos); v87
  intacto 8.011.833 B md5 `bda42c35…`. Los `.mitm` viven en
  `~/workspace/dexter-clon/captura-pro/` (no en la raíz de
  `dexter-clon/`): `dexter-captura-pro.mitm` `daf342157f90e7a12e9ff7e4622a7249`,
  `mi-uso-trafico.mitm` `a51ee93f81fa4525b56a6c71f2f2bd17`,
  `dexter-directo.mitm` `5e31803045f875eb0abe706846e1f71f` — todos
  coinciden con v87, re-verificados en v88. /tmp: sin stages
  vNNN ni rojo en /tmp, verificado en v88 (tiene otros ficheros
  de otros trabajos; el informe dice "sin stages vNNN ni rojo
  en /tmp", no "limpio"). **Las cabeceras §2a/§2b del informe
  de sesión: escribir las horas y PID reales de v89** (lección
  v76/v77/v78/v79/v80/v81/v82/v83/v84/v85/v86/v87/v88).
- Lección v87: **el parche se aplicó LIMPIO AL PRIMER INTENTO**
  (la ancla del historial se verificó antes de escribir el
  parche: línea 610 de `server.py` con `silencio ≥189 s 62a vez
  consecutiva`, única, termina en `sin cambio):` — lección
  v67/v86 aplicada; en v83 el primer intento falló porque la
  ancla llegó con el texto v82 MAL); el `device_id` SE MANTIENE
  en v87 (sin reinicio nuevo de la VM en v87; machine-id
  `5082a588…` desde 18:17:28 UTC) — el Seguimiento del veredicto,
  §3.11 y §3.12 llevan el mantenimiento explícito en
  `deriva-informe-v87.py` (no desplazar "2ª/3ª pasada" sin el
  cambio de valor); el log del clon (b) tiene 28 líneas CON
  sonda manual GET /health previa (18:59:15.472, mía — no asumir
  27) y el desglose es 2 [key] + 1 arranque + 1 sonda manual +
  13 sondas + 5 sesión + 6 AutoBlur; K01 HIT con `Age: 105006`
  mantiene el fichero de cabeceras en 34 líneas (no asumir 35);
  K02 HIT sin `Age` mantiene el fichero de cabeceras en 34
  líneas (no asumir 36); K03 en la forma de 23 líneas SIN
  `Expires:` (no asumir 24); la (b) CAE POR DEBAJO de la banda
  en v87b (por 0,110 s — 6ª vez en la serie tras v39b, v52b,
  v72b, v75b y v78b) tras salir POR ENCIMA en v86b (por 0,516 s)
  — el veredicto Gap y §3.4 llevan el texto explícito; **los
  gaps 18,945/19,027 s quedan POR ENCIMA de 17,5 s — la
  clasificación v19 NO se reabre en v87 (no escribir
  "REABIERTA")**; la 1ª consulta (b) +6,203 s es nuevo mínimo de
  1ª consulta (jitter de arranque, sin efecto); las latencias
  están en rango, sin outlier (el máximo de la serie sigue
  753,8 ms de v82b); el multiset (a)/(b) vs v86 difiere en 4
  líneas de ruta (no 2); las filas G-13 de §2.1/§2.2 se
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
  `pending`, componerlos sobre el segmento original y emitir una
  edición por span; **el fix script NO es idempotente para
  `raw()`** (docstring/print) — re-ejecutar tras un éxito parcial
  falla con raw count=0; regenerar el deriva desde el generador
  antes de re-ejecutar; **la derivación del generador de sesión
  por bump de fichero entero** produjo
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
  v85, inofensiva — v86 la dejó también); el título de §3.4 "(a)
  y (b) EN BANDA" es histórico fijo desde v84 sin rep que lo
  cubra — dejarlo; el cuerpo lleva el veredicto preciso.
  **CORRECCIONES v87:** las cabeceras §3.1 y §4 del informe v86
  ya llevaban los valores reales de v86 (verificado: §3.1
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
  20261207); captura-total intacta
  (`dexter-captura-total-20261206.zip`, 5.708.831 B, md5
  `40be5a21ea2320a7385cd65d7e3f3154`, 1.505 archivos); v86
  intacto 7.896.544 B md5 `0adec361…`. Los `.mitm` viven en
  `~/workspace/dexter-clon/captura-pro/` (no en la raíz de
  `dexter-clon/`): `dexter-captura-pro.mitm`
  `daf342157f90e7a12e9ff7e4622a7249`, `mi-uso-trafico.mitm`
  `a51ee93f81fa4525b56a6c71f2f2bd17`, `dexter-directo.mitm`
  `5e31803045f875eb0abe706846e1f71f` — todos coinciden con v86,
  re-verificados en v87. /tmp: sin stages vNNN ni rojo en /tmp,
  verificado en v87 (tiene otros ficheros de otros trabajos; el
  informe dice "sin stages vNNN ni rojo en /tmp", no "limpio").
  **Las cabeceras §2a/§2b del informe de sesión: escribir las
  horas y PID reales de v89** (lección
  v76/v77/v78/v79/v80/v81/v82/v83/v84/v85/v86/v87).

## BLOQUE 1 — Flujo OAuth completo G-08/G-09 (canje real B271/B272)

1. **El padre pasa los dos enlaces a javier en el momento** (no
   antes: el `state` caduca en 600 s): las authorize URLs se
   generan llamando a los start endpoints del clon v88 CON la
   X-API-Key (como lo hace el cliente real) — Discord
   `GET /v1/discord/oauth/start` y Twitch
   `POST /v1/auth/twitch/login-url` contra Railway
   (`https://kortex-backend-production-28fa32fb.up.railway.app`).
   **Nunca imprimir la X-API-Key ni ningún token/code/state en
   ningún informe, log, código ni ZIP.**
2. javier abre los enlaces y autoriza. **Si la página de
   autorización de Twitch muestra un nombre de app que NO es
   Kortex, decirlo en el informe**: la confirmación del Client ID
   sigue pendiente.
3. El proveedor devuelve el `code` al callback del clon
   (Discord `/discord/oauth/callback`, Twitch
   `/auth/twitch/callback`); el clon valida el `state` guardado
   (400 `bad_state` si falta/desconocido/caducado) y hace el
   canje real (implementado en v41): intercambio del `code` por
   tokens contra Discord/Twitch con el client secret.
4. **Verificar el intercambio en vivo** y actualizar § GAPS A
   CERO: G-08/G-09 se cierran SOLO si el canje devuelve 200 con
   tokens reales. Si javier no autoriza antes de empaquetar v89,
   documentar el bloque como pendiente para v90 (v89 ya lleva
   B86/B78 implementados y verificados hasta start → URL válida).
5. **Si javier añade créditos en OpenAI (billing) / compra
   créditos-licencias xAI para ese equipo antes de empaquetar
   v89, re-medir en vivo B108/B111/B97/B109 contra el clon v89**
   y cerrar los gaps que pasen: B108/B111 deberían pasar a 200
   con el cableado ya hecho; B97/B109 deberían acuñar la efímera
   (o dar 429 si el 429 es lo que toca — el 404 "Invalid URL"
   medido en v76 era gating de la cuenta, no una URL equivocada).
   **Si no llegan créditos, no re-probar los endpoints de pago
   sin cambio** (el 429 fue de facturación, no de rate-limit: no
   es un stop, pero no gastar llamadas de pago sin necesidad);
   documentar el bloqueo y dejar para v90.
6. G-06/G-07 siguen cerrados por el puente Puter (STT y visión).
   **Puter ya no es vía para el realtime** (NO APTO por plan de
   pago, medido en v66 — no re-probar el WS beta sin cambio de
   plan; solo re-verificar si javier contrata el plan de pago).
   Rotación de ambas claves (pasaron por el chat): recomendarla
   en el informe, no hacerla yo.

## Alcance v89 (resto, en orden de impacto)

1. Sesión cliente 3.5.4 contra el clon **v88**, DUR=195: vigilar
   gap (b) — ¿se mantiene POR ENCIMA de 17,5 s (v88b: 18,378 s)
   o vuelve a caer por debajo? **Si vuelve a caer, re-examinar
   con el método de v19 §3.6, como en v82b, v85a y v86b** (la 1ª
   consulta es el jitter: v88a +8,370 s, v88b +8,259 s — mínimo
   de 1ª consulta +6,203 s, v87b) y `device_id`: ¿se mantiene
   `ceb68954…` 6ª/7ª pasada? Vigilar la 2ª absoluta (a) (+27,158
   s, a 1,818 s del borde inferior; banda 25,34–30,00 s) y la
   (b) (v88: +26,637 s EN BANDA a 1,297 s — ¿se mantiene en
   banda?). Silencio ≥189 s: 65ª vez consecutiva si se
   establece en ambas pasadas. Textos de sesión ya dicen "(clon
   v87, …)" en v88 — en v89 el clon real es v88: corregir con
   el sed adicional `s/clon v87/clon v88/g` al derivar los
   scripts (lección v64; el segundo sed "Clon v87 propio" →
   "Clon v88 propio" es aparte porque el primero es
   case-sensitive). **Cabeceras §2a/§2b del informe de sesión:
   escribir las horas y PID reales de v89** (lección v76: en
   v75 quedaron con horas/PID de v74 por el SPECIFIC no
   casado). **Nunca redirigir la salida de `probes-v89b.py`**
   (lección v66: el script escribe su propio fichero vía `OUT`;
   invocar con `python3` directamente).
2. Feed R2 + Clerk, 73ª ventana: ¿sigue 3.5.4? ¿Hay 3.5.5? JWKS
   74ª ventana sin rotación; K01/K02 LM + PoP; K07 normalizar
   id efímero + timestamps (usar `client_<ID>` para el sha
   normalizado, lección v51); vigilar si `X-Clerk-Cell` VUELVE
   (ausente en v85, v86, v87 y v88 en 6/6 — 4 ventanas
   consecutivas tras volver en v84 en 5/6: ¿fue un parpadeo de
   una ventana o vuelve?). Comparación clon 16/16. Vigilar la
   forma de cabeceras de K03 (23 líneas SIN `Expires:` en v88
   — la forma oscila ventana a ventana), de K02 (EXPIRED sin
   `Age` en v88 — 34 líneas) y de K01 (HIT con `Age: 107882`
   en v88 — 34 líneas). **Verificar el PoP de K07 en
   `K07-client.curl-headers` (CF-Ray), no arrastrarlo de la
   ventana anterior** (en v88 era DFW).
3. `/health` en vivo: release (¿sigue `fc04fdd`?) + uptime +
   tamaño, antes de parchear nada.
4. Decisión pendiente G-23 (JWT en modo dev) y Frontend API de
   Kortex: sin decisión de javier, no cambiar el comportamiento.
5. Leftovers del directo (sin evidencia nueva, documentar):
   B73, B48 `expected_revision`, B146, B57, B104, B196 (Pro de
   pago inferido, todo lo observado es TRIAL). AutoBlur sigue 0
   en 3 capturas.
6. Limpieza: deriva U01 preexistente (inferido en
   `endpoints.json`, observado en `endpoints-estado.json`):
   documentar, no tocar sin evidencia.
7. Docker: bloqueado en esta VM (dockerd arranca, `docker run`
   falla setns). Documentado; no reintentarlo sin cambio de
   entorno.
8. § GAPS A CERO en `informe-v89.md` con el delta v89
   (cerrados, nuevos, total restante). La lista debe encoger
   versión a versión; lo bloqueado por falta de cuenta/claves
   queda en la lista como bloqueado con su evidencia (no se
   borra ni se da por cerrado). No se da por terminado hasta
   100% verificado en todo lo verificable sin su cuenta.

## Empaquetar

`~/workspace/your_files/dexter-clon-backend-v89-20261207.zip` con:
`server.py` actualizado, tests/ ampliados (`RESULTADOS.md`),
`informe-v89.md` COMPLETO sin placeholders ANTES de empaquetar,
`INDICE.md`, `ENTRADA-v90.md` DENTRO del ZIP, `MD5SUMS.txt`.
Verificar: `unzip -t` limpio + md5 + `zipfile` en memoria +
`MD5SUMS` en memoria + `informe-v89.md` byte-idéntico a disco +
`ENTRADA-v90.md` dentro del ZIP. Trabajo en
`~/workspace/dexter-clon/`. v1–v88 y captura-total intactos (md5
re-verificados). **Cita tamaños de ENTRADA medidos con `ls`**
(lección v52/v61).

## Reglas duras

- /tmp es un tmpfs de 512 MB: NUNCA extraigas ni verifiques ahí.
  Todo bajo `~/workspace/dexter-clon/`. Verificar ZIPs con
  `zipfile` en memoria.
- Todo en PRIMER PLANO de `muse.exec` (nunca
  `setsid nohup … &`); servidores locales con PID guardado, SE
  PARAN al final, puertos libres confirmados. Parar procesos por
  PID exacto, nunca `pkill -f`. Nunca `| tee log | head -5` en
  el pipe del clon (lo rompe, rc=52 — v29); redirigir a fichero.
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
  bash. La DB del clon de comparación va en el workspace, NUNCA
  en /tmp (lección v73).
- El ZIP nunca lleva su propio tamaño/md5 en el informe
  (autorreferecia — van en el informe de entrega del
  coordinador).
- Al terminar la v89, NO te detengas: deja `ENTRADA-v90.md` con
  el siguiente bloque y sigue con la v90 en el mismo trabajo si
  el handoff lo permite; si no, lo arranco yo al recibir tu
  informe. El trabajo solo termina con el clon idéntico en todo
  lo verificable sin la cuenta de javier.

## Entrega

Informe final a mí con: endpoints, tests, sesiones del cliente
contra el clon, qué quedó NO VERIFICADO, y tamaño/md5 del ZIP.
Nada a javier directamente.
