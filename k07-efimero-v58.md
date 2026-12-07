# K07 `/v1/client` en v58: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 05:14:56–05:15:12 UTC
(`feed-clerk-v58/K07-client.curl-body`). Base: `k07-efimero-v57.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`0ca395073b66…` en v57 → `cf420e3b0577…` en v58) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v57.**

## El cambio aparente

| Campo | v57 | v58 |
|---|---|---|
| `response.id` | `client_3N8Ck56ADTkhjkaBIilwH7gilau` | `client_3N8EteHckGZXFrqTSuERkDStglv` |
| `response.created_at` | `1796619446620` | `1796620509031` |
| `response.updated_at` | `1796619446620` | `1796620509031` |
| Tamaño | 300 B | 300 B |

Cuerpo v58 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N8EteHckGZXFrqTSuERkDStglv","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796620509031,"updated_at":1796620509031},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v57** (verificado por comparación JSON normalizada con
`sort_keys=True`, sha normalizado `7838f44486fed793` en ambas
ventanas — mismo sha que en v49/v50/v51/v52/v53/v54/v55/v56/v57). Es el mismo comportamiento que
v25–v58 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

Solo K07 tiene una línea real `Authorization:` redactada (1, el JWT
anónimo efímero del cliente) — 25ª vez consecutiva; 0 `Authorization:`
con valor en ningún fichero Clerk de la ventana.
