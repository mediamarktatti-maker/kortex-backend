# K07 `/v1/client` en v52: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 03:25:28–03:25:43 UTC
(`feed-clerk-v52/K07-client.curl-body`). Base: `k07-efimero-v51.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`074f106e3838…` en v51 → `a5ab7cc5cd9d…` en v52) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v51.**

## El cambio aparente

| Campo | v51 | v52 |
|---|---|---|
| `response.id` | `client_3N7zHd2QWbGz7pL2VYCwpPstcTM` | `client_3N81a6TajOAY8FJSmERUmGE0yHr` |
| `response.created_at` | `1796612806394` | `1796613940324` |
| `response.updated_at` | `1796612806394` | `1796613940324` |
| Tamaño | 300 B | 300 B |

Cuerpo v52 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N81a6TajOAY8FJSmERUmGE0yHr","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796613940324,"updated_at":1796613940324},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v51** (verificado por comparación JSON normalizada con
`sort_keys=True`, sha normalizado `7838f44486fed793` en ambas
ventanas — mismo sha que en v49/v50/v51). Es el mismo comportamiento que
v25–v51 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

La cabecera `Authorization:` (JWT anónimo efímero del cliente)
queda redactada por el script (`redact-headers-v52.py`, lección
v33 aplicada: K07, 1 línea; 0 `Authorization:` con valor en ningún
fichero — los `eyJ` del árbol son base64 dentro del cuerpo del
manifiesto OTA U03, igual que en v51).
