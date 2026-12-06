# ENTRADA-v30 — siguiente bloque del clon Dexter (orden de javier: nunca parar hasta el clon idéntico)

Fecha: 2026-12-06. Estado: **v29 entregada y verificada** (109/109 tests;
router 305/305; 0 endpoints nuevos; silencio ≥189 s ESTABLECIDO EN
AMBAS pasadas con DUR=195, quinta vez consecutiva: (a) [203,587,
204,587] s / (b) [204,717, 205,717] s; gap 18,893/18,576 s — mínimo
de la serie de 37 sesiones sigue 17,539 s (v24a); `device_id` estable
en `81763e0a…` (11ª/12ª pasada consecutiva); feed + Clerk 13ª ventana
sin cambios reales, JWKS 14ª ventana sin rotación; hallazgo: LM de
K01 14:31:04 GMT (ORD) y K02 17:35:23 GMT (ATL) — nuevas generaciones,
tercera LM distinta en tres ventanas; K07 `/v1/client` solo cambia el id de cliente anónimo efímero +
timestamps (normalizado byte-idéntico); comparación clon en primer
plano (lección v27 aplicada; incidencia `head -5` documentada: el
pipe roto deja el servidor sin responder — NUNCA usar `head` en el
pipe del clon; lección de espera v29: `process.poll` con timeout
largo devuelve con ~190 s de retardo aparente — las esperas de
sesión se hacen con `exec` + `sleep`); replay strict
272/3/3/18 sin regresión; Docker sigue bloqueado).
`server.py` md5 `8cab002e…`, sha256 `2ae7c544…`, VERSION
`dexter-clon-backend-v29`.
Leer antes: `informe-v29.md` entero, `silencio-189-v29.md`,
`k07-efimero-v29.md`, `cliente-local/sesion-v29/informe-sesion-v29.md`,
`feed-clerk-v29/informe-feed-clerk-v29.md`.

## Orden de impacto (atacar en este orden; si un bloque se cierra como imposible, documentarlo con evidencia y pasar al siguiente)

### 1. Sesión del cliente 3.5.4 contra el clon v29, con DUR=195 (regresión de integración)
Como V18/V19/V20/V21/V22/V23/V24/V25/V26/V27/V28/V29: feed `.../prod`, sin login.
**Novedad v29: ninguna de comportamiento (solo VERSION + 2 docs).
Novedad del harness: ninguna (DUR=195 mantenido por quinta vez consecutiva).**
Dos pasadas (sin y con clave). Verificar: AutoBlur en frío
sigue en 0 intentos, `access/status` 48 B, manifiesto OTA ×2,
`ui-updates` 200 (body con `app_version` 3.5.4), `electron.log` 94
líneas, `proxy.ndjson` 7 eventos; **vigilar el gap** (la clasificación
v19 se reabre solo si gap < 17,5 s; los gaps de v29 fueron 18,893/
18,576 s, 1,4/1,1 s por encima del umbral). **Vigilar también el
`device_id`**: ¿se mantiene `81763e0a…` (13ª/14ª pasada) o cambia?
Anotar el valor truncado (8 hex) en el informe, sin más. Lección
v20/v22: la variable de la clave en 3.5.4 es `Y1` (no `e1`);
re-localizar junto a la PUBLIC KEY y verificar por sha
(`933ad702`).
**Lección v22/v23/v24/v25/v26/v27/v28/v29: NUNCA inspeccionar el asar con
herramientas que vuelquen contenido en bruto** — verificar
literales solo con `grep -c` o `cut` parcial.
**Lección v29: NUNCA `| tee log | head -5` en el arranque del clon**
(el pipe roto deja el servidor sin responder, rc=52); **las esperas
de sesión se hacen con `exec` + `sleep`, no con `process.poll`**
(retardo aparente ~190 s).

### 2. Decimocuarta ventana feed + Clerk
Re-fetch de `latest.yml` / `latest-mac.yml` / manifiesto OTA +
K01/K02/K03/K07/K08/K09. ¿Sigue la 3.5.4? ¿Hay 3.5.5? ¿JWKS sin
rotación (15ª ventana)? ¿K07 estable (normalizar id efímero +
timestamps antes de comparar)? **Anotar LM + PoP de
K01/K02** (el LM NO es un observable estable: varias generaciones
en caché a la vez, una por PoP; un LM antiguo —o que retrocede,
como en v27/v28— o nuevo —como en v29— no es señal de nada mientras el cuerpo sea
byte-idéntico; en v29 K01 pasó a 14:31:04 GMT (ORD) y K02 a
17:35:23 GMT (ATL), tercera LM distinta en tres ventanas). **Lección de redacción de
v25/v26/v27/v28/v29**: redactar solo con regex anclada a `report/v4?s=` (la regex
genérica `s=[^"}\]]+` truncó la cola de 4 ficheros en v25). Si algo
cambia, parchear el clon.

### 3. AutoBlur / B269 / C07 / sub-paths screen-watch reales — SOLO con la cuenta de javier
Si javier aporta su sesión Clerk firmada: sondar `POST
/v1/auto-blur/session/start`, `POST /v1/billing/blur-hours`, `GET
/v1/commerce/products` y los 7 sub-paths `/screen-watch/*` reales e
implementar B265–B269 + C07 + B178 con los cuerpos reales (+ relay
de detección AutoBlur + `settings.json` persistido real). SIN su
cuenta: documentar el bloqueo con evidencia y pasar al siguiente
bloque. Nunca usar credenciales que no haya dado él.

### 4. Bloques permanentes (documentados como bloqueados)
- **Clerk login real**: solo con la cuenta de javier.
- **Docker**: `compose up` imposible en esta VM (setns
  bloqueado); ver `docker/README-docker.md` y
  `revision-v20/informe-revision-v20.md` §5 (re-probado en v20).
- **Voz real STT/TTS** (OpenAI/Inworld/xAI): solo con sus
  claves por variables de entorno.
- **Línea 429**: CERRADA en v16 (no tercer intento sin orden
  expresa de javier de escalar volumen o fijar una instancia).
- **C02/C04**: aprobación expirada desde v17/v18; no reintentar
  sin aprobación nueva.
- **Firma macOS 3.5.4**: sin `codesign` en esta VM; solo con un
  Mac real o `stapler validate`.

### 5. Todo lo demás que acerque al original, en orden de impacto
Cualquier endpoint, cabecera o comportamiento nuevo que aparezca
en el cliente 3.5.4 o en el feed: verificar con la tool real y
parchear solo con evidencia. Pistas abiertas de v29: el gap
(¿cae < 17,5 s?); el `device_id` (¿se mantiene `81763e0a…`?); el
`Last-Modified` de K01/K02 (¿qué generaciones aparecen?); la
estabilidad temporal de K03/K07/K08/K09 y de la 3.5.4.

## Reglas duras
- /tmp es un tmpfs de 512 MB: NUNCA extraer ni verificar ahí.
  Todo bajo `~/workspace/dexter-clon/`. ZIPs con `zipfile` en
  memoria. Primer plano en `muse.exec`, servidores locales con
  PID guardado (parar por PID exacto, NUNCA `pkill -f` con un
  patrón que coincida con la propia sesión), SE PARAN al final,
  puertos libres confirmados. **Lección v27/v28/v29: el clon de
  comparación también se arranca en primer plano de `muse.exec`
  (el `&` dejó el `clon.pid` en el shell envoltorio, no en el
  python). NUNCA `| tee log | head -5` (lección v29). Las esperas
  de sesión se hacen con `exec` + `sleep`, no con `process.poll`.**
- Precisión total: cada cifra verificada con la tool real. Lo no
  verificado se marca NO VERIFICADO, nunca se inventa.
- NUNCA imprimir valores de secretos/tokens/keys (ni la clave
  fallback X-API-Key, ni la `pk_live_` de Clerk, ni el Cartesia).
  Al verificar literales con grep, usar patrones que no impriman
  el valor (p. ej. `grep -c` o `cut` parcial); si una salida
  muestra un valor, no copiarlo a ningún fichero ni informe.
- Al terminar la v30: `informe-v30.md`, `ENTRADA-v31.md`, README
  actualizado, ZIP `dexter-clon-backend-v30-20261206.zip` en
  `~/workspace/your_files/` con `unzip -t` limpio + md5, y
  v1–v29 intactos (md5 re-verificados).
