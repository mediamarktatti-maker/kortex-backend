# K07 `/v1/client` en v73: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 11:23:45 UTC
(`feed-clerk-v73/K07-client.curl-body`). Base: `k07-efimero-v72.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`fbbaa39d2d9e…` en v72 → `2981bd3a0522…` en v73) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v72.**

## El cambio aparente

| Campo | v72 | v73 |
|---|---|---|
| `response.id` | `client_3N8uLSeT4IyAyt0xeWxsKOMJJ42` | `client_3N8xioLe6SFQY0jaFZMQBb3TBRF` |
| `response.created_at` | `1796640959965` | `1796642625100` |
| `response.updated_at` | `1796640959965` | `1796642625100` |
| Tamaño | 300 B | 300 B |

Cuerpo v73 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N8xioLe6SFQY0jaFZMQBb3TBRF","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796642625100,"updated_at":1796642625100},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v72** (verificado por comparación JSON normalizada con
`sort_keys=True`, sha normalizado `7838f44486fed793` en ambas
ventanas — mismo sha que en v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60/v61/v62/v63/v64/v65/v66/v67/v68/v69/v70/v71/v72). Es el mismo comportamiento que
v25–v73 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

- `Authorization:` redactada en `K07-client.curl-headers` (1 línea,
  el JWT anónimo efímero del cliente); 0 `Authorization:` con valor
  en ningún fichero. Redacción `Authorization:` aplicada por 40ª vez.
- `X-Clerk-Cell` sigue AUSENTE (36ª ventana consecutiva).
- JWKS sin rotación (58ª ventana, cuerpo `5d8dd15b…`).
