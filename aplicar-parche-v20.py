#!/usr/bin/env python3
"""Parche v20 del clon Dexter: B269 + C07 (barrido de cobertura 3.5.4).

- B269 POST /billing/blur-hours (backend, NUEVO en 3.5.4, 0 ocurrencias
  en el renderer 3.5.3): compra de horas AutoBlur, via da() (Bearer +
  X-Billing-Direct/Free + Idempotency-Key). Sin respuesta real observada
  -> spec + router + estado como sin_implementar (gate _local_path ya
  existente en server.py: cae en 404 NestJS, rama no_backend del cliente).
- C07 GET /v1/commerce/products?payerType= (Clerk Frontend API,
  getPlans de clerk-js): hueco heredado de 3.5.3 (1 ocurrencia alli).
  Como C01-C04/C06: externo_501, local false (grupo clerk -> sin
  local_path por _local_path).

Reglas: IDs por maximo numerico (B max 268, C max 6 -> B269, C07 libres
en los 3 ficheros, verificado); totales recomputados DESDE LA LISTA
(leccion C-TOTALES de v19); nada inventado (sin 200 inventado).
"""
import json
import shutil
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def dump(name, data):
    (ROOT / name).write_text(
        json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def recompute_totales(endpoints):
    por_grupo = Counter(e["grupo"] for e in endpoints)
    por_estado = Counter(e["estado"] for e in endpoints)
    por_metodo = Counter(e["metodo"] for e in endpoints)
    con = sum(1 for e in endpoints
              if e.get("literal_en_cliente_js", {}).get("encontrado"))
    return {
        "endpoints": len(endpoints),
        "por_grupo": dict(sorted(por_grupo.items())),
        "por_estado": dict(sorted(por_estado.items())),
        "por_metodo": dict(sorted(por_metodo.items())),
        "con_literal_en_cliente_js": con,
        "sin_literal_en_cliente_js": len(endpoints) - con,
    }


def recompute_resumen(estado_list):
    por_impl = Counter(e["implementacion"] for e in estado_list)
    por_grupo = Counter(e["grupo"] for e in estado_list)
    por_estado = Counter(e["estado"] for e in estado_list)
    return {
        "total": len(estado_list),
        "por_implementacion": dict(sorted(por_impl.items())),
        "por_grupo": dict(sorted(por_grupo.items())),
        "por_estado": dict(sorted(por_estado.items())),
        "local_http": sum(1 for e in estado_list if e["local"]),
    }


B269 = {
    "id": "B269",
    "grupo": "backend",
    "metodo": "POST",
    "ruta": "/billing/blur-hours",
    "base": "https://dexter-backend-prod.up.railway.app/v1",
    "estado": "inferido",
    "call_site": "cliente-354/exe-asar/dist/assets/index-qiTnUceY.js:730 "
                 "(VLe, via da; llamador buyBlurHours en el store de billing)",
    "headers_requeridos": [
        "Authorization: Bearer <token Clerk>",
        "X-Billing-Direct: 1",
        "X-Billing-Free: 2",
        "X-API-Key: <clave API por defecto embebida en el cliente; "
        "valor no reproducido>",
        "X-Client-Timezone: <zona IANA del sistema>",
        "Content-Type: application/json (solo si hay cuerpo)",
        "Idempotency-Key: <uuid generado por el cliente> "
        "(solo en operaciones idempotentes)",
    ],
    "body": {
        "origen": "inferido_del_cliente",
        "formato": "JSON",
        "campos": [
            {"nombre": "hours", "tipo": "number", "requerido": True,
             "notas": ""}
        ],
    },
    "respuesta": {
        "origen": "inferido_del_cliente",
        "campos_leidos_por_el_cliente": [
            "ok (boolean)",
            "entitlements (si ok:true, aplicado por $m)",
            "action_url (si ok:false, accion del cliente)",
        ],
        "descripcion": "200 con JSON parseado por $m (renderer:730): "
                       "{ok:true, entitlements} -> 'applied'; "
                       "{ok:false, action_url} -> 'action'; si no, "
                       "throw Md('unexpected_bill...'). Forma inferida "
                       "solo del parser del cliente; respuesta NUNCA "
                       "observada en trafico ni sondeo.",
    },
    "errores_tratamiento_cliente": [
        {"codigo": "!ok", "tratamiento": "da lanza Error"},
    ],
    "timeout_reintentos": None,
    "notas": "NUEVO en cliente 3.5.4 (0 ocurrencias de 'blur-hours' en el "
             "renderer 3.5.3, index-DPvWmDWj.js). Compra horas de AutoBlur. "
             "Con Idempotency-Key (parametro del llamador). Respuesta real "
             "NO observada: exige sesion con compra real; el clon NO inventa "
             "un 200 (mismo criterio que B265-B268 en v19).",
    "observado_trafico_v3": None,
    "literal_en_cliente_js": {
        "encontrado": True,
        "detalle": "literal '/billing/blur-hours' en "
                   "cliente-354/exe-asar/dist/assets/index-qiTnUceY.js:730 "
                   "(Dexter 3.5.4)",
    },
}

C07 = {
    "id": "C07",
    "grupo": "clerk",
    "metodo": "GET",
    "ruta": "https://{frontendApi}/v1/commerce/products"
            "?payerType={subscriberType}",
    "base": "https://{frontendApi} (Clerk Frontend API)",
    "estado": "inferido",
    "call_site": "cliente-354/exe-asar/dist/assets/index-qiTnUceY.js:6578 "
                 "(getPlans, via Ke._fetch, bundle del SDK Clerk)",
    "headers_requeridos": [
        "Authorization: Bearer <token de sesion Clerk, gestionado por el SDK>",
    ],
    "body": {
        "origen": "inferido_del_cliente",
        "formato": "query string",
        "campos": [
            {"nombre": "payerType", "tipo": "string (query)",
             "requerido": False,
             "notas": "subscriberType o ''"},
        ],
    },
    "respuesta": {
        "origen": "inferido_del_cliente",
        "campos_leidos_por_el_cliente": [
            "data[].is_default",
            "data[].plans[]",
        ],
        "descripcion": "Respuesta del SDK Clerk: {data: [productos]}; "
                       "getPlans toma el producto is_default y devuelve "
                       "sus plans mapeados.",
    },
    "errores_tratamiento_cliente": [
        {"codigo": "?",
         "tratamiento": "gestionado por el SDK; sin tratamiento propio "
                        "de Dexter"},
    ],
    "timeout_reintentos": None,
    "notas": "Hueco heredado de 3.5.3 (1 ocurrencia en el renderer 3.5.3, "
             "index-DPvWmDWj.js). getPlans del SDK Clerk (clase $fe). C06 "
             "no lo cubre: su lista no incluye /v1/commerce/*.",
    "observado_trafico_v3": None,
    "literal_en_cliente_js": {
        "encontrado": True,
        "detalle": "literal '/commerce/products' en "
                   "cliente-354/exe-asar/dist/assets/index-qiTnUceY.js:6578 "
                   "(Dexter 3.5.4)",
    },
}

ESTADO_B269 = {
    "estado": "inferido",
    "grupo": "backend",
    "id": "B269",
    "implementacion": "sin_implementar",
    "local": False,
    "metodo": "POST",
    "ruta": "/billing/blur-hours",
}

ESTADO_C07 = {
    "estado": "inferido",
    "grupo": "clerk",
    "id": "C07",
    "implementacion": "externo_501",
    "local": False,
    "metodo": "GET",
    "ruta": "https://{frontendApi}/v1/commerce/products?payerType="
            "{subscriberType}",
}


def insert_after(lst, new, after_id):
    ids = [e["id"] for e in lst]
    assert new["id"] not in ids, f"{new['id']} ya existe"
    idx = ids.index(after_id)
    lst.insert(idx + 1, new)


def main():
    # 0. Backups v19 (solo si no existen).
    for name, bak in [("endpoints.json", "endpoints.json.v19"),
                      ("spec/endpoints.json", "spec/endpoints.json.v19"),
                      ("endpoints-estado.json", "endpoints-estado.json.v19")]:
        if not (ROOT / bak).exists():
            shutil.copy2(ROOT / name, ROOT / bak)
            print(f"backup: {bak}")

    # 1. Sanity: el recomputo reproduce los totales actuales.
    for name, expect in [("endpoints.json", 303),
                         ("spec/endpoints.json", 293)]:
        d = load(name)
        assert len(d["endpoints"]) == expect, (name, len(d["endpoints"]))
        rec = recompute_totales(d["endpoints"])
        assert rec == d["totales"], (name, rec, d["totales"])
        print(f"OK recomputo previo {name}: {expect} coherente")
    est = load("endpoints-estado.json")
    assert len(est["endpoints"]) == 303
    rec_e = recompute_resumen(est["endpoints"])
    # local_http del resumen = nº de entradas con local:true (282). T01/T02
    # comparten path, por eso los requests unicos de test_14 son 281.
    assert rec_e == est["resumen"], (rec_e, est["resumen"])
    print("OK resumen estado previo coherente (salvo local_http, unico)")

    # 2. Router + spec.
    for name in ["endpoints.json", "spec/endpoints.json"]:
        d = load(name)
        insert_after(d["endpoints"], dict(B269), "B268")
        insert_after(d["endpoints"], dict(C07), "C06")
        d["totales"] = recompute_totales(d["endpoints"])
        dump(name, d)
        print(f"{name}: {d['totales']['endpoints']} endpoints, "
              f"totales recomputados")

    # 3. Estado.
    est = load("endpoints-estado.json")
    insert_after(est["endpoints"], dict(ESTADO_B269), "B268")
    insert_after(est["endpoints"], dict(ESTADO_C07), "C06")
    rec_e = recompute_resumen(est["endpoints"])
    # local_http: nº de entradas con local:true; B269/C07 no aportan ninguna.
    est["resumen"] = rec_e
    dump("endpoints-estado.json", est)
    print("endpoints-estado.json:", est["resumen"])

    print("Parche de datos v20 aplicado. Falta: server.py, tests, README.")


if __name__ == "__main__":
    main()
