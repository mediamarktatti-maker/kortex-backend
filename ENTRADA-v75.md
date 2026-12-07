# ENTRADA v75 — plan del coordinador (dexter-clon)

Fecha: 2026-12-07. Base: **v74 entregada** (ZIP
`~/workspace/your_files/dexter-clon-backend-v74-20261207.zip`,
tests 129/129 PASS, router 308/308). Orden permanente de javier
(2026-12-06 10:22 CET): **"nunca te pares hasta tener el clon
idéntico"**. Trabajo en `~/workspace/dexter-clon/`. Al terminar,
informe + ZIP a mí (el padre), NADA a javier directamente.

## Estado v74 (verificado)

- Router 308/308 (locales 285, sin_local 23, `501_sin_clave` 2,
  `sin_implementar` 5); tests 129/129 PASS (77 servidor + 28
  realtime + 24 STRICT_AUTH; sin test nuevo en v74); replay strict 273/5/18, dev
  115/163/18 (0 cambios de clase vs v73; 49 filas difieren solo
  en `sha_clon` — **48 en modo dev + H01 en strict**; H01 en
  strict tiene sha DISTINTO (`28008f48…` en v74 vs `f7b2d78f…`
  en v73 — distinto segundo de `uptime_s`; H01 strict VUELVE al
  sha de v72, `28008f48…`);
  **1 strict sha-only (H01, DIVERGENTE por release, no entre las
  filas EXACTO**; en v72→v73 habían sido 50 filas (49 en dev +
  H01 en strict, sha DISTINTO `f7b2d78f…` vs `28008f48…` en v72);
  la lista de ids es la de v73 menos H01 (48 en dev);
  5 divergencias strict confirmadas/correctas: H01, H05, H06,
  T04, U01a; 0 gaps reales).
- **§ GAPS A CERO delta v74: cerrados 0, nuevos 0; quedan 18 de 25.**
- Realtime: **OPENAI_API_KEY/XAI_API_KEY siguen sin llegar**
  (re-comprobado al arrancar v74 y antes de empaquetar). B97
  sigue solo-OpenAI y B109 solo-xAI (purpose `transcri`: OpenAI);
  test_77 pinna la matriz B109 sin token Puter. Puter NO se
  re-probó en v74 (NO APTO por plan de pago, medido en v66 — no
  re-probar el WS beta sin cambio de plan; solo re-verificar si
  javier contrata el plan de pago). G-06/G-07 siguen cerrados por
  el puente Puter (STT y visión).
- Sesión 3.5.4 vs clon v73, DUR=195, sin regresión: gaps
  18,564/18,907 s; silencio ≥189 s 50ª vez consecutiva
  ([203,238, 204,238] / [205,142, 206,142] s); **2ª absoluta (a)
  +27,538 s en banda** (a 2,198 s del borde inferior); **(b)
  +26,074 s EN BANDA** (a 0,734 s del borde inferior — se mantiene
  en banda tras volver en v73b; solo observación, decisión v24).
  **`device_id` SE MANTIENE en `e4c16dfd…` 9ª/10ª pasada** (sin
  reinicio nuevo en v74, `/etc/machine-id` con mtime 09:35:59,
  mismo valor `6d09508d…`; uptime 2 h 13 min a las 11:49:22 UTC;
  causa VERIFICADA por 4ª vez en v70; derivación exacta sigue sin
  verificar). Sondas (b) en UNA sola ejecución (lección v66
  aplicada: sin redirigir; RL 599/60, bucket fresco); clon (b)
  27 líneas (sin sonda manual GET /health previa); DB 2 filas
  `sesion_acceso` en ambas. Texto heredado "(clon v72, …)"
  CORREGIDO a "(clon v73, …)" con el sed adicional (lección
  v64; segundo sed "Clon v73 propio" → "Clon v74 propio"
  aparte porque el primero es case-sensitive). Correcciones v74:
  la cadena §3.4 del informe de sesión corrige "hasta v72"→
  "hasta v73" (el valor (a) más ajustado de la serie sigue siendo
  v57a +25,417 s); el print de restantes de
  deriva-informe-v74.py contaba v71/v70 (bug latente desde v73:
  el rep del pie cambiaba el primer argumento en vez del
  segundo) — corregido a v72/v71 (ahora: v72 restantes 26, v71
  restantes 6).
- Feed + Clerk, 58ª ventana, 11/11 sin cambios reales de cuerpo:
  sigue 3.5.4; JWKS 59ª ventana sin rotación (cuerpo `5d8dd15b`);
  K01 LM RETROCEDE a Sun, 06 Dec 2026 14:31:04 GMT (PoP ORD,
  HIT, Age 86543 — 34 líneas, cuerpo byte-idéntico; v73:
  16:05:06 GMT Dec 6 DFW, HIT, sin Age — es la generación que
  sirvió v71); K02 NUEVA generación Mon, 07 Dec 2026 11:50:54
  GMT (PoP SEA, EXPIRED, sin Age — 34 líneas, cuerpo redactado
  con diff 0 contra v73); K07 normalizado byte-idéntico
  sha `7838f44486fed793` (nuevo id efímero
  `client_3N911vEMWePadeJnjq4HxYC9aIH`, ts 1796644257293);
  **`X-Clerk-Cell` AUSENTE 37ª ventana consecutiva**;
  comparación clon 16/16.
- `/health` en vivo sigue `fc04fdd` (11:39:55 UTC, uptime
  140.125 s, 72 B; re-chequeado 12:01:35 UTC, uptime 141.427 s,
  72 B); `/widgets/health` 401, 38 B.
- Rotación de la secret key de Clerk sigue pendiente
  (`clerk.txt` 283 líneas, md5 `fcf3fe6be55bb82100fcb1a3fa62f253`
  sin cambio; re-verificado en v74). Token de Puter en
  `docs-servicios/.env.puter` (modo 600, 381 B) — **NUNCA
  reproducir su valor; como pasó por el chat, conviene
  revocarlo/regenerarlo en el dashboard de Puter cuando javier
  pueda (avisar en el informe, no hacerlo)**. Faltan solo
  `OPENAI_API_KEY` y `XAI_API_KEY` (9 claves ya en Railway). G-23
  (JWT en modo dev) y Frontend API de Kortex sin decisión de
  javier: sin decisión, no cambiar el comportamiento.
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
  de la ÚLTIMA entrada (la v73 termina en `...sin cambio):`) —
  verificar el final real de la línea antes de escribir el parche.

## BLOQUE 1 — Realtime (si llegan las claves; si no, documentar)

1. **Claves cuando lleguen:** `OPENAI_API_KEY` / `XAI_API_KEY` →
   realtime real B97 (OpenAI) y B109 (xAI sin purpose; OpenAI con
   purpose `transcri`). Si no llegan antes de empaquetar, no
   bloquear: documentar y dejar para v76. **Puter ya no es vía
   para el realtime** (NO APTO por plan de pago, medido en v66 —
   no re-probar el WS beta sin cambio de plan; solo re-verificar
   si javier contrata el plan de pago).
2. **Canje real B271/B272** con client secrets + redirect URIs
   propias registradas + `code` real (G-08/G-09). Si nada llega,
   documentar y dejar para v76.

## Alcance v75 (resto, en orden de impacto)

1. Sesión cliente 3.5.4 contra el clon **v74**, DUR=195: vigilar
   gap mínimo (17,539 s de v24a; v74: 18,564/18,907 s) y
   `device_id`: ¿se mantiene `e4c16dfd…` 11ª/12ª pasada? Vigilar
   la 2ª absoluta (a) (+27,538 s, a 2,198 s del borde inferior;
   banda 25,34–30,00 s) y la (b) (v74: +26,074 s EN BANDA, a
   0,734 s del borde inferior — se mantiene en banda tras volver
   en v73b; ¿se mantiene en banda?). Silencio ≥189 s: 51ª vez
   consecutiva si se establece en ambas pasadas. Textos de sesión
   ya dicen "(clon v73, …)" en v74 — en v75 el clon real es v74:
   corregir con el sed adicional `s/clon v73/clon v74/g` al
   derivar los scripts (lección v64; el segundo sed "Clon v73
   propio" → "Clon v74 propio" es aparte porque el primero es
   case-sensitive).
   **Nunca redirigir la salida de `probes-v75b.py`** (lección v66:
   el script escribe su propio fichero vía `OUT`; invocar con
   `python3` directamente).
2. Feed R2 + Clerk, 59ª ventana: ¿sigue 3.5.4? ¿Hay 3.5.5? JWKS
   60ª ventana sin rotación; K01/K02 LM + PoP; K07 normalizar id
   efímero + timestamps (usar `client_<ID>` para el sha
   normalizado, lección v51); vigilar si `X-Clerk-Cell` vuelve
   (ausente 37ª ventana consecutiva en v74). Comparación clon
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
8. § GAPS A CERO en `informe-v75.md` con el delta v75
   (cerrados, nuevos, total restante). La lista debe encoger
   versión a versión; lo bloqueado por falta de cuenta/claves
   queda en la lista como bloqueado con su evidencia (no se
   borra ni se da por cerrado). No se da por terminado hasta
   100% verificado en todo lo verificable sin su cuenta.

## Empaquetar

`~/workspace/your_files/dexter-clon-backend-v75-20261207.zip` con:
`server.py` actualizado, tests/ ampliados (`RESULTADOS.md`),
`informe-v75.md` COMPLETO sin placeholders ANTES de empaquetar,
`INDICE.md`, `ENTRADA-v76.md` DENTRO del ZIP, `MD5SUMS.txt`.
Verificar: `unzip -t` limpio + md5 + `zipfile` en memoria +
`MD5SUMS` en memoria + `informe-v75.md` byte-idéntico a disco +
`ENTRADA-v76.md` dentro del ZIP. Trabajo en
`~/workspace/dexter-clon/`. v1–v74 y captura-total intactos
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
- Al terminar la v75, NO te detengas: deja `ENTRADA-v76.md` con
  el siguiente bloque y sigue con la v76 en el mismo trabajo si
  el handoff lo permite; si no, lo arranco yo al recibir tu
  informe. El trabajo solo termina con el clon idéntico en todo
  lo verificable sin la cuenta de javier.

## Entrega

Informe final a mí con: endpoints, tests, sesiones del cliente
contra el clon, qué quedó NO VERIFICADO, y tamaño/md5 del ZIP.
Nada a javier directamente.
