# `latest.yml` electron-updater — bloque 2, v8 (2026-12-06)

**RECONSTRUIDO, no el backend real.** Informe del trabajador del
bloque 2 de ENTRADA-v8 (`latest.yml` electron-updater). Base: v7
(299 endpoints, tests 92/92). **No se editó `server.py` ni ningún
archivo compartido**: solo este informe. v1–v7 y captura-total
intactos (no se tocaron).

**Veredicto en una línea: el feed R2 sigue en `3.5.3` sin ningún
cambio desde el 2026-12-05; el cliente Linux nunca pide `latest.yml`
(comportamiento idéntico real/clon); el clon SÍ sirve
`/updater/latest.yml` pero con un cuerpo reconstruido que dice
`version: 3.3.7` (el real dice `3.5.3`) — parche propuesto P1+P2
(abajo), sin aplicar.**

Verificaciones en vivo: 2026-12-06 11:13–11:15 UTC (12:13–12:15 CET).
Servidor del clon levantado para la prueba en `127.0.0.1:18201`
(DB temporal `/tmp/clon-latestyml-v8.db`, borrada después) y
**parado al final, puerto 18201 libre confirmado**.

## 1. Qué es `latest.yml` en electron-updater / electron-builder

Fuente primaria: doc oficial electron-builder, "Auto Update"
(https://www.electron.build/v26/docs/features/auto-update/,
consultada 2026-12-06 11:15 UTC) + el SDK `electron-updater`
embe­bido en el propio `main.js` del cliente Dexter (ver §3).

### 1.1 Formato

`latest.yml` es el **manifiesto de canal** que `electron-builder`
genera junto a cada release y que `electron-updater` descarga para
decidir si hay una versión nueva. Es YAML plano, con estos campos
(los que el `autoUpdater` lee; `UpdateInfo` en la doc oficial):

| Campo | Obligatorio | Uso del autoUpdater |
|---|---|---|
| `version` | sí | SemVer de la release del feed; se compara con la versión instalada (`semver.gt` → hay update; `eq` → `update-not-available`; `lt` → solo si `allowDowngrade`) |
| `files[]` | sí | Ficheros descargables de esa release |
| `files[].url` | sí | Nombre/ruta relativa al feed (las URLs son relativas: el instalador debe estar en la misma carpeta que el YAML) |
| `files[].sha512` | sí | Hash base64 del instalador; el updater **rechaza un feed en el que algún fichero no tenga sha512** y verifica la descarga contra él |
| `files[].size` | sí | Tamaño en bytes del instalador |
| `path` | sí (formato ≥2.15) | Fichero principal de la release (duplica `files[0].url`) |
| `sha512` | sí (formato ≥2.15) | Hash del fichero principal (duplica `files[0].sha512`) |
| `releaseDate` | sí | Fecha ISO 8601 de la release |
| `releaseName` / `releaseNotes` | no | Nombre/notas de la release |
| `stagingPercentage` | no | Rollout por etapas (0–100) |
| `minimumSystemVersion` | no | Versión mínima del SO exigida |

Ejemplo real (el feed de Dexter, §2 — cuerpo íntegro verificado):

```yaml
version: 3.5.3
files:
  - url: Dexter-Windows-3.5.3-Setup.exe
    sha512: anyyeSMDR+mhEgTAlyHzXlOJpX6nwBTho1e5neFsZq/NXXo562EwkPJX8FWOSDszD8fYE1z0Vwmb5yT7BOiBTQ==
    size: 114997072
path: Dexter-Windows-3.5.3-Setup.exe
sha512: anyyeSMDR+mhEgTAlyHzXlOJpX6nwBTho1e5neFsZq/NXXo562EwkPJX8FWOSDszD8fYE1z0Vwmb5yT7BOiBTQ==
releaseDate: '2026-12-02T02:49:40.092Z'
```

El flujo completo es: `checkForUpdates()` → GET del fichero de
canal → comparar `version` → si es mayor, descargar el fichero de
`files` (con `sha512` verificado) → instalar al salir
(`autoInstallOnAppQuit`) o con `quitAndInstall()`.

### 1.2 Qué fichero de canal pide cada plataforma

El nombre **no está en el código Dexter** (no hay literales
`latest.yml`/`latest-mac.yml` en `main.js`: lo construye el SDK).
La regla vive en el SDK embebido
(`extraido/exe-asar/dist-electron/main.js`):

- `getChannelFilename` (línea 31160): `` `${e}.yml` ``.
- `getChannelFilePrefix` (líneas 31205–31211): `linux` →
  `"-linux"` (+ `"-<arch>"` si arch ≠ x64); `darwin` → `"-mac"`;
  Windows → `""` (sin sufijo, "por razones históricas").
- `getDefaultChannelName` (líneas 31212–31213):
  `getCustomChannelName("latest")` → canal `latest` + prefijo.

Resultado (doc oficial §"File Generated and Uploaded in Addition",
confirmado por el SDK):

| Plataforma / target | Fichero de canal | Updater |
|---|---|---|
| Windows NSIS | `latest.yml` | `NsisUpdater` |
| macOS DMG (+ zip obligatorio) | `latest-mac.yml` | `MacUpdater` (Squirrel.Mac; la actualización se instala desde el `.zip`, no desde el `.dmg`) |
| Linux AppImage | `latest-linux.yml` | `AppImageUpdater` |
| Linux DEB / RPM / Pacman | `latest-linux.yml` | `DebUpdater` / `RpmUpdater` / `PacmanUpdater` (mismo fichero de canal; el updater elige el artefacto por extensión) |

Targets auto-actualizables según la doc oficial: macOS DMG,
Linux AppImage/DEB/Pacman/RPM, Windows NSIS. **Squirrel.Windows
no está soportado.**

### 1.3 Cuándo se consulta

- Solo si la app está **empaquetada** (`app.isPackaged`): el SDK
  (`checkForUpdates`, líneas 32473–32485) no hace nada en dev
  salvo `forceDevUpdateConfig`.
- La URL base sale de `app-update.yml` (en `resources/`,
  generado por electron-builder; la doc dice "no llamar a
  `setFeedURL`"), y el updater **añade el nombre del fichero de
  canal a esa URL base por sí mismo**.
- El proveedor es `generic`: un simple servidor HTTPS estático;
  con este proveedor electron-builder **no sube nada**: los
  ficheros hay que publicarlos a mano en el bucket.
- Dexter llama a `checkForUpdates()` en arranque, cada 30 min y
  al recuperar el foco (ver §3.2).

## 2. Estado del feed R2 en vivo hoy (2026-12-06, solo lectura, GET)

Base: `https://pub-74bbdb71b8694c30a1d545f83a85ed5e.r2.dev/prod/`.
Fetches con `curl`, 2026-12-06 11:13–11:15 UTC.

| URL | Hoy | Antes | Cambio |
|---|---|---|---|
| `/prod/latest.yml` | 200, **357 B**, `version: 3.5.3`, sha256 `b02433fc…`, ETag `"6295a226551b2dff564ec071bf2455db"`, Last-Modified `Wed, 02 Dec 2026 02:50:53 GMT`, `releaseDate 2026-12-02T02:49:40.092Z` | U01a (sondeo 2026-12-05 23:33 UTC): 200, 357 B, mismo ETag, mismo Last-Modified | **NINGUNO — cuerpo byte-idéntico** (`cmp` contra `U01a-…-latest-yml.body` OK) |
| `/prod/latest-mac.yml` | 200, **864 B**, `version: 3.5.3`, sha256 `070c2517…`, ETag `"e7eb8585af8564a4aeca12eedfd1de9e"`, Last-Modified `Wed, 02 Dec 2026 02:50:54 GMT`, `releaseDate 2026-12-02T02:49:54.403Z` | Observado 2026-12-05 10:51 UTC (`dexter-forense/huecos/08-angulos-nuevos.md` A10): mismos tamaños/sha512 | **NINGUNO** |
| `/prod/latest-linux.yml` | **404** (página Cloudflare "Object not found", 27.150 B) | No probado antes en el sondeo | Nuevo dato: **no existe en el feed** |
| `/prod/latest-linux-arm64.yml` | **404** (27.150 B) | — | No existe |
| `/prod/app-update.yml` | **404** (27.150 B) | U01b (2026-12-05): 404, 27.150 B | Ninguno |
| `/prod/renderer/manifest.json` | 200, **65.621 B**, sha256 `8015aa08…` | U03 (2026-12-05): 200, 65.621 B, mismo sha | **NINGUNO — byte-idéntico** |
| `/prod/Dexter-Windows-3.5.4-Setup.exe` | **404** (27.150 B) | — | **No hay versión > 3.5.3** |

Contenido íntegro de `/prod/latest-mac.yml` hoy (864 B):

```yaml
version: 3.5.3
files:
  - url: Dexter-Mac-3.5.3-x64-Installer.zip
    sha512: qwdKivEsa1bs1XK6+XlDEbG2M2SK+HpBvLHxydFXzziLdW1RU+Y+GtYgkeZyW9Nj3z0ciiIZhsG+ZhK9O+gVmg==
    size: 135273967
  - url: Dexter-Mac-3.5.3-arm64-Installer.zip
    sha512: 1TjPtIh0AZcCcUVm2oDzQvZ63JAe9HXfWGnqmGoAJVbe76ZnXNHp/yQqaKYxr2XNesZBI69OLcbYcJ+vqtm+eA==
    size: 127238846
  - url: Dexter-Mac-3.5.3-x64-Installer.dmg
    sha512: spGjzei7F2Yb1HhN7mHv+Er/gtr8MxJ4zuHLLiVbysopyBHCrhpUqLEGhRptZbvri2c0r69Bc2YgZGA9tvq89A==
    size: 139352570
  - url: Dexter-Mac-3.5.3-arm64-Installer.dmg
    sha512: MG0jhb3pJecIv2dIEstC3YcIYyg7YqjiXV6uoQsujflKPgEPmhQ6sW6FL+zMobx6XsayUwFC/Bi8lGX8FcuEBg==
    size: 131354541
path: Dexter-Mac-3.5.3-x64-Installer.zip
sha512: qwdKivEsa1bs1XK6+XlDEbG2M2SK+HpBvLHxydFXzziLdW1RU+Y+GtYgkeZyW9Nj3z0ciiIZhsG+ZhK9O+gVmg==
releaseDate: '2026-12-02T02:49:54.403Z'
```

### 2.1 Controles cruzados (los artefactos del feed son los analizados)

- **Windows**: sha512 de `latest.yml`
  (`anyyeSMD…BTQ==`) **COINCIDE** con el sha512 calculado en local
  de `dexter-forense/descargas/dexter-copilot-windows.exe`
  (114.997.072 B). El instalador del feed es el instalador ya
  analizado en el forense.
- **Mac x64 DMG**: sha512 de `latest-mac.yml`
  (`spGjzei7…tvq89A==`) **COINCIDE** con el DMG x64 entregado
  (`dexter-mac-x64-20261205.zip`: 139.352.570 B; el informe Mac
  registra la coincidencia explícita).
- **Manifiesto OTA**: 65.621 B, sha256 `8015aa08…`, idéntico al
  `ota-manifest.json` del clon (el sobre firmado `prod-20261121T053940Z-ef84e45`, app 3.3.7).

### 2.2 Conclusión del feed

- **Versión del feed hoy: 3.5.3** (Windows y macOS, misma
  `releaseDate` 2026-12-02). **No ha aparecido ninguna versión
  > 3.5.3**: no hay `3.5.4`, no hay cambios de ETag ni de
  Last-Modified desde el 2026-12-02, y el manifiesto OTA tampoco
  cambió.
- El feed **no publica nada para Linux** (`latest-linux.yml` 404):
  coherente con que Dexter no distribuye AppImage/deb/rpm
  (instaladores conocidos: `.exe` NSIS Windows, `.dmg`/`.zip` Mac).
- No se descargó ningún instalador nuevo (orden: solo manifiesto/
  latest.yml si aparecía versión nueva; no apareció ninguna).

## 3. Qué hace el cliente (JS del cliente 3.5.3, con file:line)

Fuentes: `dexter-forense/extraido/exe-asar/dist-electron/main.js`
(52.680 líneas; SDK `electron-updater` embebido + código Dexter) y
`dexter-forense/extraido/exe-app/resources/app-update.yml`
(original, sin parchear).

### 3.1 Configuración del updater

`app-update.yml` original del cliente:

```yaml
provider: generic
url: https://pub-74bbdb71b8694c30a1d545f83a85ed5e.r2.dev/prod
updaterCacheDirName: moderai-desktopapp-updater
publisherName:
  - Dexter Forge Inc.
```

Es decir: proveedor genérico, feed base `{R2}/prod`. El SDK añade
`latest.yml` (Windows), `latest-mac.yml` (macOS) o
`latest-linux.yml` (Linux) a esa base.

### 3.2 Código Dexter que dispara el check

- `VI(e, t)` — `main.js:46554-46566`: guarda anti-throttle
  (`bb`, por defecto `gxe` = 60 s), loguea
  `` `[updater] checking (${e})` `` y llama
  `kt.autoUpdater.checkForUpdates()`; en fallo loguea
  `` `[updater] check failed (${e})` ``. Solo si `V.isPackaged`
  (línea 46555: `if (!V.isPackaged || Pl || Gu) return;`).
- `vxe()` — `main.js:46600-46653`: inicialización. Fija
  `autoUpdater.autoDownload = !0`,
  `autoUpdater.autoInstallOnAppQuit = !0`,
  `autoUpdater.logger = console`,
  `autoUpdater.disableDifferentialDownload = !0` (línea 46614);
  si es `NsisUpdater`, envuelve `verifyUpdateCodeSignature` con
  verificación propia (`hxe`, líneas 46614–46626); suscribe los
  eventos `checking-for-update` / `update-available` /
  `update-not-available` / `download-progress` /
  `update-downloaded` / `error` (reemiten por IPC
  `app:update:*`); programa `setInterval(VI("interval"), 30 min)`
  (`mxe`, línea 46647) y `V.on("browser-window-focus", VI("window-focus", 5 min))`
  (`_xe`, línea 46647); en `power-resume` vuelve a chequear
  (línea 46649); y arranca con `zg("startup")` → `VI("startup", 0)`
  (líneas 46598, 46653).
- `Mj()` — `main.js:46568-46575`: lee la `url:` de
  `app-update.yml` en `process.resourcesPath` (regex sobre el
  fichero). `Uj()` (líneas 46576–46579) deriva el feed `/prod`
  desde un feed `/beta`. `yxe()` (líneas 46580–46597,
  `move-to-prod` por IPC): cambia el feed a `/prod` con
  `autoInstallOnAppQuit = !1`, hace `checkForUpdates()` y, si hay
  update, escribe el marcador `update-feed-moved-to-prod` en
  `userData` y devuelve la versión.
- `appUpdateConfigPath` (SDK, líneas 31078–31079): empaquetado →
  `resources/app-update.yml`; dev → `dev-app-update.yml`.

### 3.3 Comportamiento por plataforma (código + observado)

| Plataforma | Qué pediría | Qué se observó |
|---|---|---|
| **Windows (NSIS)** | `GET {feed}/latest.yml` | **NO VERIFICADO** — no hay ninguna sesión Windows observada; el cliente Windows es el único que pediría `latest.yml`. El instalador es NSIS (stub 32 bits, forense v7) y `vxe` instala el override de firma solo si `instanceof NsisUpdater`. |
| **macOS** | `GET {feed}/latest-mac.yml` | **NO VERIFICADO** — no hay sesión Mac observada. El feed sirve `latest-mac.yml` 3.5.3 con 4 artefactos; Squirrel.Mac instalaría desde el `.zip` (el `path` apunta al zip x64). |
| **Linux (sesiones observadas)** | `GET {feed}/latest-linux.yml` **solo si es AppImage** | **Nunca pedido en ninguna sesión** (captura total v3, captura larga 51 flujos, sesiones clon P1/R1–R4, v4-trigger): cero peticiones `latest*.yml` al clon ni al real. Causa en código: `AppImageUpdater.isUpdaterActive` (`main.js:32904`) devuelve `false` si `process.env.APPIMAGE == null` (loguea `APPIMAGE env is not defined, current application is not an AppImage` — línea que aparece en ambos logs, real y clon, según `informe-sesion-v3.md` §2). El cliente Linux de las sesiones corre desempaquetado/desde directorio, no como AppImage, y no hay target deb/rpm/pacman detectable (el SDK loguea `Unable to detect 'package-type'`, `main.js:33560`). El `checkForUpdates()` de `[updater] checking (startup)` no emite petición HTTP ni resuelve con líneas de resultado en el log. **Comportamiento idéntico real vs clon: no es una discrepancia del clon.** |
| **Linux deb/rpm** | `latest-linux.yml` (mismo fichero) | NO VERIFICADO — no existe ese artefacto en el feed (404) ni instalador deb/rpm conocido. |

Nota: el feed R2 no tiene `latest-linux.yml` (404, §2), así que
incluso un cliente Linux AppImage recibiría 404 del feed real
(`ERR_UPDATER_CHANNEL_FILE_NOT_FOUND` en el SDK, `main.js:31430`).

### 3.4 El otro canal de update (no confundir)

El manifiesto OTA `renderer/manifest.json` (65.621 B, app 3.3.7)
**no es `electron-updater`**: es el sobre firmado del renderer
que el cliente pide 2 veces por arranque (`main.js:69282`,
canal = último segmento del feed) y que sí se observó en vivo
(sesiones v3: 2 fetches por arranque, `main_mismatch` idéntico
real/clon). `latest.yml` (app 3.5.3) versiona el **binario**;
el manifiesto OTA (app 3.3.7) versiona el **renderer**. Son
versiones distintas por diseño, no un error.

## 4. Qué sirve hoy el clon para `latest.yml`

Verificado en vivo contra `server.py` v7 (puerto 18201,
2026-12-06 11:15 UTC; servidor parado después, puerto libre):

| Ruta en el clon | Respuesta hoy |
|---|---|
| `GET /updater/latest.yml` (U01, `server.py:1549-1556`) | **200, 292 B, `Content-Type: text/yaml; charset=utf-8`** |
| `GET /prod/latest.yml` | **404** `{"ok":false,"error":"ruta_no_encontrada","clon":"dexter-clon-backend-v7","nota":"Ruta fuera del contrato v8 + OTA (299 endpoints)."}`, 132 B |
| `GET /prod/latest-mac.yml` | **404**, mismo cuerpo 132 B |
| `GET /prod/latest-linux.yml` | **404**, mismo cuerpo 132 B |
| `GET /updater/renderer/manifest.json` y `GET /prod/renderer/manifest.json` | **200, 65.621 B**, sha256 `8015aa08…` = **idéntico al real de hoy** |

Cuerpo exacto que sirve el clon en `/updater/latest.yml` (292 B):

```yaml
# latest.yml RECONSTRUIDO desde el manifiesto OTA real prod-20261121T053940Z-ef84e45
# El latest.yml real de electron-updater NO esta en el material.
version: 3.3.7
files:
  - url: ota-manifest.json
    sha256: d9fc472e00cda8a6fca7172113e131938a3428af57ec2a0fe5c1c5afaa932984
    size: 61538
```

### 4.1 Divergencias clon vs real (todas reproducibles)

1. **Versión equivocada: `3.3.7` vs `3.5.3`.** El clon deriva
   `version` de `OTA_MANIFEST['app_version']` (`ota-manifest.json`,
   app 3.3.7), que es la versión del **renderer**, no la del
   **binario**. El `latest.yml` real dice `3.5.3`. El comentario
   del propio cuerpo ("El latest.yml real NO esta en el material")
   es **falso desde el 2026-12-05**: el real SÍ está en el material
   (sondeo U01a, 357 B) y se re-verificó byte-idéntico hoy.
2. **Fichero equivocado**: el clon anuncia `ota-manifest.json`
   (61.538 B, hash **sha256**, no sha512); el real anuncia
   `Dexter-Windows-3.5.3-Setup.exe` (114.997.072 B, **sha512**).
   Un cliente que usara el yml del clon rechazaría el feed
   (electron-updater exige sha512 en todos los ficheros) y, si
   llegara a descargar, pediría `ota-manifest.json` al clon
   (U02 lo serviría, pero no es un instalador).
3. **Faltan las rutas del feed real**: `/prod/latest.yml` y
   `/prod/latest-mac.yml` dan 404 en el clon; en el real son 200.
   El clon solo tiene el alias local `/updater/*`. Un cliente con
   `app-update.yml` apuntando al feed real (`.../prod`) no
   encontraría el canal en el clon.
4. **Falta `latest-mac.yml` entero**: el clon no sirve ningún
   manifiesto Mac (ni en `/updater/` ni en `/prod/`).
5. **Cabeceras**: el clon responde `Content-Type: text/yaml;
   charset=utf-8` + `X-Dexter-Clon: dexter-clon-backend-v7
   reconstruido` + CORS (`Access-Control-Allow-*`) +
   `Server: DexterClon/1.0 Python/3.12.3`; el real responde
   `Content-Type: application/yaml`, `Server: cloudflare`,
   `Cache-Control: no-cache`, `ETag`, `Last-Modified`,
   `Accept-Ranges: bytes`. Nota de mecanismo: `_send_bytes`
   (`server.py:682-700`) emite `X-Dexter-Clon` **siempre**
   (línea 693); `api_headers=False` solo suprime
   `x-api-version`/`x-request-id`. El `X-Dexter-Clon` es la marca
   propia del clon en todas sus respuestas (decisión v6), no un
   defecto de esta ruta; se lista aquí solo como delta exacto.
6. **404 de `latest-linux.yml`**: el clon 404 (132 B JSON) y el
   real 404 (27.150 B página HTML Cloudflare) — mismo status,
   cuerpo distinto (divergencia genérica del 404 del clon, no
   específica de este bloque).

### 4.2 Qué NO es divergencia

- Que el cliente Linux no pida `latest.yml`: idéntico en real y
  clon (§3.3). El clon ya responde 200 en `/updater/latest.yml`
  (U01 existe desde v2/v3: 292 B, verificado en sesion-v3).
- El manifiesto OTA 65.621 B es byte-idéntico al real.

## 5. Parche propuesto (exacto; NO aplicado — lo aplica el coordinador)

Objetivo: que el clon sirva **los bytes reales** del canal
electron-updater (ya están en el material: sondeo U01a y fetch de
hoy), en las rutas reales y en el alias local, sin tocar el
dispatch del resto.

### P1 — Servir el `latest.yml` real (357 B, 3.5.3) en U01

- Guardar el cuerpo real como dato, p. ej.
  `datos/latest.yml.real` (357 B, sha256
  `b02433fcf117cbb8fcf4ce740f5d5892ae060b6fa01a622db18a28f383d25c76`),
  copiado de
  `../dexter-forense/captura-total/sondeo-backend/respuestas/updater/U01a-get-pub-74bbdb71b8694c30a1d545f83a85ed5e-r2-dev-prod-latest-yml.body`
  (re-verificado byte-idéntico hoy, §2).
- En `_updater`, `eid == "U01"` (`server.py:1549-1556`):
  sustituir la construcción del YAML reconstruido por servir
  esos bytes tal cual, `Content-Type: application/yaml`
  (sin `; charset=utf-8`), `api_headers=False` (como ahora).
- Efecto: `/updater/latest.yml` → 200, 357 B, `version: 3.5.3`,
  `Dexter-Windows-3.5.3-Setup.exe`, sha512 real,
  `releaseDate 2026-12-02T02:49:40.092Z`. El comentario falso
  ("NO esta en el material") desaparece con el cuerpo viejo.
- Test sugerido: GET `/updater/latest.yml` → 200, 357 B, sha256
  `b02433fc…`; `version: 3.5.3` en el cuerpo.

### P2 — Añadir `latest-mac.yml` real y las rutas `/prod/*`

- Guardar el cuerpo real como `datos/latest-mac.yml.real`
  (864 B, sha256
  `070c2517e681b71d733fbb1117421adccd5871e64d25786e17d96a9aa2996ff4`),
  copiado del fetch de hoy (`/tmp/latest-mac-v8.body` — **no**
  conservar en /tmp como fuente; re-fetch o copiar desde el
  informe: el cuerpo íntegro está en §2).
- Nuevas rutas (mismo handler que U01, `api_headers=False`,
  `Content-Type: application/yaml`):
  - `GET /updater/latest-mac.yml` → 200, 864 B (alias local,
    simétrico a U01).
  - `GET /prod/latest.yml` → 200, 357 B (ruta real del feed).
  - `GET /prod/latest-mac.yml` → 200, 864 B (ruta real del feed).
- `GET /prod/latest-linux.yml` → **seguir 404** (el real 404;
  el clon ya 404; no se añade nada).
- Registrar las rutas nuevas en el contrato (`spec/endpoints.json`,
  ids U01/U01m o nota en U01) y en `endpoints-estado.json` si el
  coordinador lo considera estado nuevo (hoy U01 figura como
  "inferido"/reconstruido; tras P1+P2 pasaría a bytes reales).
- Test sugerido: las 4 rutas → 200 con los sha256 de §2;
  `/prod/latest-linux.yml` → 404.

### P3 — Cabeceras del feed (opcional, fidelidad menor)

- `Content-Type: application/yaml` (P1/P2 ya lo incluyen).
- Añadir `Cache-Control: no-cache`, `ETag` (el del real:
  `"6295a226551b2dff564ec071bf2455db"` para latest.yml,
  `"e7eb8585af8564a4aeca12eedfd1de9e"` para latest-mac.yml) y
  `Last-Modified: Wed, 02 Dec 2026 02:50:53 GMT` /
  `02:50:54 GMT`. Opcional: no afecta al updater (no los lee),
  solo al fingerprint HTTP.
- **No** quitar `X-Dexter-Clon` ni el CORS solo en esta ruta:
  es la marca del clon en todas las respuestas (v6); quitarla
  aquí rompería la uniformidad sin ganar fidelidad de
  comportamiento.

### Qué NO incluye el parche (y por qué)

- **No descargar instaladores** (`.exe` 115 MB, `.dmg`/`.zip`
  Mac): no hay versión nueva que los exija; el `.exe` ya está en
  el material (`descargas/dexter-copilot-windows.exe`, sha512
  verificado §2.1) pero servirlo como artefacto de update es otro
  bloque (U02 hoy solo sirve ficheros OTA por sha/path).
- **No cambiar el flujo de descarga**: si un cliente < 3.5.3
  pidiera el `.exe` al clon tras P1, el clon daría 404
  (`ruta_no_encontrada`, U02 no conoce ese fichero). El flujo
  descarga→instalación sigue **NO VERIFICADO** (no existe ningún
  cliente < 3.5.3 en el material; todos los observados son 3.5.3,
  para los que el feed responde `update-not-available`).
- **No tocar `ota-manifest.json` ni el canal OTA**: `3.3.7` sigue
  siendo correcto ahí (versión del renderer).

## 6. Cierre del bloque y qué queda NO VERIFICADO

- **Bloque cerrado como DOCUMENTADO + PARCHE PROPUESTO (P1+P2,
  P3 opcional).** No hay versión nueva que verificar; el
  comportamiento del cliente Linux es idéntico real/clon; las
  divergencias del clon son reales, reproducibles y con parche
  exacto arriba.
- **NO VERIFICADO**:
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
     entre el 2026-12-05 23:33 UTC y el 2026-12-06 11:13 UTC
     (mismos ETag/Last-Modified/cuerpos); una release futura
     (> 3.5.3) invalidaría P1/P2 y exigiría re-fetch de los
     cuerpos reales.

## Fuentes (rutas exactas)

- Feed real: `https://pub-74bbdb71b8694c30a1d545f83a85ed5e.r2.dev/prod/latest.yml`
  (357 B, sha256 `b02433fc…`) y `…/prod/latest-mac.yml` (864 B,
  sha256 `070c2517…`), fetches 2026-12-06 11:13–11:15 UTC.
- Sondeo previo: `~/workspace/dexter-forense/captura-total/sondeo-backend/respuestas/updater/U01a-…-latest-yml.{body,headers,meta}`
  (2026-12-05 23:33 UTC, 357 B) y `U01b-…-app-update-yml.*` (404).
- `latest-mac.yml` ya observado 2026-12-05 10:51 UTC:
  `~/workspace/dexter-forense/huecos/08-angulos-nuevos.md` (A10).
- Cliente: `~/workspace/dexter-forense/extraido/exe-asar/dist-electron/main.js`
  (SDK: `getChannelFilename` :31160, `getChannelFilePrefix`
  :31205–31211, `getDefaultChannelName` :31212–31213,
  `checkForUpdates` :32473–32485, `checkIfUpdateSupported`
  :32527, `AppImageUpdater.isUpdaterActive` :32904, `VI`
  :46554–46566, `Mj` :46568–46575, `yxe` :46580–46597, `vxe`
  :46600–46653); `~/workspace/dexter-forense/extraido/exe-app/resources/app-update.yml`.
- Clon: `~/workspace/dexter-clon/server.py` (`LOCAL_UPDATER`
  :333–338, `_updater` U01 :1549–1556, `_send_bytes` :682–700,
  rutas `/prod/renderer/*` :809–832); `~/workspace/dexter-clon/ota-manifest.json`
  (`app_version: 3.3.7`, 364 ficheros).
- Sesiones: `~/workspace/dexter-clon/cliente-local/sesion-v3/informe-sesion-v3.md`
  §2 (ninguna petición `latest.yml` en ninguna sesión; U01 200,
  292 B); `~/workspace/dexter-clon/cliente-local/sesion-v3/app-update.yml.orig`
  (parcheado al clon: `http://127.0.0.1:18083/updater`).
- Doc oficial: https://www.electron.build/v26/docs/features/auto-update/
  (consultada 2026-12-06 11:15 UTC).
- Contrato: `~/workspace/dexter-clon/spec/endpoints.json` U01
  (líneas 13625+, estado "inferido", campos leídos por el
  cliente: `version`, `files`, `path`, `sha512`).
