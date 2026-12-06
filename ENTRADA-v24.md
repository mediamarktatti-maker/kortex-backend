# ENTRADA-v24 — siguiente bloque del clon Dexter (orden de javier: nunca parar hasta el clon idéntico)

Fecha: 2026-12-06. Estado: **v23 entregada y verificada** (103/103 tests;
router 305/305; 0 endpoints nuevos; colas de v21 §2.3 verificadas una por
una — 135 contextos, precisiones fijadas en notas B232/B233, B250, B114,
B98; sesión packed 3.5.4 vs v22 sin regresión de comportamiento, con el
matiz de medida del silencio ≥189 s no establecido en v23 por jitter de
arranque ([188,14, 189,14] s (a) / [187,51, 188,51] s por fin.txt, cero
peticiones tras el último POST en toda la ventana de 185 s); feed + Clerk
7ª ventana sin cambios; replay strict 272/3/3/18 sin regresión; Docker
sigue bloqueado).
`server.py` md5 `c1e99a80…`, VERSION `dexter-clon-backend-v23`.
Leer antes: `informe-v23.md` entero, `revision-v23/informe-revision-v23.md`,
`cliente-local/sesion-v23/informe-sesion-v23.md`,
`feed-clerk-v23/informe-feed-clerk-v23.md`, `cierre-barrido-v23.md`.

## Orden de impacto (atacar en este orden; si un bloque se cierra como imposible, documentarlo con evidencia y pasar al siguiente)

### 1. Sesión del cliente 3.5.4 contra el clon v23, con DUR=190 (regresión de integración)
Como V18/V19/V20/V21/V22/V23: 180 s, feed `.../prod`, sin login. **Novedad
v23: ninguna de comportamiento (solo VERSION + notas del spec). Novedad
del harness: DUR 185 → 190 s** para restablecer ~5 s de margen en el
método fin.txt del literal ≥189 s (propuesta de v23 §1, por el jitter de
arranque: el último POST cayó en +9,347 s / +10,089 s en v23 frente a
+8,313 s / +7,470 s en v22). Dos pasadas (sin y con clave). Verificar:
AutoBlur en frío sigue en 0 intentos, `access/status` 48 B, manifiesto
OTA ×2, `ui-updates` 200 (body con `app_version` 3.5.4), `electron.log`
94 líneas, `proxy.ndjson` 7 eventos; gap entre consultas (reapertura si
cae <17,5 s con la 2ª consulta fuera de su rango absoluto, ver
informe-v20.md §1). **Decidir además la propuesta de v23 §1**: re-baselinar
el rango absoluto de la 2ª consulta (p. ej. 25,54–28,10 s, con las
medidas v23 de +27,285 s / +28,062 s) o ponderar el gap como criterio
principal, ya que la 2ª absoluta deriva con la 1ª por jitter de arranque.
Lección v20/v22: la variable de la clave en 3.5.4 es `Y1` (no `e1`);
re-localizar junto a la PUBLIC KEY y verificar por sha (`933ad702`).
**Lección v22/v23: NUNCA inspeccionar el asar con herramientas que
vuelquen contenido en bruto** — verificar literales solo con `grep -c` o
`cut` parcial.

### 2. Octava ventana feed + Clerk
Re-fetch de `latest.yml` / `latest-mac.yml` / manifiesto OTA +
K01/K02/K03/K07/K08/K09. ¿Sigue la 3.5.4? ¿Hay 3.5.5? ¿JWKS sin
rotación (9ª ventana)? ¿K07 estable? Si algo cambia, parchear el clon.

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
parchear solo con evidencia. Pistas abiertas de v23: el `settings.json`
persistido real (solo con perfil de usuario real); las respuestas
reales de los sub-paths `/screen-watch/*` (solo con sesión Clerk);
la estabilidad temporal de K03/K07/K08/K09 y de la 3.5.4.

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
- Al terminar la v24: `informe-v24.md`, `ENTRADA-v25.md`, README
  actualizado, ZIP `dexter-clon-backend-v24-20261206.zip` en
  `~/workspace/your_files/` con `unzip -t` limpio + md5, y
  v1–v23 intactos (md5 re-verificados).
