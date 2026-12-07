# K07 `/v1/client` en v88: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 19:45:13 UTC
(`feed-clerk-v88/K07-client.curl-body`). Base: `k07-efimero-v87.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`90b6a162…` en v87 → `56b2124b…` en v88) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v87.**

## El cambio aparente

| Campo | v87 | v88 |
|---|---|---|
| `response.id` | `client_3N9qsoDNYeJNh9nZfpCKypHgp9M` | `client_3N9wi5mSrG8ZzzONks9wyQMgjuc` |
| `response.created_at` | `1796669839723` | `1796672714324` |
| `response.updated_at` | `1796669839723` | `1796672714324` |
| Tamaño | 300 B | 300 B |

Cuerpo v88 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N9wi5mSrG8ZzzONks9wyQMgjuc","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796672714324,"updated_at":1796672714324},"client":null}
```

## Normalización

Normalizado (id→`client_<ID>`, `created_at`/`updated_at`→0,
`sort_keys=True`): sha `7838f44486fed793d24a3b96fdc3c81a4cebc3219344c416c759344ae7001546`
— **el mismo sha normalizado que en v49–v87**. Sin cambio real.
`CF-Cache-Status: DYNAMIC` (PoP DFW esta ventana, verificado en
`K07-client.curl-headers`, CF-Ray `...-DFW`). 35 líneas de
cabeceras.
