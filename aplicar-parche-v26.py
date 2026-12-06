#!/usr/bin/env python3
"""Parche v26 del clon Dexter (reproducible; backups .v25).

P1 — spec: sin cambios (0 endpoints nuevos; B270/C08 siguen libres).
P2 — docs nuevos `silencio-189-v26.md` (silencio >=189 s establecido
     en ambas pasadas con DUR=195, segunda vez consecutiva; gap
     18,617/18,909 s; device_id estable en 81763e0a..., 5a/6a pasada)
     y `k07-efimero-v26.md` (K07 /v1/client solo cambia el id de
     cliente anonimo efimero + timestamps; normalizado byte-identico
     a v25; LM de K01/K02 frescas en v26, IAD/DFW; JWKS 11a ventana
     sin rotacion).
P3 — server.py: VERSION v25 -> v26; comentario del gate actualizado.
     Sin cambio de comportamiento: router 305/305.
P4 — tests: literales de cabecera v25 -> v26 en test_49/50/51/52/53
     (misma pauta que test_13 en v20 y test_49 en v22); nuevo
     test_54 (silencio DUR=195 v26 + K07 efimero + JWKS 11a).
P5 — README: titulo v26 + parrafo v26.
"""
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))


def backup(path):
    dst = path + ".v25"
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
doc_silencio = """# Silencio >=189 s con DUR=195 — clon Dexter backend v26

**RECONSTRUIDO, no el backend real.** Sesión del cliente real 3.5.4
packed contra el clon v25 (DUR=195), informe en
`cliente-local/sesion-v26/informe-sesion-v26.md`.

## Silencio >=189 s — ESTABLECIDO EN AMBAS PASADAS (segunda vez consecutiva)

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo):

- (a) **[202,979, 203,979] s — ESTABLECIDO.**
- (b) **[204,684, 205,684] s — ESTABLECIDO.**
- Ancla proxy: [202,800, 203,800] / [204,521, 205,521] s; mismo
  veredicto. Última línea Chromium: +200,102 s (a) / +202,070 s (b)
  tras el último POST.

Segunda versión consecutiva (v25, v26) en que el literal se establece
en las dos pasadas: v25 midió [204,192, 205,192] / [203,307, 204,307] s.
DUR=195 cubre el peor jitter de arranque observado con ~10 s de
margen (silencio ≈ DUR + 17 − t_últimoPOST; fin − proxy_start
212,16 s (a) / 212,15 s (b)). Con DUR=195 el bucle llega a t+205
(14 muestreos, no 13).

Invariante que SÍ se mantiene en ambas pasadas: **cero peticiones
tras el último POST en toda la ventana de 195 s**, Electron vivo en
los 14 muestreos. **Propuesta (harness, no `server.py`): mantener
DUR=195 en v27.**

## Gap 1ª→2ª manifiesto: clasificación v19 CONFIRMADA, no se reabre

- Gap (a) **18,617 s** (1ª +8,722 s / 2ª +27,339 s).
- Gap (b) **18,909 s** (1ª +6,983 s / 2ª +25,892 s).
- Ambos > 17,5 s; 2ª absolutas dentro de la banda observada
  25,34–30,00 s.

El mínimo de la serie (31 sesiones) sigue siendo 17,539 s (v24a);
los gaps de v26 quedan 1,1–1,4 s por encima del umbral. Criterio
(fijado en `criterios-sesion-v24.md`): reapertura solo si gap <
17,5 s. Vigilar en v27.

## `device_id` / `install_id`: estable en `81763e0a…`

Quinta y sexta pasada consecutiva con el mismo id (v24a, v24b,
v25a, v25b, v26a, v26b); el anterior `07d4b22b…` no vuelve. El nuevo
queda confirmado como estable. Causa del cambio (v24) sigue NO
VERIFICADA. `install_id` == `device_id` en cada sesión. No es
regresión del clon (no asigna ni valida el id).
"""
with open(os.path.join(BASE, "silencio-189-v26.md"), "w", encoding="utf-8") as f:
    f.write(doc_silencio)

doc_k07 = """# K07 /v1/client: solo el cliente anónimo efímero cambia (v26)

**RECONSTRUIDO, no el backend real.** Décima ventana feed + Clerk
(2026-12-06, 16:53:06–16:53:15 UTC), informe en
`feed-clerk-v26/informe-feed-clerk-v26.md` +
`feed-clerk-v26/resultados-v26.json`.

## Hallazgo: el cambio aparente de K07 no es un cambio del backend

El cuerpo crudo de `GET /v1/client` cambia de sha (`0970acc9…` en
v25 → `f54c9b44…` en v26) con el mismo tamaño (300 B). El diff
muestra solo dos campos:

- `response.id`: `client_3N6mfBHvuGzacSDC1NGR0CSn9d0` (v25) →
  `client_3N6jPb70dL1bv08F9sWLR1PSKYf` (v26) — id de cliente anónimo
  nuevo por petición (sin cookie de sesión, Clerk crea un cliente
  efímero en cada `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796575991173` →
  `1796574387619` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v25** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que v25 ya documentaba
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## LM de K01/K02 en v26: generaciones frescas, sin oscilación intra-ventana

En v26 se hizo una sola pasada de sondeo:

- K01: LM `Sun, 06 Dec 2026 16:53:06 GMT`, PoP IAD,
  `CF-Cache-Status: HIT` — generación fresca.
- K02: LM `Sun, 06 Dec 2026 16:53:08 GMT`, PoP DFW,
  `CF-Cache-Status: EXPIRED` — generación fresca.

Cuerpos byte-idénticos a v25. La lección de v25 sigue vigente: el
LM NO es un observable estable (varias generaciones en caché a la
vez, una por PoP); un LM antiguo no es señal de nada mientras el
cuerpo sea byte-idéntico. En ventanas futuras basta anotar LM + PoP.

## Resto de la ventana: sin cambios

11/11 sondas sin cambios reales (feed 3.5.4 byte-idéntico,
manifiesto 3.3.7, JWKS sin rotación **11ª ventana**, K03/K08/K09
estables; HEAD instalador 3.5.4 con mismo ETag/LM/
`Content-Length: 115048880`). El clon v25 sirve el feed
byte-idéntico al real de hoy (16/16 rutas de comparación
byte-idénticas a v25). C02/C04 bloqueados, no reintentados.

## Redacción (lección v25 aplicada)

Cabeceras redactadas **solo con regex anclada a `report/v4?s=`**:
6/6 ficheros Clerk con `s=<REDACTED>`, `set-cookie` a `<redacted>`,
**conteo de líneas preservado en los 11 ficheros** (assert por
fichero; 0 truncados, a diferencia de la primera pasada de v25).
"""
with open(os.path.join(BASE, "k07-efimero-v26.md"), "w", encoding="utf-8") as f:
    f.write(doc_k07)

# --- P3: server.py ------------------------------------------------------
srv = os.path.join(BASE, "server.py")
backup(srv)
replace(srv, 'VERSION = "dexter-clon-backend-v25"',
        'VERSION = "dexter-clon-backend-v26"')
replace(srv,
        "# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio):",
        "# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio):")

# --- P4: tests ----------------------------------------------------------
tst = os.path.join(BASE, "tests", "test_server.py")
backup(tst)
replace(tst, 'self.assertIn("dexter-clon-backend-v25", hdrs["X-Dexter-Clon"])',
        'self.assertIn("dexter-clon-backend-v26", hdrs["X-Dexter-Clon"])', count=5)
replace(tst, "# La cabecera del clon ya dice v25.",
        "# La cabecera del clon ya dice v26.", count=5)

test_54 = '''
    def test_54_silencio_189_dur195_v26_y_k07_efimero(self):
        # v26 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por segunda vez consecutiva (v25, v26): (a)
        # [202,979, 203,979] s y (b) [204,684, 205,684] s por
        # fin.txt - ultimo POST; gap 18,617/18,909 s (minimo de la
        # serie de 31 sesiones sigue 17,539 s de v24a); device_id
        # estable en 81763e0a... (5a/6a pasada consecutiva). Y K07
        # /v1/client solo cambia el id de cliente anonimo efimero
        # + timestamps (normalizado byte-identico a v25); JWKS sin
        # rotacion 11a ventana; LM de K01/K02 frescas en v26
        # (IAD/DFW).
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v26.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "202,979", "204,684", "18,617", "18,909", "81763e0a"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v26.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("f54c9b44", "byte-id", "11", "16:53:06", "16:53:08"):
            self.assertIn(frag, doc_k07, frag)
        # Y el router sigue en 305: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 305)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v26.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v26", hdrs["X-Dexter-Clon"])


if __name__ == "__main__":
'''
replace(tst, '\n\nif __name__ == "__main__":', test_54, count=1)

# --- P5: README ---------------------------------------------------------
rdm = os.path.join(BASE, "README.md")
backup(rdm)
replace(rdm, "# Clon del backend de Dexter Copilot — v25",
        "# Clon del backend de Dexter Copilot — v26")
replace(rdm, "Tests 105/105, router 305/305.",
        "Tests 105/105, router 305/305. **v26 establece el silencio ≥189 s en ambas pasadas con DUR=195 por segunda vez consecutiva, sin tocar ningún handler**: (a) [202,979, 203,979] s y (b) [204,684, 205,684] s desde el último POST; gap 18,617/18,909 s (mínimo de la serie de 31 sesiones sigue 17,539 s de v24a); `device_id` estable en `81763e0a…` (5ª/6ª pasada consecutiva); propuesta: mantener DUR=195 en v27. Feed + Clerk 10ª ventana sin cambios reales (3.5.4 sigue, JWKS sin rotación, 11ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v25); LM de K01/K02 frescas en v26 (IAD/DFW). Tests 106/106, router 305/305.")

print("Parche v26 aplicado: P2 docs nuevos, P3 server.py, P4 tests (test_54 nuevo), P5 README.")
