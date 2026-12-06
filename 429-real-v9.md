# 429 real — intento de observación (bloque 1, v9)

**Fecha:** 2026-12-06, ráfaga 11:30:26–11:30:32 UTC (12:30:26–12:30:32 CET).
**Veredicto en una línea: 429 NO OBSERVADA — 10 peticiones, 8×401 + 2×sin respuesta, el bucket nunca se agotó (remaining mínimo 4, reset siempre 60).**

## 1. Método (réplica exacta del sondeo)

- Objetivo: `POST https://dexter-backend-prod.up.railway.app/v1/stream-manager/scan` (B113, límite observado 6, x-ratelimit-v8.md §3).
- Cabeceras: las mismas de `sondeo.py` (`HEADERS_BASE`): `X-API-Key` fallback extraída de `main.js` solo a memoria (valor nunca impreso ni guardado), `X-Client-Timezone: Europe/Madrid`, `X-Client-Type: desktop`, `X-Client-Platform: linux`, `X-Client-Version: 3.5.3`, `Accept: application/json`, `User-Agent: Dexter/3.5.3 (Electron 30.5.1; Linux x86_64)`, `Content-Type: application/json`. Sin Bearer, sin `Origin`.
- Cuerpo: `{}` (2 B) — el que usó el sondeo para B113: el contrato v8 (`contrato.json`, B113) declara `request_body.formato = "JSON: objeto construido por el llamador; campos no visibles en el call site"` con `campos: []`, y `build_body()` del sondeo construye `{}` para ese caso. Reutilizado exactamente.
- Ráfaga: 10 peticiones secuenciales sin pausa entre ellas (duración total 5,261 s), sin reintentos, sin tocar ningún otro endpoint. Parada por límite (10ª petición), no por 429.
- Script: `429-real-v9/rafaga-b113.py` (ejecutado en primer plano). Crudos por petición en `429-real-v9/reqNN.{status,body,headers,meta}` + `429-real-v9/resumen.json`.

## 2. Las 10 respuestas

| # | Hora (Date, GMT) | Status | Cuerpo | `x-ratelimit-limit` | `remaining` | `reset` | Edge (`x-railway-edge` / `x-hikari-trace`) | `x-request-id` | ms |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 11:30:28 | 401 | `{"ok":false,"error":"Not authenticated"}` (40 B) | 6 | 5 | 60 | mia1 / `mia1.0twb` | `5f8fffd4-80a7-4c09-97f6-57c18def825b` | 741 |
| 2 | — | SIN RESPUESTA | — (0 B) | — | — | — | — | — | 578 |
| 3 | 11:30:29 | 401 | idéntico 40 B | 6 | 5 | 60 | ord1 / `ord1.zmv5` | `1e5ae55e-f3e4-4529-8dc8-020af93af3eb` | 472 |
| 4 | 11:30:29 | 401 | idéntico 40 B | 6 | 4 | 60 | ord1 / `ord1.x8wt` | `6dc22e71-68f3-4d6c-916a-801b40d8a2f6` | 467 |
| 5 | 11:30:30 | 401 | idéntico 40 B | 6 | 5 | 60 | iad1 / `iad1.fp5t` | `7486632d-ac9c-40ab-984b-8c34b960b58f` | 570 |
| 6 | 11:30:30 | 401 | idéntico 40 B | 6 | 5 | 60 | lax1 / `lax1.z1hw` | `4ee9e5a3-1b1d-4ae1-83ea-8ef43c2b0ce1` | 548 |
| 7 | 11:30:31 | 401 | idéntico 40 B | 6 | 5 | 60 | ord1 / `ord1.x8wt` | `ce760514-8b87-4201-adfd-8b52ccd3767c` | 378 |
| 8 | 11:30:31 | 401 | idéntico 40 B | 6 | 5 | 60 | lax1 / `lax1.sx7j` | `bb726de0-220c-4d39-a436-f8fb344ec38b` | 479 |
| 9 | — | SIN RESPUESTA | — (0 B) | — | — | — | — | — | 509 |
| 10 | 11:30:32 | 401 | idéntico 40 B | 6 | 5 | 60 | jfk1 / `jfk1.48ys` | `08604574-6400-4633-a46f-f1136edb9e43` | 505 |

- Cuerpo de las 8 respuestas 401: byte-idéntico al del sondeo B113 — sha256 `6a18b1b897759a4df3c5fceb7005bffc8ebdebb8c9cddc0c6d5ce90d60581bfe`, el mismo `body_sha256` de `resultados.json` (B113). 40 B, `{"ok":false,"error":"Not authenticated"}`.
- Cabeceras completas de cada respuesta 401 (idénticas en estructura a las del sondeo): `access-control-allow-credentials: true`, `access-control-expose-headers: X-Request-Id, X-API-Version`, `Content-Type: application/json; charset=utf-8`, `Server: railway-hikari`, `vary: Origin`, `x-api-version: v1`, `x-railway-request-id: <único por petición>`, `Content-Length: 40`, `Connection: close`. Ficheros crudos: `429-real-v9/reqNN.headers`.
- Peticiones 2 y 9: **sin respuesta TCP** — `RemoteDisconnected: Remote end closed connection without response` (urllib). Cuerpo 0 B, sin cabeceras. No es un 429 (no hay status ni cuerpo), y se desconoce si llegaron a contar contra algún bucket. NO se reintentaron (el límite duro es 10 peticiones en total; ambas cuentan como peticiones enviadas).

## 3. Qué pasó al (no) agotar el bucket

El bucket **nunca se agotó**: `remaining` mínimo observado = **4** (petición 4), y `reset` = **60 en las 8 respuestas** (ventana fresca en cada hit).

La explicación está en el reparto por edge/instancia:

- Las 8 respuestas llegaron desde **5 edges distintos**: mia1 (1), ord1 (3), iad1 (1), lax1 (2), jfk1 (1). El balanceador reparte cada petición entre edges/instancias, y cada instancia parece llevar su propio bucket (hipótesis H1b de x-ratelimit-v8.md §4.2, ya compatible con los datos del sondeo).
- El único par que acumuló en el mismo bucket fue req 3 → req 4 (ord1, mismo segundo): `remaining` 5 → 4, `reset` 60 en ambas (elapsed entero 0 s, coherente con ventana fija 60 s).
- La prueba de que hay más de un bucket detrás del mismo edge: req 7 llegó a ord1 (mismo `x-hikari-trace` `ord1.x8wt` que req 4) solo ~2 s después de req 4, y sin embargo devolvió `remaining: 5, reset: 60` — ventana fresca, no la continuación 3/58 que exigiría un único bucket por edge. O el trace no identifica instancia, o hay varias instancias detrás de ord1. En cualquier caso, **10 peticiones de un solo cliente no bastan para acumular 6 hits en un mismo bucket**: el máximo acumulado en un bucket fue 2 (req 3+4).

Consecuencia: con este diseño (límite 6 por bucket de instancia, balanceo entre ≥5 edges), observar una 429 exigiría o bien muchas más peticiones (decenas, fuera del límite de este bloque), o bien fijar el tráfico en una sola instancia — y no existe ninguna cabecera de afinidad observada (`x-railway-edge` es de respuesta, no de petición). **No se intentó nada de eso: fuera de la orden.**

## 4. Veredicto

- **429 real: NO OBSERVADA.** 0/10 en esta ráfaga; 0/296 en el sondeo + 0/10 aquí = 0/306 respuestas del backend real en total.
- Forma del cuerpo 429 (`retry_after_ms`, `reason`): sigue siendo **inferida del cliente** (B87, `ATe`), **NO VERIFICADA** contra el servidor.
- Umbral de disparo y comportamiento al agotar un bucket: **NO VERIFICADO**.
- Dato nuevo: el límite 6 de B113 se **re-confirma** (las 8 respuestas llevan `x-ratelimit-limit: 6`), y la ventana fresca (`remaining 5 / reset 60`) se reproduce en 7/8 hits. El reparto multi-edge/multi-instancia explica por qué el bucket no se agota con 10 peticiones.

## 5. Parche propuesto para el clon

**NINGUNO.** Sin una 429 observada, no hay umbral ni cuerpo que implementar; la decisión de v8 (no implementar 429, x-ratelimit-v8.md §6) **se mantiene**. No se propone cambiar `RATELIMIT_LIMITS` (el 6 de B113 queda re-confirmado) ni el mecanismo de ventana fija (coherente con lo observado: 5→4 en hits consecutivos al mismo bucket, reset 60).

Nota para el coordinador: el reparto por instancia observado aquí es un límite de fidelidad adicional del clon (un solo proceso = un solo bucket por patrón): bajo tráfico real, el clon agotaría su bucket de B113 a los 6 hits mientras que el real reparte. No es corregible sin replicar el balanceo multi-instancia; se deja anotado como divergencia conocida, NO VERIFICADA en su magnitud (haría falta medir cuántas instancias hay por edge, fuera de este bloque).

## 6. Estado del trabajo

- `server.py` y ningún archivo compartido editados (solo lectura de `informe-v8.md`, `x-ratelimit-v8.md`, `ENTRADA-v9.md`, contrato y sondeo). v1–v8 y captura-total intactos (no modificados).
- Archivos escritos (únicamente): `~/workspace/dexter-clon/429-real-v9.md` (este informe), `~/workspace/dexter-clon/429-real-v9/rafaga-b113.py`, `~/workspace/dexter-clon/429-real-v9/reqNN.{status,body,headers,meta}` (×10), `~/workspace/dexter-clon/429-real-v9/resumen.json`.
- Ningún secreto/token/key impreso ni guardado en ningún archivo (la X-API-Key fallback solo existió en memoria del proceso, como en el sondeo).
- Total de peticiones al endpoint: **10** (límite duro respetado). Ningún otro endpoint tocado. Ningún reintento.
