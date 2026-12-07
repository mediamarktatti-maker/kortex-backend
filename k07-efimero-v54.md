# K07 `/v1/client` en v54: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 04:02:19–04:02:35 UTC
(`feed-clerk-v54/K07-client.curl-body`). Base: `k07-efimero-v53.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`3d5c6cd41c0f…` en v53 → `4c891b454555…` en v54) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v53.**

## El cambio aparente

| Campo | v53 | v54 |
|---|---|---|
| `response.id` | `client_3N83bP5xdKBlyp7Ro3JdVxhb51S` | `client_3N8640B1a1EOTKDWy3rBK9hm884` |
| `response.created_at` | `1796614937420` | `1796616151958` |
| `response.updated_at` | `1796614937420` | `1796616151958` |
| Tamaño | 300 B | 300 B |

Cuerpo v54 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N8640B1a1EOTKDWy3rBK9hm884","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796616151958,"updated_at":1796616151958},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v53** (verificado por comparación JSON normalizada con
`sort_keys=True`, sha normalizado `7838f44486fed793` en ambas
ventanas — mismo sha que en v49/v50/v51/v52/v53). Es el mismo comportamiento que
v25–v53 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

Solo K07 tiene una línea real `Authorization:` redactada (1, el JWT
anónimo efímero del cliente) — 21ª vez consecutiva; 0 `Authorization:`
con valor en ningún fichero Clerk de la ventana.
