# K07 `/v1/client` en v69: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 09:19:57 UTC
(`feed-clerk-v69/K07-client.curl-body`). Base: `k07-efimero-v68.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`e31a6e18e40f…` en v68 → `1b41707a5b9e…` en v69) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v68.**

## El cambio aparente

| Campo | v68 | v69 |
|---|---|---|
| `response.id` | `client_3N8g2xy3gOcpH138ZkIe2ToQYSM` | `client_3N8ifRKKLyJp61FAFwGricVWI1Y` |
| `response.created_at` | `1796633904279` | `1796635197026` |
| `response.updated_at` | `1796633904279` | `1796635197026` |
| Tamaño | 300 B | 300 B |

Cuerpo v69 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N8ifRKKLyJp61FAFwGricVWI1Y","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796635197026,"updated_at":1796635197026},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v68** (verificado por comparación JSON normalizada con
`sort_keys=True`, sha normalizado `7838f44486fed793` en ambas
ventanas — mismo sha que en v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60/v61/v62/v63/v64/v65/v66/v67/v68). Es el mismo comportamiento que
v25–v69 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

- `Authorization:` redactada en `K07-client.curl-headers` (1 línea,
  el JWT anónimo efímero del cliente); 0 `Authorization:` con valor
  en ningún fichero. Redacción `Authorization:` aplicada por 36ª vez.
- `X-Clerk-Cell` sigue AUSENTE (32ª ventana consecutiva).
- JWKS sin rotación (54ª ventana, cuerpo `5d8dd15b…`).
