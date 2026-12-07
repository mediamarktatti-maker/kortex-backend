# ENTRADA-v65.md — Siguiente bloque recomendado para la v65

## § GAPS A CERO (bloque fijo, requisito permanente de javier, 2026-12-07 00:56 CET)

**BACKEND 100% IDÉNTICO. El listón es cero gaps, no "casi".** Línea base medida en v42
(2026-12-07 00:03 UTC), delta v43 medido 2026-12-07 00:43 UTC sobre el estado
v43 (cerrados 5, nuevos 0), delta v44 medido 2026-12-07 01:10 UTC sobre el estado
v44 (**cerrados 0, nuevos 0** — versión de verificación, sin evidencia nueva),
delta v45 medido 2026-12-07 01:22 UTC sobre el estado v45 (**cerrados 0, nuevos 0**
— versión de verificación, sin evidencia nueva),
delta v46 medido 2026-12-07 01:39 UTC sobre el estado v46 (**cerrados 0, nuevos 0**
— versión de verificación, sin evidencia nueva),
delta v47 medido 2026-12-07 01:56 UTC sobre el estado v47 (**cerrados 0, nuevos 0**
— versión de verificación, sin evidencia nueva),
delta v48 medido 2026-12-07 02:14 UTC sobre el estado v48 (**cerrados 0, nuevos 0**
— versión de verificación, sin evidencia nueva),
delta v49 medido 2026-12-07 02:33 UTC sobre el estado v49 (**cerrados 0, nuevos 0**
— versión de verificación, sin evidencia nueva),
delta v50 medido 2026-12-07 02:50 UTC sobre el estado v50 (**cerrados 0, nuevos 0**
— versión de verificación, sin evidencia nueva),
delta v51 medido 2026-12-07 03:11 UTC sobre el estado v51 (**cerrados 0, nuevos 0**
— versión de verificación, sin evidencia nueva),
delta v52 medido 2026-12-07 03:29 UTC sobre el estado v52 (**cerrados 0, nuevos 0**
— versión de verificación, sin evidencia nueva),
delta v53 medido 2026-12-07 03:47 UTC sobre el estado v53 (**cerrados 0, nuevos 0**
— versión de verificación, sin evidencia nueva),
delta v54 medido 2026-12-07 04:06 UTC sobre el estado v54 (**cerrados 0, nuevos 0**
— versión de verificación, sin evidencia nueva),
delta v55 medido 2026-12-07 04:25 UTC sobre el estado v55 (**cerrados 0, nuevos 0**
— versión de verificación, sin evidencia nueva para el resto; G-13 avanza
parcialmente: causa del cambio de `device_id` VERIFICADA, derivación exacta
pendiente — el gap sigue abierto),
delta v56 medido 2026-12-07 04:43 UTC sobre el estado v56 (**cerrados 0, nuevos 0** — versión de verificación, sin evidencia nueva para el resto; G-13 avanza en estabilidad: `device_id` SE MANTIENE en `5ed50dbd…` 3ª/4ª pasada, derivación exacta pendiente — el gap sigue abierto),
delta v57 medido 2026-12-07 05:01 UTC sobre el estado v57 (**cerrados 0, nuevos 0** — versión de verificación, sin evidencia nueva para el resto; G-13 avanza en estabilidad: `device_id` SE MANTIENE en `5ed50dbd…` 5ª/6ª pasada, derivación exacta pendiente — el gap sigue abierto),
delta v58 medido 2026-12-07 05:21 UTC sobre el estado v58 (**cerrados 0, nuevos 0** — versión de verificación, sin evidencia nueva para el resto; G-13 avanza en estabilidad: `device_id` SE MANTIENE en `5ed50dbd…` 7ª/8ª pasada, derivación exacta pendiente — el gap sigue abierto).
delta v59 medido 2026-12-07 05:39 UTC sobre el estado v59 (**cerrados 0, nuevos 0** — versión de verificación, sin evidencia nueva para el resto; G-13 avanza en estabilidad: `device_id` SE MANTIENE en `5ed50dbd…` 9ª/10ª pasada, derivación exacta pendiente — el gap sigue abierto).
delta v60 medido 2026-12-07 05:57 UTC sobre el estado v60 (**cerrados 0, nuevos 0** — versión de verificación, sin evidencia nueva para el resto; G-13 avanza en estabilidad: `device_id` SE MANTIENE en `5ed50dbd…` 11ª/12ª pasada, derivación exacta pendiente — el gap sigue abierto).
delta v61 medido 2026-12-07 06:18 UTC sobre el estado v61 (**cerrados 0, nuevos 0** — versión de verificación, sin evidencia nueva para el resto; G-13 CAMBIA de valor: `device_id` pasa de `5ed50dbd…` a `b95bed3a…` por el reinicio de la VM a las 05:51 UTC, causa verificada por 2ª vez — el gap sigue abierto, contador de estabilidad reiniciado a 1ª/2ª pasada).
delta v62 medido 2026-12-07 06:40 UTC sobre el estado v62 (**cerrados 0, nuevos 0** — versión de verificación, sin evidencia nueva para el resto; G-13 avanza en estabilidad: `device_id` SE MANTIENE en `b95bed3a…` 3ª/4ª pasada, sin reinicio nuevo en v62, derivación exacta pendiente — el gap sigue abierto).
delta v63 medido 2026-12-07 07:00 UTC sobre el estado v63 (**cerrados 0, nuevos 0** — versión de verificación, sin evidencia nueva para el resto; G-13 avanza en estabilidad: `device_id` SE MANTIENE en `b95bed3a…` 5ª/6ª pasada, sin reinicio nuevo en v63, derivación exacta pendiente — el gap sigue abierto).
delta v64 medido 2026-12-07 07:21 UTC sobre el estado v64 (**cerrados 0, nuevos 0** — versión de verificación, sin evidencia nueva para el resto; G-13 avanza en estabilidad: `device_id` SE MANTIENE en `b95bed3a…` 7ª/8ª pasada, sin reinicio nuevo en v64, derivación exacta pendiente — el gap sigue abierto).
Router **308/308** (locales 285, sin_local 23, `501_sin_clave` 4,
`sin_implementar` 5); inferidos 143 / observados 165; **118 respuestas
reconstruidas con implementación local** (109 `persistido` + 9 `real_local`
inferidos, grupo no itemizado, cerrables solo con tráfico autenticado).
Replay strict **273/5/18**, dev **115/163/18** (v64: strict 273/5/18, dev
115/163/18 — sin cambios de clase; 0 filas cambian de clase; 50 filas
difieren solo en `sha_clon`, mismos 49 ids + 1 strict sha-only (H01, el
`uptime_s` del clon no coincidió en esta ejecución, como en
v54/v55/v58/v59/v60/v63)).

**Delta en v64: cerrados 0** (todos los restantes bloqueados por
cuenta/claves/decisión; G-13 avanza en estabilidad — valor `b95bed3a…`
7ª/8ª pasada, sin reinicio nuevo en v64 — pero NO se cierra:
derivación exacta pendiente);
**nuevos 0**. Quedan **20 gaps itemizados**:

- G-01–G-05: B265–B269 `sin_implementar` (AutoBlur: `POST /auto-blur/session/start`,
  `POST /auto-blur/session/end`, `GET /auto-blur/status`, `POST /auto-blur/notice`,
  `POST /billing/blur-hours`). Bloqueados por Pro de pago + horas compradas
  (decisión y gasto de javier).
- G-06 B108 STT y G-07 B111 vision (`501_sin_clave`). Bloqueados por
  `OPENAI_API_KEY` (sigue sin llegar; solo el falso positivo
  `JARVIS_TRACE_CONTEXT`).
- G-08 B271 y G-09 B272 (`501_sin_clave`, canje real implementado). Bloqueados
  por client secrets + redirect URIs propias sin registrar + `code` real de un
  solo uso.
- G-13: `device_id`/`install_id` `b95bed3a…` — **causa del cambio VERIFICADA
  por 2ª vez en v61** (reinicio VM 05:51 UTC regeneró `/etc/machine-id`
  — mtime 05:51:43, nuevo valor `c4cde962…`; el cliente re-deriva el id en
  cada arranque, no lo lee del userData preservado: el `userdata-prev` de
  la (a) aún contiene `5ed50dbd…`) y **valor NUEVO 1ª/2ª pasada en v61**,
  **SE MANTIENE 3ª/4ª pasada en v62** (sin reinicio nuevo en v62: el
  `userdata-prev` de la (a) ya contiene `b95bed3a…`),
  **SE MANTIENE 5ª/6ª pasada en v63** (sin reinicio nuevo en v63: el
  `userdata-prev` de la (a) ya contiene `b95bed3a…`),
  **SE MANTIENE 7ª/8ª pasada en v64** (sin reinicio nuevo en v64: el
  `userdata-prev` de la (a) ya contiene `b95bed3a…`);
  **función exacta de derivación NO VERIFICADA** (sha256/md5/sha1 y uuid5
  del nuevo machine-id no reproducen el valor — verificado en v61 con el
  par nuevo; `main.js` no contiene la generación).
- G-14 B73; G-15 B48; G-16 B146; G-17 B57; G-18 B104; G-19 B196 (Pro de pago
  inferido, todo lo observado es TRIAL); G-20 B47/B48.
- G-23 JWT en modo dev (161 filas dev-status, divergencia deliberada
  documentada; `STRICT_AUTH` existe 24/24; **pendiente de decisión**).
- G-24 B264 WS `ws://127.0.0.1:4455` (`no_http`, sin evidencia).
- G-25 deriva U01 (documentación).

Replay strict, 5 divergencias: **0 gaps reales, 5 confirmadas/correctas**
(H01 referencia desactualizada `8effdc3` — el vivo es `fc04fdd`; H05/H06 otro
host hoy dado de baja; T04 endpoint Cloudflare `/cdn-cgi/trace`, fuera del
backend; U01a referencia desactualizada — el vivo actual `dcee3111…` == clon).
En v54: 0 cambios de clase vs v53; 50 filas difieren solo en `sha_clon`
(mismos 49 ids que v53; 1 strict sha-only — H01, el uptime del clon no
coincidió en esta ejecución; en v53 coincidió por casualidad).
18 NO_COMPARABLE: 13 filas de hosts externos (H03, W07a–d, W02, W03a–b,
W04a–b, W05, W06, C03) + 5 sin dato real (B264 ×2, H04, R03, T03).
Dev 163 = 161 status (G-23) + 2 ya contadas (H01, U01a).

Endpoints observados sin implementar (backend): **0**. Fuera del backend
(listados, no cuentan): `externo_501` 14 (R03, C01–C04, C06, C07, U05, W02–W07;
12 inferidos + W02/W03 observados, hosts de terceros), R01/R02 WSS realtime,
C05 IPC.

La lista debe encoger versión a versión; lo bloqueado por falta de
cuenta/claves queda en la lista como bloqueado con su evidencia (no se borra
ni se da por cerrado). No se da por terminado hasta 100% verificado en todo
lo verificable sin su cuenta.

## v64, en orden de impacto

1. **Puente Puter (orden de javier 2026-12-07 08:23 CET — BLOQUE 1 de v65; v64 se entrega tal cual porque el empaquetado ya estaba en curso):** cubrir OpenAI/xAI con Puter.js gratuito o un puente OpenAI-compatible, sin API keys de pago. Token YA disponible: `~/workspace/dexter-clon/docs-servicios/.env.puter` (modo 600, 1 línea, `PUTER_AUTH_TOKEN`; JWT 3 partes, cabecera HS256/kid v2/typ JWT verificada — **NUNCA reproducir su valor**; pasó por el chat: conviene revocarlo/regenerarlo en el dashboard de Puter cuando pueda). **Prueba en vivo MEDIDA en v64 (2026-12-07 ~07:26 UTC):** sin auth, `GET /v1/models` → 404 Not Found; `POST /v1/chat/completions` sin auth → timeout 20 s, 0 bytes. Con token, `POST https://api.puter.com/puterai/openai/v1/chat/completions` con modelo `gpt-4o-mini` y con `openai/gpt-4o-mini` → **HTTP 402 `subscription_required` ("A subscription is required for this action") en ~0,6 s en ambos casos** — el token es aceptado (no hay 401), pero el endpoint OpenAI-compatible exige suscripción en esta cuenta. Docs (developer.puter.com, verificadas en vivo): cuenta + token obligatorios en servidor; invitado/usuario temporal solo vía popup de navegador (`auth.signIn()` con `attempt_temp_user_creation`, método website-only); en Node se inicializa con `PUTER_AUTH_TOKEN`. La página de modelos lista modelos $0/M (Flint v1.1, ScaleDown Toolcall), pero sus slugs de API no aparecen en el texto extraído — **NO VERIFICADO si un modelo $0 evita el 402**. Trabajo en v65: (a) probar un modelo $0 por el endpoint OpenAI-compatible (resolver su slug exacto en la doc); (b) probar `speech2txt`/`txt2speech`/`realtime` vía Puter.js en Node con el token (superficie distinta, puede tener otro gating) con audio real: STT comparado con el mock, TTS real, realtime si el beta lo permite — solo apto/no apto por capacidad, con resultados medidos; (c) si todo exige suscripción, NO inventar nada: reportar que hace falta suscripción de Puter (o vía user-pays en navegador) y que G-06/G-07 siguen abiertos con el `501_sin_clave` como fallback. Cableado (solo si la prueba en vivo lo permite): stdlib Python contra `api.puter.com`, variable `PUTER_AUTH_TOKEN` por entorno, nunca en código ni ZIP; mantener el `501_sin_clave` cuando no hay token. Alcance honesto: el puente puede cerrar G-06 (STT) y G-07 (visión vía chat/img2txt) y acercar el realtime xAI; NO cierra G-01–G-05 (AutoBlur Pro de pago + horas), G-19, G-13, G-08/G-09, G-14, G-15–G-18/G-20, G-23, G-24/G-25. Actualizar § GAPS A CERO solo con lo MEDIDO.
2. **Claves cuando lleguen:** rotación Clerk como archivo (guardar como
   `.env.clerk` modo 600, re-verificar `GET /v1/instance` solo con lectura;
   sigue pendiente rotar la secret key por haber pasado por el chat);
   OpenAI/xAI → STT/realtime reales (G-06/G-07); canje real B271/B272 con
   client secrets + redirect URIs propias registradas + `code` real
   (G-08/G-09). Si nada llega antes de empaquetar, no bloquear: documentar
   y dejar para v65. **Faltan solo OPENAI_API_KEY y XAI_API_KEY** (las 9
   demás ya están en Railway desde 2026-12-07 01:31 CET).
3. **Sesión cliente 3.5.4 contra el clon v64 (DUR=195):** vigilar gap mínimo
   (17,539 s de v24a; v64: 18,693/18,934 s) y **device_id: ¿se mantiene
   `b95bed3a…` 9ª/10ª pasada?** Vigilar si la 2ª absoluta (a) sigue en la
   banda 25,34–30,00 s (v64: +27,295 s, a 1,955 s del borde inferior — la
   (a) se aleja del borde inferior tras acercarse a 1,365 s en v63a) y si
   la (b) sigue en banda (v64: +25,968 s, a 0,628 s del borde inferior).
   Silencio ≥189 s: 41ª vez consecutiva si se establece en ambas pasadas.
   Los textos de sesión ya dicen "(clon v63, …)" en v64 — en v65 el clon
   real es v64: corregir con el `sed` adicional `s/clon v63/clon v64/g`
   al derivar los scripts (lección v62, misma forma que en v64).
4. **Feed R2 + Clerk, 49ª ventana:** ¿sigue 3.5.4? ¿Hay 3.5.5? JWKS 50ª ventana
   sin rotación; K01/K02 LM + PoP (en v64: K01 LM retrocede a 11:48:28 GMT
   Dec 6 EWR HIT con `Age: 69970` — 34 líneas; K02 nueva generación
   07:14:41 GMT IAD EXPIRED sin `Age` — 34 líneas); K07 normalizar id
   efímero + timestamps (usar client_<ID> para el sha normalizado,
   lección v51);
   **vigilar si `X-Clerk-Cell` vuelve** (ausente 27ª ventana consecutiva en
   v64). Comparación clon 16/16.
5. **`/health` en vivo:** release (¿sigue `fc04fdd`?) + uptime + tamaño, antes
   de parchear nada.
6. **Decisión pendiente G-23** (JWT en modo dev) y Frontend API de Kortex:
   ¿el clon sirve la Frontend API de Kortex o sigue sirviendo el Clerk
   capturado de Dexter? Sin decisión de javier, no cambiar el comportamiento.
7. **Leftovers del directo (sin evidencia nueva, documentar):** B73, B48 expected_revision, B146, B57, B104, B196 (Pro de pago inferido, todo lo observado es TRIAL). AutoBlur sigue 0 en 3 capturas. 8) **Limpieza:** deriva U01 preexistente (inferido en endpoints.json, observado en endpoints-estado.json): documentar, no tocar sin evidencia. 9) **Docker:** bloqueado en esta VM (dockerd arranca, docker run falla setns). Documentado; no reintentarlo sin cambio de entorno. 10) **§ GAPS A CERO en informe-v65.md con el delta v65 (cerrados, nuevos, total restante).**

## Lecciones vigentes

- **v64:** el `device_id` / `install_id` SE MANTIENE en `b95bed3a…`
  (7ª/8ª pasada) — **sin reinicio nuevo en v64**: la VM sigue en el
  arranque de las 05:51 UTC (`/etc/machine-id` con mtime 05:51:43,
  valor `c4cde962…` sin cambio); el `userdata-prev` de (a), estado
  dejado por v63b, ya contiene `b95bed3a…`, así que el cliente
  re-deriva el id en cada arranque desde la identidad de la máquina.
  G-13 sigue abierto (derivación exacta pendiente, avance en
  estabilidad).
- **v64:** la 2ª absoluta (a) SIGUE EN BANDA (+27,295 s, a 1,955 s
  del borde inferior — la (a) se aleja del borde inferior tras
  acercarse a 1,365 s en v63a; v63a +26,705 s); la (b) sigue en
  banda (+25,968 s, a 0,628 s del borde inferior — v63b +26,584 s,
  a 1,244 s). Solo observación (decisión v24: el gap es el único
  criterio; gaps 18,693/18,934 s en rango). Silencio (a)
  [203,827, 204,827] s, (b) [204,451, 205,451] s — 40ª vez
  consecutiva, con más de 14 s de margen.
- **v64:** en el replay, 50 filas difieren solo en `sha_clon` vs v63
  (los mismos 49 ids que en v63; **1 strict sha-only — H01, el
  `uptime_s` del clon no coincidió en esta ejecución, como en
  v54/v55/v58/v59/v60/v63**; en v63 había 1 strict sha-only, H01).
  0 cambios de clase.
- **v64:** el texto heredado "(clon v62, …)" quedó CORREGIDO a
  "(clon v63, …)" en los 8 scripts de sesión al derivar sesion-v64
  (`sed s/clon v62/clon v63/g`; también "Clon v62 propio" → "Clon v63
  propio" en start-clon — ese segundo `sed` es aparte porque el
  primero es case-sensitive y no caza la `C` mayúscula). En v65, el clon
  real es v64: aplicar el `sed` adicional `s/clon v63/clon v64/g` al
  derivar los scripts.
- **v64:** K01 LM RETROCEDE a 11:48:28 GMT Dec 6 EWR HIT (v63:
  14:31:04 GMT ORD HIT, con `Age: 68830`) con el mismo cuerpo sha
  `5d8dd15b` y **con cabecera `Age: 69970`** esta ventana (el fichero de
  cabeceras se mantiene en 34 líneas); K02 NUEVA generación 07:14:41
  GMT IAD EXPIRED (v63: 06:34:02 GMT SEA HIT con `Age: 1298`) **sin
  cabecera `Age:`** (el fichero de cabeceras pasa de 35 a 34 líneas).
  K07 normalizado con id → `client_<ID>` da sha `7838f44486fed793`
  — mismo sha normalizado que en v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60/v61/v62/v63.
  K03: sin cambio (23 líneas, `Cache-Control` con
  `s-maxage=31536000, immutable`, sin `Expires:`).
- **v64:** `probes-v64b.py` se invocó directamente con `python3`
  (lección v61 aplicada, sin el rc=2 de v61) — 13/13 sondas, diff
  normalizado 0 contra v63b. Sin efecto en los datos.
- **v64:** la derivación automática del parche falló dos veces por
  anclas multilínea con formato inexacto (el texto concatenado no
  reproduce los `\n` + indentación del fichero); se escribió
  `aplicar-parche-v64.py` directamente desde el v63 completo, con
  los mismos asserts — aplicado limpio al primer intento. Lección:
  para anclas multilínea, usar el texto crudo exacto o escribir el
  parche directamente; no concatenar fragmentos sin los separadores.
- **v64:** citar tamaños de ENTRADA medidos con `ls`
  (lección v52/v61: `ENTRADA-v64.md` mide 48.350 B).


- **v63:** el `device_id` / `install_id` SE MANTIENE en `b95bed3a…`
  (5ª/6ª pasada) — **sin reinicio nuevo en v63**: la VM sigue en el
  arranque de las 05:51 UTC (`/etc/machine-id` con mtime 05:51:43,
  valor `c4cde962…` sin cambio); el `userdata-prev` de (a), estado
  dejado por v62b, ya contiene `b95bed3a…`, así que el cliente
  re-deriva el id en cada arranque desde la identidad de la máquina.
  G-13 sigue abierto (derivación exacta pendiente, avance en
  estabilidad).
- **v63:** la 2ª absoluta (a) SIGUE EN BANDA (+26,705 s, a 1,365 s
  del borde inferior — la (a) se acerca al borde inferior tras
  alejarse a 1,754 s en v62a; v62a +27,094 s); la (b) sigue en
  banda (+26,584 s, a 1,244 s del borde inferior — v62b +26,426 s,
  a 1,086 s). Solo observación (decisión v24: el gap es el único
  criterio; gaps 18,925/18,986 s en rango). Silencio (a)
  [204,439, 205,439] s, (b) [203,931, 204,931] s — 39ª vez
  consecutiva, con más de 14 s de margen.
- **v63:** en el replay, 50 filas difieren solo en `sha_clon` vs v62
  (los mismos 49 ids que en v62; **1 strict sha-only — H01, el
  `uptime_s` del clon no coincidió en esta ejecución, como en
  v54/v55/v58/v59/v60**; en v62 había 0 strict sha-only). 0 cambios
  de clase.
- **v63:** el texto heredado "(clon v61, …)" quedó CORREGIDO a
  "(clon v62, …)" en los 8 scripts de sesión al derivar sesion-v63
  (`sed s/clon v61/clon v62/g`; también "Clon v61 propio" → "Clon v62
  propio" en start-clon — ese segundo `sed` es aparte porque el
  primero es case-sensitive y no caza la `C` mayúscula). En v64, el clon
  real es v63: aplicar el `sed` adicional `s/clon v62/clon v63/g` al
  derivar los scripts.
- **v63:** K01 LM RETROCEDE a 14:31:04 GMT Dec 6 ORD HIT (v62:
  06:34:01 GMT MIA HIT, sin `Age`) con el mismo cuerpo sha `5d8dd15b`
  y **con cabecera `Age: 68830`** esta ventana (el fichero de
  cabeceras pasa de 33 a 34 líneas); K02 MISMA generación 06:34:02
  GMT SEA HIT (v62: EXPIRED) con `Age: 1298` (el fichero de
  cabeceras pasa de 34 a 35 líneas). K07 normalizado con id →
  `client_<ID>` da sha `7838f44486fed793` — mismo sha normalizado
  que en v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60/v61/v62.
  K03: sin cambio (23 líneas, `Cache-Control` con
  `s-maxage=31536000, immutable`, sin `Expires:`).
- **v63:** `probes-v63b.py` se invocó directamente con `python3`
  (lección v61 aplicada, sin el rc=2 de v61) — 13/13 sondas, diff
  normalizado 0 contra v62b. Sin efecto en los datos.
- **v63:** la cabecera de `ENTRADA-v63.md` seguía fosilizada en
  "ENTRADA-v61.md — Siguiente bloque recomendado para la v61"
  (arrastrada varias versiones); en `ENTRADA-v64.md` la cabecera
  ya dice v64. Citar tamaños de ENTRADA medidos con `ls`
  (lección v52/v61: `ENTRADA-v63.md` mide 45.041 B).


- **v62:** el `device_id` / `install_id` SE MANTIENE en `b95bed3a…`
  (3ª/4ª pasada) — **sin reinicio nuevo en v62**: la VM sigue en el
  arranque de las 05:51 UTC (`/etc/machine-id` con mtime 05:51:43,
  valor `c4cde962…` sin cambio); el `userdata-prev` de (a), estado
  dejado por v61b, ya contiene `b95bed3a…`, así que el cliente
  re-deriva el id en cada arranque desde la identidad de la máquina.
  G-13 sigue abierto (derivación exacta pendiente, avance en
  estabilidad).
- **v62:** la 2ª absoluta (a) SIGUE EN BANDA (+27,094 s, a 1,754 s
  del borde inferior — la (a) se aleja del borde superior tras
  acercarse a 0,674 s en v61a; v61a +29,326 s); la (b) sigue en
  banda (+26,426 s, a 1,086 s del borde inferior — v61b +25,800 s,
  a 0,460 s). Solo observación (decisión v24: el gap es el único
  criterio; gaps 18,747/18,556 s en rango). Silencio (a)
  [203,542, 204,542] s, (b) [204,015, 205,015] s — 38ª vez
  consecutiva, con más de 14 s de margen.
- **v62:** en el replay, 49 filas difieren solo en `sha_clon` vs v61
  (mismos 49 ids que en v61; **0 strict sha-only** — el `uptime_s`
  del clon coincidió en esta ejecución en ambos modos, como en
  v52/v56/v57/v61). 0 cambios de clase.
- **v62:** el texto heredado "(clon v60, …)" quedó CORREGIDO a
  "(clon v61, …)" en los 8 scripts de sesión al derivar sesion-v62
  (`sed s/clon v60/clon v61/g`; también "Clon v60 propio" → "Clon v61
  propio" en start-clon — ese segundo `sed` es aparte porque el
  primero es case-sensitive y no caza la `C` mayúscula). En v63, el clon
  real es v62: aplicar el `sed` adicional `s/clon v61/clon v62/g` al
  derivar los scripts.
- **v62:** K01 LM NUEVA GENERACIÓN 06:34:01 GMT MIA HIT (v61:
  15:18:50 GMT SEA HIT) con el mismo cuerpo sha `5d8dd15b` y **sin
  cabecera `Age`** esta ventana (v61 traía `Age: 59089` — el fichero
  de cabeceras pasa de 34 a 33 líneas); K02 nueva generación
  06:34:02 GMT SEA EXPIRED (v61: 06:11:57 GMT SEA HIT). K07
  normalizado con id → `client_<ID>` da sha `7838f44486fed793`
  — mismo sha normalizado que en v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60/v61.
  K03: sin cambio (23 líneas, `Cache-Control` con
  `s-maxage=31536000, immutable`, sin `Expires:`).
- **v62:** `probes-v62b.py` se invocó directamente con `python3`
  (lección v61 aplicada, sin el rc=2 de v61) — 13/13 sondas, diff
  normalizado 0 contra v61b. Sin efecto en los datos.


- **v61:** el `device_id` / `install_id` CAMBIA (`5ed50dbd…` →
  `b95bed3a…`, 1ª/2ª pasada) — **causa VERIFICADA, misma que en v55**:
  la VM reinició a las 05:51 UTC entre v60b y v61a y
  `/etc/machine-id` se regeneró en el arranque (mtime 05:51:43,
  nuevo valor `c4cde962…`); el `userdata-prev` de (a), estado dejado
  por v60b, aún contiene `5ed50dbd…`, así que el cliente re-deriva
  el id en cada arranque desde la identidad de la máquina. Los
  hashes simples del nuevo machine-id tampoco reproducen el valor.
  G-13 sigue abierto (causa verificada por 2ª vez, estabilidad
  reiniciada). **El mismo reinicio explica la incidencia de v60:**
  la primera invocación de la sonda del feed en v60 se interrumpió
  por el reinicio del servicio — era el reinicio de la VM.
- **v61:** la 2ª absoluta (a) SIGUE EN BANDA (+29,326 s, a 0,674 s
  del borde SUPERIOR — la (a) más cercana al borde superior de la
  serie; v60a +27,663 s, a 2,323 s del borde inferior); la (b)
  sigue en banda (+25,800 s, a 0,460 s del borde inferior — v60b
  +26,133 s, a 0,793 s). Solo observación (decisión v24: el gap es
  el único criterio; gaps 18,665/18,847 s en rango). Silencio (a)
  [201,934, 202,934] s, (b) [204,897, 205,897] s — 37ª vez
  consecutiva, con más de 12 s de margen.
- **v61:** en el replay, 49 filas difieren solo en `sha_clon` vs v60
  (mismos 49 ids que v60; **0 strict sha-only** — el `uptime_s` del
  clon coincidió en esta ejecución en ambos modos, como en
  v52/v56/v57; en v60 había 1 strict sha-only, H01). 0 cambios de
  clase.
- **v61:** el texto heredado "(clon v59, …)" quedó CORREGIDO a
  "(clon v60, …)" en los 8 scripts de sesión al derivar sesion-v61
  (`sed s/clon v59/clon v60/g`; también "Clon v59 propio" → "Clon v60
  propio" en start-clon — ese segundo `sed` es aparte porque el
  primero es case-sensitive y no caza la `C` mayúscula). En v62, el clon
  real es v61: aplicar el `sed` adicional `s/clon v60/clon v61/g` al
  derivar los scripts.
- **v61:** K01 LM RETROCEDE a 15:18:50 GMT SEA HIT (v60: 16:25:11
  GMT DEN HIT) con el mismo cuerpo sha `5d8dd15b`; K02 nueva
  generación 06:11:57 GMT SEA HIT (v60: 05:52:38 GMT MIA EXPIRED).
  K07 normalizado con id → `client_<ID>` da sha `7838f44486fed793`
  — mismo sha normalizado que en v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60.
  K03: el reordenamiento de v59/v60 se REVIERTE (`Cache-Control`
  recupera `s-maxage=31536000, immutable`, desaparece `Expires:`)
  con el cuerpo byte-idéntico — el fichero de cabeceras pasa de 24
  a 23 líneas.
- **v61:** `probes-v61b.py` es un script Python: la primera
  invocación con `bash` falló (rc=2, `import: command not found`);
  se re-ejecutó con `python3` — 13/13 sondas, diff normalizado 0
  contra v60b. Sin efecto en los datos.


- **v60:** el `device_id` / `install_id` SE MANTIENE en `5ed50dbd…`
  (11ª/12ª pasada) — el `userdata-prev` de (a), estado dejado por v59b,
  ya contiene `5ed50dbd…`, coherente con la re-derivación en cada
  arranque desde la identidad de la máquina (causa verificada en v55).
  La función exacta de derivación sigue NO VERIFICADA. G-13 sigue
  abierto (avance en estabilidad, no cierre).
- **v60:** la 2ª absoluta (a) SIGUE EN BANDA (+27,663 s, a 2,323 s
  del borde inferior — v59a +25,998 s, a 0,658 s; la (a) se aleja del
  borde tras acercarse en v59a); la (b) sigue en banda (+26,133 s,
  a 0,793 s del borde inferior — v59b +26,312 s, a 0,972 s).
  Solo observación (decisión v24: el gap es el único criterio; gaps
  18,635/18,905 s en rango). Silencio (a) [203,187, 204,187] s,
  (b) [205,237, 206,237] s — 36ª vez consecutiva, con más de 14 s
  de margen.
- **v60:** en el replay, 50 filas difieren solo en `sha_clon` vs v59
  (mismos 49 ids que v59, verificado por comparación de listas;
  **1 strict sha-only — H01, el `uptime_s` del clon no coincidió en
  esta ejecución; en v57 había 0 strict sha-only**).
  0 cambios de clase.
- **v60:** el texto heredado "(clon v58, …)" quedó CORREGIDO a
  "(clon v59, …)" en los 8 scripts de sesión al derivar sesion-v60
  (`sed s/clon v58/clon v59/g`; también "Clon v58 propio" → "Clon v59
  propio" en start-clon — ese segundo `sed` es aparte porque el
  primero es case-sensitive y no caza la `C` mayúscula). En v61, el clon
  real es v60: aplicar el `sed` adicional `s/clon v59/clon v60/g` al
  derivar los scripts.
- **v60:** K01 LM MISMA generación 16:25:11 GMT DEN HIT (igual que v59)
  con el mismo cuerpo sha `5d8dd15b`; K02 nueva generación
  05:52:38 GMT MIA EXPIRED (v59: 05:34:11 GMT SJC HIT). K07 normalizado
  con id → `client_<ID>` da sha `7838f44486fed793` — mismo sha
  normalizado que en v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59. K03:
  el reordenamiento de v59 PERSISTE (`Cache-Control` sin
  `s-maxage=31536000, immutable`, `Expires:` presente) con el cuerpo
  byte-idéntico — el fichero de cabeceras se mantiene en 24 líneas.
- **v60:** la primera invocación de la sonda del feed se interrumpió
  por un reinicio del servicio tras completar solo U01 + K01 (sin
  `resultados-v60.json`); la sonda es idempotente y se re-ejecutó
  completa al momento (11/11, mismos valores en U01/K01). Sin efecto
  en los datos.

- **v59:** el `device_id` / `install_id` SE MANTIENE en `5ed50dbd…`
  (9ª/10ª pasada) — el `userdata-prev` de (a), estado dejado por v58b,
  ya contiene `5ed50dbd…`, coherente con la re-derivación en cada
  arranque desde la identidad de la máquina (causa verificada en v55).
  La función exacta de derivación sigue NO VERIFICADA. G-13 sigue
  abierto (avance en estabilidad, no cierre).
- **v59:** la 2ª absoluta (a) SIGUE EN BANDA (+25,998 s, a 0,658 s
  del borde inferior — v58a +26,424 s, a 1,084 s); la (b) sigue en banda
  (+26,312 s, a 0,972 s del borde inferior — v58b +25,646 s, a 0,306 s).
  Solo observación (decisión v24: el gap es el único criterio; gaps
  18,578/18,782 s en rango). Silencio (a) [204,527, 205,527] s,
  (b) [204,385, 205,385] s — 35ª vez consecutiva, con más de 14 s
  de margen.
- **v59:** en el replay, 50 filas difieren solo en `sha_clon` vs v58
  (mismos 49 ids que v58; **1 strict sha-only — H01, el `uptime_s` del
  clon no coincidió en esta ejecución; en v57 había 0 strict sha-only**).
  0 cambios de clase.
- **v59:** el texto heredado "(clon v57, …)" quedó CORREGIDO a
  "(clon v58, …)" en los 8 scripts de sesión al derivar sesion-v59
  (`sed s/clon v57/clon v58/g`; también "Clon v57 propio" → "Clon v58
  propio" en start-clon — ese segundo `sed` es aparte porque el
  primero es case-sensitive y no caza la `C` mayúscula). En v60, el clon
  real es v59: aplicar el `sed` adicional `s/clon v58/clon v59/g` al
  derivar los scripts.
- **v59:** K01 LM MISMA generación 16:25:11 GMT DEN HIT (igual que v58)
  con el mismo cuerpo sha `5d8dd15b`; K02 nueva generación
  05:34:11 GMT SJC HIT (v58: 05:15:05 GMT DFW EXPIRED). K07 normalizado
  con id → `client_<ID>` da sha `7838f44486fed793` — mismo sha
  normalizado que en v49/v50/v51/v52/v53/v54/v55/v56/v57/v58. K03: el
  reordenamiento de v58 se revierte (`Cache-Control` pierde
  `s-maxage=31536000, immutable`, reaparece `Expires:`) con el cuerpo
  byte-idéntico — el fichero de cabeceras pasa de 23 a 24 líneas.


- **v58:** el `device_id` / `install_id` SE MANTIENE en `5ed50dbd…`
  (7ª/8ª pasada) — el `userdata-prev` de (a), estado dejado por v57b,
  ya contiene `5ed50dbd…`, coherente con la re-derivación en cada
  arranque desde la identidad de la máquina (causa verificada en v55).
  La función exacta de derivación sigue NO VERIFICADA. G-13 sigue
  abierto (avance en estabilidad, no cierre).
- **v58:** la 2ª absoluta (a) SIGUE EN BANDA (+26,424 s, a 1,084 s
  del borde inferior — v57a +25,417 s, el valor (a) más ajustado de la
  serie); la (b) sigue en banda (+25,646 s, a 0,306 s del borde).
  Solo observación (decisión v24: el gap es el único criterio; gaps
  18,544/18,983 s en rango). Silencio (a) [203,748, 204,748] s,
  (b) [204,613, 205,613] s — 34ª vez consecutiva, con más de 14 s
  de margen.
- **v58:** en el replay, 50 filas difieren solo en `sha_clon` vs v57
  (mismos 49 ids que v57; **1 strict sha-only — H01, el `uptime_s` del
  clon no coincidió en esta ejecución; en v57 había 0 strict sha-only**).
  0 cambios de clase.
- **v58:** el texto heredado "(clon v56, …)" quedó CORREGIDO a
  "(clon v57, …)" en los 8 scripts de sesión al derivar sesion-v58
  (`sed s/clon v56/clon v57/g`; también "Clon v56 propio" → "Clon v57
  propio" en start-clon — ese segundo `sed` es aparte porque el
  primero es case-sensitive y no caza la `C` mayúscula). En v59, el clon
  real es v58: aplicar el `sed` adicional `s/clon v57/clon v58/g` al
  derivar los scripts.
- **v58:** K01 LM nueva generación 16:25:11 GMT DEN HIT (v57: 11:48:28
  GMT EWR HIT) con el mismo cuerpo sha `5d8dd15b`; K02 nueva generación
  05:15:05 GMT DFW EXPIRED (v57: 04:57:23 GMT SEA HIT). K07 normalizado
  con id → `client_<ID>` da sha `7838f44486fed793` — mismo sha
  normalizado que en v49/v50/v51/v52/v53/v54/v55/v56/v57. K03: el
  reordenamiento de v57 se revierte (`Cache-Control` recupera
  `s-maxage=31536000, immutable`, desaparece `Expires:`) con el cuerpo
  byte-idéntico — el fichero de cabeceras pasa de 24 a 23 líneas.

- **v57:** el `device_id` / `install_id` SE MANTIENE en `5ed50dbd…`
  (5ª/6ª pasada) — el `userdata-prev` de (a), estado dejado por v56b,
  ya contiene `5ed50dbd…`, coherente con la re-derivación en cada
  arranque desde la identidad de la máquina (causa verificada en v55).
  La función exacta de derivación sigue NO VERIFICADA. G-13 sigue
  abierto (avance en estabilidad, no cierre).
- **v57:** la 2ª absoluta (a) SIGUE EN BANDA (+25,417 s, a 0,077 s
  del borde inferior — **el valor (a) más ajustado de la serie**);
  la (b) sigue en banda (+25,896 s, a 0,556 s del borde). Solo
  observación (decisión v24: el gap es el único criterio; gaps
  18,817/18,916 s en rango). Silencio (a) [205,477, 206,477] s,
  (b) [205,051, 206,051] s — 33ª vez consecutiva, con más de 16 s
  de margen.
- **v57:** en el replay, 49 filas difieren solo en `sha_clon` vs v56
  (mismos 49 ids que v56; **0 strict sha-only** — el `uptime_s` del
  clon coincidió en esta ejecución en ambos modos, como en v52/v56;
  en v55 había 1 strict sha-only, H01). 0 cambios de clase.
- **v57:** el texto heredado "(clon v55, …)" quedó CORREGIDO a
  "(clon v56, …)" en los 8 scripts de sesión al derivar sesion-v57
  (`sed s/clon v55/clon v56/g`; también "Clon v55 propio" → "Clon v56
  propio" en start-clon — ese segundo `sed` es aparte porque el
  primero es case-sensitive y no caza la `C` mayúscula). En v58, el clon
  real es v57: aplicar el `sed` adicional `s/clon v56/clon v57/g` al
  derivar los scripts.
- **v57:** K01 LM retrocede a 11:48:28 GMT EWR HIT (v56: 13:47:07
  GMT SJC HIT) con el mismo cuerpo sha `5d8dd15b`; K02 nueva generación
  04:57:23 GMT SEA HIT (v56: 04:32:30 GMT DEN HIT). K07 normalizado
  con id → `client_<ID>` da sha `7838f44486fed793` — mismo sha
  normalizado que en v49/v50/v51/v52/v53/v54/v55/v56. K03: solo un
  reordenamiento de cabeceras de Cloudflare (`Cache-Control` pierde
  `s-maxage=31536000, immutable`, aparece `Expires:`) con el cuerpo
  byte-idéntico — el fichero de cabeceras pasa de 23 a 24 líneas.

- **v56:** el `device_id` / `install_id` SE MANTIENE en `5ed50dbd…`
  (3ª/4ª pasada) — el `userdata-prev` de (a), estado dejado por v55b,
  ya contiene `5ed50dbd…`, coherente con la re-derivación en cada
  arranque desde la identidad de la máquina (causa verificada en v55).
  La función exacta de derivación sigue NO VERIFICADA. G-13 sigue
  abierto (avance en estabilidad, no cierre).
- **v56:** la 2ª absoluta (a) VUELVE A LA BANDA (+26,865 s, a 1,525 s
  del borde inferior) tras salir por encima en v55 (+32,644 s); la (b)
  sigue en banda (+26,266 s, a 0,926 s del borde). Solo observación
  (decisión v24: el gap es el único criterio; gaps 19,025/18,967 s
  en rango). Silencio (a) [203,766, 204,766] s, (b) [204,583, 205,583] s
  — 32ª vez consecutiva, con más de 14 s de margen.
- **v56:** en el replay, 49 filas difieren solo en `sha_clon` vs v55
  (mismos 49 ids que v55; **0 strict sha-only** — el `uptime_s` del
  clon coincidió en esta ejecución en ambos modos, como en v52; en v55
  había 1 strict sha-only, H01). 0 cambios de clase.
- **v56:** el texto heredado "(clon v54, …)" quedó CORREGIDO a
  "(clon v55, …)" en los 8 scripts de sesión al derivar sesion-v56
  (`sed s/clon v54/clon v55/g`; también "Clon v54 propio" → "Clon v55
  propio" en start-clon — ese segundo `sed` es aparte porque el
  primero es case-sensitive y no caza la `C` mayúscula). En v57, el clon
  real es v56: aplicar el `sed` adicional `s/clon v55/clon v56/g` al
  derivar los scripts.
- **v56:** K01 LM nueva generación 13:47:07 GMT SJC HIT (v55: 14:31:04
  GMT ORD HIT) con el mismo cuerpo sha `5d8dd15b`; K02 nueva generación
  04:32:30 GMT DEN HIT (v55: 04:14:09 GMT SJC EXPIRED). K07 normalizado
  con id → `client_<ID>` da sha `7838f44486fed793` — mismo sha
  normalizado que en v49/v50/v51/v52/v53/v54/v55.

- **v55:** el `device_id` / `install_id` CAMBIA (`987207e7…` → `5ed50dbd…`,
  1ª/2ª pasada) — **causa VERIFICADA**: la VM reinició a las 04:10:11 UTC
  entre v54b y v55a y `/etc/machine-id` se regeneró en el arranque; el
  `userdata-prev` de (a) aún contiene `987207e7…`, así que el cliente
  re-deriva el id en cada arranque desde la identidad de la máquina. La
  función exacta de derivación sigue NO VERIFICADA (sha256/md5/sha1 del
  machine-id en texto o bytes crudos y uuid5 con los 4 namespaces estándar
  NO reproducen el valor; `main.js` no contiene la generación). G-13:
  causa identificada; derivación exacta pendiente. NO es una regresión.
- **v55:** gap (a) 17,598 s — a solo 0,059 s del mínimo histórico 17,539 s
  (v24a), el más ajustado desde v24a; sigue > 17,5 s, sin re-apertura de
  v19. La 2ª absoluta (a) +32,644 s sale POR ENCIMA de la banda
  25,34–30,00 s por 1ª vez (el 1er manifiesto llegó tarde, +15,046 s,
  primer arranque tras el reinicio de la VM) — solo observación
  (decisión v24: el gap es el único criterio). La 2ª absoluta (b)
  +25,360 s sigue EN BANDA, a 0,020 s del borde inferior — el valor más
  ajustado de la serie. Silencio (a) [196,649, 197,649] s — la (a) más
  ajustada de la serie reciente, sigue ≥189 s con > 7 s de margen.
- **v55:** en el replay, 50 filas difieren solo en `sha_clon` vs v54
  (mismos 49 ids que v54; 1 strict sha-only — H01, el `uptime_s` del clon
  no coincidió en esta ejecución; en v54 tampoco coincidió). 0 cambios
  de clase.
- **v55:** el texto heredado "(clon v53, …)" quedó CORREGIDO a
  "(clon v54, …)" en los 8 scripts de sesión al derivar sesion-v55
  (`sed s/clon v53/clon v54/g`; también "Clon v53 propio" → "Clon v54
  propio" en start-clon — ese segundo `sed` es aparte porque el
  primero es case-sensitive y no caza la `C` mayúscula). En v56, el clon
  real es v55: aplicar el `sed` adicional `s/clon v54/clon v55/g` al
  derivar los scripts.
- **v55:** K01 LM vuelve a 14:31:04 GMT ORD HIT (v54: 16:25:11 GMT DEN
  HIT) con el mismo cuerpo sha `5d8dd15b`; K02 nueva generación
  04:14:09 GMT SJC EXPIRED (v54: 04:02:28 GMT ATL HIT). K07 normalizado
  con id → `client_<ID>` da sha `7838f44486fed793` — mismo sha
  normalizado que en v49/v50/v51/v52/v53/v54.

- **v54:** la 2ª absoluta (b) sigue EN BANDA (+25,908 s, a
  0,568 s del borde inferior; v53b +25,740 s, a 0,400 s) — solo
  observación (decisión v24: el gap es el único criterio; gap (b)
  18,734 s en rango). No es una regresión. El gap (a) 19,105 s es
  el mayor de la serie reciente (v50–v54) sin amenazar el mínimo
  histórico 17,539 s (v24a).
- **v54:** en el replay, 50 filas difieren solo en `sha_clon` vs v53
  (mismos 49 ids que v53; 1 strict sha-only — H01, el `uptime_s`
  del clon no coincidió en esta ejecución). 0 cambios de clase.
- **v54:** el texto heredado "(clon v52, …)" quedó CORREGIDO a
  "(clon v53, …)" en los 8 scripts de sesión al derivar sesion-v54
  (`sed s/clon v52/clon v53/g`; también "Clon v52 propio" → "Clon v53
  propio" en start-clon — ese segundo `sed` es aparte porque el
  primero es case-sensitive y no caza la `C` mayúscula). En v55, el clon
  real es v54: aplicar el `sed` adicional `s/clon v53/clon v54/g` al
  derivar los scripts.
- **v54:** K01 LM nueva generación 16:25:11 GMT DEN HIT (v53: 14:31:04
  GMT ORD HIT) con el mismo cuerpo sha `5d8dd15b`; K02 nueva generación
  04:02:28 GMT ATL HIT (v53: 03:42:14 GMT DEN HIT). K07 normalizado con
  id → `client_<ID>` da sha `7838f44486fed793` — mismo sha normalizado
  que en v49/v50/v51/v52/v53.

- **v53:** la 2ª absoluta (b) VUELVE A LA BANDA (+25,740 s, a
  0,400 s del borde inferior) tras caer por debajo en v52 (+24,903 s,
  a 0,437 s) — solo observación (decisión v24: el gap es el único
  criterio; gap (b) 18,830 s en rango). No es una regresión.
- **v53:** en el replay, 1 fila strict difiere en `sha_clon` vs v52
  (H01) porque el `uptime_s` del clon no coincidió en esta ejecución
  (en v52 coincidió por casualidad). 50 filas difieren solo en
  `sha_clon` (mismos 49 ids que v52). 0 cambios de clase.
- **v53:** el texto heredado "(clon v51, …)" quedó CORREGIDO a
  "(clon v52, …)" en los 8 scripts de sesión al derivar sesion-v53
  (`sed s/clon v51/clon v52/g`; también "Clon v51 propio" → "Clon v52
  propio" en start-clon — ese segundo `sed` es aparte porque el
  primero es case-sensitive y no caza la `C` mayúscula). En v54, el clon
  real es v53: aplicar el `sed` adicional `s/clon v52/clon v53/g` al
  derivar los scripts.
- **v53:** K02 nueva generación 03:42:14 GMT DEN HIT (v52: 03:25:37
  GMT EWR HIT). K07 normalizado con id → `client_<ID>` da sha
  `7838f44486fed793` — mismo sha normalizado que en v49/v50/v51/v52.

- **v52:** la 2ª absoluta (b) cae POR DEBAJO de la banda (+24,903 s, a
  0,437 s del borde inferior) — 2ª vez en la serie tras v39b (+25,184 s).
  Solo observación (decisión v24: el gap es el único criterio; gap (b)
  18,795 s en rango). No es una regresión.
- **v52:** en el replay, 0 filas strict difieren en `sha_clon` vs v51
  (en v51 la única strict era H01 por `uptime_s`); el sha strict de H01
  es idéntico en v51/v52 — el uptime del clon coincidió en ambas
  ejecuciones. 49 filas difieren solo en `sha_clon` (mismos 49 ids que
  v51). 0 cambios de clase.
- **v52:** el texto heredado "(clon v50, …)" quedó CORREGIDO a
  "(clon v51, …)" en los 8 scripts de sesión al derivar sesion-v52
  (`sed s/clon v50/clon v51/g`; también "Clon v50 propio" → "Clon v51
  propio" en start-clon). En v53, el clon real es v52: aplicar el
  `sed` adicional `s/clon v51/clon v52/g` al derivar los scripts.
- **v52:** el clon 18097 para la comparación del feed se arrancó en
  primer plano de `muse.exec` con redirección directa a fichero
  (`> logs-compara-v52.log 2>&1`, PID 66228 del proceso `python3`,
  parado después por PID exacto; puerto libre). El exec en segundo
  plano termina con exit 143 SIGTERM al pararlo — es el kill
  esperado, no un fallo. **Nunca `| tee | head` en el pipe del clon:
  redirigir a fichero.**
- **v52:** el log del clon (a) tiene 19 líneas (igual que v51a) por
  UNA sonda manual `GET /health` previa contra el clon
  (03:16:05.046); la (b) tiene 28, igual que v51b, por la sonda manual
  previa (03:20:33.746) más las 6 sondas AutoBlur post-sesión. Las
  líneas extra son esas sondas, no tráfico del cliente.
- **v52:** K01 LM se mantiene en 14:31:04 GMT ORD HIT (igual que v51);
  K02 nueva generación 03:25:37 GMT EWR HIT (v51: 03:06:43 GMT ORD
  EXPIRED). K07 normalizado con id → `client_<ID>` da sha
  `7838f44486fed793` — mismo sha normalizado que en v49/v50/v51.

- **v51:** el texto heredado "(clon v49, …)" quedó CORREGIDO a
  "(clon v50, …)" en los 8 scripts de sesión al derivar sesion-v51
  (`sed s/clon v49/clon v50/g`; también "Clon v49 propio" → "Clon v50
  propio" en start-clon). En v52, el clon real es v51: aplicar el
  `sed` adicional `s/clon v50/clon v51/g` al derivar los scripts.
- **v51:** el multiset de `electron.log` SIN ordenar muestra
  reordenación de líneas (orden asíncrono de Chromium entre
  ejecuciones); la comparación canónica es la ordenada
  (`normaliza-electron.py` + `LC_ALL=C sort`): 0 diff (a) vs (b)
  y vs v50 salvo rutas. No es una regresión.
- **v51:** el clon 18097 para la comparación del feed se arrancó en
  primer plano de `muse.exec` con redirección directa a fichero
  (`> logs-compara-v51.log 2>&1`, PID 62562 del proceso `python3`,
  parado después por PID exacto; puerto libre). El exec en segundo
  plano termina con exit 143 SIGTERM al pararlo — es el kill
  esperado, no un fallo. **Nunca `| tee | head` en el pipe del clon:
  redirigir a fichero.**
- **v51:** la 2ª absoluta (b) vuelve a acercarse al borde inferior de
  la banda (+26,037 s, a 0,697 s — mismo valor que v46b) tras
  alejarse en v50 (+27,543 s, a 2,203 s). Solo observación.
- **v51:** el log del clon (a) tiene 19 líneas (igual que v50a) por
  UNA sonda manual `GET /health` previa contra el clon
  (02:58:00.136); la (b) tiene 28, igual que v50b, por la sonda
  manual previa (03:02:20.174) más las 6 sondas AutoBlur
  post-sesión. Las líneas extra son esas sondas, no tráfico del
  cliente.
- **v51:** K07 normalizado con id → `client_<ID>` da sha
  `7838f44486fed793` — mismo sha normalizado que en v49/v50
  (la variante con `client_X` da otro sha; usar siempre
  `client_<ID>` para comparar con la serie).
- **v50:** el texto heredado "(clon v48, …)" quedó CORREGIDO a
  "(clon v49, …)" en los 8 scripts de sesión al derivar sesion-v50
  (`sed s/clon v48/clon v49/g`; también "Clon v48 propio" → "Clon v49
  propio" en start-clon). En v51, el clon real es v50: aplicar el
  `sed` adicional `s/clon v49/clon v50/g` al derivar los scripts.
- **v50:** el log del clon (a) tiene 19 líneas (v49a: 20) porque en v50
  solo se hizo UNA sonda manual `GET /health` previa contra el clon
  (02:39:07.421); la (b) tiene 28, igual que v49b, por la sonda manual
  previa (02:43:24.756). Las líneas extra son esas sondas, no tráfico
  del cliente. Si se quiere el conteo exacto de v49, hacer una segunda
  sonda previa en la (a).
- **v50:** el clon 18097 para la comparación del feed se arrancó en
  primer plano de `muse.exec` con redirección directa a fichero
  (`> logs-compara-v50.log 2>&1`, PID 58894 del proceso `python3`,
  parado después por PID exacto; puerto libre). **Nunca `| tee | head`
  en el pipe del clon: redirigir a fichero.**
- **v49:** el texto heredado "(clon v47, …)" quedó CORREGIDO a
  "(clon v48, …)" en los 8 scripts de sesión al derivar sesion-v49
  (`sed s/clon v47/clon v48/g`; también "Clon v47 propio" → "Clon v48
  propio" en start-clon). En v50, el clon real es v49: aplicar el
  `sed` adicional `s/clon v48/clon v49/g` al derivar los scripts.
- **v49:** el log del clon (a) tiene 20 líneas (v48a: 19) por una
  segunda sonda manual `GET /health` previa contra el clon
  (02:19:45.624, comprobación del uptime — el uptime del clon es por
  diseño `100000 + elapsed`, siempre 6 dígitos); la (b) tiene 28,
  igual que v48b, por la sonda manual previa (02:24:24.220). Las
  líneas extra son esas sondas, no tráfico del cliente. Si se quiere
  el conteo exacto de v48, hacer una sola sonda previa.
- **v49:** el clon 18097 para la comparación del feed se arrancó
  primero con `| tee log | head -3` (patrón prohibido, lección v29)
  — sobrevivió, pero se paró por PID exacto (55270) y se rearrancó
  limpio con redirección directa a fichero (PID 55324). **Nunca
  `| tee | head` en el pipe del clon: redirigir a fichero.**
- **v48:** el texto heredado "(clon v45, …)" quedó CORREGIDO a
  "(clon v47, …)" en los 6 scripts de sesión al derivar sesion-v48
  (`sed s/clon v45/clon v47/g`; también "Clon v42 propio" → "Clon v47
  propio" en start-clon). En v49, el clon real es v48: aplicar el
  `sed` adicional `s/clon v47/clon v48/g` al derivar los scripts.
- **v48:** el clon 18097 para la comparación del feed se arrancó en
  primer plano de `muse.exec` (sin `&`, lección v47 aplicada); el
  proceso `python3` quedó vivo (PID 51659, verificado con `ss -ltnp`)
  y se paró después por PID exacto. Sin efecto en los datos.
- **v48:** el log del clon (b) tiene 28 líneas (v47b: 27) por la sonda
  manual `GET /health` previa contra el clon (02:06:32.904); la (a)
  tiene 19, igual que v47a, por la misma sonda (02:01:20.547). La
  línea extra es esa sonda, no tráfico del cliente.
- **v47:** la cabecera de `run-sesion-v47.sh` / `run-sesion-v47b.sh` y de
  `probes-autoblur-v47b.py` sigue diciendo "(clon v45, …)" — texto heredado
  de v46 que el `sed v46→v47` no tocó (en v46 la sesión corría contra el
  clon v45); el clon real de v47 era v46 (md5 `c94afd12…` verificado). En
  v48, corregir el texto al derivar los scripts (o aceptar el `sed`
  adicional `s/clon v46/clon v47/g` sobre los scripts de sesión).
- **v47:** el clon 18097 para la comparación del feed se arrancó con `&`
  en segundo plano de `muse.exec` — el exec devolvió
  `output_drain_timeout` (salida abierta, sin fallo del clon); el proceso
  `python3` quedó vivo (PID 47997, verificado con `ss -ltnp`) y se paró
  por PID exacto. Sin efecto en los datos.
- **v47:** el `sed` de sesión en DOS pasadas (`V46→V47` y `v46→v47`) dejó
  la `V` mayúscula de `V46-passthrough` bien desde el montaje — sin
  renombre manual (lección v46 aplicada).
- **v46:** el `sed v45→v46` no tocó la `V` mayúscula de `V45-passthrough`
  en los scripts de sesión — el directorio de logs de la (a) se renombró a
  `V46-passthrough` antes del análisis y los scripts se corrigieron con
  `sed -i 's/V45/V46/g'` antes de la (b). En v47, revisar la `V` mayúscula
  al renombrar (o usar dos `sed`, uno para `V45→V46` y otro para `v45→v46`).
- **v46:** en v46 sí se repitió la sonda manual `GET /health` previa contra
  el clon — el log del clon (a) tiene 1 línea más que v45a (19 vs 18).
  La línea extra es esa sonda, no tráfico del cliente. Sin efecto en el
  veredicto.
- **v46 (sesión):** `eventos_telemetria` 0 en ambas DB es el comportamiento
  correcto del clon v45 (G-12: envelopes sin DSN → 401 Sentry exacto, sin
  almacenar), no una regresión (v44 tenía 1 porque corrió contra v43…
  en v45/v46 el clon ya es v44/v45).
- **v45:** en v45 no se repitió la sonda manual `GET /health` previa contra
  el clon — el log del clon tiene 1 línea menos por pasada que v44 (18/27
  vs 19/28). La línea extra de v44 era esa sonda, no tráfico del cliente.
  Sin efecto en el veredicto; si se quiere el conteo exacto de v44, repetir
  la sonda (no necesario).
- **v45:** `analiza-sesion.py` ya fija `datetime(2026, 12, 7, …)` desde v44
  — sin incidencia de fecha en v45 (los silencios salieron correctos al
  primer análisis). Lección permanente: **actualizar la fecha hardcodeada
  del analizador en cada versión (o derivarla de `fin.txt`); verificar
  siempre el silencio a mano (fin.txt − último POST).**
- **v44:** `analiza-sesion.py` fija la fecha de los timestamps del log del
  clon en `datetime(2026, 12, 6, …)` (líneas 40 y 59) — la sesión v44 corre
  el 2026-12-07, así que el primer análisis dio silencio [86604, 86605] s
  (un día de más). Corregida la fecha a 2026-12-07 y re-analizadas ambas
  pasadas. Lección: **actualizar la fecha hardcodeada del analizador en
  cada versión (o derivarla de `fin.txt`); verificar siempre el silencio
  a mano (fin.txt − último POST).**
- **v43:** el parche falló tres veces antes de aplicar limpio: (1) ancla del
  bloque MP3-crudo de test_71 — la línea del bytes literal lleva `\n` y el
  ancla usaba el nombre ya renombrado (el renombre global se aplica antes
  en la lista); (2) ancla del bloque de documentación de test_71 — el
  comentario no existe en el fichero; (3) `real_body()` en replay.py —
  `rec.get("endpoint")` no existe (el registro usa `"id"`) y `sha` se
  referenciaba antes de asignarse (el primer replay post-parche dio 271/7/18
  en vez de 273/5/18). Lecciones: verificar cada ancla con `count()` en
  Python contra el texto ORIGINAL antes de fijarla; el orden de las
  sustituciones importa (un ancla que depende de un renombre debe aplicarse
  ANTES que él); no referenciar variables antes de asignarlas.
- **v43 (tests):** el primer run post-parche dio 122/124 — test_72 sin
  importar `clon_server` (NameError) y test_14 con T01/T02 en 401 (cuerpo
  `{}` sin DSN). Corregir en el parche, no a mano: import local en test_72
  y `{"dsn": "test"}` para T01/T02 en el barrido.
- **v43 (sesión):** crear `logs/` en el montaje ANTES de arrancar el clon
  (el `tee` de la pasada (a) falló porque `logs/` no existía; el log se
  reconstruyó desde la salida de la sesión).
- **v42:** el parche falló en P1e porque el ancla del detalle 502 termina en
  `"})`, no en `")` — restaurado desde backups `.v41` y reaplicado limpio.
  Verificar el final exacto del ancla antes de fijar `count=`.
- **v41:** `grep -c` cuenta LÍNEAS, no ocurrencias. Antes de fijar un ancla,
  verificar con `count()` en Python o con `grep -o`.
- **v40:** `k07-efimero-vNN.md` vive en la RAÍZ de `dexter-clon/`, no en
  `feed-clerk-vNN/` (el empaquetador lo espera en raíz). El ancla de cola del
  párrafo de integración del INDICE comparte texto con la nota de `informe-vNN.md` — distinguirla por el cierre `",` (INDICE) frente a `"),`
  (nota FILES).
- **v41 (verificación Clerk):** `urllib` agota el timeout (20 s) contra el
  proxy al llamar a `api.clerk.com` — usar `curl -K -` con la clave solo por
  stdin del config, nunca en disco, argv ni salida.
- **v39:** `span_replace` conserva el ancla de inicio — el bloque nuevo NO
  debe re-incluirla.
- Generador de parche: al sustituir texto viejo extraído por `span`, el texto
  nuevo debe terminar exactamente igual que el viejo (con o sin `\n` final);
  el ancla de fin debe ser un comentario único posterior, no una línea
  `assertEqual` repetida. Verificar conteos de literales con `grep -c` antes
  de fijar `count=`. Al añadir un id a un set `ESPECIAL_*`, verificar que
  también esté en `ESPECIAL`. Al hacer `replace` sobre un gate-comment
  acumulado, el argumento viejo es la línea NUEVA del parche anterior. Nunca
  emitir rutas Windows con barras invertidas en un script generado.
- **/tmp es un tmpfs de 512 MB: NUNCA extraer ni verificar ahí.** Todo bajo
  `~/workspace/dexter-clon/`. Verificar ZIPs con `zipfile` en memoria.
- Todo en PRIMER PLANO de `muse.exec` (nunca `setsid nohup … &`); servidores
  locales con PID guardado, SE PARAN al final, puertos libres confirmados.
  **Parar procesos por PID exacto, nunca `pkill -f`.** Nunca
  `| tee log | head -5` en el pipe del clon (lo rompe, rc=52 — v29); long waits
  con `exec` + `sleep`, no `process.poll` largo.
- `informe-vNN.md` debe estar COMPLETO (sin placeholders) ANTES de empaquetar
  (lección v37). `ENTRADA-vN+1.md` debe quedar DENTRO del ZIP (lección v40).
- LEGIONS + heartbeat pausados desde 2026-12-06 00:22 CET por orden de javier
  (100% Dexter); no es cancelación, reactivar solo cuando él lo diga.
- Railway EN VIVO desde 2026-12-07 01:22 CET (kortex-backend, release
  `fc04fdd`); cada push a main redespliega. Faltan solo OPENAI_API_KEY y
  XAI_API_KEY. Nada se entrega a javier directamente.
