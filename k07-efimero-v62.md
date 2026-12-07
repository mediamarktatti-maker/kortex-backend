# K07 `/v1/client` en v62: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 06:33:53–06:34:09 UTC
(`feed-clerk-v62/K07-client.curl-body`). Base: `k07-efimero-v61.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`8979a652f7b6…` en v61 → `033e439920a0…` en v62) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v61.**

## El cambio aparente

| Campo | v60 | v61 |
|---|---|---|
| `response.id` | `client_3N8LoJdrrSdQDdML2qnkJFUNSr1` | `client_3N8OUlIyLWFXj8f0vKhWHV3HPov` |
| `response.created_at` | `1796623920827` | `1796625245811` |
| `response.updated_at` | `1796623920827` | `1796625245811` |
| Tamaño | 300 B | 300 B |

Cuerpo v62 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N8OUlIyLWFXj8f0vKhWHV3HPov","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796625245811,"updated_at":1796625245811},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v61** (verificado por comparación JSON normalizada con
`sort_keys=True`, sha normalizado `7838f44486fed793` en ambas
ventanas — mismo sha que en v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60/v61). Es el mismo comportamiento que
v25–v62 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

Solo K07 tiene una línea real `Authorization:` redactada (1, el JWT
anónimo efímero del cliente) — 29ª vez consecutiva; 0 `Authorization:`
con valor en ningún fichero Clerk de la ventana.
