# K07 `/v1/client` en v75: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 12:17:35 UTC
(`feed-clerk-v75/K07-client.curl-body`). Base: `k07-efimero-v74.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`8c3ace9338d6…` en v74 → `54017d67ac3c…` en v75) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v74.**

## El cambio aparente

| Campo | v74 | v75 |
|---|---|---|
| `response.id` | `client_3N911vEMWePadeJnjq4HxYC9aIH` | `client_3N94GsfndFkFdSCwq7QW8RGTvXy` |
| `response.created_at` | `1796644257293` | `1796645856436` |
| `response.updated_at` | `1796644257293` | `1796645856436` |
| Tamaño | 300 B | 300 B |

Cuerpo v75 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N94GsfndFkFdSCwq7QW8RGTvXy","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796645856436,"updated_at":1796645856436},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v74** (verificado por comparación JSON normalizada con
`sort_keys=True`, sha normalizado `7838f44486fed793` en ambas
ventanas — mismo sha que en v49/v50/v51/v52/v53/v54/v55/v56/v57/v58/v59/v60/v61/v62/v63/v64/v65/v66/v67/v68/v69/v70/v71/v72/v73/v74). Es el mismo comportamiento que
v25–v75 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

- `Authorization:` redactada en `K07-client.curl-headers` (1 línea,
  el JWT anónimo efímero del cliente); 0 `Authorization:` con valor
  en ningún fichero. Redacción `Authorization:` aplicada por 42ª vez.
- `X-Clerk-Cell` sigue AUSENTE (38ª ventana consecutiva).
- JWKS sin rotación (60ª ventana, cuerpo `5d8dd15b…`).
