# Parches propuestos — cliente Dexter 3.5.4 (BORRADOR, no aplicado)

**RECONSTRUIDO, no el backend real.** Borrador del trabajador del BLOQUE 2
de la v19. Los ficheros de producción del clon (`server.py`,
`endpoints-estado.json`, `spec/`, `datos/`) **NO se han tocado**. El
coordinador decide y aplica. Detalle completo en
`informe-cliente-354.md`.

## P1 — spec: 4 endpoints nuevos B100–B103 (APLICAR)

Añadir a `spec/endpoints.json` las 4 entradas de
`spec-draft/endpoints-auto-blur.json` (ids B100–B103, grupo `backend`,
estado `inferido`, base `https://dexter-backend-prod.up.railway.app/v1`).
Son literales exactos del `main.js` 3.5.4 (líneas 52112/52123/52127/52131);
ninguno existe en 3.5.3. Formato verificado con `python3 -m json.tool`.

Resumen del contrato (inferido solo del cliente; respuesta real NUNCA
observada):

| ID | Método / ruta | Auth | Body | Respuesta leída por el cliente |
|---|---|---|---|---|
| B100 | POST `/auto-blur/session/start` | X-API-Key (fallback) + Bearer Clerk | `{sensitivity, client_version, platform}` | `{session_id, detect_url, warm_url?, sampling?, limits?, meter?}` |
| B101 | POST `/auto-blur/session/end` | igual | `{session_id, reason}` | ignorada (best-effort) |
| B102 | GET `/auto-blur/status` | igual | — | `{notice_accepted, meter{left_s, grace_left_s}, bought_left_s, resets_at}` |
| B103 | POST `/auto-blur/notice` | igual | `{}` | igual que B102, con `noticeAccepted:true` forzado |

Mapa de errores del cliente (`Jz`, `main.js:52040`): 404 `no_backend`;
401 → reintento con token fresco, luego `not_signed_in`; 402
`plan_limit` → `auto_blur_exhausted` / `auto_blur_trial_used`
(out-of-hours); 403 `AUTO_BLUR_OFF`; 409 `AUTO_BLUR_SESSION_ENDED`
(`replaced` → stop, resto → restart); 429 `rate_limited` (retry);
502 `DETECTOR_UNAVAILABLE` (retry); 503 `not_configured` (stop);
400/413/415 `bad_request` (retry).

## P2 — endpoints-estado.json: 4 entradas B100–B103 (APLICAR)

Añadir a `endpoints-estado.json` las 4 entradas de
`spec-draft/endpoints-estado-auto-blur.json`:

```json
{"id": "B100", "grupo": "backend", "metodo": "POST", "ruta": "/auto-blur/session/start", "estado": "inferido", "implementacion": "sin_implementar", "local": false}
{"id": "B101", "grupo": "backend", "metodo": "POST", "ruta": "/auto-blur/session/end", "estado": "inferido", "implementacion": "sin_implementar", "local": false}
{"id": "B102", "grupo": "backend", "metodo": "GET", "ruta": "/auto-blur/status", "estado": "inferido", "implementacion": "sin_implementar", "local": false}
{"id": "B103", "grupo": "backend", "metodo": "POST", "ruta": "/auto-blur/notice", "estado": "inferido", "implementacion": "sin_implementar", "local": false}
```

Notas de decisión (para el coordinador):

- `implementacion: "sin_implementar"` es un valor **nuevo**: hoy no hay
  ningún endpoint HTTP de backend con `local: false` (los 299 actuales
  son todos locales o no-HTTP). Si el coordinador prefiere no ampliar
  el vocabulario, alternativa: dejar las 4 entradas fuera de
  `endpoints-estado.json` hasta tener una respuesta real que
  implementar, y registrar solo la spec (P1).
- El `resumen` de `endpoints-estado.json` pasaría de 299 a 303
  endpoints (backend 274 → 278, inferido 179 → 183). Actualizarlo al
  aplicar.
- IDs B100–B103: el máximo backend actual es B99; no hay colisión.

## P3 — server.py: SIN CAMBIO (propuesta explícita: no inventar)

**No se propone ningún handler nuevo.** Motivo: no existe ninguna
respuesta real observada de estos 4 endpoints (ni tráfico v3, ni
sondeo: exigen sesión Clerk firmada). Implementar un 200 inventado
violaría la regla de precisión del clon. Hoy el clon ya responde a
estas rutas con el 404 NestJS del fall-through, que es exactamente la
rama `no_backend` que el cliente maneja (`Jz`: 404 → auto-blur
apagado). Esa es la conducta correcta hasta tener una muestra real.

Lo que falta para poder implementar P3 de verdad (bloque futuro):

1. Sesión Clerk firmada de javier → `POST /v1/auto-blur/session/start`
   real y guardar la respuesta (detect_url, sampling, limits, meter).
2. Con esa respuesta, implementar B100–B103 en `server.py` con los
   cuerpos reales, y el relay de detección (URL la da el backend en
   `detect_url`; host hoy desconocido — puede ser el propio backend u
   otro host de detector).
3. Re-sondear B102/B103 y el mapa de errores 402/403/409 con la sesión
   real.

## P4 — resto del contrato: SIN CAMBIO

- Feed R2 / updater: sin cambio (feed sigue 3.5.4, manifiesto OTA sigue
  3.3.7, `app-update.yml` byte-idéntico). Nada que parchear en U01–U04.
- Puerta X-API-Key: sin cambio (misma clave fallback, mismo literal de
  14 caracteres, sha256 verificado idéntico; la 3.5.4 añade 2 referencias
  más a la misma base y 3 usos más del header, pero la puerta es la
  misma). Nada que parchear.
- R01/R02 (realtime OpenAI/xAI), T02 (Sentry), `access/status`,
  `ui-updates`: call sites semánticamente idénticos (solo renombrado
  de identificadores del re-bundle). Nada que parchear.
- El relay de detección (`POST <detect_url>?session=…&sensitivity=…`,
  warm `GET <warmPath>`, respuesta `{boxes, count, at_least, presence,
  nsfw, refusal, meter}`) NO es una ruta fija del backend: la URL la
  entrega el backend en cada sesión. No se registra como endpoint
  fijo; queda documentado en el informe §5.

## Verificación del borrador

- `spec-draft/endpoints-auto-blur.json`: `python3 -m json.tool` OK.
- `spec-draft/endpoints-estado-auto-blur.json`: `python3 -m json.tool` OK.
- Ningún fichero de producción modificado en este bloque (verificado:
  `server.py`, `endpoints-estado.json`, `spec/`, `datos/` intactos;
  trabajo solo bajo `cliente-354/`).
