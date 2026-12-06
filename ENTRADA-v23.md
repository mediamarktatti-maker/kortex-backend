# ENTRADA-v23 — siguiente bloque del clon Dexter (orden de javier: nunca parar hasta el clon idéntico)

Fecha: 2026-12-06. Estado: **v22 entregada y verificada** (102/102 tests;
router 305/305; 0 endpoints nuevos; 16 literales con comilla final
verificados uno por uno + lazy chunks 3.5.3 comparados chunk por chunk;
corrección obsproject (pre-existe en 3.5.3, solo composite-blur.1780 es
nuevo); silencio ≥189 s CERRADO con ventana de 185 s ([189,26, 190,26] s
(a) / [190,55, 191,55] s (b)); sesión packed 3.5.4 vs v21 sin regresión;
feed + Clerk 6ª ventana sin cambios; replay strict 272/3/3/18 sin
regresión; Docker sigue bloqueado).
`server.py` md5 `702690c5…`, VERSION `dexter-clon-backend-v22`.
Leer antes: `informe-v22.md` entero, `revision-v22/informe-revision-v22.md`,
`cliente-local/sesion-v22/informe-sesion-v22.md`,
`feed-clerk-v22/informe-feed-clerk-v22.md`, `cierre-barrido-v22.md`.

## Orden de impacto (atacar en este orden; si un bloque se cierra como imposible, documentarlo con evidencia y pasar al siguiente)

### 1. Sesión del cliente 3.5.4 contra el clon v22 (regresión de integración)
Como V18/V19/V20/V21/V22: 180 s, feed `.../prod`, sin login. **Novedad
v22: ninguna de comportamiento (solo VERSION + notas B91/B72).** Dos
pasadas (sin y con clave). Verificar: AutoBlur en frío sigue en 0
intentos, `access/status` 48 B, manifiesto OTA ×2, `ui-updates` 200
(body con `app_version` 3.5.4), `electron.log` 94 líneas,
`proxy.ndjson` 7 eventos; gap entre consultas (reapertura si cae
<17,5 s con la 2ª consulta fuera de su rango absoluto, ver
informe-v20.md §1). Ventana de 185 s (DUR=185) para el silencio, como
en v22. Lección v20/v22: la variable de la clave en 3.5.4 es `Y1`
(no `e1`); re-localizar junto a la PUBLIC KEY y verificar por sha
(`933ad702`). **Lección v22: NUNCA inspeccionar el asar con
herramientas que vuelquen contenido en bruto** — verificar literales
solo con `grep -c` o `cut` parcial (un fragmento de 3 caracteres de
la clave apareció en una salida intermedia del bloque 1; se borró en
el acto y no quedó en ningún fichero, pero no debe repetirse).

### 2. Séptima ventana feed + Clerk
Re-fetch de `latest.yml` / `latest-mac.yml` / manifiesto OTA +
K01/K02/K03/K07/K08/K09. ¿Sigue la 3.5.4? ¿Hay 3.5.5? ¿JWKS sin
rotación (8ª ventana)? ¿K07 estable? Si algo cambia, parchear el clon.

### 3. Cierre del barrido, segunda parte: las demás colas de v21 §2.3
v22 cerró los 16 literales con comilla final y los lazy chunks 3.5.3.
Quedan clasificadas pero no re-verificadas una por una: los internos
del SDK Clerk (región clerk-js L6573–6581: `/checkouts"`,
`/external_accounts"`, `/payment_sources"`, `/sessions"`,
`/sign_ins"`, `/sign_ups"`, `/totp"`, `/products"`, `/create"`,
`/settings'`, `/settings\``, `/settings":`), las colas de literales
cubiertos (`/create"`, `/all"`, `/draft"`, `/did"`, `/claimable"`,
`/prep"`, `/state"`, `/preferences"`, `/samples"`, `/runs"`,
`/scores"`, `/account"`, `/report"`, `/tool-log"`, `/transcribe"`,
`/usage"`, `/summarize"`, `/obs-summary"`, `/stream-stats"`,
`/settings"`), la allowlist `XLe`, los artefactos RegExp, los 14
webp de `/game/shoot-dexter/*`, el `/api` de Sentry (L756) y los bare
de navegación. Verificarlos uno por uno con contexto de código
literal, igual que los 16 de v22. IDs por máximo numérico (B=269, C=7
libres siguientes: B270+, C08+); verificar libres en los TRES
ficheros antes de proponer.

### 4. AutoBlur / B269 / C07 / sub-paths screen-watch reales — SOLO con la cuenta de javier
Si javier aporta su sesión Clerk firmada: sondar `POST
/v1/auto-blur/session/start`, `POST /v1/billing/blur-hours`, `GET
/v1/commerce/products` y los 7 sub-paths `/screen-watch/*` reales e
implementar B265–B269 + C07 + B178 con los cuerpos reales (+ relay
de detección AutoBlur + `settings.json` persistido real). SIN su
cuenta: documentar el bloqueo con evidencia y pasar al siguiente
bloque. Nunca usar credenciales que no haya dado él.

### 5. Bloques permanentes (documentados como bloqueados)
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

### 6. Todo lo demás que acerque al original, en orden de impacto
Cualquier endpoint, cabecera o comportamiento nuevo que aparezca
en el cliente 3.5.4 o en el feed: verificar con la tool real y
parchear solo con evidencia. Pistas abiertas de v22: las demás colas
de v21 §2.3 (§3); el `settings.json` persistido real (solo con perfil
de usuario real); las respuestas reales de los sub-paths
`/screen-watch/*` (solo con sesión Clerk).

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
- Al terminar la v23: `informe-v23.md`, `ENTRADA-v24.md`, README
  actualizado, ZIP `dexter-clon-backend-v23-20261206.zip` en
  `~/workspace/your_files/` con `unzip -t` limpio + md5, y
  v1–v22 intactos (md5 re-verificados).
