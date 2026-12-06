# ENTRADA-v21 — siguiente bloque del clon Dexter (orden de javier: nunca parar hasta el clon idéntico)

Fecha: 2026-12-06. Estado: **v20 entregada y verificada** (100/100 tests;
router 305/305; B269 + C07 registrados sin handler; sesión packed 3.5.4
vs v19 sin regresión; variantes Mac 3.5.4 sha512 4/4 con main.js idéntico;
feed + Clerk 4ª ventana sin cambios; Docker sigue bloqueado; replay
strict 272/3/3/18 sin regresión).
`server.py` md5 `c4560865…`, VERSION `dexter-clon-backend-v20`.
Leer antes: `informe-v20.md` entero, `revision-v20/informe-revision-v20.md`,
`cliente-local/sesion-v20/informe-sesion-v20.md`.

## Orden de impacto (atacar en este orden; si un bloque se cierra como imposible, documentarlo con evidencia y pasar al siguiente)

### 1. Sesión del cliente 3.5.4 contra el clon v20 (regresión de integración)
Como V18/V19/V20: 180 s, feed `.../prod`, sin login. **Novedad
v20: el clon registra B269/C07 (sin handler).** Dos pasadas (sin y
con clave). Verificar: AutoBlur en frío sigue en 0 intentos,
`access/status` 48 B, manifiesto OTA ×2, `ui-updates` 200 (body con
`app_version` 3.5.4), silencio ≥189 s, `electron.log` 94 líneas
(nueva referencia 3.5.4, no 113), `proxy.ndjson` 7 eventos; gap entre
consultas (reapertura si cae <17,5 s con la 2ª consulta fuera de su
rango absoluto, ver informe-v20.md §1). Sin regresión = sin parche.
Lección v20: la variable de la clave en 3.5.4 es `Y1` (no `e1`);
re-localizar junto a la PUBLIC KEY y verificar por sha (`933ad702`).

### 2. Quinta ventana feed + Clerk
Re-fetch de `latest.yml` / `latest-mac.yml` / manifiesto OTA +
K01/K02/K03/K07/K08/K09. ¿Sigue la 3.5.4? ¿Hay 3.5.5? ¿JWKS sin
rotación (6ª ventana)? ¿K07 estable? Si algo cambia, parchear el clon.

### 3. Barrido de cobertura del renderer 3.5.4, segunda pasada
El barrido v20 cubrió main.js (3/3) y renderer (6/6 en `/v1/`,
137/159 fuera). Re-barrer el renderer buscando llamadas fetch
nuevas que el primer barrido clasificó como UI (revisar
`/chat/moderation/*`, `/analytics/streams`, allowlist `XLe`) y
cualquier literal `/v1/` en chunks lazy no cargados en el barrido.
IDs por máximo numérico (B=269, C=7 libres siguientes: B270+, C08+);
verificar libres en los TRES ficheros antes de proponer.

### 4. AutoBlur / B269 / C07 reales — SOLO con la cuenta de javier
Si javier aporta su sesión Clerk firmada: sondar `POST
/v1/auto-blur/session/start`, `POST /v1/billing/blur-hours` y `GET
/v1/commerce/products` reales e implementar B265–B269 + C07 con los
cuerpos reales (+ relay de detección AutoBlur). SIN su cuenta:
documentar el bloqueo con evidencia y pasar al siguiente bloque.
Nunca usar credenciales que no haya dado él.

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
parchear solo con evidencia. Pistas abiertas de v20: contenido
exacto del builder `Pn()` (compartido por billing y
`access/status`); default en frío del flag `enabled` de AutoBlur;
`Retry-After: 0`, `x-ratelimit: 0` (¿valores reales o placeholder?).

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
- Al terminar la v21: `informe-v21.md`, `ENTRADA-v22.md`, README
  actualizado, ZIP `dexter-clon-backend-v21-20261206.zip` en
  `~/workspace/your_files/` con `unzip -t` limpio + md5, y
  v1–v20 intactos (md5 re-verificados).
