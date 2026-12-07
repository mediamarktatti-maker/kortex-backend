# ENTRADA-v43.md — Siguiente bloque recomendado para la v43

## § GAPS A CERO (bloque fijo, requisito permanente de javier, 2026-12-07 00:56 CET)

**BACKEND 100% IDÉNTICO. El listón es cero gaps, no "casi".** Línea base medida en v42
(2026-12-07 00:03 UTC) sobre el estado v41. Router **308/308** (locales 285,
sin_local 23, `501_sin_clave` 4, `sin_implementar` 5); inferidos 143 / observados
165; **118 respuestas reconstruidas con implementación local** (109 `persistido` +
9 `real_local` inferidos, grupo no itemizado, cerrables solo con tráfico
autenticado). Replay strict **270/8/18**, dev **112/166/18** (idéntico a v41).

**25 gaps itemizados G-01–G-25:**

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
- G-10 B91 y G-11 B91a: replay strict, real 401 **0 B** vs clon 401 **37 B**
  `{"ok":false,"error":"INVALID_TICKET"}`. **Cerrables sin cuenta, CANDIDATOS v43**
  (los tests fijan los 37 B; habría que actualizar sus asserts).
- G-12 T01 Sentry: real 401 **99 B**
  `{"detail":"bad envelope authentication header","causes":["missing field \`dsn\` at line 1 column 2"]}`,
  sha `e4ac73bd…`; clon 401 38 B. **Cerrable sin cuenta, CANDIDATO v43.**
- G-13: `device_id`/`install_id` `987207e7…` — origen/causa NO VERIFICADOS
  (estable 7ª/8ª pasada en v42).
- G-14 B73; G-15 B48; G-16 B146; G-17 B57; G-18 B104; G-19 B196 (Pro de pago
  inferido, todo lo observado es TRIAL); G-20 B47/B48.
- G-21 U01 `/prod/latest-linux.yml`: clon 404 93 B vs R2 404 27.150 B.
  **Cerrable sin cuenta, CANDIDATO v43** (servir el cuerpo R2).
- G-22 R03b: contrato R03 dice `audioEncoding: LINEAR16` (WAV) y cliente que
  parsea cabecera WAV, pero el vivo sirvió MP3 en las 3 llamadas (nuevo en v42).
- G-23 JWT en modo dev (161 filas dev-status, divergencia deliberada
  documentada; `STRICT_AUTH` existe 24/24; **pendiente de decisión**).
- G-24 B264 WS `ws://127.0.0.1:4455` (`no_http`, sin evidencia).
- G-25 deriva U01 (documentación).

Replay strict, 8 divergencias: 3 gaps reales (B91, B91a, T01) + 5
confirmadas/correctas (H01 referencia desactualizada `8effdc3` — el vivo es
`fc04fdd`; H05/H06 otro host hoy dado de baja; T04 endpoint Cloudflare
`/cdn-cgi/trace`, fuera del backend; U01a referencia desactualizada — el vivo
actual `dcee3111…` == clon). 18 NO_COMPARABLE: 13 filas de hosts externos
(H03, W07a–d, W02, W03a–b, W04a–b, W05, W06, C03) + 5 sin dato real (B264 ×2,
H04, R03, T03). Dev 166 = 161 status (G-23) + 5 ya contadas.

Endpoints observados sin implementar (backend): **0**. Fuera del backend
(listados, no cuentan): `externo_501` 14 (R03, C01–C04, C06, C07, U05, W02–W07;
12 inferidos + W02/W03 observados, hosts de terceros), R01/R02 WSS realtime,
C05 IPC.

**Delta en v42: cerrado 1** (R03: auth Inworld + formato del stream verificados
en vivo); **nuevo 1** (G-22, surgido al verificar R03); resto heredado de v41,
ahora itemizado por primera vez. La lista debe encoger versión a versión; lo
bloqueado por falta de cuenta/claves queda en la lista como bloqueado con su
evidencia (no se borra ni se da por cerrado). No se da por terminado hasta 100%
verificado en todo lo verificable sin su cuenta.

## v43, en orden de impacto

1. **Cerrar gaps cerrables sin cuenta (prioridad máxima):** G-10/G-11 (B91/B91a
   401 con cuerpo vacío + actualizar asserts de test), G-12 (T01 cuerpo Sentry
   401 exacto, 99 B, sha `e4ac73bd…`), G-21 (servir el cuerpo R2 27.150 B en
   `/prod/latest-linux.yml`).
2. **Claves cuando lleguen:** rotación Clerk como archivo (guardar como
   `.env.clerk` modo 600, re-verificar `GET /v1/instance` solo con lectura;
   sigue pendiente rotar la secret key por haber pasado por el chat);
   OpenAI/xAI → STT/realtime reales; canje real B271/B272 con client secrets +
   redirect URIs propias registradas + `code` real. Si nada llega antes de
   empaquetar, no bloquear: documentar y dejar para v44.
3. **Sesión cliente 3.5.4 contra el clon v42 (DUR=195):** vigilar gap mínimo
   (17,539 s de v24a; v42: 18,282/18,219 s) y **device_id: ¿se mantiene
   `987207e7…` 9ª/10ª pasada?** Vigilar si la 2ª absoluta (b) se mantiene en la
   banda 25,34–30,00 s (v42: +27,020 s). Silencio ≥189 s: 19ª vez consecutiva
   si se establece en ambas pasadas.
4. **Feed R2 + Clerk, 27ª ventana:** ¿sigue 3.5.4? ¿Hay 3.5.5? JWKS 28ª ventana
   sin rotación; K01/K02 LM + PoP; K07 normalizar id efímero + timestamps;
   **vigilar si `X-Clerk-Cell` vuelve** (ausente 5ª ventana consecutiva en
   v42). Comparación clon 16/16.
5. **`/health` en vivo:** release (¿sigue `fc04fdd`?) + uptime + tamaño, antes
   de parchear nada.
6. **G-22 R03b:** más llamadas TTS / otra voz para confirmar MP3 vs WAV
   (¿depende de la voz o del modelo?).
7. **Decisión pendiente G-23** (JWT en modo dev) y Frontend API de Kortex:
   ¿el clon sirve la Frontend API de Kortex o sigue sirviendo el Clerk
   capturado de Dexter? Sin decisión de javier, no cambiar el comportamiento.
8. **Leftovers del directo (sin evidencia nueva, documentar):** B73 contenido
   real no reproducible; B48 `expected_revision` distinto (¿409?); B146
   ambigüedad id-vs-auth; B57 umbrales; B104 no acumula el thread; B196 cuerpo
   de Pro de pago sigue inferido (todo lo observado es TRIAL). AutoBlur sigue
   0 en 3 capturas (vía cuenta/backend; siguiente prueba sería Pro de pago +
   horas compradas — decisión y gasto de javier). device_id sin verificar su
   origen; voz audio/WSS no capturable vía proxy WinINET.
9. **Limpieza:** deriva U01 preexistente (`inferido` en endpoints.json,
   `observado` en endpoints-estado.json): documentar, no tocar sin evidencia.
10. **Docker:** bloqueado en esta VM (dockerd arranca, `docker run` falla
    setns). Documentado; no reintentarlo sin cambio de entorno.

## Lecciones vigentes

- **v42:** el parche falló en P1e porque el ancla del detalle 502 termina en
  `"})`, no en `")` — restaurado desde backups `.v41` y reaplicado limpio.
  Verificar el final exacto del ancla antes de fijar `count=`.
- **v41:** `grep -c` cuenta LÍNEAS, no ocurrencias. Antes de fijar un ancla,
  verificar con `count()` en Python o con `grep -o`.
- **v40:** `k07-efimero-vNN.md` vive en la RAÍZ de `dexter-clon/`, no en
  `feed-clerk-vNN/` (el empaquetador lo espera en raíz). El ancla de cola del
  párrafo de integración del INDICE comparte texto con la nota de
  `informe-vNN.md` — distinguirla por el cierre `",` (INDICE) frente a `"),`
  (nota FILES).
- **v41 (verificación Clerk):** `urllib` agota el timeout (20 s) contra el
  proxy al llamar a `api.clerk.com`. Usar `curl -K -` con la clave solo por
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
- javier se fue a dormir 2026-12-07 00:57 CET. Quedan corriendo de noche:
  cadena del clon, preparación Railway (kortex-backend) y builder del .exe.
  Nada se entrega a javier directamente.
