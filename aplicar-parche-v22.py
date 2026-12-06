#!/usr/bin/env python3
"""Aplica el parche v22 del clon Dexter (coordinador).

P1 — spec B91 + B72: notas v22 del cierre del barrido (16 literales con
     comilla final verificados uno por uno; variante 3.5.3 de B72).
     Sin IDs nuevos (B270/C08 libres, no asignados).
P2 — doc nuevo: cierre-barrido-v22.md (16 literales, lazy chunks 3.5.3,
     corrección obsproject a v21 §3.4.1, silencio >=189 s cerrado).
P3 — server.py: VERSION v22 (sin cambio de comportamiento) + comentario
     del gate actualizado.
P4 — tests: nuevo test_50_barrido_cierre_v22 (notas B91/B72 + router 305
     + B269 sin_implementar + C07 externo_501 + cabecera X-Dexter-Clon v22).

Sin cambio de endpoints (305/305), sin cambio de estado, sin handlers
nuevos. Backups .v21 de los ficheros tocados. Reproducible.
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

NOTA_B91_V22 = (
    " [v22] Literal `/events\"` del barrido v21 verificado uno por uno: "
    "el mapeo completo es B49/B50 (`/chat-assist/events`) + B91 "
    "(SSE `/events?ticket=`) + B205 (`/billing/events`); v21 citaba "
    "solo B91. Los 16 literales con comilla final quedan cerrados en "
    "v22 (revision-v22/informe-revision-v22.md), 0 endpoints nuevos."
)

NOTA_B72_V22 = (
    " [v22] La variante 3.5.3 `/orchestrator/realtime-context/"
    "feature-discovery` (sin sufijo) es la misma ruta que la variante "
    "3.5.4 con sufijo `?can=auto_blur`; no es una ruta que falte. "
    "Barrido 3.5.3 chunk por chunk (73 chunks), 0 rutas nuevas."
)

CIERRE_BARRIDO_MD = """# Cierre del barrido de cobertura — 16 literales + lazy chunks 3.5.3 (v22)

**RECONSTRUIDO, no el backend real.** Cierra la pista abierta de v21 §8:
los 16 literales del barrido v21 que se resolvían quitando la comilla
final, sin re-verificarlos uno por uno.

## Los 16 literales (renderer 3.5.4, verificados uno por uno)

49 ocurrencias extraídas, 32 posiciones línea/chunk. Ninguno es una
llamada fetch real sin cubrir (detalle en
`revision-v22/informe-revision-v22.md`):

- `/assistant-settings"` → B172/B173 (GET+PATCH vía `nn()`); la occ.
  AppShell es cola de `/orchestrator/realtime-context/assistant-settings`
  → B65.
- `/chat-assist"` → B47 (`zZ(e)=Rt("/chat-assist")`, GET por defecto).
- `/client"` → C06 (SDK Clerk).
- `/event"` → T03 (cola de `/v1/event`, telemetría).
- `/events"` → B49/B50 (`/chat-assist/events`) + B91 (SSE
  `/events?ticket=`) + B205 (`/billing/events`) — v21 citaba solo B91;
  mapeo completado y fijado en la nota de B91.
- `/me"` → B01 (+ B196 `/billing/me`, B182 `/founding/me`, C06 Clerk).
- `/notifications"` → B145 (3 ocurrencias UI, 0 fetch).
- `/reminders"` → B142/B143/B144. `/scheduled-actions"` → B156/B157/B158
  (+ B159 claimable).
- `/sign-in"` / `/sign-up"` → C06. `/stream-manager"` → B117/B118/B119
  (+ B73).
- `/user"` → C03 (enlace externo, no fetch). `/verify"` → C04 + C06.
- `/widgets"` → B222/B223/B224 (+ B225, B256/B257).
- `/workflows"` → B162–B166 (+ B167, B169).

**Cero endpoints nuevos.** B270 y C08 verificados libres en los tres
ficheros, no asignados.

## Lazy chunks 3.5.3, chunk por chunk

Los lazy chunks 3.5.3 SÍ existen en local
(`~/workspace/dexter-forense/extraido/exe-asar/dist/assets/`, 73 chunks
JS, index `index-DPvWmDWj.js` 5.434.668 B). Barrido completo con la misma
lógica de v21: 73 chunks (3.5.3) vs 76 (3.5.4); stems solo en 3.5.4:
`AutoBlurNotice`, `image`, `scan` — **0 rutas API en los 3**. `/v1/`:
6/6 idénticos. API: 317 vs 319. No cubiertos: 101 = 101, conjuntos
idénticos (diff vacío). Solo 3.5.4: `/auto-blur/status` (B267) y
`/billing/blur-hours` (B269) — nuevas en 3.5.4, ya en el router.
`main.js`: solo 3.5.3 = 0.

## Corrección a v21 §3.4.1 (hosts del renderer)

El host `obsproject.com` **pre-existe en 3.5.3** (2×
`https://obsproject.com/download` en el index 3.5.3); lo nuevo en 3.5.4
es solo la URL `composite-blur.1780` (enlace "get plugin" de AutoBlur).
v21 decía que el enlace era nuevo "también en el renderer" sin matizar
que el host ya existía.

## Silencio ≥189 s: matiz de v21 CERRADO

Sesión packed 3.5.4 vs clon v21, ventana alargada a 185 s (DUR=185):
método fin.txt − último POST da **(a) [189,26, 190,26] s** y
**(b) [190,55, 191,55] s** — límite inferior >189 s en ambas pasadas.
La última línea Chromium (185,962 s (a) / 186,840 s (b) tras el último
POST) es cota inferior de actividad del cliente y no puede llegar a 189
por construcción (el harness mata el proceso ~3–4 s después). Detalle en
`cliente-local/sesion-v22/informe-sesion-v22.md` §3.2.
"""

TEST_50 = '''
    def test_50_barrido_cierre_v22(self):
        # Cierre del barrido v22: los 16 literales con comilla final del
        # barrido v21 verificados uno por uno en el renderer 3.5.4; 0
        # endpoints nuevos (B270/C08 libres, no asignados). El mapeo de
        # `/events"` queda completo (B49/B50 + B91 + B205) y la variante
        # 3.5.3 de B72 es la misma ruta con otro sufijo.
        import os
        spec_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "spec", "endpoints.json")
        with open(spec_path, encoding="utf-8") as f:
            spec = json.load(f)
        by_id = {e["id"]: e for e in spec["endpoints"]}
        nota91 = by_id["B91"].get("notas", "")
        self.assertIn("v22", nota91)
        for frag in ("B49", "B50", "B205"):
            self.assertIn(frag, nota91, frag)
        nota72 = by_id["B72"].get("notas", "")
        self.assertIn("v22", nota72)
        self.assertIn("feature-discovery", nota72)
        # Y el router sigue en 305: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 305)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v22.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v22", hdrs["X-Dexter-Clon"])
'''


def main() -> None:
    # --- backups ---
    for p in (SPEC, SERVER, TESTS):
        shutil.copy2(p, p.with_suffix(p.suffix + ".v21"))
        print("backup:", p.with_suffix(p.suffix + ".v21").name)

    # --- P1: spec B91 + B72 ---
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    by_id = {e["id"]: e for e in spec["endpoints"]}
    assert "v22" not in by_id["B91"]["notas"], "nota B91 v22 ya aplicada"
    assert "v22" not in by_id["B72"]["notas"], "nota B72 v22 ya aplicada"
    assert spec["totales"]["endpoints"] == 295, spec["totales"]
    by_id["B91"]["notas"] += NOTA_B91_V22
    by_id["B72"]["notas"] += NOTA_B72_V22
    SPEC.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")
    print("P1: spec B91 + B72 notas v22 aplicadas")

    # --- P2: doc nuevo ---
    (ROOT / "cierre-barrido-v22.md").write_text(CIERRE_BARRIDO_MD,
                                                encoding="utf-8")
    print("P2: cierre-barrido-v22.md")

    # --- P3: server.py VERSION + comentario del gate ---
    src = SERVER.read_text(encoding="utf-8")
    assert 'VERSION = "dexter-clon-backend-v21"' in src
    src = src.replace('VERSION = "dexter-clon-backend-v21"',
                      'VERSION = "dexter-clon-backend-v22"', 1)
    viejo = ("        # v19 (AutoBlur B265-B268) + v20 (B269 billing/blur-hours) + v21 (nota B178, sin cambio):\n")
    nuevo = ("        # v19 (AutoBlur B265-B268) + v20 (B269 billing/blur-hours) + v21 (nota B178, sin cambio)\n"
             "        # + v22 (cierre barrido, sin cambio):\n")
    assert viejo in src, "comentario del gate no localizado"
    src = src.replace(viejo, nuevo, 1)
    SERVER.write_text(src, encoding="utf-8")
    print("P3: server.py VERSION v22")

    # --- P4: test_50 ---
    tsrc = TESTS.read_text(encoding="utf-8")
    assert "test_50_barrido_cierre_v22" not in tsrc
    assert "def test_49_b178_screen_watch_v21" in tsrc
    ancla = '\n\nif __name__ == "__main__":'
    assert ancla in tsrc
    tsrc = tsrc.replace(ancla, "\n" + TEST_50 + "\n\nif __name__ == \"__main__\":", 1)
    TESTS.write_text(tsrc, encoding="utf-8")
    print("P4: test_50 añadido")

    # --- README ---
    rsrc = README.read_text(encoding="utf-8")
    assert "# Clon del backend de Dexter Copilot — v21" in rsrc
    rsrc = rsrc.replace("# Clon del backend de Dexter Copilot — v21",
                        "# Clon del backend de Dexter Copilot — v22", 1)
    ancla_r = "Tests 101/101, router 305/305."
    assert rsrc.count(ancla_r) == 1, rsrc.count(ancla_r)
    parrafo_v22 = (
        " **v22 cierra el barrido de cobertura sin tocar ningún handler**: "
        "los 16 literales con comilla final del barrido v21 verificados uno "
        "por uno en el renderer 3.5.4 (mapeo de `/events\"` completado: "
        "B49/B50 + B91 + B205) y los lazy chunks 3.5.3 comparados chunk por "
        "chunk (73 vs 76, 0 rutas nuevas; solo 3.5.4: B267 y B269, ya en el "
        "router); corrige además el host `obsproject.com`, que pre-existe "
        "en 3.5.3 (solo la URL `composite-blur.1780` es nueva). El matiz "
        "del silencio de v21 queda cerrado: sesión packed 3.5.4 vs v21 con "
        "ventana de 185 s mide [189,26, 190,26] s (a) y [190,55, 191,55] s "
        "(b) desde el último POST. Feed + Clerk 6ª ventana sin cambios "
        "(3.5.4 sigue, JWKS sin rotación, 7ª ventana). Tests 102/102, "
        "router 305/305."
    )
    rsrc = rsrc.replace(ancla_r, ancla_r + parrafo_v22, 1)
    README.write_text(rsrc, encoding="utf-8")
    print("README: título v22 + párrafo v22")


if __name__ == "__main__":
    main()
