# K07 `/v1/client` en v47: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 01:46:00–01:47:00 UTC
(`feed-clerk-v47/K07-client.curl-body`). Base: `k07-efimero-v46.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`1af2c1759d0f…` en v46 → `793f5a4b10e9…` en v47) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v46.**

## El cambio aparente

| Campo | v46 | v47 |
|---|---|---|
| `response.id` | `client_3N7nkUjirqn1dRchd50KUSPSVdm` | `client_3N7pZRvfovqeseE5bE2qbMjunmS` |
| `response.created_at` | `1796607116070` | `1796608014943` |
| `response.updated_at` | `1796607116070` | `1796608014943` |
| Tamaño | 300 B | 300 B |

Cuerpo v47 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N7pZRvfovqeseE5bE2qbMjunmS","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796608014943,"updated_at":1796608014943},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v46** (verificado por comparación JSON normalizada con
`sort_keys=True`). Es el mismo comportamiento que
v25–v46 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

La cabecera `Authorization:` (JWT anónimo efímero del cliente)
queda redactada por el script (`redact-headers-v47.py`, lección
v33 aplicada: K07, 1 línea; 0 `Authorization:` con valor en ningún
fichero — los `eyJ` del árbol son base64 dentro del cuerpo del
manifiesto OTA U03, igual que en v46).
