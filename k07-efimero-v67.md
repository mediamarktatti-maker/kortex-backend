# K07 `/v1/client` en v67: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 08:36:12–08:36:13 UTC
(`feed-clerk-v67/K07-client.curl-body`). Base: `k07-efimero-v66.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`003412b44d96…` en v66 → `c8038016bdde…` en v67) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v66.**

## El cambio aparente

| Campo | v66 | v67 |
|---|---|---|
| `response.id` | `client_3N8aX0peYFyPbot9V5UCDPSUKYU` | `client_3N8dLzKKUwmvbyy5QG8prRBMU1v` |
| `response.created_at` | `1796631183043` | `1796632576529` |
| `response.updated_at` | `1796631183043` | `1796632576529` |
| Tamaño | 300 B | 300 B |

Cuerpo v67 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N8dLzKKUwmvbyy5QG8prRBMU1v","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796632576529,"updated_at":1796632576529},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v66** (verificado por comparación JSON normalizada con
`sort_keys=True`, sha normalizado `7838f44486fed793` en ambas
ventanas — mismo sha que en v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60/v61/v62/v63/v64/v65/v66). Es el mismo comportamiento que
v25–v67 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

- `Authorization:` redactada en `K07-client.curl-headers` (1 línea,
  el JWT anónimo efímero del cliente); 0 `Authorization:` con valor
  en ningún fichero. Redacción `Authorization:` aplicada por 34ª vez.
- `X-Clerk-Cell` sigue AUSENTE (30ª ventana consecutiva).
- JWKS sin rotación (52ª ventana, cuerpo `5d8dd15b…`).
