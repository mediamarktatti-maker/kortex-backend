# Feed R2 — re-verificación v13 (bloque 1 de ENTRADA-v13)

**RECONSTRUIDO, no el backend real.** Informe del trabajador del
bloque 1 de ENTRADA-v13 (re-verificar el feed R2). Base: v12 (299
endpoints, tests 95/95, `server.py` md5
`2ec63a5a22aa5c226c09bfe913fa22b0`). **No se editó `server.py` ni
ningún archivo compartido**: solo este informe y los cuerpos
descargados bajo `feed-r2-v13/`. v1–v12 y captura-total intactos
(no se tocaron; `server.py` md5 verificado intacto tras el trabajo).

**Veredicto en una línea: SIN CAMBIOS — el feed R2 sigue en
`3.5.3`, byte-idéntico a lo observado el 2026-12-06 11:29–11:30 UTC
(v9) y a `datos/latest*.real` / `datos/manifest-envelope.json` del
clon; no hay versión > 3.5.3.**

Verificaciones en vivo: **2026-12-06 12:21:08–12:21:12 UTC**
(13:21–13:21 CET). Solo lectura, GET públicos, sin autenticación,
sin datos personales. Base:
`https://pub-74bbdb71b8694c30a1d545f83a85ed5e.r2.dev/prod/`.
No se descargó ningún instalador (solo sondas de existencia).

## 1. Tabla de fetches: hoy (v13) vs v9

| URL | Hoy (2026-12-06 12:21 UTC) | v9 (2026-12-06 11:29 UTC) | Cambio |
|---|---|---|---|
| `/prod/latest.yml` | **200, 357 B**, `version: 3.5.3`, sha256 `b02433fcf117cbb8fcf4ce740f5d5892ae060b6fa01a622db18a28f383d25c76`, ETag `"6295a226551b2dff564ec071bf2455db"`, Last-Modified `Wed, 02 Dec 2026 02:50:53 GMT`, `Content-Type: application/yaml`, `Cache-Control: no-cache`, `releaseDate 2026-12-02T02:49:40.092Z`, `path: Dexter-Windows-3.5.3-Setup.exe` | 200, 357 B, mismo sha256, mismo ETag, mismo Last-Modified | **NINGUNO — byte-idéntico** (`cmp` contra `datos/latest.yml.real` OK) |
| `/prod/latest-mac.yml` | **200, 864 B**, `version: 3.5.3`, sha256 `070c2517e681b71d733fbb1117421adccd5871e64d25786e17d96a9aa2996ff4`, ETag `"e7eb8585af8564a4aeca12eedfd1de9e"`, Last-Modified `Wed, 02 Dec 2026 02:50:54 GMT`, `Content-Type: application/yaml`, `Cache-Control: no-cache`, `releaseDate 2026-12-02T02:49:54.403Z`, `path: Dexter-Mac-3.5.3-x64-Installer.zip` | 200, 864 B, mismo sha256, mismo ETag, mismo Last-Modified | **NINGUNO — byte-idéntico** (`cmp` contra `datos/latest-mac.yml.real` OK) |
| `/prod/renderer/manifest.json` | **200, 65.621 B**, sha256 `8015aa0899a4055cebc1080315e2fa56a78468a3cf1076cbc97965d949f3b217`, ETag `"236079a2a5ebc600ef2defca7ead4fb5"`, Last-Modified `Sat, 21 Nov 2026 05:39:50 GMT`, `Content-Type: application/json`, `Cache-Control: no-cache`; sobre `prod-20261121T053940Z-ef84e45`, app `3.3.7` | 200, 65.621 B, mismo sha256 | **NINGUNO — byte-idéntico** (`cmp` contra `datos/manifest-envelope.json` OK) |
| `/prod/Dexter-Windows-3.5.4-Setup.exe` | **404 Not Found**, 27.150 B (página Cloudflare "Object not found"), sha256 `62c1c0b235e26952857139537b65f8272026cd1c385c1bf6dba20481ee8a6619`, idéntico a `datos/r2-404.html` | 404, 27.150 B (v9) | **Ninguno — no hay versión > 3.5.3** |
| `/prod/latest-linux.yml` | **404**, 27.150 B, mismo sha256 `62c1c0b2…` | 404, 27.150 B (v9) | Ninguno — sigue sin haber nada para Linux |

Tiempos de fetch (curl, hoy): latest.yml 1,10 s; latest-mac.yml
0,73 s; manifest.json 0,53 s; setup-3.5.4 0,64 s; latest-linux.yml
0,57 s. Las cabeceras `Date` de hoy son las únicas que difieren
respecto a v9 (esperable: fecha de la respuesta); ETag,
Last-Modified, Content-Length y cuerpos son idénticos.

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
  byte-idénticos al feed real (`cmp` OK en ambos), y el
  manifiesto servido por el clon sigue siendo el vigente
  (`cmp` contra `datos/manifest-envelope.json` OK). Las 4 rutas
  del clon (`/updater/latest.yml`, `/updater/latest-mac.yml`,
  `/prod/latest.yml`, `/prod/latest-mac.yml`) siguen sirviendo
  los bytes reales vigentes. **Parche propuesto: ninguno.**

## 3. Cuerpos descargados (evidencia, en el clon — no solo /tmp)

Bajo `~/workspace/dexter-clon/feed-r2-v13/`:

| Fichero | Contenido |
|---|---|
| `latest.yml.body` | 357 B, sha256 `b02433fc…` (= `datos/latest.yml.real`) |
| `latest.yml.headers` | Cabeceras del fetch de hoy (200, ETag, Last-Modified) |
| `latest-mac.yml.body` | 864 B, sha256 `070c2517…` (= `datos/latest-mac.yml.real`) |
| `latest-mac.yml.headers` | Cabeceras del fetch de hoy |
| `manifest.json.body` | 65.621 B, sha256 `8015aa08…` (= `datos/manifest-envelope.json`) |
| `manifest.json.headers` | Cabeceras del fetch de hoy |
| `setup-3.5.4.body` | 27.150 B, página 404 de Cloudflare, sha256 `62c1c0b2…` (= `datos/r2-404.html`) |
| `setup-3.5.4.headers` | Cabeceras del fetch de hoy (404) |
| `latest-linux.yml.body` | 27.150 B, página 404 de Cloudflare, sha256 `62c1c0b2…` |
| `latest-linux.yml.headers` | Cabeceras del fetch de hoy (404) |

## 4. Qué queda NO VERIFICADO (sin cambios respecto a v9 §4)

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
   entre el 2026-12-06 11:29 UTC (v9) y hoy 12:21 UTC (mismos
   ETag/Last-Modified/cuerpos); una release futura (> 3.5.3)
   invalidaría `datos/latest*.real` y exigiría re-fetch de los
   cuerpos reales.

## Fuentes

- Feed real: `https://pub-74bbdb71b8694c30a1d545f83a85ed5e.r2.dev/prod/`
  (`latest.yml`, `latest-mac.yml`, `renderer/manifest.json`,
  `Dexter-Windows-3.5.4-Setup.exe`, `latest-linux.yml`),
  fetches 2026-12-06 12:21:08–12:21:12 UTC.
- Referencia anterior: `feed-r2-v9.md` §1 (fetches 2026-12-06
  11:29–11:30 UTC).
- Clon: `datos/latest.yml.real` (357 B, sha256 `b02433fc…`),
  `datos/latest-mac.yml.real` (864 B, sha256 `070c2517…`),
  `datos/manifest-envelope.json` (65.621 B, sha256 `8015aa08…`),
  `datos/r2-404.html` (27.150 B, sha256 `62c1c0b2…`).
