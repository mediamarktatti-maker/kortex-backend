# ENTRADA v66 — plan del coordinador (dexter-clon)

Fecha: 2026-12-07. Base: **v65 entregada** (ZIP
`~/workspace/your_files/dexter-clon-backend-v65-20261207.zip`,
tests 127/127 PASS, router 308/308). Orden permanente de javier
(2026-12-06 10:22 CET): **"nunca te pares hasta tener el clon
idéntico"**. Trabajo en `~/workspace/dexter-clon/`. Al terminar,
informe + ZIP a mí (el padre), NADA a javier directamente.

## Estado v65 (verificado)

- Router 308/308 (locales 285, sin_local 23, `501_sin_clave` 2,
  `sin_implementar` 5); tests 127/127 PASS (75 servidor + 28
  realtime + 24 STRICT_AUTH); replay strict 273/5/18, dev
  115/163/18 (0 cambios de clase vs v64; 51 filas difieren solo
  en `sha_clon`, todas en dev, 51 ids únicos; **0 strict
  sha-only**; 5 divergencias strict confirmadas/correctas: H01,
  H05, H06, T04, U01a; 0 gaps reales).
- **§ GAPS A CERO delta v65: cerrados 2 (G-06 STT, G-07 visión —
  puente Puter), nuevos 0; quedan 18 de 25.**
- Sesión 3.5.4 vs clon v64, DUR=195, sin regresión: gaps
  18,897/18,831 s; silencio ≥189 s 41ª vez consecutiva
  ([205,744, 206,744] / [203,504, 204,504] s); **2ª absoluta (a)
  +25,291 s POR DEBAJO de la banda por 0,049 s (1ª (a) por
  debajo)**; (b) +27,421 s en banda a 2,081 s del borde inferior.
  **`device_id` CAMBIA a `5154008e…` 1ª pasada en (b)** por
  reinicio de la VM a las 07:42:14 UTC (causa VERIFICADA por 3ª
  vez; la (b) se interrumpió y se repitió entera).
- Feed + Clerk, 49ª ventana, 11/11 sin cambios reales de cuerpo:
  sigue 3.5.4; JWKS 50ª ventana sin rotación (cuerpo `5d8dd15b`);
  K01 LM avanza a 15:18:50 GMT Dec 6 (PoP SEA, HIT, Age 64315);
  K02 nueva generación 07:39:04 GMT (PoP SEA, EXPIRED, sin Age);
  K07 normalizado byte-idéntico sha `7838f44486fed793`;
  **`X-Clerk-Cell` AUSENTE 28ª ventana consecutiva**;
  comparación clon 16/16.
- `/health` en vivo sigue `fc04fdd` (~07:30 UTC, uptime 63.277 s,
  71 B; Railway uptime 125.139 s, 72 B); `/widgets/health` 401,
  38 B.
- Puente Puter cableado en B108 (STT) y B111 (visión gpt-4o) vía
  `POST /drivers/call`, `PUTER_AUTH_TOKEN` por entorno. Endpoint
  OpenAI-compatible 402 `subscription_required` (cuenta); SDK
  2.6.5 sin realtime (`puter.ai.realtime` undefined). Token de
  Puter en `docs-servicios/.env.puter` (modo 600) — **NUNCA
  reproducir su valor; como pasó por el chat, conviene
  revocarlo/regenerarlo en el dashboard de Puter cuando javier
  pueda (avisar en el informe, no hacerlo)**.
- Rotación de la secret key de Clerk sigue pendiente
  (`clerk.txt` 283 líneas, md5 `fcf3fe6b…` sin cambio).
  Faltan solo `OPENAI_API_KEY` y `XAI_API_KEY` (9 claves ya en
  Railway). G-23 (JWT en modo dev) y Frontend API de Kortex sin
  decisión de javier: sin decisión, no cambiar el comportamiento.

## BLOQUE 1 — Realtime (si llegan las claves; si no, documentar)

1. **Claves cuando lleguen:** `OPENAI_API_KEY` / `XAI_API_KEY` →
   realtime real B97/B109 (G-06/G-07 ya cerrados por Puter; el
   realtime sigue abierto por B97/B109). Si no llegan antes de
   empaquetar, no bloquear: documentar y dejar para v67.
2. **Puter realtime:** el SDK 2.6.5 no trae realtime en Node.
   Investigar si `POST /drivers/call` expone algún driver de
   realtime (xAI grok-voice) o si el beta de Puter lo permite
   solo en navegador (popup `auth.signIn()` con
   `attempt_temp_user_creation`, website-only). Solo apto/no
   apto por capacidad, con resultados medidos; no inventar nada.
3. **Canje real B271/B272** con client secrets + redirect URIs
   propias registradas + `code` real (G-08/G-09). Si nada llega,
   documentar y dejar para v67.

## Alcance v66 (resto, en orden de impacto)

1. Sesión cliente 3.5.4 contra el clon **v65**, DUR=195: vigilar
   gap mínimo (17,539 s de v24a; v65: 18,897/18,831 s) y
   `device_id`: ¿se mantiene `5154008e…` 2ª/3ª pasada? Vigilar si
   la 2ª absoluta (a) vuelve a banda tras caer por debajo por
   0,049 s en v65a (banda 25,34–30,00 s) y la (b) (v65:
   +27,421 s, a 2,081 s del borde inferior). Silencio ≥189 s:
   42ª vez consecutiva si se establece en ambas pasadas. Textos
   de sesión ya dicen "(clon v64, …)" en v65 — en v66 el clon
   real es v65: corregir con el sed adicional
   `s/clon v64/clon v65/g` al derivar los scripts (lección v64;
   el segundo sed "Clon v64 propio" → "Clon v65 propio" es
   aparte porque el primero es case-sensitive).
2. Feed R2 + Clerk, 50ª ventana: ¿sigue 3.5.4? ¿Hay 3.5.5? JWKS
   51ª ventana sin rotación; K01/K02 LM + PoP; K07 normalizar id
   efímero + timestamps (usar `client_<ID>` para el sha
   normalizado, lección v51); vigilar si `X-Clerk-Cell` vuelve
   (ausente 28ª ventana consecutiva en v65). Comparación clon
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
8. § GAPS A CERO en `informe-v66.md` con el delta v66
   (cerrados, nuevos, total restante). La lista debe encoger
   versión a versión; lo bloqueado por falta de cuenta/claves
   queda en la lista como bloqueado con su evidencia (no se
   borra ni se da por cerrado). No se da por terminado hasta
   100% verificado en todo lo verificable sin su cuenta.

## Empaquetar

`~/workspace/your_files/dexter-clon-backend-v66-20261207.zip` con:
`server.py` actualizado, tests/ ampliados (`RESULTADOS.md`),
`informe-v66.md` COMPLETO sin placeholders ANTES de empaquetar,
`INDICE.md`, `ENTRADA-v67.md` DENTRO del ZIP, `MD5SUMS.txt`.
Verificar: `unzip -t` limpio + md5 + `zipfile` en memoria +
`MD5SUMS` en memoria + `informe-v66.md` byte-idéntico a disco +
`ENTRADA-v67.md` dentro del ZIP. Trabajo en
`~/workspace/dexter-clon/`. v1–v65 y captura-total intactos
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
- Al terminar la v66, NO te detengas: deja `ENTRADA-v67.md` con
  el siguiente bloque y sigue con la v67 en el mismo trabajo si
  el handoff lo permite; si no, lo arranco yo al recibir tu
  informe. El trabajo solo termina con el clon idéntico en todo
  lo verificable sin la cuenta de javier.

## Entrega

Informe final a mí con: endpoints, tests, sesiones del cliente
contra el clon, qué quedó NO VERIFICADO, y tamaño/md5 del ZIP.
Nada a javier directamente.
