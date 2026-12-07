# K07 `/v1/client` en v59: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 05:34:02–05:34:17 UTC
(`feed-clerk-v59/K07-client.curl-body`). Base: `k07-efimero-v58.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`cf420e3b0577…` en v58 → `e1fa6d755129…` en v59) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v58.**

## El cambio aparente

| Campo | v58 | v59 |
|---|---|---|
| `response.id` | `client_3N8EteHckGZXFrqTSuERkDStglv` | `client_3N8HDTWTLaIEUgLHDiMRoLHdUIC` |
| `response.created_at` | `1796620509031` | `1796621654136` |
| `response.updated_at` | `1796620509031` | `1796621654136` |
| Tamaño | 300 B | 300 B |

Cuerpo v59 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N8HDTWTLaIEUgLHDiMRoLHdUIC","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796621654136,"updated_at":1796621654136},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v58** (verificado por comparación JSON normalizada con
`sort_keys=True`, sha normalizado `7838f44486fed793` en ambas
ventanas — mismo sha que en v49/v50/v51/v52/v53/v54/v55/v56/v57/v58). Es el mismo comportamiento que
v25–v59 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

Solo K07 tiene una línea real `Authorization:` redactada (1, el JWT
anónimo efímero del cliente) — 26ª vez consecutiva; 0 `Authorization:`
con valor en ningún fichero Clerk de la ventana.
