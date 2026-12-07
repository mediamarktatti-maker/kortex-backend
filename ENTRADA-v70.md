# ENTRADA v70 — plan del coordinador (dexter-clon)

Fecha: 2026-12-07. Base: **v69 entregada** (ZIP
`~/workspace/your_files/dexter-clon-backend-v69-20261207.zip`,
tests 129/129 PASS, router 308/308). Orden permanente de javier
(2026-12-06 10:22 CET): **"nunca te pares hasta tener el clon
idéntico"**. Trabajo en `~/workspace/dexter-clon/`. Al terminar,
informe + ZIP a mí (el padre), NADA a javier directamente.

## Estado v69 (verificado)

- Router 308/308 (locales 285, sin_local 23, `501_sin_clave` 2,
  `sin_implementar` 5); tests 129/129 PASS (77 servidor + 28
  realtime + 24 STRICT_AUTH; sin test nuevo en v69); replay strict 273/5/18, dev
  115/163/18 (0 cambios de clase vs v68; 49 filas difieren solo
  en `sha_clon` — todas en dev, mismos 49 ids únicos que en v68;
  H01 en strict coincide en `sha_clon` otra vez, por el mismo
  segundo de `uptime_s`; **0 strict sha-only entre las filas
  EXACTO**; 5 divergencias strict confirmadas/correctas: H01,
  H05, H06, T04, U01a; 0 gaps reales).
- **§ GAPS A CERO delta v69: cerrados 0, nuevos 0; quedan 18 de 25.**
- Realtime: **OPENAI_API_KEY/XAI_API_KEY siguen sin llegar**
  (re-comprobado al arrancar v69). B97 sigue solo-OpenAI y B109
  solo-xAI (purpose `transcri`: OpenAI); test_77 pinna la matriz
  B109 sin token Puter (verificada en vivo contra v67: sin purpose
  → 501 `XAI_API_KEY`; purpose transcri → 501 `OPENAI_API_KEY`;
  detalle nunca nombra `PUTER_AUTH_TOKEN`). Puter NO se re-probó
  en v69 (NO APTO por plan de pago, medido en v66 — no re-probar
  el WS beta sin cambio de plan; solo re-verificar si javier
  contrata el plan de pago). G-06/G-07 siguen cerrados por el
  puente Puter (STT y visión).
- Sesión 3.5.4 vs clon v68, DUR=195, sin regresión: gaps
  18,833/18,724 s; silencio ≥189 s 45ª vez consecutiva
  ([205,123, 206,123] / [205,631, 206,631] s); **2ª absoluta (a)
  +25,767 s en banda** (a 0,427 s del borde INFERIOR); (b)
  +25,410 s en banda a 0,070 s del borde inferior — segundo valor
  (b) más ajustado de la serie tras v55b +25,360 s (a 0,020 s).
  **`device_id` SE MANTIENE en `5154008e…` 8ª/9ª pasada** (sin
  reinicio nuevo en v69; derivación exacta sigue sin verificar).
  Sondas (b) en UNA sola ejecución (lección v66 aplicada: sin
  redirigir; RL 599/60, bucket fresco); clon (b) 28 líneas (no
  41); DB 2 filas `sesion_acceso` en ambas.
- Feed + Clerk, 53ª ventana, 11/11 sin cambios reales de cuerpo:
  sigue 3.5.4; JWKS 54ª ventana sin rotación (cuerpo `5d8dd15b`);
  K01 LM cambia a una NUEVA generación 06:34:01 GMT Dec 7 (PoP
  MIA, HIT, Age 77483 — 34 líneas); K02 MISMA generación
  08:23:13 GMT (PoP ORD, HIT, con Age 3401 — 35 líneas, cuerpo
  redactado con diff 0 contra v68); K07 normalizado byte-idéntico
  sha `7838f44486fed793`; **`X-Clerk-Cell` AUSENTE 32ª ventana
  consecutiva**; comparación clon 16/16.
- `/health` en vivo sigue `fc04fdd` (09:19:28 UTC, uptime
  131.698 s, 72 B; re-chequeado 09:39:37 UTC, uptime 132.907 s,
  72 B); `/widgets/health` 401, 38 B.
- Rotación de la secret key de Clerk sigue pendiente
  (`clerk.txt` 283 líneas, md5 `fcf3fe6be55bb82100fcb1a3fa62f253`
  sin cambio; re-verificado en v69). Token de Puter en
  `docs-servicios/.env.puter` (modo 600, 381 B) — **NUNCA
  reproducir su valor; como pasó por el chat, conviene
  revocarlo/regenerarlo en el dashboard de Puter cuando javier
  pueda (avisar en el informe, no hacerlo)**. Faltan solo
  `OPENAI_API_KEY` y `XAI_API_KEY` (9 claves ya en Railway). G-23
  (JWT en modo dev) y Frontend API de Kortex sin decisión de
  javier: sin decisión, no cambiar el comportamiento.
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
  de la ÚLTIMA entrada (la v68 termina en `...sin cambio):`) —
  verificar el final real de la línea antes de escribir el parche.

## BLOQUE 1 — Realtime (si llegan las claves; si no, documentar)

1. **Claves cuando lleguen:** `OPENAI_API_KEY` / `XAI_API_KEY` →
   realtime real B97 (OpenAI) y B109 (xAI sin purpose; OpenAI con
   purpose `transcri`). Si no llegan antes de empaquetar, no
   bloquear: documentar y dejar para v71. **Puter ya no es vía
   para el realtime** (NO APTO por plan de pago, medido en v66 —
   no re-probar el WS beta sin cambio de plan; solo re-verificar
   si javier contrata el plan de pago).
2. **Canje real B271/B272** con client secrets + redirect URIs
   propias registradas + `code` real (G-08/G-09). Si nada llega,
   documentar y dejar para v71.

## Alcance v70 (resto, en orden de impacto)

1. Sesión cliente 3.5.4 contra el clon **v69**, DUR=195: vigilar
   gap mínimo (17,539 s de v24a; v69: 18,833/18,724 s) y
   `device_id`: ¿se mantiene `5154008e…` 10ª/11ª pasada? Vigilar
   la 2ª absoluta (a) (+25,767 s, a 0,427 s del borde INFERIOR;
   banda 25,34–30,00 s) y la (b) (v69: +25,410 s, a 0,070 s del
   borde inferior — segundo valor (b) más ajustado de la serie
   tras v55b). Silencio ≥189 s: 46ª vez consecutiva si se
   establece en ambas pasadas. Textos de sesión ya dicen
   "(clon v68, …)" en v69 — en v70 el clon real es v69: corregir
   con el sed adicional `s/clon v68/clon v69/g` al derivar los
   scripts (lección v64; el segundo sed "Clon v68 propio" →
   "Clon v69 propio" es aparte porque el primero es
   case-sensitive).
   **Nunca redirigir la salida de `probes-v70b.py`** (lección v66:
   el script escribe su propio fichero vía `OUT`; invocar con
   `python3` directamente).
2. Feed R2 + Clerk, 54ª ventana: ¿sigue 3.5.4? ¿Hay 3.5.5? JWKS
   55ª ventana sin rotación; K01/K02 LM + PoP; K07 normalizar id
   efímero + timestamps (usar `client_<ID>` para el sha
   normalizado, lección v51); vigilar si `X-Clerk-Cell` vuelve
   (ausente 32ª ventana consecutiva en v69). Comparación clon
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
8. § GAPS A CERO en `informe-v70.md` con el delta v70
   (cerrados, nuevos, total restante). La lista debe encoger
   versión a versión; lo bloqueado por falta de cuenta/claves
   queda en la lista como bloqueado con su evidencia (no se
   borra ni se da por cerrado). No se da por terminado hasta
   100% verificado en todo lo verificable sin su cuenta.

## Empaquetar

`~/workspace/your_files/dexter-clon-backend-v70-20261207.zip` con:
`server.py` actualizado, tests/ ampliados (`RESULTADOS.md`),
`informe-v70.md` COMPLETO sin placeholders ANTES de empaquetar,
`INDICE.md`, `ENTRADA-v71.md` DENTRO del ZIP, `MD5SUMS.txt`.
Verificar: `unzip -t` limpio + md5 + `zipfile` en memoria +
`MD5SUMS` en memoria + `informe-v70.md` byte-idéntico a disco +
`ENTRADA-v71.md` dentro del ZIP. Trabajo en
`~/workspace/dexter-clon/`. v1–v69 y captura-total intactos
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
- Al terminar la v70, NO te detengas: deja `ENTRADA-v71.md` con
  el siguiente bloque y sigue con la v71 en el mismo trabajo si
  el handoff lo permite; si no, lo arranco yo al recibir tu
  informe. El trabajo solo termina con el clon idéntico en todo
  lo verificable sin la cuenta de javier.

## Entrega

Informe final a mí con: endpoints, tests, sesiones del cliente
contra el clon, qué quedó NO VERIFICADO, y tamaño/md5 del ZIP.
Nada a javier directamente.
