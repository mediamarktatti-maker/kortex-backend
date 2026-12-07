# K07 `/v1/client` en v84: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 17:03:15 UTC
(`feed-clerk-v84/K07-client.curl-body`). Base: `k07-efimero-v83.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`952f01c2adca…` en v83 → `855725fd904f…` en v84) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v83.**

## El cambio aparente

| Campo | v83 | v84 |
|---|---|---|
| `response.id` | `client_3N9ZXvulepaiAorSH5V3kufunzd` | `client_3N9d0ghQZKINyM7YViBH7z4P0zj` |
| `response.created_at` | `1796661286962` | `1796662995469` |
| `response.updated_at` | `1796661286962` | `1796662995469` |
| Tamaño | 300 B | 300 B |

Cuerpo v84 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N9d0ghQZKINyM7YViBH7z4P0zj","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796662995469,"updated_at":1796662995469},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v83** (verificado por comparación JSON normalizada con
`sort_keys=True`, sha normalizado `7838f44486fed793` en ambas
ventanas — mismo sha que en v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60/v61/v62/v63/v64/v65/v66/v67/v68/v69/v70/v71/v72/v73/v74/v75/v76/v77/v78/v79/v80/v81/v82/v83). Es el mismo comportamiento que
v25–v84 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

- `Authorization:` redactada en `K07-client.curl-headers` (1 línea,
  el JWT anónimo efímero del cliente); 0 `Authorization:` con valor
  en ningún fichero. Redacción `Authorization:` aplicada por 51ª vez.
- **`X-Clerk-Cell` VUELVE en v84**: presente en 5/6 ficheros Clerk
  (K01, K02, K07, K08, K09 — valor `cell_01`; ausente solo en K03),
  tras 46 ventanas consecutivas ausente (v38–v83). Ver §4 de
  `feed-clerk-v84/informe-feed-clerk-v84.md`.
- JWKS sin rotación (69ª ventana, cuerpo `5d8dd15b…`).
