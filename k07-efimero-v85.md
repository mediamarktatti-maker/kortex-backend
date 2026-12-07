# K07 `/v1/client` en v85: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 17:45:53 UTC
(`feed-clerk-v85/K07-client.curl-body`). Base: `k07-efimero-v84.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`855725fd904f…` en v84 → `37c7423fac9e…` en v85) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v84.**

## El cambio aparente

| Campo | v84 | v85 |
|---|---|---|
| `response.id` | `client_3N9d0ghQZKINyM7YViBH7z4P0zj` | `client_3N9iCAaeifXw6ZEPpgQqtTRgC5b` |
| `response.created_at` | `1796662995469` | `1796665553604` |
| `response.updated_at` | `1796662995469` | `1796665553604` |
| Tamaño | 300 B | 300 B |

Cuerpo v85 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3N9iCAaeifXw6ZEPpgQqtTRgC5b","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796665553604,"updated_at":1796665553604},"client":null}
```

## Normalización

Normalizado (id→`client_<ID>`, `created_at`/`updated_at`→0,
`sort_keys=True`): sha `7838f44486fed793d24a3b96fdc3c81a4cebc3219344c416c759344ae7001546`
— **el mismo sha normalizado que en v49–v84**. Sin cambio real.
`CF-Cache-Status: DYNAMIC` (PoP SJC esta ventana). 35 líneas de
cabeceras.
