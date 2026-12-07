# K07 `/v1/client` en v49: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 02:29:21–02:29:38 UTC
(`feed-clerk-v49/K07-client.curl-body`). Base: `k07-efimero-v48.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`981de10c25a4…` en v48 → `fda13fa54d51…` en v49) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v48.**

## El cambio aparente

| Campo | v48 | v49 |
|---|---|---|
| `response.id` | `client_3N7rdTnOkOwqVN770Ygq7FGijd5` | `client_3N7ul6G4SZvmsIOsZ9Cj0Lqzxz3` |
| `response.created_at` | `1796609033237` | `1796610574916` |
| `response.updated_at` | `1796609033237` | `1796610574916` |
| Tamaño | 300 B | 300 B |

Cuerpo v49 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N7ul6G4SZvmsIOsZ9Cj0Lqzxz3","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796610574916,"updated_at":1796610574916},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v48** (verificado por comparación JSON normalizada con
`sort_keys=True`, sha normalizado `7838f44486fed793` en ambas
ventanas). Es el mismo comportamiento que
v25–v48 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

La cabecera `Authorization:` (JWT anónimo efímero del cliente)
queda redactada por el script (`redact-headers-v49.py`, lección
v33 aplicada: K07, 1 línea; 0 `Authorization:` con valor en ningún
fichero — los `eyJ` del árbol son base64 dentro del cuerpo del
manifiesto OTA U03, igual que en v48).
