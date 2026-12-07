# K07 `/v1/client` en v53: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 03:42:04–03:42:20 UTC
(`feed-clerk-v53/K07-client.curl-body`). Base: `k07-efimero-v52.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`a5ab7cc5cd9d…` en v52 → `3d5c6cd41c0f…` en v53) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v52.**

## El cambio aparente

| Campo | v52 | v53 |
|---|---|---|
| `response.id` | `client_3N81a6TajOAY8FJSmERUmGE0yHr` | `client_3N83bP5xdKBlyp7Ro3JdVxhb51S` |
| `response.created_at` | `1796613940324` | `1796614937420` |
| `response.updated_at` | `1796613940324` | `1796614937420` |
| Tamaño | 300 B | 300 B |

Cuerpo v53 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N83bP5xdKBlyp7Ro3JdVxhb51S","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796614937420,"updated_at":1796614937420},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v52** (verificado por comparación JSON normalizada con
`sort_keys=True`, sha normalizado `7838f44486fed793` en ambas
ventanas — mismo sha que en v49/v50/v51/v52). Es el mismo comportamiento que
v25–v52 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

Solo K07 tiene una línea real `Authorization:` redactada (1, el JWT
anónimo efímero del cliente) — 20ª vez consecutiva; 0 `Authorization:`
con valor en ningún fichero Clerk de la ventana.
