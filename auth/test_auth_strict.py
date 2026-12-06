#!/usr/bin/env python3
"""Tests de STRICT_AUTH (auth/auth_strict.py). Solo stdlib.

Las claves de prueba se generan EN EL TEST (RSA 1024 bits, Miller-Rabin
puro Python); NUNCA se usan claves reales ni la clave privada observada
(que no existe en el material: solo tenemos la publica).

Uso: python3 -m unittest discover -s auth -v
     o: python3 auth/test_auth_strict.py
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import random
import sys
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from auth_strict import (  # noqa: E402
    ISSUER_DEFAULT, StrictAuth, cargar_jwks, cargar_tabla_401,
    extraer_bearer, verificar_jwt)

OBSERVED_JWKS = HERE / "jwks-observado.json"
TABLA_401 = HERE / "401-observados.json"
OBSERVED_KID = "ins_3F404ppXJ8eLkm7OVzoOnssJjwQ"


# ---- generacion RSA de prueba (puro Python, 1024 bits) --------------
def _es_probable_primo(n: int, rondas: int = 12) -> bool:
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29):
        if n % p == 0:
            return n == p
    d = n - 1
    r = 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for _ in range(rondas):
        a = random.randrange(2, n - 1)
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def _primo(bits: int) -> int:
    while True:
        c = random.getrandbits(bits) | (1 << (bits - 1)) | 1
        if _es_probable_primo(c):
            return c


def generar_rsa(bits: int = 1024) -> tuple[int, int, int]:
    """Devuelve (n, e, d) de prueba."""
    e = 65537
    while True:
        p = _primo(bits // 2)
        q = _primo(bits // 2)
        if p == q:
            continue
        phi = (p - 1) * (q - 1)
        if phi % e:
            break
    n = p * q
    d = pow(e, -1, phi)
    return n, e, d


def _b64url(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


def firmar_rs256(n: int, d: int, mensaje: bytes) -> bytes:
    """Firma RSASSA-PKCS#1 v1.5 / SHA-256 (solo para tests)."""
    k = (n.bit_length() + 7) // 8
    t = bytes.fromhex("3031300d060960864801650304020105000420") \
        + hashlib.sha256(mensaje).digest()
    ps = b"\xff" * (k - len(t) - 3)
    em = b"\x00\x01" + ps + b"\x00" + t
    return pow(int.from_bytes(em, "big"), d, n).to_bytes(k, "big")


def hacer_token(n: int, e: int, d: int, kid: str = "test-kid",
                claims: dict | None = None, alg: str = "RS256",
                firmar: bool = True) -> str:
    ahora = int(time.time())
    base = {"iss": ISSUER_DEFAULT, "sub": "user_test",
            "iat": ahora, "nbf": ahora, "exp": ahora + 300}
    if claims:
        base.update(claims)
    cab = {"alg": alg, "typ": "JWT", "kid": kid}
    p0 = _b64url(json.dumps(cab, separators=(",", ":")).encode())
    p1 = _b64url(json.dumps(base, separators=(",", ":")).encode())
    if firmar:
        sig = firmar_rs256(n, d, f"{p0}.{p1}".encode())
    else:
        sig = b"\x00" * ((n.bit_length() + 7) // 8)
    return f"{p0}.{p1}.{_b64url(sig)}"


class TestVerificarJwt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        random.seed(20261206)
        cls.n, cls.e, cls.d = generar_rsa()
        cls.jwks = {"test-kid": (cls.n, cls.e)}

    def test_token_valido(self):
        tok = hacer_token(self.n, self.e, self.d)
        ok, claims = verificar_jwt(tok, self.jwks)
        self.assertTrue(ok)
        self.assertEqual(claims["sub"], "user_test")
        self.assertEqual(claims["iss"], ISSUER_DEFAULT)

    def test_payload_alterado_firma_invalida(self):
        tok = hacer_token(self.n, self.e, self.d)
        p0, p1, p2 = tok.split(".")
        p1b = _b64url(json.dumps(
            {"iss": ISSUER_DEFAULT, "sub": "atacante",
             "iat": int(time.time()), "exp": int(time.time()) + 300},
            separators=(",", ":")).encode())
        ok, motivo = verificar_jwt(f"{p0}.{p1b}.{p2}", self.jwks)
        self.assertFalse(ok)
        self.assertEqual(motivo, "bad_signature")

    def test_alg_none_rechazado(self):
        tok = hacer_token(self.n, self.e, self.d, alg="none", firmar=False)
        ok, motivo = verificar_jwt(tok, self.jwks)
        self.assertFalse(ok)
        self.assertEqual(motivo, "bad_alg")

    def test_alg_hs256_rechazado(self):
        tok = hacer_token(self.n, self.e, self.d, alg="HS256", firmar=False)
        ok, motivo = verificar_jwt(tok, self.jwks)
        self.assertFalse(ok)
        self.assertEqual(motivo, "bad_alg")

    def test_kid_desconocido(self):
        tok = hacer_token(self.n, self.e, self.d, kid="otro-kid")
        ok, motivo = verificar_jwt(tok, self.jwks)
        self.assertFalse(ok)
        self.assertEqual(motivo, "unknown_kid")

    def test_token_expirado(self):
        tok = hacer_token(self.n, self.e, self.d,
                          claims={"exp": int(time.time()) - 10})
        ok, motivo = verificar_jwt(tok, self.jwks)
        self.assertFalse(ok)
        self.assertEqual(motivo, "expired")

    def test_sin_exp(self):
        ahora = int(time.time())
        cab = {"alg": "RS256", "typ": "JWT", "kid": "test-kid"}
        pl = {"iss": ISSUER_DEFAULT, "sub": "x", "iat": ahora}
        p0 = _b64url(json.dumps(cab, separators=(",", ":")).encode())
        p1 = _b64url(json.dumps(pl, separators=(",", ":")).encode())
        sig = firmar_rs256(self.n, self.d, f"{p0}.{p1}".encode())
        ok, motivo = verificar_jwt(f"{p0}.{p1}.{_b64url(sig)}", self.jwks)
        self.assertFalse(ok)
        self.assertEqual(motivo, "missing_exp")

    def test_nbf_futuro(self):
        tok = hacer_token(self.n, self.e, self.d,
                          claims={"nbf": int(time.time()) + 3600})
        ok, motivo = verificar_jwt(tok, self.jwks)
        self.assertFalse(ok)
        self.assertEqual(motivo, "not_yet_valid")

    def test_issuer_distinto(self):
        tok = hacer_token(self.n, self.e, self.d,
                          claims={"iss": "https://evil.example.com"})
        ok, motivo = verificar_jwt(tok, self.jwks)
        self.assertFalse(ok)
        self.assertEqual(motivo, "bad_issuer")

    def test_malformado(self):
        for malo in ("aaa", "a.b", "a.b.c.d",
                     "!!!.bbb.ccc"):
            ok, motivo = verificar_jwt(malo, self.jwks)
            self.assertFalse(ok)
            self.assertEqual(motivo, "malformed")

    def test_sin_token(self):
        ok, motivo = verificar_jwt("", self.jwks)
        self.assertFalse(ok)
        self.assertEqual(motivo, "missing_token")


class TestBearer(unittest.TestCase):
    def test_extraer_bearer(self):
        self.assertEqual(extraer_bearer("Bearer abc.def.ghi"),
                         "abc.def.ghi")
        self.assertEqual(extraer_bearer("bearer  abc  "), "abc")
        self.assertIsNone(extraer_bearer(None))
        self.assertIsNone(extraer_bearer(""))
        self.assertIsNone(extraer_bearer("Basic xyz"))
        self.assertIsNone(extraer_bearer("Bearer"))


class TestTabla401(unittest.TestCase):
    def test_tabla_158_ids(self):
        tabla = cargar_tabla_401(TABLA_401)
        self.assertEqual(len(tabla), 158)

    def test_variantes_reparto(self):
        tabla = cargar_tabla_401(TABLA_401)
        from collections import Counter
        reparto = Counter(json.dumps(v, sort_keys=True) for v in tabla.values())
        self.assertEqual(reparto['{"error": "Not authenticated", "ok": false}'], 109)
        self.assertEqual(
            reparto['{"error": "NOT_AUTHENTICATED", "message": "NOT_AUTHENTICATED", "ok": false}'], 40)
        self.assertEqual(reparto['{"error": "UNAUTHORIZED", "ok": false}'], 8)
        self.assertEqual(reparto['{"error": "NOT_AUTHENTICATED", "ok": false}'], 1)

    def test_ejemplos_puntuales(self):
        tabla = cargar_tabla_401(TABLA_401)
        self.assertEqual(tabla["B02"],
                         {"ok": False, "error": "Not authenticated"})
        self.assertEqual(tabla["B259"],
                         {"ok": False, "error": "NOT_AUTHENTICATED"})
        # B91 (SSE) NO esta en la tabla: lo gestiona server.py (401 0 B).
        self.assertNotIn("B91", tabla)


class TestJwksObservado(unittest.TestCase):
    def test_carga_clave_observada(self):
        jwks = cargar_jwks(OBSERVED_JWKS)
        self.assertEqual(list(jwks.keys()), [OBSERVED_KID])
        n, e = jwks[OBSERVED_KID]
        self.assertEqual(e, 65537)
        self.assertEqual(n.bit_length(), 2048)

    def test_token_con_kid_observado_y_firma_falsa_rechazado(self):
        jwks = cargar_jwks(OBSERVED_JWKS)
        ahora = int(time.time())
        cab = {"alg": "RS256", "typ": "JWT", "kid": OBSERVED_KID}
        pl = {"iss": ISSUER_DEFAULT, "sub": "x", "iat": ahora,
              "exp": ahora + 300}
        p0 = _b64url(json.dumps(cab, separators=(",", ":")).encode())
        p1 = _b64url(json.dumps(pl, separators=(",", ":")).encode())
        firma_falsa = _b64url(b"\x01" * 256)
        ok, motivo = verificar_jwt(f"{p0}.{p1}.{firma_falsa}", jwks)
        self.assertFalse(ok)
        self.assertEqual(motivo, "bad_signature")


class TestStrictAuthCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        random.seed(20261206)
        cls.n, cls.e, cls.d = generar_rsa()
        cls.jwks = {"test-kid": (cls.n, cls.e)}
        cls.tabla = cargar_tabla_401(TABLA_401)
        cls.token_valido = hacer_token(cls.n, cls.e, cls.d)

    def test_sin_flag_no_actua(self):
        os.environ.pop("STRICT_AUTH", None)
        s = StrictAuth(self.jwks, self.tabla)
        self.assertFalse(s.enabled)
        self.assertIsNone(s.check("B02", None))
        self.assertIsNone(s.check("B02", "Bearer basura"))

    def test_con_flag_sin_token_401_observado(self):
        s = StrictAuth(self.jwks, self.tabla, enabled=True)
        r = s.check("B02", None)
        self.assertEqual(r, (401, {"ok": False,
                                   "error": "Not authenticated"}))

    def test_con_flag_token_invalido_401(self):
        s = StrictAuth(self.jwks, self.tabla, enabled=True)
        self.assertEqual(s.check("B02", "Bearer xxx.yyy.zzz"),
                         (401, {"ok": False, "error": "Not authenticated"}))

    def test_con_flag_token_valido_pasa(self):
        s = StrictAuth(self.jwks, self.tabla, enabled=True)
        self.assertIsNone(s.check("B02", f"Bearer {self.token_valido}"))

    def test_con_flag_variante_por_endpoint(self):
        s = StrictAuth(self.jwks, self.tabla, enabled=True)
        self.assertEqual(s.check("B259", None),
                         (401, {"ok": False, "error": "NOT_AUTHENTICATED"}))

    def test_endpoint_fuera_de_tabla_no_se_toca(self):
        s = StrictAuth(self.jwks, self.tabla, enabled=True)
        # B89 (access/status, publico) y B01 (/v1/me) no estan en la tabla.
        self.assertIsNone(s.check("B89", None))
        self.assertIsNone(s.check("B01", None))

    def test_flag_distinto_de_1_no_actua(self):
        os.environ["STRICT_AUTH"] = "true"
        try:
            s = StrictAuth(self.jwks, self.tabla)
            self.assertFalse(s.enabled)
        finally:
            os.environ.pop("STRICT_AUTH", None)


if __name__ == "__main__":
    unittest.main(verbosity=2)
