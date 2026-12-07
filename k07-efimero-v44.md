# K07 `/v1/client` en v44: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 00:57:28–00:57:46 UTC
(`feed-clerk-v44/K07-client.curl-body`). Base: `k07-efimero-v43.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`90f30c0e9eeb…` en v43 → `9f6e68f5c38e…` en v44) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v43.**

## El cambio aparente

| Campo | v43 | v44 |
|---|---|---|
| `response.id` | `client_3N7gQ2AVjZ6G29Ig2XtyPUyUrXS` | `client_3N7jaRZ6SlWCjRpdtFmK7dMZLng` |
| `response.created_at` | `1796603499901` | `1796605062117` |
| `response.updated_at` | `1796603499901` | `1796605062117` |
| Tamaño | 300 B | 300 B |

Cuerpo v44 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N7jaRZ6SlWCjRpdtFmK7dMZLng","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796605062117,"updated_at":1796605062117},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v43** (verificado por comparación JSON normalizada con
`sort_keys=True`). Es el mismo comportamiento que
v25–v43 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

La cabecera `Authorization:` (JWT anónimo efímero del cliente)
queda redactada por el script (`redact-headers-v44.py`, lección
v33 aplicada por 11ª vez: K07, 1 línea; 0 `Authorization:` con
valor en ningún fichero — los `eyJ` del árbol son base64 dentro
del cuerpo del manifiesto OTA U03, igual que en v43).
