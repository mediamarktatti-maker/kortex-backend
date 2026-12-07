# K07 `/v1/client` en v43: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 00:31:28–00:31:43 UTC
(`feed-clerk-v43/K07-client.curl-body`). Base: `k07-efimero-v42.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`85e0ad18c070…` en v42 → `90f30c0e9eeb…` en v43) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v42.**

## El cambio aparente

| Campo | v42 | v43 |
|---|---|---|
| `response.id` | `client_3N7bjk3aChkNDljI3e0NDHlY3PG` | `client_3N7gQ2AVjZ6G29Ig2XtyPUyUrXS` |
| `response.created_at` | `1796601189993` | `1796603499901` |
| `response.updated_at` | `1796601189993` | `1796603499901` |
| Tamaño | 300 B | 300 B |

Cuerpo v43 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N7gQ2AVjZ6G29Ig2XtyPUyUrXS","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796603499901,"updated_at":1796603499901},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v42** (verificado por comparación JSON normalizada con
`sort_keys=True`). Es el mismo comportamiento que
v25–v42 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

La cabecera `Authorization:` (JWT anónimo efímero del cliente)
queda redactada por el script (`redact-headers-v43.py`, lección
v33 aplicada por 10ª vez: K07, 1 línea; 0 `Authorization:` con
valor en ningún fichero — los `eyJ` del árbol son base64 dentro
del cuerpo del manifiesto OTA U03, igual que en v42).
