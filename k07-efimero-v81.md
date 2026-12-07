# K07 `/v1/client` en v81: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 15:34:19 UTC
(`feed-clerk-v81/K07-client.curl-body`). Base: `k07-efimero-v80.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`9f33c81994c7…` en v80 → `6783e1771713…` en v81) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v80.**

## El cambio aparente

| Campo | v80 | v81 |
|---|---|---|
| `response.id` | `client_3N9P3T2fnJjTLeEp2UTIQrF6Y2P` | `client_3N9SBxzogldfPyLt1RSg7AunpgQ` |
| `response.created_at` | `1796656110664` | `1796657658232` |
| `response.updated_at` | `1796656110664` | `1796657658232` |
| Tamaño | 300 B | 300 B |

Cuerpo v81 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N9SBxzogldfPyLt1RSg7AunpgQ","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796657658232,"updated_at":1796657658232},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v80** (verificado por comparación JSON normalizada con
`sort_keys=True`, sha normalizado `7838f44486fed793` en ambas
ventanas — mismo sha que en v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60/v61/v62/v63/v64/v65/v66/v67/v68/v69/v70/v71/v72/v73/v74/v75/v76/v77/v78/v79/v80). Es el mismo comportamiento que
v25–v81 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

- `Authorization:` redactada en `K07-client.curl-headers` (1 línea,
  el JWT anónimo efímero del cliente); 0 `Authorization:` con valor
  en ningún fichero. Redacción `Authorization:` aplicada por 48ª vez.
- `X-Clerk-Cell` sigue AUSENTE (44ª ventana consecutiva).
- JWKS sin rotación (66ª ventana, cuerpo `5d8dd15b…`).
