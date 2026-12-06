# ENTRADA-v22 — siguiente bloque del clon Dexter (orden de javier: nunca parar hasta el clon idéntico)

Fecha: 2026-12-06. Estado: **v21 entregada y verificada** (101/101 tests;
router 305/305; 0 endpoints nuevos; pistas Pn() + AutoBlur enabled=false +
Retry-After/x-ratelimit cerradas con código literal; nota B178 con los 7
sub-paths /screen-watch/*; sesión packed 3.5.4 vs v20 sin regresión —
silencio 188,0–189,7 s, literal ≥189 s no establecido con certeza por
precisión de segundo del harness; feed + Clerk 5ª ventana sin cambios;
barrido completo de los 76 chunks del renderer; replay strict 272/3/3/18
sin regresión; Docker sigue bloqueado).
`server.py` md5 `17bb27b0…`, VERSION `dexter-clon-backend-v21`.
Leer antes: `informe-v21.md` entero, `revision-v21/informe-revision-v21.md`,
`cliente-local/sesion-v21/informe-sesion-v21.md`,
`feed-clerk-v21/informe-feed-clerk-v21.md`, `builder-pn-v21.md`,
`autoblur-enabled-v21.md`.

## Orden de impacto (atacar en este orden; si un bloque se cierra como imposible, documentarlo con evidencia y pasar al siguiente)

### 1. Sesión del cliente 3.5.4 contra el clon v21 (regresión de integración)
Como V18/V19/V20/V21: 180 s, feed `.../prod`, sin login. **Novedad
v21: ninguna de comportamiento (solo VERSION + nota B178).** Dos
pasadas (sin y con clave). Verificar: AutoBlur en frío sigue en 0
intentos, `access/status` 48 B, manifiesto OTA ×2, `ui-updates` 200
(body con `app_version` 3.5.4), `electron.log` 94 líneas,
`proxy.ndjson` 7 eventos; gap entre consultas (reapertura si cae
<17,5 s con la 2ª consulta fuera de su rango absoluto, ver
informe-v20.md §1). **Novedad de medición (informe-v21 §1): alargar
la ventana ~5 s o medir el silencio hasta la última línea Chromium**
para establecer el literal ≥189 s con certeza (en v21 quedó en
188,0–189,7 s por precisión de segundo de fin.txt). Sin regresión =
sin parche. Lección v20: la variable de la clave en 3.5.4 es `Y1`
(no `e1`); re-localizar junto a la PUBLIC KEY y verificar por sha
(`933ad702`).

### 2. Sexta ventana feed + Clerk
Re-fetch de `latest.yml` / `latest-mac.yml` / manifiesto OTA +
K01/K02/K03/K07/K08/K09. ¿Sigue la 3.5.4? ¿Hay 3.5.5? ¿JWKS sin
rotación (7ª ventana)? ¿K07 estable? Si algo cambia, parchear el clon.

### 3. Cierre del barrido: los 16 literales con comilla final + lazy chunks 3.5.3
El barrido v21 clasificó 16 literales como "colas de literales
cubiertos" que se resuelven quitando la comilla final, sin
re-verificarlos uno por uno. Verificar los 16: ¿alguno es una
llamada fetch real sin cubrir? Además: comparar los lazy chunks
3.5.3 (la novedad del enlace OBS en renderer se apoya en
`urls-render-353.txt` + index 3.5.3 — verificar chunk por chunk).
IDs por máximo numérico (B=269, C=7 libres siguientes: B270+, C08+);
verificar libres en los TRES ficheros antes de proponer.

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
parchear solo con evidencia. Pistas abiertas de v21: los 16
literales con comilla final (§3); el `settings.json` persistido
real (solo con perfil de usuario real); las respuestas reales de
los sub-paths `/screen-watch/*` (solo con sesión Clerk).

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
- Al terminar la v22: `informe-v22.md`, `ENTRADA-v23.md`, README
  actualizado, ZIP `dexter-clon-backend-v22-20261206.zip` en
  `~/workspace/your_files/` con `unzip -t` limpio + md5, y
  v1–v21 intactos (md5 re-verificados).
