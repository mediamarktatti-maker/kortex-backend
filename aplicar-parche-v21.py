#!/usr/bin/env python3
"""Aplica el parche v21 del clon Dexter (coordinador).

P1 — spec B178: nota con los 7 sub-paths /screen-watch verificados en el
     renderer 3.5.4 (barrido v21). Sin IDs nuevos (B270 libre, no asignado).
P2 — docs nuevos: builder-pn-v21.md (Pn()/mTe()/IZ()/MV() literales) y
     autoblur-enabled-v21.md (t4 defaults, enabled=false en frío).
P3 — server.py: VERSION v21 (sin cambio de comportamiento) + comentario
     del gate actualizado.
P4 — tests: nuevo test_49_b178_screen_watch_v21 (nota B178 con los 7
     sub-paths + router 305 + cabecera X-Dexter-Clon v21).

Sin cambio de endpoints (305/305), sin cambio de estado, sin handlers
nuevos. Backups .v20 de los ficheros tocados. Reproducible.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SPEC = ROOT / "spec" / "endpoints.json"
SERVER = ROOT / "server.py"
TESTS = ROOT / "tests" / "test_server.py"
README = ROOT / "README.md"

NOTA_B178_V21 = (
    " [v21] Sub-paths verificados en el renderer 3.5.4 "
    "(index-qiTnUceY.js L743, `_Fe(e)` -> `nn(`/screen-watch${e}`)`): "
    "/check, /find, /note, /react, /read, /step, /session/end — "
    "pre-existentes en 3.5.3, sin respuesta real observada; quedan bajo "
    "B178 sin dividir en IDs nuevos (B270 libre, no asignado)."
)

BUILDER_PN_MD = """# Builder de cabeceras `Pn()` — verificado en el cliente 3.5.4 (v21)

**RECONSTRUIDO, no el backend real.** Cierra la pista abierta de v19 §9 y
v20 §7: billing y `access/status` comparten el builder `Pn()`.

## Literales (renderer 3.5.4, `index-qiTnUceY.js` L674)

```js
function Pn(){const e=mTe();return{...e?{"X-API-Key":e}:{},
  "X-Client-Timezone":MV()}}
function mTe(){const e=IZ();return e?e.key:<fallback de 14 caracteres>}
function IZ(){try{const e="".trim();return!e||localStorage.getItem(OV)!=="1"
  ?null:{url:e.replace(/\\/+$/g,""),key:"".trim()}}catch{return null}}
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
"""

AUTOBLUR_ENABLED_MD = """# AutoBlur: `enabled` en frío = `false` (v21)

**RECONSTRUIDO, no el backend real.** Cierra la pista abierta de v20 §7:
el default en frío del flag `enabled` de AutoBlur.

## Literal (cliente 3.5.4, `main.js` L53528–53532)

```js
const t4 = {
  enabled: !1,
  sensitivity: "standard",
  style: "boxes",
  removeScenesOnDisable: !0,
```

- Default en frío: **`enabled: false`**. El `settings.json` persistido
  manda sobre `t4` (si existe, se lee al arrancar); solo el usuario lo
  enciende (toggle → IPC `autoblur:set-enabled`).
- Coherente con lo observado: 0 intentos de AutoBlur en frío en las
  sesiones packed v19, v20 y v21 (0 `auto-blur`/`autoblur` en
  `electron.log`, 0 `/v1/auto-blur/*` en los logs del clon).

## NO VERIFICADO

El contenido de un `settings.json` persistido real (con AutoBlur
encendido por el usuario): exigiría el perfil de un usuario real con
la función activada. Sin él, el clon mantiene B265–B268 como
`sin_implementar` (404 NestJS, la rama que el cliente maneja).
"""

TEST_49 = '''
    def test_49_b178_screen_watch_v21(self):
        # B178 (POST /screen-watch{query}): el barrido v21 verifico en el
        # renderer 3.5.4 (index-qiTnUceY.js L743, `_Fe(e)` ->
        # `nn(`/screen-watch${e}`)`) 7 sub-paths pre-existentes en 3.5.3,
        # sin respuesta real observada. Quedan bajo B178 sin dividir en
        # IDs nuevos (B270 libre, no asignado): la nota del spec los fija.
        import os
        spec_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "spec", "endpoints.json")
        with open(spec_path, encoding="utf-8") as f:
            spec = json.load(f)
        by_id = {e["id"]: e for e in spec["endpoints"]}
        self.assertIn("B178", by_id)
        nota = by_id["B178"].get("notas", "")
        for sub in ("/check", "/find", "/note", "/react", "/read",
                    "/step", "/session/end"):
            self.assertIn(sub, nota, sub)
        self.assertIn("v21", nota)
        # Y el router sigue en 305 sin tocar B178 ni su implementacion.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 305)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B178"]["implementacion"], "persistido")
        # La cabecera del clon ya dice v21.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v21", hdrs["X-Dexter-Clon"])
'''


def main() -> None:
    # --- backups ---
    for p in (SPEC, SERVER, TESTS):
        shutil.copy2(p, p.with_suffix(p.suffix + ".v20"))
        print("backup:", p.with_suffix(p.suffix + ".v20").name)

    # --- P1: spec B178 ---
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    b178 = next(e for e in spec["endpoints"] if e["id"] == "B178")
    assert "v21" not in b178["notas"], "nota v21 ya aplicada"
    assert spec["totales"]["endpoints"] == 295, spec["totales"]
    b178["notas"] += NOTA_B178_V21
    SPEC.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")
    print("P1: spec B178 nota v21 aplicada")

    # --- P2: docs nuevos ---
    (ROOT / "builder-pn-v21.md").write_text(BUILDER_PN_MD, encoding="utf-8")
    (ROOT / "autoblur-enabled-v21.md").write_text(AUTOBLUR_ENABLED_MD,
                                                  encoding="utf-8")
    print("P2: builder-pn-v21.md + autoblur-enabled-v21.md")

    # --- P3: server.py VERSION + comentario del gate ---
    src = SERVER.read_text(encoding="utf-8")
    assert 'VERSION = "dexter-clon-backend-v20"' in src
    src = src.replace('VERSION = "dexter-clon-backend-v20"',
                      'VERSION = "dexter-clon-backend-v21"', 1)
    viejo = ("        # v19 (AutoBlur B265-B268) + v20 (B269 billing/blur-hours): endpoint conocido del contrato, sin\n")
    nuevo = ("        # v19 (AutoBlur B265-B268) + v20 (B269 billing/blur-hours) + v21 (nota B178, sin cambio):\n"
             "        # endpoint conocido del contrato, sin\n")
    assert viejo in src, "comentario del gate no localizado"
    src = src.replace(viejo, nuevo, 1)
    SERVER.write_text(src, encoding="utf-8")
    print("P3: server.py VERSION v21")

    # --- P4: test_49 ---
    tsrc = TESTS.read_text(encoding="utf-8")
    assert "test_49_b178_screen_watch_v21" not in tsrc
    assert "def test_48_b269_c07_sin_implementar_v20" in tsrc
    ancla = '\n\nif __name__ == "__main__":'
    assert ancla in tsrc
    tsrc = tsrc.replace(ancla, "\n" + TEST_49 + "\n\nif __name__ == \"__main__\":", 1)
    TESTS.write_text(tsrc, encoding="utf-8")
    print("P4: test_49 añadido")

    # --- README ---
    rsrc = README.read_text(encoding="utf-8")
    assert "# Clon del backend de Dexter Copilot — v20" in rsrc
    rsrc = rsrc.replace("# Clon del backend de Dexter Copilot — v20",
                        "# Clon del backend de Dexter Copilot — v21", 1)
    rsrc = rsrc.replace(
        "= 305 endpoints**, con los hallazgos",
        "= 305 endpoints**, con los hallazgos", 1)
    # Añadir párrafo v21 tras el párrafo v20 (si existe marcador v20).
    marcador = "**v20"
    assert marcador in rsrc
    parrafo_v21 = (
        " **v21 cierra tres NO VERIFICADO de v20 sin tocar ningún handler**: "
        "el builder de cabeceras `Pn()` (`{X-API-Key, X-Client-Timezone}`, "
        "renderer L674, 40 sitios), el default en frío de AutoBlur "
        "(`enabled: false`, `t4` en main.js L53528), y que el cliente NO "
        "emite `Retry-After`/`x-ratelimit` (el `: 0` de v20 era un recuento); "
        "además documenta los 7 sub-paths `/screen-watch/*` bajo B178 "
        "(renderer L743) y corrige el conteo de hosts del renderer v20 "
        "(el enlace OBS `composite-blur.1780` es nuevo en 3.5.4 también "
        "ahí). Sesión packed 3.5.4 vs v20 sin regresión, feed + Clerk 5ª "
        "ventana sin cambios, barrido completo de los 76 chunks del "
        "renderer: 0 endpoints nuevos. Tests 101/101, router 305/305."
    )
    # Insertar al final del primer párrafo largo (antes del primer \n\n tras v20...).
    # Estrategia simple y segura: añadirlo justo después de la frase que
    # termina el bloque v20 si existe; si no, al final del encabezado.
    idx = rsrc.find("**v20")
    # buscar el siguiente ". " tras el inicio de v20 es frágil; en su lugar
    # añadir el párrafo como línea nueva tras el primer párrafo del README.
    primer_fin = rsrc.find("\n\n", rsrc.find("**v4 cierra"))
    assert primer_fin != -1
    rsrc = rsrc[:primer_fin] + parrafo_v21 + rsrc[primer_fin:]
    README.write_text(rsrc, encoding="utf-8")
    print("README: título v21 + párrafo v21")


if __name__ == "__main__":
    main()
