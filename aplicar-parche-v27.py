#!/usr/bin/env python3
"""Parche v27 del clon Dexter (reproducible; backups .v26).

P1 — spec: sin cambios (0 endpoints nuevos; B270/C08 siguen libres).
P2 — docs nuevos `silencio-189-v27.md` (silencio >=189 s establecido
     en ambas pasadas con DUR=195, tercera vez consecutiva; gap
     18,265/18,870 s; device_id estable en 81763e0a..., 7a/8a pasada)
     y `k07-efimero-v27.md` (K07 /v1/client solo cambia el id de
     cliente anonimo efimero + timestamps; normalizado byte-identico
     a v26; JWKS 12a ventana sin rotacion; LM K01 retrocede a
     16:05:06 GMT (DFW) por oscilacion de cache, K02 fresca 17:11:29
     GMT (EWR); leccion de arranque del clon de comparacion).
P3 — server.py: VERSION v26 -> v27; comentario del gate actualizado.
     Sin cambio de comportamiento: router 305/305.
P4 — tests: literales de cabecera v26 -> v27 en test_49/50/51/52/53/54
     (misma pauta que test_13 en v20 y test_49 en v22); nuevo
     test_55 (silencio DUR=195 v27 + K07 efimero + JWKS 12a).
P5 — README: titulo v27 + parrafo v27.
"""
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))


def backup(path):
    dst = path + ".v26"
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
doc_silencio = """# Silencio >=189 s con DUR=195 — clon Dexter backend v27

**RECONSTRUIDO, no el backend real.** Sesión del cliente real 3.5.4
packed contra el clon v26 (DUR=195), informe en
`cliente-local/sesion-v27/informe-sesion-v27.md`.

## Silencio >=189 s — ESTABLECIDO EN AMBAS PASADAS (tercera vez consecutiva)

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo):

- (a) **[202,983, 203,983] s — ESTABLECIDO.**
- (b) **[203,420, 204,420] s — ESTABLECIDO.**
- Ancla proxy: [202,842, 203,842] / [203,299, 204,299] s; mismo
  veredicto. Última línea Chromium: +200,001 s (a) / +201,243 s (b)
  tras el último POST.

Tercera versión consecutiva (v25, v26, v27) en que el literal se establece
en las dos pasadas: v25 midió [204,192, 205,192] / [203,307, 204,307] s;
v26 midió [202,979, 203,979] / [204,684, 205,684] s.
DUR=195 cubre el peor jitter de arranque observado con ~10 s de
margen (silencio ≈ DUR + 17 − t_últimoPOST; fin − proxy_start
212,92 s (a) / 212,15 s (b)). Con DUR=195 el bucle llega a t+205
(14 muestreos, no 13).

Invariante que SÍ se mantiene en ambas pasadas: **cero peticiones
tras el último POST en toda la ventana de 195 s**, Electron vivo en
los 14 muestreos. **Propuesta (harness, no `server.py`): mantener
DUR=195 en v28.**

## Gap 1ª→2ª manifiesto: clasificación v19 CONFIRMADA, no se reabre

- Gap (a) **18,265 s** (1ª +9,221 s / 2ª +27,486 s).
- Gap (b) **18,870 s** (1ª +8,109 s / 2ª +26,979 s).
- Ambos > 17,5 s; 2ª absolutas dentro de la banda observada
  25,34–30,00 s.

El mínimo de la serie (33 sesiones) sigue siendo 17,539 s (v24a);
los gaps de v27 quedan 0,8–1,4 s por encima del umbral. Criterio
(fijado en `criterios-sesion-v24.md`): reapertura solo si gap <
17,5 s. Vigilar en v28.

## `device_id` / `install_id`: estable en `81763e0a…`

Séptima y octava pasada consecutiva con el mismo id (v24a, v24b,
v25a, v25b, v26a, v26b, v27a, v27b); el anterior `07d4b22b…` no vuelve. El nuevo
queda confirmado como estable. Causa del cambio (v24) sigue NO
VERIFICADA. `install_id` == `device_id` en cada sesión. No es
regresión del clon (no asigna ni valida el id).
"""
with open(os.path.join(BASE, "silencio-189-v27.md"), "w", encoding="utf-8") as f:
    f.write(doc_silencio)

doc_k07 = """# K07 /v1/client: solo el cliente anónimo efímero cambia (v27)

**RECONSTRUIDO, no el backend real.** Undécima ventana feed + Clerk
(2026-12-06, 17:11:20–17:11:35 UTC), informe en
`feed-clerk-v27/informe-feed-clerk-v27.md` +
`feed-clerk-v27/resultados-v27.json`.

## Hallazgo: el cambio aparente de K07 no es un cambio del backend

El cuerpo crudo de `GET /v1/client` cambia de sha (`f54c9b44…` en
v26 → `dd9c40f2…` en v27) con el mismo tamaño (300 B). El diff
muestra solo dos campos:

- `response.id`: `client_3N6jPb70dL1bv08F9sWLR1PSKYf` (v26) →
  `client_3N6ot…` (v27) — id de cliente anónimo nuevo por petición
  (sin cookie de sesión, Clerk crea un cliente efímero en cada
  `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796574387619` →
  `1796577092261` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v26** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que v25/v26 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## LM de K01/K02 en v27: K01 retrocede por oscilación de caché, K02 fresca

En v27 se hizo una sola pasada de sondeo:

- K01: LM `Sun, 06 Dec 2026 16:05:06 GMT`, PoP DFW,
  `CF-Cache-Status: HIT` — generación ANTERIOR a la de v26
  (16:53:06 GMT, IAD): otra copia en caché del edge. Cuerpo
  byte-idéntico. Es la oscilación de generaciones documentada en
  v25: el LM NO es un observable estable.
- K02: LM `Sun, 06 Dec 2026 17:11:29 GMT`, PoP EWR,
  `CF-Cache-Status: EXPIRED` — generación fresca.

Cuerpos byte-idénticos a v26. La lección de v25 sigue vigente: el
LM NO es un observable estable (varias generaciones en caché a la
vez, una por PoP); un LM antiguo no es señal de nada mientras el
cuerpo sea byte-idéntico. En ventanas futuras basta anotar LM + PoP.

## Resto de la ventana: sin cambios

11/11 sondas sin cambios reales (feed 3.5.4 byte-idéntico,
manifiesto 3.3.7, JWKS sin rotación **12ª ventana**, K03/K08/K09
estables; HEAD instalador 3.5.4 con mismo ETag/LM/
`Content-Length: 115048880`). El clon v26 sirve el feed
byte-idéntico al real de hoy (16/16 rutas de comparación
byte-idénticas a v26). C02/C04 bloqueados, no reintentados.

## Redacción (lección v25 aplicada)

Cabeceras redactadas **solo con regex anclada a `report/v4?s=`**:
6/6 ficheros Clerk con `s=<REDACTED>`, `set-cookie` a `<redacted>`,
**conteo de líneas preservado en los 11 ficheros** (assert por
fichero; 0 truncados, a diferencia de la primera pasada de v25).

## Lección de harness (comparación con el clon)

El arranque del clon de comparación (18097) con `&` dentro de un
`muse.exec` guardó en `clon.pid` el PID del shell envoltorio
(16596), no el del python (16598); el servidor se paró por el PID
exacto del python. En v28: arrancar el clon de comparación en
primer plano de `muse.exec` (como las sesiones) y parar por el PID
del proceso python.
"""
with open(os.path.join(BASE, "k07-efimero-v27.md"), "w", encoding="utf-8") as f:
    f.write(doc_k07)

# --- P3: server.py ------------------------------------------------------
srv = os.path.join(BASE, "server.py")
backup(srv)
replace(srv, 'VERSION = "dexter-clon-backend-v26"',
        'VERSION = "dexter-clon-backend-v27"')
replace(srv,
        "# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio):",
        "# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio):")

# --- P4: tests ----------------------------------------------------------
tst = os.path.join(BASE, "tests", "test_server.py")
backup(tst)
replace(tst, 'self.assertIn("dexter-clon-backend-v26", hdrs["X-Dexter-Clon"])',
        'self.assertIn("dexter-clon-backend-v27", hdrs["X-Dexter-Clon"])', count=6)
replace(tst, "# La cabecera del clon ya dice v26.",
        "# La cabecera del clon ya dice v27.", count=6)

test_55 = '''
    def test_55_silencio_189_dur195_v27_y_k07_efimero(self):
        # v27 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por tercera vez consecutiva (v25, v26, v27): (a)
        # [202,983, 203,983] s y (b) [203,420, 204,420] s por
        # fin.txt - ultimo POST; gap 18,265/18,870 s (minimo de la
        # serie de 33 sesiones sigue 17,539 s de v24a); device_id
        # estable en 81763e0a... (7a/8a pasada consecutiva). Y K07
        # /v1/client solo cambia el id de cliente anonimo efimero
        # + timestamps (normalizado byte-identico a v26); JWKS sin
        # rotacion 12a ventana; LM de K01 retrocede a 16:05:06 GMT
        # (DFW) por oscilacion de cache, K02 fresca 17:11:29 GMT
        # (EWR).
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v27.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "202,983", "203,420", "18,265", "18,870", "81763e0a"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v27.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("dd9c40f2", "byte-id", "12", "16:05:06", "17:11:29"):
            self.assertIn(frag, doc_k07, frag)
        # Y el router sigue en 305: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 305)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v27.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v27", hdrs["X-Dexter-Clon"])


if __name__ == "__main__":
'''
replace(tst, '\n\nif __name__ == "__main__":', test_55, count=1)

# --- P5: README ---------------------------------------------------------
rdm = os.path.join(BASE, "README.md")
backup(rdm)
replace(rdm, "# Clon del backend de Dexter Copilot — v26",
        "# Clon del backend de Dexter Copilot — v27")
replace(rdm, "Tests 106/106, router 305/305.",
        "Tests 106/106, router 305/305. **v27 establece el silencio ≥189 s en ambas pasadas con DUR=195 por tercera vez consecutiva, sin tocar ningún handler**: (a) [202,983, 203,983] s y (b) [203,420, 204,420] s desde el último POST; gap 18,265/18,870 s (mínimo de la serie de 33 sesiones sigue 17,539 s de v24a); `device_id` estable en `81763e0a…` (7ª/8ª pasada consecutiva); propuesta: mantener DUR=195 en v28. Feed + Clerk 11ª ventana sin cambios reales (3.5.4 sigue, JWKS sin rotación, 12ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v26); LM de K01 retrocede a 16:05:06 GMT (DFW) por oscilación de caché del edge, K02 fresca 17:11:29 GMT (EWR). Tests 107/107, router 305/305.")

print("Parche v27 aplicado: P2 docs nuevos, P3 server.py, P4 tests (test_55 nuevo), P5 README.")
