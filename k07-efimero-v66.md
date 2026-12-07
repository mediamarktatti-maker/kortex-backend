# K07 `/v1/client` en v66: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 08:12:49–08:13:07 UTC
(`feed-clerk-v66/K07-client.curl-body`). Base: `k07-efimero-v65.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`ac862d923cb7…` en v65 → `003412b44d96…` en v66) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v65.**

## El cambio aparente

| Campo | v65 | v66 |
|---|---|---|
| `response.id` | `client_3N8WP9IOP2cXDkbzDrI6IqJccUQ` | `client_3N8aX0peYFyPbot9V5UCDPSUKYU` |
| `response.created_at` | `1796629147730` | `1796631183043` |
| `response.updated_at` | `1796629147730` | `1796631183043` |
| Tamaño | 300 B | 300 B |

Cuerpo v66 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N8aX0peYFyPbot9V5UCDPSUKYU","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796631183043,"updated_at":1796631183043},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v65** (verificado por comparación JSON normalizada con
`sort_keys=True`, sha normalizado `7838f44486fed793` en ambas
ventanas — mismo sha que en v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60/v61/v62/v63/v64/v65). Es el mismo comportamiento que
v25–v66 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

- `Authorization:` redactada en `K07-client.curl-headers` (1 línea,
  el JWT anónimo efímero del cliente); 0 `Authorization:` con valor
  en ningún fichero. Redacción `Authorization:` aplicada por 33ª vez.
- `X-Clerk-Cell` sigue AUSENTE (29ª ventana consecutiva).
- JWKS sin rotación (51ª ventana, cuerpo `5d8dd15b…`).
