# K07 `/v1/client` en v89: solo el id de cliente anónimo efímero + timestamps

Fecha: 2026-12-07, ventana 20:51:33 UTC
(`feed-clerk-v89/K07-client.curl-body`). Base: `k07-efimero-v88.md`.

## Veredicto

**Sin cambio real.** El cuerpo crudo cambia de sha
(`56b2124b…` en v88 → `8d4e61f7…` en v89) con el mismo
tamaño (300 B), pero solo cambian el id de cliente anónimo efímero
y sus timestamps. **Normalizado, byte-idéntico a v88.**

## El cambio aparente

| Campo | v88 | v89 |
|---|---|---|
| `response.id` | `client_3N9wi5mSrG8ZzzONks9wyQMgjuc` | `client_3NA4maQz3wnc1xGFB0BFSPhQJc5` |
| `response.created_at` | `1796672714324` | `1796676697001` |
| `response.updated_at` | `1796672714324` | `1796676697001` |
| Tamaño | 300 B | 300 B |

Cuerpo v89 (íntegro, sin secretos — el id es efímero y público por
diseño de Clerk):

```json
{"response":{"object":"client","id":"client_3NA4maQz3wnc1xGFB0BFSPhQJc5","sessions":[],"sign_in":null,"sign_up":null,"last_active_session_id":null,"last_authentication_strategy":null,"cookie_expires_at":null,"captcha_bypass":false,"created_at":1796676697001,"updated_at":1796676697001},"client":null}
```

## Normalización

Normalizado (id→`client_<ID>`, `created_at`/`updated_at`→0,
`sort_keys=True`): sha `7838f44486fed793d24a3b96fdc3c81a4cebc3219344c416c759344ae7001546`
— **el mismo sha normalizado que en v49–v88**. Sin cambio real.
`CF-Cache-Status: DYNAMIC` (PoP SJC esta ventana, verificado en
`K07-client.curl-headers`, CF-Ray `...-SJC`). 35 líneas de
cabeceras.
