# K07 `/v1/client` en v65: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 07:38:55–07:39:08 UTC
(`feed-clerk-v65/K07-client.curl-body`). Base: `k07-efimero-v64.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`1cc006cd3465…` en v64 → `ac862d923cb7…` en v65) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v64.**

## El cambio aparente

| Campo | v64 | v65 |
|---|---|---|
| `response.id` | `client_3N8TRF376XoiE4GTZD0qiQ7LhcP` | `client_3N8WP9IOP2cXDkbzDrI6IqJccUQ` |
| `response.created_at` | `1796627684049` | `1796629147730` |
| `response.updated_at` | `1796627684049` | `1796629147730` |
| Tamaño | 300 B | 300 B |

Cuerpo v65 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N8WP9IOP2cXDkbzDrI6IqJccUQ","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796629147730,"updated_at":1796629147730},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v64** (verificado por comparación JSON normalizada con
`sort_keys=True`, sha normalizado `7838f44486fed793` en ambas
ventanas — mismo sha que en v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60/v61/v62/v63/v64). Es el mismo comportamiento que
v25–v65 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

Solo K07 tiene una línea real `Authorization:` redactada (1, el JWT
anónimo efímero del cliente) — 32ª vez consecutiva; 0 `Authorization:`
con valor en ningún fichero Clerk de la ventana.
