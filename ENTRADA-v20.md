# ENTRADA-v20 — clon Dexter backend

**RECONSTRUIDO, no el backend real.** Orden permanente de javier
(2026-12-06 10:22 CET): "nunca te pares hasta tener el clon
idéntico". Después de cada versión, la siguiente arranca sola.

## Estado al empezar la v20

- v19 entregada: `~/workspace/your_files/dexter-clon-backend-v19-20261206.zip`
  (tests 99/99, `server.py` md5 `bfcee7752d3dbb45da8ef08cd549aa9b`,
  sha256 `46a2a309…`, router 303/303).
- Replay: strict 272/3/3/18, dev 114/3/161/18 (sin cambios desde
  v11; U01a diverge solo porque la referencia del sondeo es la
  3.5.3 desactualizada).
- AutoBlur B265–B268 registrados en spec + router + estado como
  `sin_implementar` (sin handler, 404 NestJS deliberado; ver
  informe-v19.md §2.4 y §4, lecciones C-TOTALES y colisión
  B100–B103).

## Lecciones de v19 (aplicar siempre)

1. **IDs por máximo numérico, no lexicográfico**: `"B99" > "B264"`
   como cadena. Antes de asignar un ID nuevo, contar B01–B264 y
   verificar que el ID propuesto está libre en los TRES ficheros
   (router, spec, estado).
2. **Recomputar `totales` desde la lista** al editar ficheros de
   endpoints; nunca parchear los contadores a mano (C-TOTALES:
   el router llevaba 289 desactualizado desde v2).
3. **Copiar los resultados del replay a su archivo de versión
   ANTES de re-ejecutar el replay** (en v19 se sobrescribió
   `resultados-replay-v18.json`; se restauró desde el ZIP v18).

## Bloques para v20 (en orden de impacto)

### 1. Sesión del cliente 3.5.4 contra el clon v19
La sesión v19 usó el 3.5.3. Ejecutar la copia packed de la 3.5.4
(extraída en `cliente-354/`, `main.js` md5 `d1f5f4c9…`) contra el
clon v19, 180 s, dos pasadas (sin y con clave). Verificar: el
comportamiento de AutoBlur en frío (se espera que el cliente no
intente nada sin `enabled` — si intenta B265 sin clave, anotar
la respuesta del clon); `access/status` 48 B, manifiesto OTA ×2,
`ui-updates` 200, silencio ≥189 s, `electron.log` 113 líneas,
`proxy.ndjson` 7 eventos; gap entre consultas (reapertura si
cae <17,5 s con la 2ª consulta fuera de su rango absoluto, ver
informe-v19.md §1). Sin regresión = sin parche.

### 2. Variantes Mac de 3.5.4 (zip + arm64)
Descargar `latest-mac.yml` ya cubre x64 (DMG verificado sha512
en v19). Descargar la variante zip (si existe en el feed) y la
arm64 (si existe URL), verificar sha512 contra los yml y
comparar `main.js` (debe ser el mismo md5 `d1f5f4c9…`).

### 3. Cuarta ventana feed + Clerk
Re-fetch de `latest.yml` / `latest-mac.yml` / manifiesto OTA +
K01/K02/K03/K07/K08/K09. ¿Sigue la 3.5.4? ¿JWKS sin rotación
(5ª ventana)? ¿K07 estable? Si algo cambia, parchear el clon.

### 4. AutoBlur real — SOLO con la cuenta de javier
Si javier aporta su sesión Clerk firmada: sondar `POST
/v1/auto-blur/session/start` real (detect_url, sampling, limits,
meter), implementar B265–B268 con los cuerpos reales + relay de
detección. SIN su cuenta: documentar el bloqueo con evidencia y
pasar al siguiente bloque. Nunca usar credenciales que no haya
dado él.

### 5. Bloques permanentes (documentados como bloqueados)
- **Clerk login real**: solo con la cuenta de javier.
- **Docker**: `compose up` imposible en esta VM (setns
  bloqueado); ver `docker/README-docker.md`.
- **Voz real STT/TTS** (OpenAI/Inworld/xAI): solo con sus
  claves por variables de entorno.
- **Línea 429**: CERRADA en v16 (no tercer intento sin orden
  expresa de javier de escalar volumen o fijar una instancia).
- **C02/C04**: aprobación expirada desde v17/v18; no reintentar
  sin aprobación nueva.

### 6. Todo lo demás que acerque al original, en orden de impacto
Cualquier endpoint, cabecera o comportamiento nuevo que aparezca
en el cliente 3.5.4 o en el feed: verificar con la tool real y
parchear solo con evidencia.

## Reglas duras
- /tmp es un tmpfs de 512 MB: NUNCA extraer ni verificar ahí.
  Todo bajo `~/workspace/dexter-clon/`. ZIPs con `zipfile` en
  memoria. Primer plano en `muse.exec`, servidores locales con
  PID guardado, SE PARAN al final, puertos libres confirmados.
- Precisión total: cada cifra verificada con la tool real. Lo no
  verificado se marca NO VERIFICADO, nunca se inventa.
- NUNCA imprimir valores de secretos/tokens/keys (ni la clave
  fallback X-API-Key, ni la `pk_live_` de Clerk, ni el Cartesia).
- Al terminar la v20: `informe-v20.md`, `ENTRADA-v21.md`, README
  actualizado, ZIP `dexter-clon-backend-v20-20261206.zip` en
  `~/workspace/your_files/` con `unzip -t` limpio + md5, y
  v1–v19 intactos (md5 re-verificados).
