# K07 `/v1/client` en v56: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 04:32:21–04:32:36 UTC
(`feed-clerk-v56/K07-client.curl-body`). Base: `k07-efimero-v55.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`2320378a15ba…` en v55 → `df8d9b25b53d…` en v56) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v55.**

## El cambio aparente

| Campo | v55 | v56 |
|---|---|---|
| `response.id` | `client_3N87U39x4AZhAFJh97EfWMJM9Kx` | `client_3N89iPGPfL737lTXcGEKrhC9A3F` |
| `response.created_at` | `1796616852663` | `1796617953337` |
| `response.updated_at` | `1796616852663` | `1796617953337` |
| Tamaño | 300 B | 300 B |

Cuerpo v56 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N89iPGPfL737lTXcGEKrhC9A3F","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796617953337,"updated_at":1796617953337},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v55** (verificado por comparación JSON normalizada con
`sort_keys=True`, sha normalizado `7838f44486fed793` en ambas
ventanas — mismo sha que en v49/v50/v51/v52/v53/v54/v55). Es el mismo comportamiento que
v25–v55 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

Solo K07 tiene una línea real `Authorization:` redactada (1, el JWT
anónimo efímero del cliente) — 23ª vez consecutiva; 0 `Authorization:`
con valor en ningún fichero Clerk de la ventana.
