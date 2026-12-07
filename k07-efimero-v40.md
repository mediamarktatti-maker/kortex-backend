# K07 `/v1/client` en v40: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-06, ventana 23:03:33–23:03:48 UTC
(`feed-clerk-v40/K07-client.curl-body`). Base: `k07-efimero-v39.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`6527cebf3c76…` en v39 → `292e7ecba87e…` en v40) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v39.**

## El cambio aparente

| Campo | v39 | v40 |
|---|---|---|
| `response.id` | `client_3N7S4AVKLK2LE55hkLpFEB6H5kU` | `client_3N7VjCBEKifLApJJ81EVO4xiadf` |
| `response.created_at` | `1796596418370` | `1796598225343` |
| `response.updated_at` | `1796596418370` | `1796598225343` |
| Tamaño | 300 B | 300 B |

Cuerpo v40 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N7VjCBEKifLApJJ81EVO4xiadf","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796598225343,"updated_at":1796598225343},"client":null}
```

## Normalización

Normalizando `response.id` (a `client_<ID>`) y
`created_at`/`updated_at` (a 0), el JSON es **byte-idéntico al de
v39** (verificado por comparación JSON normalizada con
`sort_keys=True`). Es el mismo comportamiento que
v25–v39 ya documentaban: sin cookie de sesión, Clerk crea un
cliente efímero nuevo en cada `GET /v1/client`. **No es un cambio
del backend.**

## Redacción

La cabecera `Authorization:` (JWT anónimo efímero del cliente)
queda redactada por el script (`redact-headers-v40.py`, lección
v33 aplicada por 7ª vez: K07, 1 línea; 0 `Authorization:` con
valor en ningún fichero).
