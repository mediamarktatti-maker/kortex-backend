# K07 `/v1/client` en v57: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 04:57:14–04:57:30 UTC
(`feed-clerk-v57/K07-client.curl-body`). Base: `k07-efimero-v56.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`df8d9b25b53d…` en v56 → `0ca395073b66…` en v57) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v56.**

## El cambio aparente

| Campo | v56 | v57 |
|---|---|---|
| `response.id` | `client_3N89iPGPfL737lTXcGEKrhC9A3F` | `client_3N8Ck56ADTkhjkaBIilwH7gilau` |
| `response.created_at` | `1796617953337` | `1796619446620` |
| `response.updated_at` | `1796617953337` | `1796619446620` |
| Tamaño | 300 B | 300 B |

Cuerpo v57 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N8Ck56ADTkhjkaBIilwH7gilau","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796619446620,"updated_at":1796619446620},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v56** (verificado por comparación JSON normalizada con
`sort_keys=True`, sha normalizado `7838f44486fed793` en ambas
ventanas — mismo sha que en v49/v50/v51/v52/v53/v54/v55/v56). Es el mismo comportamiento que
v25–v56 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

Solo K07 tiene una línea real `Authorization:` redactada (1, el JWT
anónimo efímero del cliente) — 24ª vez consecutiva; 0 `Authorization:`
con valor en ningún fichero Clerk de la ventana.
