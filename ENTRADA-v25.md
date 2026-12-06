# ENTRADA-v25 — siguiente bloque del clon Dexter (orden de javier: nunca parar hasta el clon idéntico)

Fecha: 2026-12-06. Estado: **v24 entregada y verificada** (104/104 tests;
router 305/305; 0 endpoints nuevos; decisión del criterio de sesión:
gap 1ª→2ª manifiesto como criterio principal, NO re-baseline — la
propuesta de v23 (25,54–28,10 s) quedó falsada por ambos extremos en
v24 (+29,992 s (a) / +25,337 s (b)); sesión packed 3.5.4 vs v23 con
DUR=190 sin regresión, silencio ≥189 s establecido solo en (b)
([189,919, 190,919] s; (a) [184,894, 185,894] s por jitter de
arranque, último POST en +13,032 s); gap (a) 17,539 s, mínimo de la
serie de 27 sesiones, a 0,039 s del umbral; `device_id`/`install_id`
cambió a `81763e0a…` (causa NO VERIFICADA); feed + Clerk 8ª ventana
sin cambios, JWKS 9ª ventana sin rotación; replay strict 272/3/3/18
sin regresión; Docker sigue bloqueado).
`server.py` md5 `32363b81…`, VERSION `dexter-clon-backend-v24`.
Leer antes: `informe-v24.md` entero, `criterios-sesion-v24.md`,
`cliente-local/sesion-v24/informe-sesion-v24.md`,
`feed-clerk-v24/informe-feed-clerk-v24.md`.

## Orden de impacto (atacar en este orden; si un bloque se cierra como imposible, documentarlo con evidencia y pasar al siguiente)

### 1. Sesión del cliente 3.5.4 contra el clon v24, con DUR=195 (regresión de integración)
Como V18/V19/V20/V21/V22/V23/V24: 180 s, feed `.../prod`, sin login. **Novedad
v24: ninguna de comportamiento (solo VERSION + doc de criterios). Novedad
del harness: DUR 190 → 195 s** (propuesta de v24 §1: para cubrir un último
POST en +13,03 s hace falta DUR ≥ 194,2 s). Dos pasadas (sin y con clave).
Verificar: AutoBlur en frío sigue en 0 intentos, `access/status` 48 B,
manifiesto OTA ×2, `ui-updates` 200 (body con `app_version` 3.5.4),
`electron.log` 94 líneas, `proxy.ndjson` 7 eventos; **vigilar el gap**
(la clasificación v19 se reabre solo si gap < 17,5 s; el gap (a) de v24
fue 17,539 s, mínimo de la serie). **Vigilar también el `device_id`**:
¿vuelve `07d4b22b…`, se mantiene `81763e0a…`, o aparece otro? Anotar el
valor truncado (8 hex) en el informe, sin más. Lección v20/v22: la
variable de la clave en 3.5.4 es `Y1` (no `e1`); re-localizar junto a
la PUBLIC KEY y verificar por sha (`933ad702`).
**Lección v22/v23/v24: NUNCA inspeccionar el asar con herramientas que
vuelquen contenido en bruto** — verificar literales solo con `grep -c` o
`cut` parcial.

### 2. Novena ventana feed + Clerk
Re-fetch de `latest.yml` / `latest-mac.yml` / manifiesto OTA +
K01/K02/K03/K07/K08/K09. ¿Sigue la 3.5.4? ¿Hay 3.5.5? ¿JWKS sin
rotación (10ª ventana)? ¿K07 estable? **Vigilar el `Last-Modified` de
K01/K02**: en v24 rompieron la oscilación entre las dos copias de
caché (K01 14:31:04 → 16:05:06 GMT, K02 14:56:43 → 16:05:08 GMT) —
¿se estabiliza la generación fresca o vuelve la oscilación? Si algo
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
parchear solo con evidencia. Pistas abiertas de v24: el
`device_id`/`install_id` (¿cambia de nuevo? ¿vuelve el anterior?);
el `Last-Modified` de K01/K02 (¿generación fresca estable?); la
estabilidad temporal de K03/K07/K08/K09 y de la 3.5.4.

## Reglas duras
- /tmp es un tmpfs de 512 MB: NUNCA extraer ni verificar ahí.
  Todo bajo `~/workspace/dexter-clon/`. ZIPs con `zipfile` en
  memoria. Primer plano en `muse.exec`, servidores locales con
  PID guardado (parar por PID exacto, NUNCA `pkill -f` con un
  patrón que coincida con la propia sesión), SE PARAN al final,
  puertos libres confirmados.
- Precisión total: cada cifra verificada con la tool real. Lo no
  verificado se marca NO VERIFICADO, nunca se inventa.
- NUNCA imprimir valores de secretos/tokens/keys (ni la clave
  fallback X-API-Key, ni la `pk_live_` de Clerk, ni el Cartesia).
  Al verificar literales con grep, usar patrones que no impriman
  el valor (p. ej. `grep -c` o `cut` parcial); si una salida
  muestra un valor, no copiarlo a ningún fichero ni informe.
- Al terminar la v25: `informe-v25.md`, `ENTRADA-v26.md`, README
  actualizado, ZIP `dexter-clon-backend-v25-20261206.zip` en
  `~/workspace/your_files/` con `unzip -t` limpio + md5, y
  v1–v24 intactos (md5 re-verificados).
