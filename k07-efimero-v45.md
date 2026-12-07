# K07 `/v1/client` en v45: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 01:10:00–01:10:17 UTC
(`feed-clerk-v45/K07-client.curl-body`). Base: `k07-efimero-v44.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`9f6e68f5c38e…` en v44 → `41258edae1b2…` en v45) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v44.**

## El cambio aparente

| Campo | v44 | v45 |
|---|---|---|
| `response.id` | `client_3N7jaRZ6SlWCjRpdtFmK7dMZLng` | `client_3N7l6r2cTVFVVDTrMMkVhWISXKv` |
| `response.created_at` | `1796605062117` | `1796605813640` |
| `response.updated_at` | `1796605062117` | `1796605813640` |
| Tamaño | 300 B | 300 B |

Cuerpo v45 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N7l6r2cTVFVVDTrMMkVhWISXKv","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796605813640,"updated_at":1796605813640},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v44** (verificado por comparación JSON normalizada con
`sort_keys=True`). Es el mismo comportamiento que
v25–v44 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

La cabecera `Authorization:` (JWT anónimo efímero del cliente)
queda redactada por el script (`redact-headers-v45.py`, lección
v33 aplicada por 12ª vez: K07, 1 línea; 0 `Authorization:` con
valor en ningún fichero — los `eyJ` del árbol son base64 dentro
del cuerpo del manifiesto OTA U03, igual que en v44).
