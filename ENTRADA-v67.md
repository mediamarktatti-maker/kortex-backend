# ENTRADA v67 — plan del coordinador (dexter-clon)

Fecha: 2026-12-07. Base: **v66 entregada** (ZIP
`~/workspace/your_files/dexter-clon-backend-v66-20261207.zip`,
tests 128/128 PASS, router 308/308). Orden permanente de javier
(2026-12-06 10:22 CET): **"nunca te pares hasta tener el clon
idéntico"**. Trabajo en `~/workspace/dexter-clon/`. Al terminar,
informe + ZIP a mí (el padre), NADA a javier directamente.

## Estado v66 (verificado)

- Router 308/308 (locales 285, sin_local 23, `501_sin_clave` 2,
  `sin_implementar` 5); tests 128/128 PASS (76 servidor + 28
  realtime + 24 STRICT_AUTH; test nuevo 76); replay strict 273/5/18, dev
  115/163/18 (0 cambios de clase vs v65; 50 filas difieren solo
  en `sha_clon` — 49 en dev, 49 ids únicos, más H01 en strict,
  divergencia conocida; **0 strict sha-only entre las filas
  EXACTO**; 5 divergencias strict confirmadas/correctas: H01,
  H05, H06, T04, U01a; 0 gaps reales).
- **§ GAPS A CERO delta v66: cerrados 0, nuevos 0; quedan 18 de 25.**
- Realtime Puter **NO APTO por plan de pago, medido en vivo**:
  WS beta `wss://api.puter.com/puterai/openai/v1/realtime`
  abre el handshake en 0,71 s y Puter lo cierra con
  `subscription_required` (código 1008) a los 0,72 s; SDK 2.6.5
  sin módulo realtime (0 ocurrencias en `puter.cjs`);
  `/drivers/call` sin driver realtime (`speech2speech` es voice
  changer de una pasada, no sesión realtime). B97 sigue
  solo-OpenAI y B109 solo-xAI (purpose `transcri`: OpenAI);
  test_76 guarda el veredicto en código. G-06/G-07 siguen
  cerrados por el puente Puter (STT y visión).
- Sesión 3.5.4 vs clon v65, DUR=195, sin regresión: gaps
  19,142/19,067 s; silencio ≥189 s 42ª vez consecutiva
  ([205,000, 206,000] / [205,110, 206,110] s); **2ª absoluta (a)
  +26,592 s VUELVE A BANDA** (v65a cayó por debajo por 0,049 s);
  (b) +25,659 s en banda a 0,319 s del borde inferior.
  **`device_id` SE MANTIENE en `5154008e…` 2ª/3ª pasada** (sin
  reinicio nuevo en v66; derivación exacta sigue sin verificar).
  Incidencia de harness: sondas (b) ejecutadas dos veces (la
  primera con redirección duplicó la cabecera; la segunda, sin
  redirigir, es la válida — lección v66: nunca redirigir la
  salida de `probes-v66b.py`).
- Feed + Clerk, 50ª ventana, 11/11 sin cambios reales de cuerpo:
  sigue 3.5.4; JWKS 51ª ventana sin rotación (cuerpo `5d8dd15b`);
  K01 LM retrocede a 11:48:28 GMT Dec 6 (PoP ATL, HIT, Age 73469);
  K02 nueva generación 08:12:59 GMT (PoP SJC, HIT, sin Age);
  K07 normalizado byte-idéntico sha `7838f44486fed793`;
  **`X-Clerk-Cell` AUSENTE 29ª ventana consecutiva**;
  comparación clon 16/16.
- `/health` en vivo sigue `fc04fdd` (~08:07 UTC, uptime 65.540 s,
  71 B; Railway uptime 127.416 s, 72 B); `/widgets/health` 401,
  38 B.
- Rotación de la secret key de Clerk sigue pendiente
  (`clerk.txt` 283 líneas, md5 `fcf3fe6be55bb82100fcb1a3fa62f253`
  sin cambio). Token de Puter en `docs-servicios/.env.puter`
  (modo 600, 381 B) — **NUNCA reproducir su valor; como pasó por
  el chat, conviene revocarlo/regenerarlo en el dashboard de
  Puter cuando javier pueda (avisar en el informe, no hacerlo)**.
  Faltan solo `OPENAI_API_KEY` y `XAI_API_KEY` (9 claves ya en
  Railway). G-23 (JWT en modo dev) y Frontend API de Kortex sin
  decisión de javier: sin decisión, no cambiar el comportamiento.

## BLOQUE 1 — Realtime (si llegan las claves; si no, documentar)

1. **Claves cuando lleguen:** `OPENAI_API_KEY` / `XAI_API_KEY` →
   realtime real B97 (OpenAI) y B109 (xAI sin purpose; OpenAI con
   purpose `transcri`). Si no llegan antes de empaquetar, no
   bloquear: documentar y dejar para v68. **Puter ya no es vía
   para el realtime** (NO APTO por plan de pago, medido en v66 —
   no re-probar el WS beta sin cambio de plan; solo re-verificar
   si javier contrata el plan de pago).
2. **Canje real B271/B272** con client secrets + redirect URIs
   propias registradas + `code` real (G-08/G-09). Si nada llega,
   documentar y dejar para v68.

## Alcance v67 (resto, en orden de impacto)

1. Sesión cliente 3.5.4 contra el clon **v66**, DUR=195: vigilar
   gap mínimo (17,539 s de v24a; v66: 19,142/19,067 s) y
   `device_id`: ¿se mantiene `5154008e…` 4ª/5ª pasada? Vigilar la
   2ª absoluta (b) tras acercarse a 0,319 s del borde inferior en
   v66b (banda 25,34–30,00 s) y la (a) (v66: +26,592 s, a 1,252 s
   del borde inferior). Silencio ≥189 s: 43ª vez consecutiva si
   se establece en ambas pasadas. Textos de sesión ya dicen
   "(clon v65, …)" en v66 — en v67 el clon real es v66: corregir
   con el sed adicional `s/clon v65/clon v66/g` al derivar los
   scripts (lección v64; el segundo sed "Clon v65 propio" →
   "Clon v66 propio" es aparte porque el primero es case-sensitive).
   **Nunca redirigir la salida de `probes-v67b.py`** (lección v66:
   el script escribe su propio fichero vía `OUT`; invocar con
   `python3` directamente).
2. Feed R2 + Clerk, 51ª ventana: ¿sigue 3.5.4? ¿Hay 3.5.5? JWKS
   52ª ventana sin rotación; K01/K02 LM + PoP; K07 normalizar id
   efímero + timestamps (usar `client_<ID>` para el sha
   normalizado, lección v51); vigilar si `X-Clerk-Cell` vuelve
   (ausente 29ª ventana consecutiva en v66). Comparación clon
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
8. § GAPS A CERO en `informe-v67.md` con el delta v67
   (cerrados, nuevos, total restante). La lista debe encoger
   versión a versión; lo bloqueado por falta de cuenta/claves
   queda en la lista como bloqueado con su evidencia (no se
   borra ni se da por cerrado). No se da por terminado hasta
   100% verificado en todo lo verificable sin su cuenta.

## Empaquetar

`~/workspace/your_files/dexter-clon-backend-v67-20261207.zip` con:
`server.py` actualizado, tests/ ampliados (`RESULTADOS.md`),
`informe-v67.md` COMPLETO sin placeholders ANTES de empaquetar,
`INDICE.md`, `ENTRADA-v68.md` DENTRO del ZIP, `MD5SUMS.txt`.
Verificar: `unzip -t` limpio + md5 + `zipfile` en memoria +
`MD5SUMS` en memoria + `informe-v67.md` byte-idéntico a disco +
`ENTRADA-v68.md` dentro del ZIP. Trabajo en
`~/workspace/dexter-clon/`. v1–v66 y captura-total intactos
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
  (autorreferecia — van en el informe de entrega del
  coordinador).
- Al terminar la v67, NO te detengas: deja `ENTRADA-v68.md` con
  el siguiente bloque y sigue con la v68 en el mismo trabajo si
  el handoff lo permite; si no, lo arranco yo al recibir tu
  informe. El trabajo solo termina con el clon idéntico en todo
  lo verificable sin la cuenta de javier.

## Entrega

Informe final a mí con: endpoints, tests, sesiones del cliente
contra el clon, qué quedó NO VERIFICADO, y tamaño/md5 del ZIP.
Nada a javier directamente.
