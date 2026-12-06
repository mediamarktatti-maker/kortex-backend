#!/usr/bin/env python3
"""Parche reproducible cliente Dexter -> clon local (v2 integracion).

Reemplaza SOLO la base del backend en la COPIA de cliente-local/app.
NO toca claves ni credenciales (ni la clave API fallback, ni la clave
publica Ed25519 del updater, ni el host fallback dexterbackend-production,
que solo se usa si la base quedara vacia y tras el parche no lo esta).
NO toca el updater R2 (app-update.yml no existe en el asar desempaquetado;
el feed R2 vive en el paquete instalado, fuera de esta copia).

Reglas de sustitucion (literal, sin regex sobre valores):
  - "https://dexter-backend-prod.up.railway.app/v1" -> "http://127.0.0.1:18080/v1"
  - "https://dexter-backend-prod.up.railway.app"     -> "http://127.0.0.1:18080"
    (segunda regla solo donde la primera no aplico; el orden importa)
Uso: python3 parche-cliente.py [--check]   (check = solo contar, sin escribir)
Salida: solo fichero, linea y nº de ocurrencias. Nunca vuelca contenido.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent / "app"
HOST_V1 = "https://dexter-backend-prod.up.railway.app/v1"
HOST = "https://dexter-backend-prod.up.railway.app"
LOCAL_V1 = "http://127.0.0.1:18080/v1"
LOCAL = "http://127.0.0.1:18080"

TARGETS = [
    "dist-electron/main.js",
    "dist/assets/AppShell-w-TrG6Rt.js",
    "dist/assets/index-DPvWmDWj.js",
]

def line_of(txt, pos):
    return txt.count("\n", 0, pos) + 1

def main():
    check = "--check" in sys.argv
    total = 0
    for rel in TARGETS:
        p = ROOT / rel
        txt = p.read_text(errors="replace")
        hits = []
        # contar sin doble conteo: primero la forma con /v1, luego la base
        # sola sobre el texto restante (HOST es subcadena de HOST_V1)
        tmp = txt
        for old, new in ((HOST_V1, LOCAL_V1), (HOST, LOCAL)):
            start = 0
            while True:
                i = tmp.find(old, start)
                if i < 0:
                    break
                hits.append((line_of(txt, i), old))
                start = i + len(old)
            tmp = tmp.replace(old, "\x00" * len(old))
        # aplicar en orden: primero la forma con /v1, luego la base sola
        new_txt = txt.replace(HOST_V1, LOCAL_V1).replace(HOST, LOCAL)
        n = len(hits)
        total += n
        print(f"{rel}: {n} ocurrencias "
              f"(lineas: {sorted({ln for ln, _ in hits})})")
        if n and not check:
            p.write_text(new_txt, errors="replace")
            print(f"  -> parcheado ({n} sustituciones)")
    # verificacion: no debe quedar el host real en los 3 ficheros
    # (solo tiene sentido tras escribir; en --check el texto es el original)
    rest = 0
    for rel in TARGETS:
        txt = (ROOT / rel).read_text(errors="replace")
        rest += txt.count("dexter-backend-prod.up.railway.app")
    print(f"TOTAL sustituciones: {total}; restos del host real en los 3 ficheros: {rest}")
    assert total == 6, f"se esperaban 6 ocurrencias, hay {total}"
    if not check:
        assert rest == 0, f"quedan {rest} restos del host real"
    print("OK: parche aplicado y verificado" if not check else "OK: check superado")

if __name__ == "__main__":
    main()
