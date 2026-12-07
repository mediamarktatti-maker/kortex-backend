#!/usr/bin/env python3
"""Aplica el parche v67 al clon Dexter (v66 -> v67).

Cambios:
  P1 server.py VERSION v66->v67 + entrada v67 en el historial.
     (Sin cambio de comportamiento: OPENAI_API_KEY/XAI_API_KEY siguen
     sin llegar; B97/B109 siguen solo-proveedor; el realtime por
     Puter sigue NO APTO por plan de pago, medido en v66.)
  P2 tests/test_server.py: test_71 VERSION v67; 18 literales de
     cabecera v66->v67 + 18 comentarios "ya dice v66."->v67 (paso
     P4c2, mismo bump que v64/v65/v66 — aplicar en el mismo paso);
     test_77 nuevo (matriz B109 sin token Puter).
  P3 tests/run_tests.py prosa v66->v67.
  P4 README.md titulo v67 + seccion v67.

Cada sustitucion verifica count() contra el texto ORIGINAL (leccion
v43/v64: para anclas multilinea, texto crudo exacto). Backups .v66
con md5.
"""
import hashlib
import shutil
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def backup(p: Path) -> None:
    b = p.with_suffix(p.suffix + ".v66")
    shutil.copy2(p, b)
    assert md5(b) == md5(p), f"backup md5 distinto: {p}"


def rep(txt: str, old: str, new: str, count: int = 1) -> str:
    n = txt.count(old)
    assert n == count, f"ancla count={n} esperado {count}: {old[:90]!r}"
    return txt.replace(old, new, 1)


# ---------------------------------------------------------------- server.py
srv = ROOT / "server.py"
backup(srv)
s = srv.read_text(encoding="utf-8")

# P1a VERSION
s = rep(s, 'VERSION = "dexter-clon-backend-v66"',
        'VERSION = "dexter-clon-backend-v67"')

# P1b historial: anadir la entrada v67 al final de la linea 610 (ancla unica v66)
lines = s.split("\n")
idx = [i for i, ln in enumerate(lines)
       if "gaps 19,142/19,067 s, silencio ≥189 s 42a vez consecutiva" in ln]
assert len(idx) == 1, f"linea historial v66: {len(idx)}"
i = idx[0]
assert lines[i].rstrip().endswith("sin cambio):"), lines[i][-60:]
v67_hist = (" + v67 (version de verificacion, sin cambio de "
            "comportamiento: OPENAI_API_KEY/XAI_API_KEY siguen sin llegar "
            "(re-comprobado al arrancar v67); B97/B109 siguen "
            "solo-proveedor y el realtime por Puter sigue NO APTO por plan "
            "de pago (medido en v66); test_77 nuevo pinna la matriz B109 "
            "sin token Puter (sin purpose: XAI_API_KEY; purpose transcri: "
            "OPENAI_API_KEY), verificada en vivo contra v66; "
            "sesion 3.5.4 vs v66, DUR=195: gaps 18,597/19,232 s, "
            "silencio ≥189 s 43a vez consecutiva, device_id SE MANTIENE "
            "en 5154008e 4a/5a pasada (sin reinicio nuevo en v67; "
            "derivacion exacta pendiente), 2a absoluta (a) +28,323 s "
            "en banda (a 1,677 s del borde SUPERIOR); (b) +25,895 s "
            "en banda (a 0,555 s del borde inferior); sondas (b) una sola "
            "ejecucion (leccion v66 aplicada); "
            "feed + Clerk 51a ventana: 3.5.4, JWKS 52a ventana sin "
            "rotacion, X-Clerk-Cell ausente 30a vez, K07 normalizado "
            "byte-identico, K01 LM nueva generacion 16:25:11 GMT DEN HIT "
            "con Age 67744 (34 lineas), K02 nueva generacion 08:23:13 GMT "
            "ORD HIT con Age 780 (35 lineas), K03 23 lineas; replay strict "
            "273/5/18 sin regresion; tests 129/129, router 308/308, "
            "sin cambio)")
lines[i] = lines[i].rstrip()[:-1] + v67_hist + ":"
s = "\n".join(lines)

srv.write_text(s, encoding="utf-8")
print(f"server.py parcheado: {len(s.splitlines())} lineas, md5 {md5(srv)}")

# ---------------------------------------------------------------- tests
tst = ROOT / "tests/test_server.py"
backup(tst)
t = tst.read_text(encoding="utf-8")

# P2a test_71 VERSION v67
t = rep(t, 'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v66")',
        'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v67")')

# P2b 18 literales de cabecera v66->v67 + 18 comentarios "ya dice v66."->v67
# (mismo bump que P4c2 en v64/v65/v66: aplicar en el MISMO paso que el parche,
# leccion v65 — el primer run post-parche de v65 fue 109/127 por olvidar el bump).
_n66 = t.count('"dexter-clon-backend-v66"')
assert _n66 == 18, f"literales cabecera v66: {_n66}"
t = t.replace('"dexter-clon-backend-v66"', '"dexter-clon-backend-v67"')
_ncom = t.count('ya dice v66.')
assert _ncom == 18, f"comentarios ya dice v66: {_ncom}"
t = t.replace('ya dice v66.', 'ya dice v67.')

# P2c test_77 nuevo antes de if __name__
new_test = '''    def test_77_realtime_b109_sin_token_puter(self):
        # v67 (matriz B109 sin token Puter, verificada en vivo contra
        # v66): sin PUTER_AUTH_TOKEN ni OPENAI_API_KEY ni XAI_API_KEY,
        # B109 sin purpose es la efimera xAI (501 XAI_API_KEY) y con
        # purpose "transcri" usa la puerta OpenAI (501 OPENAI_API_KEY);
        # el detalle nombra SOLO la clave del proveedor real, nunca
        # PUTER_AUTH_TOKEN (el puente Puter no cubre el realtime, ver
        # test_76). B97 sin token ya esta pinnado en test_73; aqui se
        # completa la matriz con B97 incluido.
        status, _, obj, _ = self.jreq("GET", "/__clon/info")
        self.assertEqual(status, 200)
        self.assertFalse(obj["claves_configuradas"]["PUTER_AUTH_TOKEN"])
        for path, body, clave in [
                ("/v1/dexter-chat/voice-turn", {"text": "hola"},
                 "OPENAI_API_KEY"),
                ("/v1/realtime/client-secret", {},
                 "XAI_API_KEY"),
                ("/v1/realtime/client-secret",
                 {"purpose": "transcri"}, "OPENAI_API_KEY")]:
            status, _, obj, _ = self.jreq("POST", path, body)
            self.assertEqual(status, 501, path)
            self.assertEqual(obj["error"], "sin_clave_configurada")
            self.assertIn(clave, obj["detalle"], path)
            self.assertNotIn("PUTER_AUTH_TOKEN", obj["detalle"], path)

'''
t = rep(t, 'if __name__ == "__main__":', new_test + 'if __name__ == "__main__":')
tst.write_text(t, encoding="utf-8")
print(f"tests/test_server.py parcheado: {len(t.splitlines())} lineas, md5 {md5(tst)}")

# ---------------------------------------------------------------- run_tests.py
rt = ROOT / "tests/run_tests.py"
backup(rt)
r = rt.read_text(encoding="utf-8")
r = rep(r, "endpoints-estado.json v66", "endpoints-estado.json v67")
rt.write_text(r, encoding="utf-8")
print(f"tests/run_tests.py parcheado, md5 {md5(rt)}")

# ---------------------------------------------------------------- README.md
rd = ROOT / "README.md"
backup(rd)
d = rd.read_text(encoding="utf-8")
d = rep(d, "# Clon del backend de Dexter Copilot — v66",
        "# Clon del backend de Dexter Copilot — v67")
v67_sec = """## v67 — 2026-12-07

Versión de verificación, sin cambio de comportamiento: OPENAI_API_KEY/XAI_API_KEY siguen sin llegar (re-comprobado al arrancar v67); B97/B109 siguen solo-proveedor (realtime por Puter NO APTO por plan de pago, medido en v66); test_77 nuevo pinna la matriz B109 sin token Puter (sin purpose: XAI_API_KEY; purpose transcri: OPENAI_API_KEY), verificada en vivo contra v66. Sesión 3.5.4 vs v66 (DUR=195): gaps 18,597/19,232 s, silencio ≥189 s 43a vez consecutiva, device_id SE MANTIENE en 5154008e 4a/5a pasada (sin reinicio nuevo en v67; derivación exacta pendiente), 2a absoluta (a) +28,323 s en banda (a 1,677 s del borde SUPERIOR); (b) +25,895 s en banda (a 0,555 s del borde inferior); sondas (b) una sola ejecución (lección v66 aplicada). Feed + Clerk 51a ventana: 3.5.4, JWKS 52a ventana sin rotación, X-Clerk-Cell ausente 30a vez, K07 normalizado byte-idéntico, K01 LM nueva generación 16:25:11 GMT DEN HIT con Age 67744 (34 líneas), K02 nueva generación 08:23:13 GMT ORD HIT con Age 780 (35 líneas), K03 23 líneas. Replay strict 273/5/18, dev 115/163/18, sin regresión. Tests 129/129, router 308/308. Clerk sin rotación.

"""
d = rep(d, "## v66 — 2026-12-07\n", v67_sec + "## v66 — 2026-12-07\n")
rd.write_text(d, encoding="utf-8")
print(f"README.md parcheado, md5 {md5(rd)}")
print("PARCHE v67 APLICADO")
