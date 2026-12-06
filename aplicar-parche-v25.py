#!/usr/bin/env python3
"""Parche v25 del clon Dexter (reproducible; backups .v24).

P1 — spec: sin cambios (0 endpoints nuevos; B270/C08 siguen libres).
P2 — docs nuevos `silencio-189-v25.md` (silencio >=189 s establecido
     en ambas pasadas con DUR=195, primera vez desde v22; gap
     17,850 s segundo valor mas bajo de la serie; device_id estable
     en 81763e0a...) y `lm-k01-k02-v25.md` (el Last-Modified de
     K01/K02 NO es un observable estable: varias generaciones en
     cache a la vez, una por PoP; cuerpos byte-identicos; leccion de
     redaccion para v26).
P3 — server.py: VERSION v24 -> v25; comentario del gate actualizado.
     Sin cambio de comportamiento: router 305/305.
P4 — tests: literales de cabecera v24 -> v25 en test_49/50/51/52
     (misma pauta que test_13 en v20 y test_49 en v22); nuevo
     test_53 (silencio DUR=195 + LM K01/K02).
P5 — README: titulo v25 + parrafo v25.
"""
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))


def backup(path):
    dst = path + ".v24"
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


# --- P2: docs nuevos ----------------------------------------------------
doc_silencio = """# Silencio >=189 s con DUR=195 — clon Dexter backend v25

**RECONSTRUIDO, no el backend real.** Sesión del cliente real 3.5.4
packed contra el clon v24 (DUR=195), informe en
`cliente-local/sesion-v25/informe-sesion-v25.md` (683 líneas).

## Silencio >=189 s — ESTABLECIDO EN AMBAS PASADAS (primera vez desde v22)

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo):

- (a) **[204,192, 205,192] s — ESTABLECIDO.**
- (b) **[203,307, 204,307] s — ESTABLECIDO.**
- Ancla proxy: [204,044, 205,044] / [203,197, 204,197] s; mismo
  veredicto. Última línea Chromium: +200,818 s (a) / +200,233 s (b)
  tras el último POST.

Es la primera vez desde v22 que el literal se establece en las dos
pasadas: v23 no lo estableció en ninguna ([188,14, 189,14] /
[187,51, 188,51] s con DUR=185) y v24 solo en (b) ([189,919,
190,919] s con DUR=190). DUR=195 cubre el peor jitter de arranque
observado con ~10 s de margen (silencio ≈ DUR + 18 − t_últimoPOST;
fin − proxy_start 213,05 s (a) / 212,39 s (b)). Con DUR=195 el
bucle llega a t+205 (14 muestreos, no 13).

Invariante que SÍ se mantiene en ambas pasadas: **cero peticiones
tras el último POST en toda la ventana de 195 s**, Electron vivo en
los 14 muestreos. **Propuesta (harness, no `server.py`): mantener
DUR=195 en v26.**

## Gap 1ª→2ª manifiesto: clasificación v19 CONFIRMADA, no se reabre

- Gap (a) **18,635 s** (1ª +7,597 s / 2ª +26,232 s).
- Gap (b) **17,850 s** (1ª +8,467 s / 2ª +26,317 s).
- Ambos > 17,5 s; 2ª absolutas dentro de la banda observada
  25,34–30,00 s.

El mínimo de la serie (29 sesiones) sigue siendo 17,539 s (v24a);
el gap (b) de v25 (17,850 s) es el **segundo valor más bajo** —
vigilar en v26. Criterio (fijado en `criterios-sesion-v24.md`):
reapertura solo si gap < 17,5 s.

## `device_id` / `install_id`: estable en `81763e0a…`

Tercera y cuarta pasada consecutiva con el mismo id (v24a, v24b,
v25a, v25b); el anterior `07d4b22b…` no vuelve. El nuevo queda
confirmado como estable. Causa del cambio (v24) sigue NO
VERIFICADA. `install_id` == `device_id` en cada sesión. No es
regresión del clon (no asigna ni valida el id).
"""
with open(os.path.join(BASE, "silencio-189-v25.md"), "w", encoding="utf-8") as f:
    f.write(doc_silencio)

doc_lm = """# Last-Modified de K01/K02 — NO es un observable estable (v25)

**RECONSTRUIDO, no el backend real.** Novena ventana feed + Clerk
(2026-12-06, 16:26:16–16:26:31 UTC), informe en
`feed-clerk-v25/informe-feed-clerk-v25.md` (354 líneas) +
`feed-clerk-v25/resultados-v25.json`.

## Hallazgo: la generación fresca NO se estabilizó — vuelve la oscilación, con más generaciones

Dos pasadas con ~70 s de diferencia sirvieron copias distintas,
cuerpo idéntico en todos los casos:

- **K01**: pasada 1 → LM `16:25:11 GMT` (fresca, PoP DEN);
  pasada 2 → LM **`11:48:28 GMT`** (copia de la ventana v11, ~4,5 h
  de antigüedad, `CF-Cache-Status: HIT`, PoP ATL). Serie:
  14:31:04 → 16:05:06 → 16:25:11 → 11:48:28.
- **K02**: pasada 1 → LM `16:25:12 GMT` (fresca, PoP EWR);
  pasada 2 → LM **`16:23:17 GMT`** (HIT, PoP IAD) — tercera
  generación, distinta del par oscilante 14:31:06/14:56:43 de
  v20–v23 y anterior a ambas pasadas. Serie: 14:31:06 → 14:56:43 →
  14:31:06 → 14:56:43 → 16:05:08 → 16:25:12 → 16:23:17.

Lectura: varias generaciones en caché a la vez, una por PoP de
Cloudflare (CF-Ray de la ventana: ATL/IAD/MIA/ORD). En v24 la
generación fresca rompió la oscilación entre las dos copias de
caché; en v25 vuelve la oscilación con más generaciones. **El LM no
es un observable estable; un LM antiguo no es señal de nada
mientras el cuerpo sea byte-idéntico.** En ventanas futuras basta
anotar LM + PoP.

## Resto de la ventana: sin cambios

11/11 sondas sin cambios (feed 3.5.4 byte-idéntico, manifiesto
3.3.7, JWKS sin rotación 10ª ventana, K03/K07/K08/K09 estables).
El clon v24 sirve el feed byte-idéntico al real de hoy (16/16
rutas). C02/C04 bloqueados, no reintentados.

## Lección de redacción (para v26)

La primera regex de redacción (`s=[^"}\\]]+` genérica) truncó la
cola de 4 ficheros de cabeceras: una subcadena en un valor de
cookie extendió el match hasta fin de fichero. Detectado por
conteo de líneas; se re-sondeó completo y se redactó con regex
anclada a `report/v4?s=`. En v26: redactar solo con regex anclada.
Durante el diagnóstico, una salida de herramienta mostró valores
NEL sin redactar en pantalla; no se copiaron a ningún fichero ni
informe.
"""
with open(os.path.join(BASE, "lm-k01-k02-v25.md"), "w", encoding="utf-8") as f:
    f.write(doc_lm)

# --- P3: server.py ------------------------------------------------------
srv = os.path.join(BASE, "server.py")
backup(srv)
replace(srv, 'VERSION = "dexter-clon-backend-v24"',
        'VERSION = "dexter-clon-backend-v25"')
replace(srv,
        "# + v24 (criterios de sesión, sin cambio):",
        "# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio):")

# --- P4: tests ----------------------------------------------------------
tst = os.path.join(BASE, "tests", "test_server.py")
backup(tst)
replace(tst, 'self.assertIn("dexter-clon-backend-v24", hdrs["X-Dexter-Clon"])',
        'self.assertIn("dexter-clon-backend-v25", hdrs["X-Dexter-Clon"])', count=4)
replace(tst, "# La cabecera del clon ya dice v24.",
        "# La cabecera del clon ya dice v25.", count=4)

test_53 = '''
    def test_53_silencio_189_dur195_y_lm_v25(self):
        # v25 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 (primera vez desde v22): (a) [204,192, 205,192] s
        # y (b) [203,307, 204,307] s por fin.txt - ultimo POST;
        # gap (b) 17,850 s, segundo valor mas bajo de la serie (el
        # minimo sigue 17,539 s de v24a); device_id estable en
        # 81763e0a... (3a/4a pasada consecutiva). Y el LM de K01/K02
        # NO es un observable estable: varias generaciones en cache
        # a la vez, una por PoP (K01 16:25:11 -> 11:48:28, K02
        # 16:25:12 -> 16:23:17); cuerpos byte-identicos.
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v25.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "204,192", "203,307", "17,850", "81763e0a"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "lm-k01-k02-v25.md"), encoding="utf-8") as f:
            doc_lm = f.read()
        for frag in ("11:48:28", "16:23:17", "byte-id"):
            self.assertIn(frag, doc_lm, frag)
        # Y el router sigue en 305: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 305)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v25.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v25", hdrs["X-Dexter-Clon"])


if __name__ == "__main__":
'''
replace(tst, '\n\nif __name__ == "__main__":', test_53, count=1)

# --- P5: README ---------------------------------------------------------
rdm = os.path.join(BASE, "README.md")
backup(rdm)
replace(rdm, "# Clon del backend de Dexter Copilot — v24",
        "# Clon del backend de Dexter Copilot — v25")
replace(rdm, "Tests 104/104, router 305/305.",
        "Tests 104/104, router 305/305. **v25 establece el silencio ≥189 s en ambas pasadas con DUR=195, primera vez desde v22, sin tocar ningún handler**: (a) [204,192, 205,192] s y (b) [203,307, 204,307] s desde el último POST; gap 18,635/17,850 s (el (b) es el segundo valor más bajo de la serie de 29 sesiones; el mínimo sigue 17,539 s de v24a, a 0,039 s del umbral — vigilar en v26); `device_id` estable en `81763e0a…` (3ª/4ª pasada consecutiva); propuesta: mantener DUR=195 en v26. Feed + Clerk 9ª ventana sin cambios (3.5.4 sigue, JWKS sin rotación, 10ª ventana); hallazgo: el `Last-Modified` de K01/K02 NO es un observable estable — varias generaciones en caché a la vez, una por PoP (K01 16:25:11 → 11:48:28, K02 16:25:12 → 16:23:17), cuerpos byte-idénticos. Tests 105/105, router 305/305.")

print("Parche v25 aplicado: P2 docs nuevos, P3 server.py, P4 tests (test_53 nuevo), P5 README.")
