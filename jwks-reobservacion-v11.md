# JWKS de Clerk — re-observación v11 (bloque 2 de ENTRADA-v11)

**Veredicto: SIN ROTACIÓN.** El JWKS actual es byte-idéntico al observado
en v5. No se actualiza `auth/jwks-observado.json`. No se re-ejecutan los
tests STRICT_AUTH (solo aplican si hay rotación).

Fecha de la re-observación: **2026-12-06 11:48:27–11:48:28 UTC**.

## Método

- Una única petición `GET` pública, sin autenticación, sin datos
  personales, en primer plano de `muse.exec` (sin `nohup`, sin
  background):
  `https://clerk.dexterai.org/.well-known/jwks.json`
- Comparación byte a byte (`cmp` + `sha256sum`) contra
  `auth/jwks-observado.json`.
- Sin ZIPs implicados; nada en `/tmp`.
- `server.py` NO editado (ni tocado): md5 verificado intacto, ver §4.

## Evidencia del fetch

| Dato | Valor |
|---|---|
| URL | `https://clerk.dexterai.org/.well-known/jwks.json` |
| Fecha/hora (inicio) | 2026-12-06 11:48:27 UTC |
| `Date` de la respuesta | Sun, 06 Dec 2026 11:48:28 GMT |
| HTTP | 200 OK |
| Tamaño descargado | 450 B |
| Duración | 0,94 s |
| `CF-Cache-Status` | MISS |
| `Cache-Control` | `public, max-age=14400` |
| `Expires` | Sun, 06 Dec 2026 15:48:28 GMT |
| `Last-Modified` | Sun, 06 Dec 2026 11:48:28 GMT |
| Cabecera `Age` | **ausente** (0 ocurrencias en las cabeceras) |

Ficheros de evidencia (en `~/workspace/dexter-clon/`):
`jwks-fetched-v11.json` (450 B, copia íntegra del fetch) y
`jwks-headers-v11.txt` (cabeceras de la respuesta; las 2 líneas
`set-cookie` de Cloudflare se eliminaron del fichero guardado).

## Comparación byte a byte

```
sha256  auth/jwks-observado.json : 5d8dd15b38f621635578ae578e68059768723bd22a72f5c6718f6f0d6acfc8a4
sha256  jwks-fetched-v11.json    : 5d8dd15b38f621635578ae578e68059768723bd22a72f5c6718f6f0d6acfc8a4
tamaño  ambos                    : 450 B
cmp     auth/jwks-observado.json jwks-fetched-v11.json : BYTE-IDENTICAL
```

Contenido (sin copiar claves enteras; solo identificadores):

| Campo | Valor |
|---|---|
| Nº de claves | 1 |
| `kid` | `ins_3F404ppXJ8eLkm7OVzoOnssJjwQ` |
| `kty` | RSA |
| `alg` | RS256 |
| `use` | sig |
| `e` | AQAB |
| `n`: longitud | 342 caracteres |
| `n`: sha256 | `7107febd8fcfd39a80071a6277bbcb424ae609dc96a3c201e0776abfbeed374f` |

La `kid` es la misma en ambos ficheros; no hay ninguna `kid` nueva ni
clave nueva.

## Historial de observación (sin rotación)

- **2026-11-06**: JWKS observado por primera vez (origen de
  `auth/jwks-observado.json`).
- **2026-12-06 10:41 UTC (v5)**: re-observado, byte-idéntico.
- **2026-12-06 11:48 UTC (v11, esta re-observación)**: byte-idéntico
  de nuevo.

Sin rotación desde al menos el 2026-11-06 (~30 días).

## Notas y cautelas (lo no verificado, marcado como tal)

- `Last-Modified: Sun, 06 Dec 2026 11:48:28 GMT` coincide con la hora
  del fetch, no con la fecha de creación de la clave: es un valor
  generado por respuesta, **NO** evidencia de la edad de la clave ni
  de una rotación. No se interpreta como tal.
- Cabecera `Age` ausente y `CF-Cache-Status: MISS`: no hay evidencia
  de edad de caché; la ausencia de `Age` se registra, no se inventa
  un valor.
- `x-clerk-instance-id` de la respuesta
  (`ins_3F404ppXJ8eLkm7OVzoOnssJjwQ`) coincide con la `kid`: coherente
  con la instancia Clerk de Dexter, sin cambio.

## Tests STRICT_AUTH

**NO APLICABLE en v11**: la re-ejecución de los 24 tests
(`tests/run_tests.py`) solo se exige si hay rotación. Al no haberla,
no se re-ejecutaron; el último resultado vigente sigue siendo el de
v10 (**94/94 PASS**, 42 servidor + 28 realtime + 24 STRICT_AUTH).
No se afirma un resultado de tests que no se ha corrido en v11.

## Integridad del clon (verificación lateral)

- `server.py` md5: `1ce6217fb4d6ce2e378ac34857b1316d` — idéntico al de
  v8/v10. **Sin cambios.** (Nota: el informe-v10 cita el md5; el
  sha256 de `server.py` es distinto por ser otro algoritmo, no una
  discrepancia.)
- `auth/jwks-observado.json`: sin modificar (contenido idéntico,
  mtime anterior al fetch).

## Conclusión

Bloque 2 de ENTRADA-v11 **cerrado como SIN ROTACIÓN**. Nada que
actualizar, nada que re-testear. Próxima re-observación: en la
siguiente versión que lo pida (o si Clerk anuncia rotación).
