# K07 `/v1/client` en v42: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-06, ventana 23:52:58–23:53:13 UTC
(`feed-clerk-v42/K07-client.curl-body`). Base: `k07-efimero-v41.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`5b3d51988f8c…` en v41 → `85e0ad18c070…` en v42) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v41.**

## El cambio aparente

| Campo | v41 | v42 |
|---|---|---|
| `response.id` | `client_3N7XvGWcGFxZGbEhwlZv8Qp1rUU` | `client_3N7bjk3aChkNDljI3e0NDHlY3PG` |
| `response.created_at` | `1796599307792` | `1796601189993` |
| `response.updated_at` | `1796599307792` | `1796601189993` |
| Tamaño | 300 B | 300 B |

Cuerpo v42 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N7bjk3aChkNDljI3e0NDHlY3PG","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796601189993,"updated_at":1796601189993},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v41** (verificado por comparación JSON normalizada con
`sort_keys=True`). Es el mismo comportamiento que
v25–v41 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

La cabecera `Authorization:` (JWT anónimo efímero del cliente)
queda redactada por el script (`redact-headers-v42.py`, lección
v33 aplicada por 9ª vez: K07, 1 línea; 0 `Authorization:` con
valor en ningún fichero — los `eyJ` del árbol son base64 dentro
del cuerpo del manifiesto OTA U03, igual que en v41).
