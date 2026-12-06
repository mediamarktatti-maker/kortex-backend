#!/usr/bin/env python3
"""Parche v24 del clon Dexter (reproducible; backups .v23).

P1 — spec: sin cambios (0 endpoints nuevos; B270/C08 siguen libres).
P2 — doc nuevo `criterios-sesion-v24.md`: decision del criterio de
     sesion (gap como criterio principal, NO re-baseline), silencio
     >=189 s con DUR=190, propuesta DUR=195 para v25, cambio de
     device_id (causa NO VERIFICADA).
P3 — server.py: VERSION v23 -> v24; comentario del gate actualizado.
     Sin cambio de comportamiento: router 305/305.
P4 — tests: literales de cabecera v23 -> v24 en test_49/50/51
     (misma pauta que test_13 en v20 y test_49 en v22); nuevo
     test_52 (criterios de sesion v24).
P5 — README: titulo v24 + parrafo v24.
"""
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))


def backup(path):
    dst = path + ".v23"
    if not os.path.exists(dst):
        shutil.copy2(path, dst)
    return dst


def replace(path, old, new, count=1):
    with open(path, encoding="utf-8") as f:
        txt = f.read()
    assert txt.count(old) == count, f"{path}: {old!r} aparece {txt.count(old)} veces (esperadas {count})"
    txt = txt.replace(old, new)
    with open(path, "w", encoding="utf-8") as f:
        f.write(txt)


# --- P2: doc nuevo ------------------------------------------------------
doc = """# Criterios de sesión v24 — clon Dexter backend

**RECONSTRUIDO, no el backend real.** Decisión metodológica del
harness de sesión (no del servidor): cómo se evalúa la sesión del
cliente real 3.5.4 packed contra el clon. Base: sesión v24 contra
el clon v23 (DUR=190), informe en
`cliente-local/sesion-v24/informe-sesion-v24.md` (727 líneas).

## Decisión: NO re-baselinar la 2ª consulta absoluta; el gap es el criterio principal

La propuesta de v23 §1 (re-baselinar el rango absoluto de la 2ª
consulta del manifiesto OTA a 25,54–28,10 s, con las medidas v23 de
+27,285 s / +28,062 s) queda **falsada por ambos extremos en dos
pasadas de v24**:

- 1ª consulta (desde proxy_start): +12,453 s (a) / +7,119 s (b).
- 2ª consulta: **+29,992 s (a) / +25,337 s (b)** — fuera del rango
  propuesto por arriba y por abajo a la vez.
- Gap 1ª→2ª: **17,539 s (a) / 18,218 s (b)** — ambos > 17,5 s.

La 2ª absoluta es 1ª + gap y la 1ª es jitter puro de arranque
(spawn→1ª: ~3,4 s (b) vs ~8,5 s (a), con 6 min de diferencia entre
pasadas). El gap es estable: serie de 27 sesiones **17,539–19,147 s**
(clasificación v19 confirmada, no se reabre).

**Criterio a partir de v24**: reapertura solo si **gap < 17,5 s**.
Las absolutas quedan como **observaciones** (banda actual
25,34–30,00 s), sin valor de pasa/falla. Aviso: el gap (a) de v24
(17,539 s) es el mínimo de toda la serie, a solo 0,039 s del umbral
— vigilar en v25.

## Silencio ≥189 s con DUR=190: establecido solo en (b)

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo):

- (a) **[184,894, 185,894] s — NO establecido.**
- (b) **[189,919, 190,919] s — ESTABLECIDO.**
- Ancla proxy: [184,718, 185,718] / [189,777, 190,777] s; mismo
  veredicto. Última línea Chromium: +181,121 s (a) / +186,459 s (b)
  tras el último POST.

Causa: el jitter de arranque creció aún más — último POST en
+13,032 s (a), nuevo máximo de la serie (v23: +9,35/+10,09 s; v22:
+8,31/+7,47 s). Fin−proxy_start medido 197,9 s, o sea silencio ≈
DUR + 7,8 − t_últimoPOST. **Para cubrir 13,03 s hace falta
DUR ≥ 194,2 s. Propuesta (harness, no `server.py`): DUR=195 en v25.**

Invariante que SÍ se mantiene en ambas pasadas: **cero peticiones
tras el último POST en toda la ventana de 190 s**, Electron vivo en
los 13 muestreos.

## Cambio de `device_id` / `install_id` en v24 (causa NO VERIFICADA)

En v24 el cliente usa `device_id` / `install_id` **`81763e0a…`** en
ambas pasadas (con userData borrado entre ellas), frente al
`07d4b22b…` estable desde P2b hasta V23. Mismo id nuevo en ambas
pasadas pese a borrar `~/.config/Dexter` entre ellas; vive solo en
el Local Storage del perfil fresco. **No es regresión del clon**
(no asigna ni valida el id; `install_id` == `device_id` en cada
sesión). Causa NO VERIFICADA.
"""
with open(os.path.join(BASE, "criterios-sesion-v24.md"), "w", encoding="utf-8") as f:
    f.write(doc)

# --- P3: server.py ------------------------------------------------------
srv = os.path.join(BASE, "server.py")
backup(srv)
replace(srv, 'VERSION = "dexter-clon-backend-v23"',
        'VERSION = "dexter-clon-backend-v24"')
replace(srv,
        "# + v22 (cierre barrido, sin cambio) + v23 (cierre barrido 2a parte, sin cambio):",
        "# + v22 (cierre barrido, sin cambio) + v23 (cierre barrido 2a parte, sin cambio)\n        # + v24 (criterios de sesión, sin cambio):")

# --- P4: tests ----------------------------------------------------------
tst = os.path.join(BASE, "tests", "test_server.py")
backup(tst)
replace(tst, 'self.assertIn("dexter-clon-backend-v23", hdrs["X-Dexter-Clon"])',
        'self.assertIn("dexter-clon-backend-v24", hdrs["X-Dexter-Clon"])', count=3)
replace(tst, "# La cabecera del clon ya dice v22.",
        "# La cabecera del clon ya dice v24.", count=2)
replace(tst, "# La cabecera del clon ya dice v23.",
        "# La cabecera del clon ya dice v24.", count=1)

test_52 = '''
    def test_52_criterios_sesion_v24(self):
        # v24 decide el criterio de sesion: NO re-baselinar la 2a
        # consulta absoluta; el gap 1a->2a manifiesto es el criterio
        # principal (reapertura solo si gap < 17,5 s). La propuesta
        # de v23 (25,54-28,10 s) quedo falsada por ambos extremos en
        # v24 (+29,992 s (a) / +25,337 s (b)). Las absolutas quedan
        # como observaciones (banda actual 25,34-30,00 s). El doc
        # fija ademas DUR=195 propuesto para v25 y el cambio de
        # device_id (causa NO VERIFICADA).
        import os
        doc_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "criterios-sesion-v24.md")
        with open(doc_path, encoding="utf-8") as f:
            doc = f.read()
        for frag in ("gap", "17,5", "25,34", "DUR=195", "81763e0a"):
            self.assertIn(frag, doc, frag)
        # Y el router sigue en 305: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 305)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v24.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v24", hdrs["X-Dexter-Clon"])


if __name__ == "__main__":
'''
replace(tst, '\n\nif __name__ == "__main__":', test_52, count=1)

# --- P5: README ---------------------------------------------------------
rdm = os.path.join(BASE, "README.md")
backup(rdm)
replace(rdm, "# Clon del backend de Dexter Copilot — v23",
        "# Clon del backend de Dexter Copilot — v24")
replace(rdm, "Tests 103/103, router 305/305.",
        "Tests 103/103, router 305/305. **v24 decide el criterio de sesión sin tocar ningún handler**: la propuesta de re-baseline de v23 (2ª consulta absoluta 25,54–28,10 s) queda falsada por ambos extremos en v24 (+29,992 s (a) / +25,337 s (b)); el gap 1ª→2ª manifiesto es el criterio principal (reapertura solo si gap < 17,5 s; serie de 27 sesiones 17,539–19,147 s) y las absolutas quedan como observaciones (banda 25,34–30,00 s). Sesión packed 3.5.4 vs v23 con DUR=190: silencio ≥189 s establecido solo en (b) ([189,919, 190,919] s; (a) [184,894, 185,894] s por jitter de arranque, último POST en +13,032 s); cero peticiones tras el último POST en toda la ventana de 190 s en ambas pasadas; propuesta DUR=195 en v25. Novedad: el `device_id`/`install_id` del cliente cambió a `81763e0a…` (antes `07d4b22b…`, causa NO VERIFICADA, no es regresión del clon). Feed + Clerk 8ª ventana sin cambios (3.5.4 sigue, JWKS sin rotación, 9ª ventana). Tests 104/104, router 305/305.")

print("Parche v24 aplicado: P2 doc nuevo, P3 server.py, P4 tests (test_52 nuevo), P5 README.")
