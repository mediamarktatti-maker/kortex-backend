# K07 `/v1/client` en v68: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 08:58:23 UTC
(`feed-clerk-v68/K07-client.curl-body`). Base: `k07-efimero-v67.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`c8038016bdde…` en v67 → `e31a6e18e40f…` en v68) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v67.**

## El cambio aparente

| Campo | v67 | v68 |
|---|---|---|
| `response.id` | `client_3N8dLzKKUwmvbyy5QG8prRBMU1v` | `client_3N8g2xy3gOcpH138ZkIe2ToQYSM` |
| `response.created_at` | `1796632576529` | `1796633904279` |
| `response.updated_at` | `1796632576529` | `1796633904279` |
| Tamaño | 300 B | 300 B |

Cuerpo v68 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N8g2xy3gOcpH138ZkIe2ToQYSM","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796633904279,"updated_at":1796633904279},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v67** (verificado por comparación JSON normalizada con
`sort_keys=True`, sha normalizado `7838f44486fed793` en ambas
ventanas — mismo sha que en v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60/v61/v62/v63/v64/v65/v66/v67). Es el mismo comportamiento que
v25–v68 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

- `Authorization:` redactada en `K07-client.curl-headers` (1 línea,
  el JWT anónimo efímero del cliente); 0 `Authorization:` con valor
  en ningún fichero. Redacción `Authorization:` aplicada por 35ª vez.
- `X-Clerk-Cell` sigue AUSENTE (31ª ventana consecutiva).
- JWKS sin rotación (53ª ventana, cuerpo `5d8dd15b…`).
