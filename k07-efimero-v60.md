# K07 `/v1/client` en v60: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 05:52:26–05:52:45 UTC
(`feed-clerk-v60/K07-client.curl-body`). Base: `k07-efimero-v59.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`e1fa6d755129…` en v59 → `9bee04c5aa59…` en v60) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v59.**

## El cambio aparente

| Campo | v59 | v60 |
|---|---|---|
| `response.id` | `client_3N8HDTWTLaIEUgLHDiMRoLHdUIC` | `client_3N8JSdsPzV3rl2Vtgirr5D2VlNk` |
| `response.created_at` | `1796621654136` | `1796622761663` |
| `response.updated_at` | `1796621654136` | `1796622761663` |
| Tamaño | 300 B | 300 B |

Cuerpo v60 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N8JSdsPzV3rl2Vtgirr5D2VlNk","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796622761663,"updated_at":1796622761663},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v59** (verificado por comparación JSON normalizada con
`sort_keys=True`, sha normalizado `7838f44486fed793` en ambas
ventanas — mismo sha que en v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59). Es el mismo comportamiento que
v25–v60 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

Solo K07 tiene una línea real `Authorization:` redactada (1, el JWT
anónimo efímero del cliente) — 27ª vez consecutiva; 0 `Authorization:`
con valor en ningún fichero Clerk de la ventana.
