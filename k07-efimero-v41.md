# K07 `/v1/client` en v41: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-06, ventana 23:21:36–23:21:51 UTC
(`feed-clerk-v41/K07-client.curl-body`). Base: `k07-efimero-v40.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`292e7ecba87e…` en v40 → `5b3d51988f8c…` en v41) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v40.**

## El cambio aparente

| Campo | v40 | v41 |
|---|---|---|
| `response.id` | `client_3N7VjCBEKifLApJJ81EVO4xiadf` | `client_3N7XvGWcGFxZGbEhwlZv8Qp1rUU` |
| `response.created_at` | `1796598225343` | `1796599307792` |
| `response.updated_at` | `1796598225343` | `1796599307792` |
| Tamaño | 300 B | 300 B |

Cuerpo v41 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N7XvGWcGFxZGbEhwlZv8Qp1rUU","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796599307792,"updated_at":1796599307792},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v40** (verificado por comparación JSON normalizada con
`sort_keys=True`). Es el mismo comportamiento que
v25–v40 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

La cabecera `Authorization:` (JWT anónimo efímero del cliente)
queda redactada por el script (`redact-headers-v41.py`, lección
v33 aplicada por 8ª vez: K07, 1 línea; 0 `Authorization:` con
valor en ningún fichero — los 2 únicos `eyJ` del árbol son base64
dentro del cuerpo del manifiesto OTA U03, igual que en v40).
