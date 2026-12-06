# Builder de cabeceras `Pn()` — verificado en el cliente 3.5.4 (v21)

**RECONSTRUIDO, no el backend real.** Cierra la pista abierta de v19 §9 y
v20 §7: billing y `access/status` comparten el builder `Pn()`.

## Literales (renderer 3.5.4, `index-qiTnUceY.js` L674)

```js
function Pn(){const e=mTe();return{...e?{"X-API-Key":e}:{},
  "X-Client-Timezone":MV()}}
function mTe(){const e=IZ();return e?e.key:<fallback de 14 caracteres>}
function IZ(){try{const e="".trim();return!e||localStorage.getItem(OV)!=="1"
  ?null:{url:e.replace(/\/+$/g,""),key:"".trim()}}catch{return null}}
function MV(){try{return Intl.DateTimeFormat().resolvedOptions().timeZone
  ||""}catch{return""}}
```

- `Pn()` = `{X-API-Key: <fallback u override IZ>, X-Client-Timezone:
  <zona IANA del sistema>}`. No incluye `Authorization` (el Bearer va
  aparte donde hay sesión) ni `Content-Type` (lo pone el llamador).
- `IZ()` es el override de clave por URL: en este build la URL está vacía
  (`""`), así que `IZ()` siempre devuelve `null` y **siempre se usa el
  fallback**. El valor del fallback NO se reproduce en ningún fichero ni
  informe: longitud 14, sha256 `933ad702b448b9f9…` (idéntico al citado en
  v19 para `main.js` — misma clave fallback en renderer y main).
- `MV()` es la zona IANA del sistema (`Intl.DateTimeFormat()`).
- **40 sitios `...Pn()`** en el renderer: `Qj` (`access/status`), `da`
  (billing), `Lae` (screen-watch), `tme`/`$mt` (assistant-settings), `Dt`
  y resto de helpers `nn()`.

## Alcance

`Pn()` es código del cliente, no del backend: no cambia ningún handler
del clon. Sirve para documentar qué cabeceras exactas envía el cliente
real en cada llamada autenticada por clave (la puerta X-API-Key del clon
ya las exige desde v17).
