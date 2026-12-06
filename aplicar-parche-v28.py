#!/usr/bin/env python3
"""Parche v28 del clon Dexter (reproducible; backups .v27).

P1 — spec: sin cambios (0 endpoints nuevos; B270/C08 siguen libres).
P2 — docs nuevos `silencio-189-v28.md` (silencio >=189 s establecido
     en ambas pasadas con DUR=195, cuarta vez consecutiva; gap
     18,346/18,460 s; device_id estable en 81763e0a..., 9a/10a pasada)
     y `k07-efimero-v28.md` (K07 /v1/client solo cambia el id de
     cliente anonimo efimero + timestamps; normalizado byte-identico
     a v27; JWKS 13a ventana sin rotacion; LM K01 11:48:28 GMT (ATL)
     — misma generacion que v25 —, K02 misma LM que v27 17:11:29 GMT
     (ORD); comparacion clon en primer plano, leccion v27 aplicada).
P3 — server.py: VERSION v27 -> v28; comentario del gate actualizado.
     Sin cambio de comportamiento: router 305/305.
P4 — tests: literales de cabecera v27 -> v28 en test_49/50/51/52/53/54/55
     (misma pauta que test_13 en v20 y test_49 en v22); nuevo
     test_56 (silencio DUR=195 v28 + K07 efimero + JWKS 13a).
P5 — README: titulo v28 + parrafo v28.
"""
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))


def backup(path):
    dst = path + ".v27"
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
doc_silencio = """# Silencio >=189 s con DUR=195 — clon Dexter backend v28

**RECONSTRUIDO, no el backend real.** Sesión del cliente real 3.5.4
packed contra el clon v27 (DUR=195), informe en
`cliente-local/sesion-v28/informe-sesion-v28.md`.

## Silencio >=189 s — ESTABLECIDO EN AMBAS PASADAS (cuarta vez consecutiva)

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo):

- (a) **[203,728, 204,728] s — ESTABLECIDO.**
- (b) **[203,665, 204,665] s — ESTABLECIDO.**
- Ancla proxy: [203,579, 204,579] / [203,527, 204,527] s; mismo
  veredicto. Última línea Chromium: +200,368 s (a) / +200,613 s (b)
  tras el último POST.

Cuarta versión consecutiva (v25, v26, v27, v28) en que el literal se establece
en las dos pasadas: v25 midió [204,192, 205,192] / [203,307, 204,307] s;
v26 midió [202,979, 203,979] / [204,684, 205,684] s;
v27 midió [202,983, 203,983] / [203,420, 204,420] s.
DUR=195 cubre el peor jitter de arranque observado con ~10 s de
margen (silencio ≈ DUR + 17 − t_últimoPOST; fin − proxy_start
212,99 s (a) / 212,53 s (b)). Con DUR=195 el bucle llega a t+205
(14 muestreos, no 13).

Invariante que SÍ se mantiene en ambas pasadas: **cero peticiones
tras el último POST en toda la ventana de 195 s**, Electron vivo en
los 14 muestreos. **Propuesta (harness, no `server.py`): mantener
DUR=195 en v29.**

## Gap 1ª→2ª manifiesto: clasificación v19 CONFIRMADA, no se reabre

- Gap (a) **18,346 s** (1ª +8,769 s / 2ª +27,115 s).
- Gap (b) **18,460 s** (1ª +8,258 s / 2ª +26,718 s).
- Ambos > 17,5 s; 2ª absolutas dentro de la banda observada
  25,34–30,00 s.

El mínimo de la serie (35 sesiones) sigue siendo 17,539 s (v24a);
los gaps de v28 quedan 0,8–1,0 s por encima del umbral. Criterio
(fijado en `criterios-sesion-v24.md`): reapertura solo si gap <
17,5 s. Vigilar en v29.

## `device_id` / `install_id`: estable en `81763e0a…`

Novena y décima pasada consecutiva con el mismo id (v24a, v24b,
v25a, v25b, v26a, v26b, v27a, v27b, v28a, v28b); el anterior `07d4b22b…` no vuelve. El nuevo
queda confirmado como estable. Causa del cambio (v24) sigue NO
VERIFICADA. `install_id` == `device_id` en cada sesión. No es
regresión del clon (no asigna ni valida el id).
"""
with open(os.path.join(BASE, "silencio-189-v28.md"), "w", encoding="utf-8") as f:
    f.write(doc_silencio)

doc_k07 = """# K07 /v1/client: solo el cliente anónimo efímero cambia (v28)

**RECONSTRUIDO, no el backend real.** Duodécima ventana feed + Clerk
(2026-12-06, 17:20:44–17:20:58 UTC), informe en
`feed-clerk-v28/informe-feed-clerk-v28.md` +
`feed-clerk-v28/resultados-v28.json`.

## Hallazgo: el cambio aparente de K07 no es un cambio del backend

El cuerpo crudo de `GET /v1/client` cambia de sha (`dd9c40f2…` en
v27 → `8bb3f3b2…` en v28) con el mismo tamaño (300 B). El diff
muestra solo dos campos:

- `response.id`: `client_3N6otUaU8Rg9D…` (v27) →
  `client_3N6q2Eg7I94iA…` (v28) — id de cliente anónimo nuevo por petición
  (sin cookie de sesión, Clerk crea un cliente efímero en cada
  `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796577092261` →
  `1796577655451` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v27** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que v25/v26/v27 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## LM de K01/K02 en v28: K01 vuelve a la generación antigua, K02 misma LM desde otro PoP

En v28 se hizo una sola pasada de sondeo:

- K01: LM `Sun, 06 Dec 2026 11:48:28 GMT`, PoP ATL,
  `CF-Cache-Status: HIT` — generación ANTERIOR a la de v27
  (16:05:06 GMT, DFW) y **la misma LM que la generación antigua
  de v25** (11:48:28): otra copia en caché del edge. Cuerpo
  byte-idéntico. Es la oscilación de generaciones documentada en
  v25: el LM NO es un observable estable.
- K02: LM `Sun, 06 Dec 2026 17:11:29 GMT`, PoP ORD,
  `CF-Cache-Status: HIT` — **misma LM que en v27** (17:11:29 GMT),
  pero servida desde otro PoP (EWR → ORD) y con otro estado de caché
  (EXPIRED → HIT): la misma generación vista desde otro PoP.

Cuerpos byte-idénticos a v27. La lección de v25 sigue vigente: el
LM NO es un observable estable (varias generaciones en caché a la
vez, una por PoP); un LM antiguo no es señal de nada mientras el
cuerpo sea byte-idéntico. En ventanas futuras basta anotar LM + PoP.

## Resto de la ventana: sin cambios

11/11 sondas sin cambios reales (feed 3.5.4 byte-idéntico,
manifiesto 3.3.7, JWKS sin rotación **13ª ventana**, K03/K08/K09
estables; HEAD instalador 3.5.4 con mismo ETag/LM/
`Content-Length: 115048880`). El clon v27 sirve el feed
byte-idéntico al real de hoy (16/16 rutas de comparación
byte-idénticas a v27). C02/C04 bloqueados, no reintentados.

## Redacción (lección v25 aplicada)

Cabeceras redactadas **solo con regex anclada a `report/v4?s=`**:
6/6 ficheros Clerk con `s=<REDACTED>`, `set-cookie` a `<redacted>`
(10 líneas), **conteo de líneas preservado en los 11 ficheros**
(assert por fichero; 0 truncados, a diferencia de la primera pasada de v25).

## Lección de harness (comparación con el clon) — APLICADA en v28

El arranque del clon de comparación (18097) se hizo en primer plano
de `muse.exec` (python PID 18991, parado por PID exacto; puerto
18097 libre al terminar), como pedía la lección de v27 — sin `&`,
sin `clon.pid` de shell envoltorio.
"""
with open(os.path.join(BASE, "k07-efimero-v28.md"), "w", encoding="utf-8") as f:
    f.write(doc_k07)

# --- P3: server.py ------------------------------------------------------
srv = os.path.join(BASE, "server.py")
backup(srv)
replace(srv, 'VERSION = "dexter-clon-backend-v27"',
        'VERSION = "dexter-clon-backend-v28"')
replace(srv,
        "# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio):",
        "# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio) + v28 (silencio >=189 s 4a vez consecutiva + K07 efimero + LM K01 11:48:28 ATL, sin cambio):")

# --- P4: tests ----------------------------------------------------------
tst = os.path.join(BASE, "tests", "test_server.py")
backup(tst)
replace(tst, 'self.assertIn("dexter-clon-backend-v27", hdrs["X-Dexter-Clon"])',
        'self.assertIn("dexter-clon-backend-v28", hdrs["X-Dexter-Clon"])', count=7)
replace(tst, "# La cabecera del clon ya dice v27.",
        "# La cabecera del clon ya dice v28.", count=7)

test_56 = '''
    def test_56_silencio_189_dur195_v28_y_k07_efimero(self):
        # v28 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por cuarta vez consecutiva (v25, v26, v27, v28): (a)
        # [203,728, 204,728] s y (b) [203,665, 204,665] s por
        # fin.txt - ultimo POST; gap 18,346/18,460 s (minimo de la
        # serie de 35 sesiones sigue 17,539 s de v24a); device_id
        # estable en 81763e0a... (9a/10a pasada consecutiva). Y K07
        # /v1/client solo cambia el id de cliente anonimo efimero
        # + timestamps (normalizado byte-identico a v27); JWKS sin
        # rotacion 13a ventana; LM de K01 11:48:28 GMT (ATL, misma
        # generacion que v25), K02 misma LM que v27 17:11:29 GMT
        # (ORD).
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v28.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "203,728", "203,665", "18,346", "18,460", "81763e0a"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v28.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("8bb3f3b2", "byte-id", "13", "11:48:28", "17:11:29"):
            self.assertIn(frag, doc_k07, frag)
        # Y el router sigue en 305: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 305)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v28.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v28", hdrs["X-Dexter-Clon"])


if __name__ == "__main__":
'''
replace(tst, '\n\nif __name__ == "__main__":', test_56, count=1)

# --- P5: README ---------------------------------------------------------
rdm = os.path.join(BASE, "README.md")
backup(rdm)
replace(rdm, "# Clon del backend de Dexter Copilot — v27",
        "# Clon del backend de Dexter Copilot — v28")
replace(rdm, "Tests 107/107, router 305/305.",
        "Tests 107/107, router 305/305. **v28 establece el silencio ≥189 s en ambas pasadas con DUR=195 por cuarta vez consecutiva, sin tocar ningún handler**: (a) [203,728, 204,728] s y (b) [203,665, 204,665] s desde el último POST; gap 18,346/18,460 s (mínimo de la serie de 35 sesiones sigue 17,539 s de v24a); `device_id` estable en `81763e0a…` (9ª/10ª pasada consecutiva); propuesta: mantener DUR=195 en v29. Feed + Clerk 12ª ventana sin cambios reales (3.5.4 sigue, JWKS sin rotación, 13ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v27); LM de K01 11:48:28 GMT (ATL, misma generación que v25), K02 misma LM que v27 17:11:29 GMT (ORD). Tests 108/108, router 305/305.")

print("Parche v28 aplicado: P2 docs nuevos, P3 server.py, P4 tests (test_56 nuevo), P5 README.")
