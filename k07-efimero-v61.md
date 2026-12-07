# K07 `/v1/client` en v61: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 06:11:48–06:12:04 UTC
(`feed-clerk-v61/K07-client.curl-body`). Base: `k07-efimero-v60.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`9bee04c5aa59…` en v60 → `8979a652f7b6…` en v61) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v60.**

## El cambio aparente

| Campo | v60 | v61 |
|---|---|---|
| `response.id` | `client_3N8JSdsPzV3rl2Vtgirr5D2VlNk` | `client_3N8LoJdrrSdQDdML2qnkJFUNSr1` |
| `response.created_at` | `1796622761663` | `1796623920827` |
| `response.updated_at` | `1796622761663` | `1796623920827` |
| Tamaño | 300 B | 300 B |

Cuerpo v61 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N8LoJdrrSdQDdML2qnkJFUNSr1","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796623920827,"updated_at":1796623920827},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v60** (verificado por comparación JSON normalizada con
`sort_keys=True`, sha normalizado `7838f44486fed793` en ambas
ventanas — mismo sha que en v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60). Es el mismo comportamiento que
v25–v61 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

Solo K07 tiene una línea real `Authorization:` redactada (1, el JWT
anónimo efímero del cliente) — 28ª vez consecutiva; 0 `Authorization:`
con valor en ningún fichero Clerk de la ventana.
