# Feed R2 — verificación en vivo v18 (coordinador)

**RECONSTRUIDO, no el backend real.** Re-fetch independiente del
coordinador del feed electron-updater de Dexter, 2026-12-06
13:54:44–13:54:46 UTC (14:54 CET), para verificar el hallazgo del
bloque 2 de ENTRADA-v18 (`sin-sondeo-v18.md` §4) antes de aplicar
el parche P-U01. Evidencia en `feed-r2-v18/` (7 ficheros).

## Método

5 peticiones públicas, sin auth, sin Bearer, sin claves, UA curl
por defecto, parser de última línea HTTP (el proxy CONNECT 200 no
es respuesta del origen):

| Petición | Resultado |
|---|---|
| `GET {R2}/prod/latest.yml` | **200, 357 B**, sha `dcee3111…` |
| `GET {R2}/prod/latest-mac.yml` | **200, 864 B**, sha `a7fb4f23…` |
| `HEAD {R2}/prod/Dexter-Windows-3.5.4-Setup.exe` | **200, Content-Length 115048880** |
| `GET {R2}/prod/renderer/manifest.json` | **200, 65.621 B**, sha `8015aa08…` |
| `GET {R2}/prod/latest-linux.yml` | no re-sondeado aquí (404 en el bloque 2, 13:48 UTC) |

`{R2}` = `https://pub-74bbdb71b8694c30a1d545f83a85ed5e.r2.dev`.

## Veredicto: el feed publicó Dexter 3.5.4 hoy — CONFIRMADO

- `latest.yml` (357 B, sha256
  `dcee31112cd941c59d8ac5d042944844e4c992fa72fac1f93ceebccd268806fc`):
  `version: 3.5.4`, `Dexter-Windows-3.5.4-Setup.exe`,
  sha512 `4V3jXqadpmw6/jfqS6ZEtNs8Gz8L7w6JMNrb/TMUQK3IKU9HhvKXxOo92ltUUWgd8yhkn4fwA2xfmQ3UjJP+xA==`,
  size 115048880, `releaseDate: '2026-12-06T12:29:13.513Z'`.
  ETag `"be883356f5ee2e1ef7b71c34f1224794"`, Last-Modified
  `Sun, 06 Dec 2026 12:30:23 GMT`, `Content-Type: application/yaml`,
  `Cache-Control: no-cache`.
- `latest-mac.yml` (864 B, sha256
  `a7fb4f235dda99ae7771d4303e4a5292ad1f4d8757cf2b3214de473dddb74fe0`):
  `version: 3.5.4`, 4 artefactos (x64/arm64 × zip/dmg),
  `releaseDate: '2026-12-06T12:28:07.544Z'`, ETag
  `"19b650639418ebac429c23d5e0393bf9"`, Last-Modified
  `Sun, 06 Dec 2026 12:30:24 GMT`. Tamaños: x64 zip 135.336.026,
  arm64 zip 127.301.251, x64 dmg 139.469.394, arm64 dmg 131.441.934.
- Instalador Windows 3.5.4: HEAD 200, `Content-Length: 115048880`
  (= size del yml), `Content-Type: application/x-msdos-program`,
  ETag `"47d05d177b6f2041a5e370ee07a53707-14"`, Last-Modified
  `Sun, 06 Dec 2026 12:30:04 GMT`. **No descargado** (solo
  existencia, como en v13).
- Manifiesto OTA: 200, 65.621 B, sha
  `8015aa0899a4055cebc1080315e2fa56a78468a3cf1076cbc97965d949f3b217`
  — **byte-idéntico** a `datos/manifest-envelope.json`
  (`prod-20261121T053940Z-ef84e45`, app 3.3.7). La 3.5.4 no trae
  manifiesto OTA nuevo.

## Comparación con el bloque 2 (trabajador, 13:26 UTC)

**Byte-idéntico en las 4 respuestas comparables**: `cmp` de mis
cuerpos frescos contra `sin-sondeo-v18/U01-latest-yml.curl-body`,
`U01-latest-mac-yml.curl-body` y `U03-manifest.curl-body` — 0
diferencias; shas, ETags y Last-Modified coinciden. El feed es
estable entre las 13:26 y las 13:54 UTC (misma 3.5.4).

## Comparación con v13 (12:21 UTC, 3.5.3)

- `latest.yml`: 3.5.3 → **3.5.4** (size 114.997.072 → 115.048.880,
  +51.808 B; releaseDate 2026-12-02T02:49:40.092Z →
  2026-12-06T12:29:13.513Z).
- `latest-mac.yml`: 3.5.3 → **3.5.4** (mismos 864 B; 4 artefactos
  con nombres 3.5.4).
- Manifiesto OTA: **sin cambios** (mismo sha, mismo ETag
  `"236079a2a5ebc600ef2defca7ead4fb5"`).

## Consecuencia para el clon (parche P-U01, aplicado en v18)

El clon servía 3.5.3 en las 4 rutas (`/updater/latest.yml`,
`/updater/latest-mac.yml`, `/prod/latest.yml`,
`/prod/latest-mac.yml`) — **divergía del feed real desde las
12:29 UTC de hoy**. Tras el parche, los 4 sirven los cuerpos
3.5.4 reales (copiados de estos fetches, no re-escritos a mano),
con sus ETag/Last-Modified reales y asserts sha256 en `server.py`
(véase `informe-v18.md` §2). `datos/manifest-envelope.json` NO se
toca (el manifiesto sigue en 3.3.7).

## Evidencia

Bajo `~/workspace/dexter-clon/feed-r2-v18/` (7 ficheros):

| Fichero | Contenido |
|---|---|
| `latest-yml.body` / `.headers` | 200, 357 B, 3.5.4, sha `dcee3111…` |
| `latest-mac-yml.body` / `.headers` | 200, 864 B, 3.5.4, sha `a7fb4f23…` |
| `manifest.body` / `.headers` | 200, 65.621 B, sha `8015aa08…` (= clon) |
| `setup354-head.txt` | HEAD exe 3.5.4 → 200, 115.048.880 B |

NO VERIFICADO (sin cambios vs v13): el flujo electron-updater
en un cliente Windows/macOS real contra el feed, el cliente
Linux AppImage, la estabilidad temporal de la 3.5.4 más allá de
hoy (el feed puede moverse de nuevo; primera observación
13:26 UTC, segunda 13:54 UTC), y el binario 3.5.4 en sí
(115.048.880 B, no descargado ni analizado; su `main.js` podría
cambiar call sites — si se captura, re-auditar).
