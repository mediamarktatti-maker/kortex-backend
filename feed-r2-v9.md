# Feed R2 — re-verificación v9 (bloque 3 de ENTRADA-v9)

**RECONSTRUIDO, no el backend real.** Informe del trabajador del
bloque 3 de ENTRADA-v9 (re-verificar el feed R2). Base: v8 (299
endpoints, tests 94/94). **No se editó `server.py` ni ningún archivo
compartido**: solo este informe y los cuerpos descargados bajo
`feed-r2-v9/`. v1–v8 y captura-total intactos (no se tocaron).

**Veredicto en una línea: SIN CAMBIOS — el feed R2 sigue en
`3.5.3`, byte-idéntico a lo observado el 2026-12-06 11:13–11:15 UTC
(v8) y a `datos/latest*.real` del clon; no hay versión > 3.5.3.**

Verificaciones en vivo: **2026-12-06 11:29–11:30 UTC**
(12:29–12:30 CET). Solo lectura, GET. Base:
`https://pub-74bbdb71b8694c30a1d545f83a85ed5e.r2.dev/prod/`.

## 1. Tabla de fetches: antes (v8, 2026-12-06 11:13–11:15 UTC) vs hoy

| URL | Hoy (2026-12-06 11:29–11:30 UTC) | Antes (v8, §2) | Cambio |
|---|---|---|---|
| `/prod/latest.yml` | **200, 357 B**, `version: 3.5.3`, sha256 `b02433fcf117cbb8fcf4ce740f5d5892ae060b6fa01a622db18a28f383d25c76`, ETag `"6295a226551b2dff564ec071bf2455db"`, Last-Modified `Wed, 02 Dec 2026 02:50:53 GMT`, `Content-Type: application/yaml`, `Cache-Control: no-cache`, `releaseDate 2026-12-02T02:49:40.092Z` | 200, 357 B, mismo sha256, mismo ETag, mismo Last-Modified | **NINGUNO — byte-idéntico** (`cmp` contra `datos/latest.yml.real` OK) |
| `/prod/latest-mac.yml` | **200, 864 B**, `version: 3.5.3`, sha256 `070c2517e681b71d733fbb1117421adccd5871e64d25786e17d96a9aa2996ff4`, ETag `"e7eb8585af8564a4aeca12eedfd1de9e"`, Last-Modified `Wed, 02 Dec 2026 02:50:54 GMT`, `Content-Type: application/yaml`, `Cache-Control: no-cache`, `releaseDate 2026-12-02T02:49:54.403Z` | 200, 864 B, mismo sha256, mismo ETag, mismo Last-Modified | **NINGUNO — byte-idéntico** (`cmp` contra `datos/latest-mac.yml.real` OK) |
| `/prod/renderer/manifest.json` | **200, 65.621 B**, sha256 `8015aa0899a4055cebc1080315e2fa56a78468a3cf1076cbc97965d949f3b217`, ETag `"236079a2a5ebc600ef2defca7ead4fb5"`, Last-Modified `Sat, 21 Nov 2026 05:39:50 GMT`, `Content-Type: application/json`, `Cache-Control: no-cache`; sobre `prod-20261121T053940Z-ef84e45`, app `3.3.7` | 200, 65.621 B, mismo sha256 | **NINGUNO — byte-idéntico** |
| `/prod/Dexter-Windows-3.5.4-Setup.exe` | **404 Not Found**, 27.150 B (página Cloudflare "Object not found") | 404, 27.150 B (v8) | **Ninguno — no hay versión > 3.5.3** |
| `/prod/latest-linux.yml` | **404**, 27.150 B | 404, 27.150 B (v8) | Ninguno — sigue sin haber nada para Linux |

## 2. Conclusión

- **Versión del feed hoy: 3.5.3** (Windows y macOS, misma
  `releaseDate` 2026-12-02). No ha aparecido ninguna versión
  > 3.5.3: no hay `3.5.4`, no hay cambios de ETag, Last-Modified
  ni cuerpos desde el 2026-12-02, y el manifiesto OTA tampoco
  cambió (sigue en el sobre `prod-20261121T053940Z-ef84e45`,
  app 3.3.7).
- El feed sigue sin publicar nada para Linux
  (`latest-linux.yml` 404).
- **Nada que actualizar en el clon**: `datos/latest.yml.real`
  (357 B) y `datos/latest-mac.yml.real` (864 B) siguen
  byte-idénticos al feed real (`cmp` OK en ambos). Las 4 rutas
  del clon (`/updater/latest.yml`, `/updater/latest-mac.yml`,
  `/prod/latest.yml`, `/prod/latest-mac.yml`) siguen sirviendo
  los bytes reales vigentes. No se descargó ningún instalador
  (no había versión nueva que lo exigiera).

## 3. Cuerpos descargados (evidencia, en el clon — no solo /tmp)

Bajo `~/workspace/dexter-clon/feed-r2-v9/`:

| Fichero | Contenido |
|---|---|
| `latest.yml.body` | 357 B, sha256 `b02433fc…` (= `datos/latest.yml.real`) |
| `latest.yml.headers` | Cabeceras del fetch de hoy (200, ETag, Last-Modified) |
| `latest-mac.yml.body` | 864 B, sha256 `070c2517…` (= `datos/latest-mac.yml.real`) |
| `latest-mac.yml.headers` | Cabeceras del fetch de hoy |
| `manifest.json.body` | 65.621 B, sha256 `8015aa08…` |
| `manifest.json.headers` | Cabeceras del fetch de hoy |
| `setup-3.5.4.body` | 27.150 B, página 404 de Cloudflare |
| `setup-3.5.4.headers` | Cabeceras del fetch de hoy (404) |
| `latest-linux.yml.body` | 27.150 B, página 404 de Cloudflare |

## 4. Qué queda NO VERIFICADO (sin cambios respecto a v8 §6)

1. Flujo descarga/instalación de electron-updater en Windows
   (cliente 3.5.3 → `update-not-available`; haría falta un
   cliente < 3.5.3, que no existe en el material) y en macOS
   (ninguna sesión Mac observada).
2. Comportamiento del cliente Windows real contra el feed
   (ninguna sesión Windows observada en ninguna versión).
3. Qué haría un cliente Linux AppImage contra el feed real
   (el feed 404 `latest-linux.yml`; no hay AppImage de Dexter
   conocido).
4. Estabilidad temporal más allá de hoy: el feed no cambió
   entre el 2026-12-05 23:33 UTC y hoy 11:29 UTC (mismos
   ETag/Last-Modified/cuerpos); una release futura (> 3.5.3)
   invalidaría `datos/latest*.real` y exigiría re-fetch de los
   cuerpos reales.

## Fuentes

- Feed real: `https://pub-74bbdb71b8694c30a1d545f83a85ed5e.r2.dev/prod/`
  (`latest.yml`, `latest-mac.yml`, `renderer/manifest.json`,
  `Dexter-Windows-3.5.4-Setup.exe`, `latest-linux.yml`),
  fetches 2026-12-06 11:29–11:30 UTC.
- Referencia anterior: `latest-yml-v8.md` §2 (fetches 2026-12-06
  11:13–11:15 UTC) e `informe-v8.md` (bloque 2).
- Clon: `datos/latest.yml.real` (357 B, sha256 `b02433fc…`),
  `datos/latest-mac.yml.real` (864 B, sha256 `070c2517…`).
