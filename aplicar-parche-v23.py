#!/usr/bin/env python3
"""Aplica el parche v23 del clon Dexter (coordinador).

P1 — spec B232/B233 + B250 + B114 + B98: notas v23 del cierre del
     barrido, 2ª parte (colas de v21 §2.3 verificadas una por una).
     Sin IDs nuevos (B270/C08 libres, no asignados).
P2 — doc nuevo: cierre-barrido-v23.md (135 contextos, 12 internos
     Clerk, 20 colas de literales, XLe, RegExp, webp, Sentry /api,
     bare de navegación; precisiones a v21 §2.3; matiz del silencio
     ≥189 s en v23).
P3 — server.py: VERSION v23 (sin cambio de comportamiento) +
     comentario del gate actualizado.
P4 — tests: nuevo test_51_barrido_cierre_v23 (notas B232/B233/B250/
     B114/B98 + router 305 + B269 sin_implementar + C07 externo_501
     + cabecera X-Dexter-Clon v23).

Sin cambio de endpoints (305/305), sin cambio de estado, sin handlers
nuevos. Backups .v22 de los ficheros tocados. Reproducible.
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

NOTA_B232_V23 = (
    " [v23] Literal `/sessions\"` del barrido v21 verificado uno por "
    "uno: 2/5 occ. son Dexter (`/designer/sessions`, L741), no Clerk; "
    "el resto es C06 (SDK Clerk vía `Ke._fetch`)."
)

NOTA_B250_V23 = (
    " [v23] Literal `/settings`` (backtick) del barrido v21: no es "
    "Clerk, es B250 (PATCH `/designer/elements/{id}/settings`, L741)."
)

NOTA_B114_V23 = (
    " [v23] Literal `/state\"` del barrido v21: AppShell es B114 (no "
    "B121); `/polls/state` es B139 y `/giveaways/state` es B135."
)

NOTA_B98_V23 = (
    " [v23] Literal `/usage\"` del barrido v21: la occ. L730 es B98; "
    "solo L1400 es B110."
)

CIERRE_BARRIDO_MD = """# Cierre del barrido de cobertura, 2ª parte — colas de v21 §2.3 (v23)

**RECONSTRUIDO, no el backend real.** Cierra la pista abierta de v22
§8: las demás colas de v21 §2.3, clasificadas pero no re-verificadas
una por una en v22.

## Las colas, una por una (renderer 3.5.4)

**131 ocurrencias únicas de literales + 3 de `XLe` + 1 de Sentry
`/api` = 135 contextos extraídos** (detalle en
`revision-v23/informe-revision-v23.md`,
`revision-v23/contexto-colas-v23.txt`,
`revision-v23/recuentos-colas-v23.json`). Ninguna es una llamada fetch
real sin cubrir:

- **Internos Clerk (12 literales, 22 occ., index L6577–6580):
  12/12.** 16 occ. son C06 (vía `Ke._fetch` del SDK Clerk, nunca
  `nn()`), 1 es C07 (`/commerce/products`, `getPlans`). Las 5
  restantes son colas Dexter/UI: `/sessions"` L741 → **B232/B233**
  (`/designer/sessions`), `/create"` L1870 → **B153**
  (`/timers/create`), `/settings`` L741 → **B250** (PATCH
  `/designer/elements/{id}/settings`), `/settings":` L5914 → clave
  lazy de React Router.
- **Colas de literales cubiertos (20 literales, 35 occ.): 20/20.**
  Cada una es la cola de una llamada `nn()`/`Rt()`/`Qj()`/`zo()`/
  `ma()`/`Ba()`/`Dt()`/`au()` ya en el router (p. ej. `/state"` →
  B114/B139/B135, `/usage"` → B98/B110, `/runs"` → B180/B170,
  `/account"` → N01, `/report"` → B94/B175, `/settings"` → B08 +
  7 UI).
- **Allowlist `XLe`: SIN CAMBIOS.** Exactamente
  `["/orchestrator/","/realtime/","/execute/","/designer/"]`
  (index L730); 2 ocurrencias reales (definición + uso en
  `onPlanLimit`); la 3ª es un falso positivo dentro de un blob
  base64 en L5914.
- **Artefactos RegExp: 4/4, 0 rutas.** Tres son RegExp literales
  (`/chat/i`, `/discord/`, `/discord/i`). El cuarto
  (`/streams"{}.startsWith`) no tiene forma cruda: es un artefacto
  del propio escáner v21 (ternario de `RRt` en L5914).
- **14 webp `/game/shoot-dexter/*`: assets, 0 fetch al backend.**
  Mapa de imports Vite `Mo` (14 claves) + mapa de sheets (14
  `file:`) en `ShootDexterPage` L1; 108 webp en `dist/assets`.
  Precisión: sí pasan por `fetch()`, pero de la URL local del mapa
  de imports → `createImageBitmap` (asset estático same-origin).
- **Sentry `/api` L756: SDK Sentry.** `Y6e()`/`Q6e()` construyen
  `${host}/api/${projectId}/envelope/` → **T01/T02**. `/api"` con
  comilla de cierre tiene 0 ocurrencias en todo el index.
- **Bare de navegación (59 nuevas + 9 compartidas): todas UI**,
  salvo 2 colas API ya cubiertas (`/rewards/chat` → **B193**,
  `/integrations/settings` → **B08**).

**Cero endpoints nuevos.** B270 y C08 verificados libres en los tres
ficheros, no asignados.

## Precisiones a v21 §2.3 (documentación, sin cambio de IDs)

- (a) `/sessions"`: 2/5 occ. son Dexter (B232/B233), no Clerk.
- (b) `/settings``: no es Clerk, es B250.
- (c) `/settings"` conflaba tres literales distintos (`/settings'`
  L6580 Clerk, `/settings`` L741 B250, `/settings"` 8 occ.: B08 +
  7 UI).
- (d) `/streams"{}.startsWith` no es artefacto RegExp sino del
  escáner.
- (e) `/create"`: solo 1/2 occ. es Clerk; la otra es B153.
- (f) `/state"`: AppShell es B114 (no B121); `/polls/state` B139,
  `/giveaways/state` B135.
- (g) `/usage"` L730 es B98, solo L1400 es B110.
- (h) Los webp sí usan `fetch()` local.

Nota estructural: `spec/endpoints.json` (295) no lleva la familia N;
**N01** (`POST /access/account`) existe solo en `endpoints.json` y
`endpoints-estado.json` (305). No es discrepancia de este bloque.

## Silencio ≥189 s: matiz de medida en v23 (no regresión)

Sesión packed 3.5.4 vs clon v22, ventana de 185 s (DUR=185): método
fin.txt − último POST da **(a) [188,14, 189,14] s** y
**(b) [187,51, 188,51] s** — el límite inferior queda <189 s en ambas
pasadas, así que el literal ≥189 s **no queda establecido en v23**.
No es un cambio del clon ni del cliente: cero peticiones tras el
último POST durante toda la ventana de 185 s en ambas pasadas,
Electron vivo en los 13 muestreos de cada pasada. Causa: el último
POST cayó en +9,347 s (a) / +10,089 s (b) desde proxy_start, frente
a +8,313 s / +7,470 s en v22 (jitter de arranque; spawn→1ª consulta
~5,2 s / ~5,9 s vs 3,8 s en V22b). Con DUR=185 el margen del método
es de ~1 s, así que un arranque lento lo rompe. El cierre "≥189 s"
de v22 era correcto para v22, pero depende del jitter de arranque y
no es un invariante del clon. **Propuesta para v24: DUR=190** para
restablecer ~5 s de margen. Detalle en
`cliente-local/sesion-v23/informe-sesion-v23.md` §3.2.
"""

TEST_51 = '''
    def test_51_barrido_cierre_v23(self):
        # Cierre del barrido v23, 2a parte: las colas de v21 S2.3
        # verificadas una por una en el renderer 3.5.4; 0 endpoints
        # nuevos (B270/C08 libres, no asignados). Las precisiones
        # quedan fijadas en las notas: /sessions" es B232/B233 (no
        # Clerk), /settings` es B250, /state" AppShell es B114,
        # /usage" L730 es B98.
        import os
        spec_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "spec", "endpoints.json")
        with open(spec_path, encoding="utf-8") as f:
            spec = json.load(f)
        by_id = {e["id"]: e for e in spec["endpoints"]}
        for eid, frag in (("B232", "/sessions"), ("B233", "/sessions"),
                          ("B250", "/settings"), ("B114", "/state"),
                          ("B98", "/usage")):
            nota = by_id[eid].get("notas", "")
            self.assertIn("v23", nota, eid)
            self.assertIn(frag, nota, eid)
        # Y el router sigue en 305: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 305)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v23.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v23", hdrs["X-Dexter-Clon"])
'''


def main() -> None:
    # --- backups ---
    for p in (SPEC, SERVER, TESTS):
        shutil.copy2(p, p.with_suffix(p.suffix + ".v22"))
        print("backup:", p.with_suffix(p.suffix + ".v22").name)

    # --- P1: spec B232/B233 + B250 + B114 + B98 ---
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    by_id = {e["id"]: e for e in spec["endpoints"]}
    for eid in ("B232", "B233", "B250", "B114", "B98"):
        assert "v23" not in by_id[eid]["notas"], f"nota {eid} v23 ya aplicada"
    assert spec["totales"]["endpoints"] == 295, spec["totales"]
    by_id["B232"]["notas"] += NOTA_B232_V23
    by_id["B233"]["notas"] += NOTA_B232_V23
    by_id["B250"]["notas"] += NOTA_B250_V23
    by_id["B114"]["notas"] += NOTA_B114_V23
    by_id["B98"]["notas"] += NOTA_B98_V23
    SPEC.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")
    print("P1: spec B232/B233 + B250 + B114 + B98 notas v23 aplicadas")

    # --- P2: doc nuevo ---
    (ROOT / "cierre-barrido-v23.md").write_text(CIERRE_BARRIDO_MD,
                                                encoding="utf-8")
    print("P2: cierre-barrido-v23.md")

    # --- P3: server.py VERSION + comentario del gate ---
    src = SERVER.read_text(encoding="utf-8")
    assert 'VERSION = "dexter-clon-backend-v22"' in src
    src = src.replace('VERSION = "dexter-clon-backend-v22"',
                      'VERSION = "dexter-clon-backend-v23"', 1)
    viejo = ("        # v19 (AutoBlur B265-B268) + v20 (B269 billing/blur-hours) + v21 (nota B178, sin cambio)\n"
             "        # + v22 (cierre barrido, sin cambio):\n")
    nuevo = ("        # v19 (AutoBlur B265-B268) + v20 (B269 billing/blur-hours) + v21 (nota B178, sin cambio)\n"
             "        # + v22 (cierre barrido, sin cambio) + v23 (cierre barrido 2a parte, sin cambio):\n")
    assert viejo in src, "comentario del gate no localizado"
    src = src.replace(viejo, nuevo, 1)
    SERVER.write_text(src, encoding="utf-8")
    print("P3: server.py VERSION v23")

    # --- P4: test_51 ---
    tsrc = TESTS.read_text(encoding="utf-8")
    assert "test_51_barrido_cierre_v23" not in tsrc
    assert "def test_50_barrido_cierre_v22" in tsrc
    ancla = '\n\nif __name__ == "__main__":'
    assert ancla in tsrc
    tsrc = tsrc.replace(ancla, "\n" + TEST_51 + "\n\nif __name__ == \"__main__\":", 1)
    TESTS.write_text(tsrc, encoding="utf-8")
    print("P4: test_51 añadido")

    # --- README ---
    rsrc = README.read_text(encoding="utf-8")
    assert "# Clon del backend de Dexter Copilot — v22" in rsrc
    rsrc = rsrc.replace("# Clon del backend de Dexter Copilot — v22",
                        "# Clon del backend de Dexter Copilot — v23", 1)
    ancla_r = "Tests 102/102, router 305/305."
    assert rsrc.count(ancla_r) == 1, rsrc.count(ancla_r)
    parrafo_v23 = (
        " **v23 cierra el barrido de cobertura, 2ª parte, sin tocar "
        "ningún handler**: las demás colas de v21 §2.3 verificadas una "
        "por una en el renderer 3.5.4 (135 contextos: 12 internos Clerk, "
        "20 colas de literales, allowlist `XLe` sin cambios, artefactos "
        "RegExp, 14 webp de `/game/shoot-dexter/*`, Sentry `/api` y bare "
        "de navegación; 0 endpoints nuevos) con precisiones a v21 "
        "(`/sessions\"` es B232/B233, `/settings`` es B250, `/state\"` "
        "AppShell es B114, `/usage\"` L730 es B98). Sesión packed 3.5.4 "
        "vs v22 sin regresión de comportamiento, aunque el literal "
        "≥189 s no queda establecido en v23 por jitter de arranque "
        "([188,14, 189,14] s (a) / [187,51, 188,51] s por fin.txt; cero "
        "peticiones tras el último POST en toda la ventana de 185 s); "
        "propuesta DUR=190 en v24. Feed + Clerk 7ª ventana sin cambios "
        "(3.5.4 sigue, JWKS sin rotación, 8ª ventana). Tests 103/103, "
        "router 305/305."
    )
    rsrc = rsrc.replace(ancla_r, ancla_r + parrafo_v23, 1)
    README.write_text(rsrc, encoding="utf-8")
    print("README: título v23 + párrafo v23")


if __name__ == "__main__":
    main()
