# Informe — variantes Mac de Dexter 3.5.4: zip + arm64 (BLOQUE 2, v20)

**RECONSTRUIDO, no el backend real.** Trabajo del BLOQUE 2 de la v20
del clon Dexter (`~/workspace/dexter-clon/`), 2026-12-06 ~15:31–15:45
CET. Nada entregado a javier. Ningún fichero de producción del clon
tocado: todo el trabajo está bajo
`cliente-354/variantes-mac-v20/`.

## 0. Veredicto

**Las 4 variantes Mac de la 3.5.4 existen en el feed y las 4 están
verificadas.** El `latest-mac.yml` re-fetcheado es byte-idéntico al
de v19 (864 B, sha256 `a7fb4f23…`): sigue en 3.5.4, sin 3.5.5.
Descargadas y verificadas sha512 contra el yml las 3 variantes que
faltaban (zip x64, zip arm64, DMG arm64); el DMG x64 se re-verificó
contra el fichero ya descargado en v19. **sha512: 4/4 MATCH.**

**`main.js` es byte-idéntico en las 4 variantes** (2.115.671 B,
55.511 líneas, md5 `d1f5f4c99cc59c6916b2bc1eb760f04e`, sha256
`afd7aa25a123cccd08394e4a96ae6ec75e8675886ae4f2027c2416f04294124f`).
`preload.mjs` idéntico en las 4. El árbol completo del asar (556
ficheros) es idéntico entre zip y DMG de la misma arquitectura, y
entre x64 y arm64 **solo difieren 10 ficheros `.node`** — todos
binarios nativos: los `build/Release` son el binario de la
arquitectura correcta (x86_64 vs arm64), y los prebuilds son los
mismos binarios upstream re-firmados por build (firma CMS con
timestamps distintos). **Cero diferencias de código JS.**

**Parche al clon: NINGUNO.** No hay ninguna novedad de contrato:
mismo `main.js`, mismo preload, mismo `app-update.yml` (Mac),
mismos endpoints (B265–B268 AutoBlur incluidos, ya registrados en
v19). La variante arm64 no aporta ni una ruta, literal ni
comportamiento nuevo.

## 1. Feed R2 re-fetcheado (paso 1)

Base `{R2}` =
`https://pub-74bbdb71b8694c30a1d545f83a85ed5e.r2.dev`.
Re-fetch 2026-12-06 15:31:10 CET (14:31:10 UTC):

| Recurso | Status | Tamaño | sha256 | Veredicto |
|---|---|---|---|---|
| `GET /prod/latest-mac.yml` | 200 | 864 B | `a7fb4f235dda99ae7771d4303e4a5292ad1f4d8757cf2b3214de473dddb74fe0` | **byte-idéntico a v19** |

Cabeceras: ETag `"19b650639418ebac429c23d5e0393bf9"`,
Last-Modified `Sun, 06 Dec 2026 12:30:24 GMT`, `CF-Cache-Status`
no presente en la respuesta (no-cache). `version: 3.5.4`,
`releaseDate: '2026-12-06T12:28:07.544Z'`, `path:` por defecto =
zip x64. **No aparece 3.5.5.** Cuarta ventana del feed hoy
(13:26 / 13:54 / 14:07 / 14:31 UTC), sin cambios.

### 1.1 Las 4 entradas del yml (todas existen)

| Variante | URL (relativa a `/prod/`) | size (B) | sha512 (base64, exacto del yml) |
|---|---|---|---|
| zip x64 | `Dexter-Mac-3.5.4-x64-Installer.zip` | 135.336.026 | `khu1biTICWCo0CfUV3txECPSggArwS4xOHgdRI7wkDQ+LwSgPNHHlZ5imbNx9k+SVEs0vqoY8kSb/OGgzhM3TA==` |
| zip arm64 | `Dexter-Mac-3.5.4-arm64-Installer.zip` | 127.301.251 | `sbG32y4/Ak6XeIzVEWYSkReJjQxajXce2jzU/IqUl1wYXVKi/B7zoLHrTf4XKgz/eIgJKm94rMHZIuTbNKFrdA==` |
| DMG x64 | `Dexter-Mac-3.5.4-x64-Installer.dmg` | 139.469.394 | `VBThwo/YOy3RW/pDh+qH/SY4nbulalg6SBkZjoZpkRW//J3xloD/QLmLNLecbbHSxSXIwBSjZSAlkV2bYuvjrQ==` |
| DMG arm64 | `Dexter-Mac-3.5.4-arm64-Installer.dmg` | 131.441.934 | `suJz5EMsC5Z3Dsnj9EWkh+4BWNjkZH3BoSYX0GHuQ0Zh4DuHWRT4vBYHX0W+QgUwrTUeKTfnoqqfW9T8LD5qWg==` |

Ninguna variante ausente: **no hay nada que documentar como "no
existe"**. El yml lista las 4 desde v19 (entonces solo se
descargaron Win + DMG x64).

## 2. Descargas y verificación sha512 (paso 2)

Descargas directas con curl desde esta VM. Verificación byte a
byte contra el yml (sha512 del fichero en hex == base64 del yml
decodificado a hex, comparación exacta):

| Artefacto | Tamaño | sha512 (hex) | sha512 vs yml |
|---|---|---|---|
| `Dexter-Mac-3.5.4-x64-Installer.zip` | 135.336.026 B | `921bb56e24c80960a8d027d4577b711023d282002bc12e3138781d448ef090343e2f04a03cd1c7959e6299b371f64f92544b34beaa18f2449bfce1a0ce13374c` | **MATCH (True)** |
| `Dexter-Mac-3.5.4-arm64-Installer.zip` | 127.301.251 B | `b1b1b7db2e3f024e97788cd51166129117898d0c5a8d771eda3cd4fc8a94975c185d52a2fc1ef3a0b1eb4dfe172a0cff7888092a6f78acc1d922e4db34a16b74` | **MATCH (True)** |
| `Dexter-Mac-3.5.4-arm64-Installer.dmg` | 131.441.934 B | `b2e273e4432c0b96770ec9e3f445a487ee0158d8e4647dc1a12617d061ee434661e03b875914f8bc16075f45be420530ad351e2937e7a2aa9f5bd4fc2c3e6a5a` | **MATCH (True)** |
| `Dexter-Mac-3.5.4-x64-Installer.dmg` (v19, re-verificado) | 139.469.394 B | `5414e1c28fd83b2dd15bfa4387ea87fd26389dbba56a583a4819198e86699115bffc9df19680ff40b98b34b79c6db1d2c525c8c014a3652025915d9b62ebe3ad` | **MATCH (True)** |

Cabeceras de descarga (ETag / Last-Modified): zip x64
`"088bdc918ce133c23fc7dae8e2e4b7d8-17"` / 12:29:58 GMT; zip
arm64 `"953fd9d530a79e109cfc869309311a85-16"` / 12:29:47 GMT; DMG
arm64 `"dca6367e4e86f533a10f75c04e1775c5-16"` / 12:29:40 GMT.

## 3. Extracción (paso 3)

Herramientas reutilizadas del forense v2 (sin instalar nada
nuevo): `~/workspace/dexter-forense/tools/7zz` (7-Zip 25.01) y
`@electron/asar` v4.3.4 (`bin/asar.mjs`). Nada en `/tmp` (tmpfs
512 MB): todo en `variantes-mac-v20/`. Ningún binario descargado
ejecutado, solo extracción. Todo en primer plano de `muse.exec`.

| Variante | Extracción contenedor | Resultado |
|---|---|---|
| zip x64 | `7zz x` → `zip-x64/` | 247 ficheros, 314.451.782 B descomprimidos |
| zip arm64 | `7zz x` → `zip-arm64/` | 247 ficheros, 305.167.076 B descomprimidos |
| DMG arm64 | `7zz x` → `dmg-arm64-hfs/` (volumen `Dexter 3.5.4-arm64`) | 305.272.514 B + 698.968 B de alternate streams (xattrs HFS) |
| DMG x64 (v19) | ya extraído en `../dmg-hfs/` (volumen `Dexter 3.5.4`) | referencia |

`app.asar` (56.241.454 B en las 4 variantes):

| Variante | app.asar md5 | app.asar sha256 |
|---|---|---|
| x64 (zip y DMG, idéntico) | `5ad86465dd25ff61ee50204ef61251b0` | `cd4f78f484595386816a9a470302a29247e2e1b8502c42d94ccc0a67b42b8076` |
| arm64 (zip y DMG, idéntico) | `b058ea7be3d0c8dad0482cdc96021efe` | `5f1f814c5c925b6228c016c2f80e7372c265a1ba8a69cbbe946436a62e270f81` |

Mismo tamaño, hash distinto por arquitectura: la diferencia está
solo en los `.node` (ver §5). Extracción asar (`node asar.mjs
extract`) en `asar-x64-zip/`, `asar-arm64-zip/`,
`asar-arm64-dmg/`: **556 ficheros en cada una**, igual que
`../dmg-asar/` (x64 DMG, v19).

## 4. `main.js` y ficheros JS: idénticos en las 4 variantes

| Fichero | x64 zip | arm64 zip | arm64 DMG | x64 DMG (v19) |
|---|---|---|---|---|
| `dist-electron/main.js` | 2.115.671 B, 55.511 líneas, md5 `d1f5f4c99cc59c6916b2bc1eb760f04e`, sha256 `afd7aa25a123cccd08394e4a96ae6ec75e8675886ae4f2027c2416f04294124f` | **idéntico** | **idéntico** | **idéntico** |
| `dist-electron/preload.mjs` | 15.256 B, md5 `d074b34fb397fd0e8e9aee811ed0ebb1` | **idéntico** | **idéntico** | **idéntico** |
| `package.json` (asar) | md5 `85752a0ae6fc533109e20be3e7bdafdf` | **idéntico** | **idéntico** | **idéntico** |

`cmp` byte a byte `main.js` x64-zip vs arm64-zip: **idéntico**.
Los valores coinciden con los de v19 (md5 `d1f5f4c9…`,
2.115.671 B, 55.511 líneas; preload md5 `d074b34f…`). Como
`main.js` no difiere, **no procede el diff por
literales/URLs/rutas** (el encargo lo pedía solo si difería).

`app-update.yml` (en `Contents/Resources/`, fuera del asar):
md5 `ae64655a7f5dc7a9aa055abd5913012e` **idéntico en las 4
variantes Mac**. Contenido: `provider: generic`, `url:
https://pub-74bbdb71b8694c30a1d545f83a85ed5e.r2.dev/prod`,
`updaterCacheDirName: moderai-desktopapp-updater`. Nota: el md5
`780061fa…` citado en v19 §3 es el del **Windows**
(`exe-app/resources/app-update.yml`), que añade el bloque
`publisherName: [Dexter Forge Inc.]` — diferencia Win vs Mac ya
conocida, no una discrepancia entre variantes Mac.

## 5. Diff completo del árbol asar (556 ficheros, por md5)

- **zip x64 vs DMG x64: 0 diferencias — IDENTICOS.**
- **zip arm64 vs DMG arm64: 0 diferencias — IDENTICOS.**
- **x64 vs arm64: solo 10 ficheros difieren, todos `.node`**
  (ficheros `md5-*.txt` en este directorio; diff de 34 líneas =
  10 ficheros × 2 + cabeceras):

| Fichero `.node` | x64 | arm64 | Lectura |
|---|---|---|---|
| `@koromix/koffi-darwin-arm64/darwin_arm64/koffi.node` | 1.236.368 B, md5 `2f102a00…` | 1.236.368 B, md5 `2eb75ae5…` | mismo tamaño; solo firma (ver abajo) |
| `bufferutil/build/Release/bufferutil.node` | 33.888 B, Mach-O x86_64 | 70.832 B, Mach-O arm64 | **binario de la arquitectura** |
| `bufferutil/prebuilds/darwin-arm64/bufferutil.node` | 52.144 B, Mach-O arm64 | 52.144 B, Mach-O arm64 | mismo tamaño/arch; solo firma |
| `bufferutil/prebuilds/darwin-x64/bufferutil.node` | 27.792 B, Mach-O x86_64 | 27.792 B, Mach-O x86_64 | mismo tamaño/arch; solo firma |
| `uiohook-napi/build/Release/uiohook_napi.node` | 84.304 B, Mach-O x86_64 | 103.456 B, Mach-O arm64 | **binario de la arquitectura** |
| `uiohook-napi/prebuilds/darwin-arm64/uiohook-napi.node` | 102.112 B, Mach-O arm64 | 102.112 B, Mach-O arm64 | mismo tamaño/arch; solo firma |
| `uiohook-napi/prebuilds/darwin-x64/uiohook-napi.node` | 77.824 B, Mach-O x86_64 | 77.824 B, Mach-O x86_64 | mismo tamaño/arch; solo firma |
| `utf-8-validate/build/Release/validation.node` | 53.136 B, Mach-O x86_64 | 78.304 B, Mach-O arm64 | **binario de la arquitectura** |
| `utf-8-validate/prebuilds/darwin-arm64/utf-8-validate.node` | 54.336 B, Mach-O arm64 | 54.336 B, Mach-O arm64 | mismo tamaño/arch; solo firma |
| `utf-8-validate/prebuilds/darwin-x64/utf-8-validate.node` | 39.056 B, Mach-O x86_64 | 39.056 B, Mach-O x86_64 | mismo tamaño/arch; solo firma |

Los otros 546 ficheros del asar (todo el JS, renderer, assets)
son **byte-idénticos** entre x64 y arm64.

### 5.1 Por qué difieren los prebuilds del mismo arch y tamaño

Análisis por `cmp -l` + conjuntos de strings: en cada prebuild
que difiere, ~4.331 bytes distintos se concentran en **un bloque
contiguo de ~4.565 B al final del fichero** (la firma CMS de
código), más unos pocos bytes sueltos antes (hashes del
CodeDirectory de las páginas que solapan con la firma). Los
únicos strings que difieren entre variantes son los timestamps
de firma:

- Build x64 firmado **2026-12-06 12:26:03/04Z**.
- Build arm64 firmado **2026-12-06 12:23:59/12:24:00Z**.

Es decir: los prebuilds son los mismos binarios upstream, pero
cada build de electron-builder los **re-firma** en su minuto de
empaquetado. Diferencia esperada, no código distinto. (La
búsqueda de `CSMAGIC` con el patrón little-endian no lo localizó;
la evidencia por rangos de `cmp` + timestamps es concluyente.)

Dos notas:

- Solo existe el paquete `koffi-darwin-arm64` en **ambos**
  asares (no hay koffi x64): peso muerto arm64 también en el
  build x64 — coherente con el hallazgo del forense Dexter Mac
  x64.
- Los prebuilds de **ambas** arquitecturas se empaquetan en
  **ambos** builds (cada asar lleva `darwin-arm64` y `darwin-x64`
  de bufferutil/uiohook/utf-8-validate); lo que cambia por
  arquitectura es solo el `build/Release/*.node` realmente
  cargado.

## 6. Comparación `Dexter.app` (zip vs DMG, x64 vs arm64)

| Elemento | x64 | arm64 |
|---|---|---|
| `Contents/MacOS/Dexter` | 37.280 B, Mach-O 64-bit x86_64 | 70.000 B, Mach-O 64-bit arm64 |
| `Electron Framework` | 169.355.856 B, x86_64 | 149.246.880 B, arm64 |
| Helpers (`Dexter Helper`, GPU, Plugin, Renderer) | 102.704 B / 102.688 B | 139.120 B / 139.104 B |
| `chrome_crashpad_handler` | 1.136.496 B | 1.010.752 B |
| `libEGL.dylib` / `libGLESv2.dylib` / `libffmpeg.dylib` / `libvk_swiftshader.dylib` | 228.768 / 7.970.512 / 2.444.544 / 4.639.136 B | 244.000 / 7.193.600 / 2.104.080 / 16.382.112 B |
| `Mantle` / `ReactiveObjC` / `Squirrel` / `ShipIt` | tamaños x64 (ver `diff-list-arch.txt`) | tamaños arm64 |
| `v8_context_snapshot.*.bin` | `v8_context_snapshot.x86_64.bin` | `v8_context_snapshot.arm64.bin` |
| `Info.plist` | `CFBundleShortVersionString` 3.5.4, `CFBundleVersion` 3.5.4 | idéntico |
| `Dexter.app` total (zip) | 314.451.782 B | 305.167.076 B |
| `CodeResources` md5 | `520ae2e100040bdb0862a4945ce1a6cd` (zip = DMG) | `ed30731abae478c57ca41f8832afbecb` (zip = DMG) |

- **zip vs DMG, misma arquitectura:** el listado de ficheros
  (nombre+tamaño) difiere **solo** en 225 streams de atributos
  extendidos HFS que 7zz expone como pseudo-ficheros
  (`:com.apple.cs.CodeDirectory`, `:com.apple.cs.CodeRequirements`,
  `:com.apple.cs.CodeSignature`) en la extracción del DMG; 0
  ficheros reales con tamaño distinto (verificado por grep sobre
  `diff-list-x64.txt` / `diff-list-arm64.txt`: 0 líneas no-xattr).
  La diferencia de tamaño total del `.app` (~699 KB) es justo el
  volumen de esos xattrs. `CodeResources` idéntico entre zip y
  DMG de la misma arquitectura: el contenido firmado es el mismo.
- **x64 vs arm64:** solo cambian de tamaño los binarios
  Electron/Chromium, los frameworks y los `.node` de
  `app.asar.unpacked` (21 rutas en `diff-list-arch.txt`); todo lo
  demás (recursos, locales, `app.asar`, plists) es idéntico.
- **Firma:** `_CodeSignature/CodeResources` presente en las 4
  variantes; la **validez** de la firma (Developer ID, cadena,
  notarización) es **NO VERIFICADA**: `codesign` no existe en
  esta VM Linux y no se puede verificar una firma macOS aquí.
  Solo se verifica presencia + igualdad de `CodeResources` por
  arquitectura.

## 7. `app.asar.unpacked` (127 ficheros)

- zip x64 vs DMG x64: **IDÉNTICO** (tras excluir los pseudo-ficheros
  `:com.apple.cs.*` del HFS).
- zip arm64 vs DMG arm64: **IDÉNTICO**.
- x64 vs arm64: solo los mismos 10 `.node` del §5 (los 3
  `build/Release` con la arquitectura correcta + los 7 prebuilds
  re-firmados). El resto (127 − 10 = 117 ficheros: JS, docs,
  fuentes C) idéntico.
- El `.node` desempaquetado es el mismo fichero que dentro del
  asar (mismo md5; p. ej. koffi x64 `2f102a00…` en ambos sitios).

## 8. Parche al clon

**Ninguno.** Evidencia: `main.js` byte-idéntico en las 4
variantes (md5 `d1f5f4c9…`); preload idéntico; árbol asar
idéntico salvo `.node` nativos; `app-update.yml` Mac idéntico.
No hay endpoints, literales, URLs ni comportamientos nuevos
respecto a lo ya registrado en v19 (B265–B268 AutoBlur). La
variante arm64 no cambia nada del contrato backend; el clon ya
sirve el feed 3.5.4 y el manifiesto OTA correctos.

## 9. Limpieza y evidencias

- 0 procesos propios al final (sin servidores, sin curl/7zz/node
  en ejecución).
- Nada en `/tmp` creado por este bloque (un temporal
  `/tmp/x64zip.md5` creado por error en un comando se eliminó en
  el acto; los ficheros que hoy hay en `/tmp` son de otros
  bloques/trabajadores, no de este).
- Todo bajo `~/workspace/dexter-clon/cliente-354/variantes-mac-v20/`
  (1,5 GB): 3 instaladores + re-fetch del yml + cabeceras,
  extracciones `zip-x64/`, `zip-arm64/`, `dmg-arm64-hfs/`,
  asares `asar-x64-zip/`, `asar-arm64-zip/`, `asar-arm64-dmg/`,
  evidencias `md5-*.txt`, `list-*.txt`, `diff-list-*.txt`,
  `*.headers`, `*.log` y este informe. El DMG x64 y su
  extracción siguen en `../` (v19, no duplicados).
- Lo NO VERIFICADO: validez de la firma macOS (`codesign`,
  imposible en Linux) — solo presencia e igualdad de
  `CodeResources` por arquitectura.

## 10. Resumen de cifras

| Métrica | Valor |
|---|---|
| `latest-mac.yml` | 864 B, sha256 `a7fb4f23…`, byte-idéntico a v19, 4/4 variantes presentes |
| sha512 verificados | **4/4 MATCH** (zip x64, zip arm64, DMG arm64 nuevos + DMG x64 re-verificado) |
| `main.js` (4 variantes) | 2.115.671 B, 55.511 líneas, md5 `d1f5f4c9…`, **byte-idéntico** |
| `preload.mjs` (4 variantes) | 15.256 B, md5 `d074b34f…`, **idéntico** |
| `app.asar` | 56.241.454 B; md5 x64 `5ad86465…`, arm64 `b058ea7b…` |
| Árbol asar | 556 ficheros; zip=DMG por arch; x64 vs arm64 solo 10 `.node` |
| `app-update.yml` Mac | md5 `ae64655a…`, idéntico en las 4 |
| Parche al clon | **ninguno** |
