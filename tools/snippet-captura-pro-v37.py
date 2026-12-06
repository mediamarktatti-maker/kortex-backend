# --- PARTE A (nivel de modulo; insertar tras _TEMPLATES = json.loads(...)) ---

# ---- cuerpos reales de la captura Pro autenticada (v37) --------------
# Captura mitmproxy cerrada 2026-12-06 22:14 CET (1.196 flujos, ~36 min,
# trial Pro): los cuerpos autenticados reales pasan de `inferido` a
# `observado`. Ver captura-pro-implementacion-v37.md. Los UUID de
# cuenta/sesion/workflow son PLACEHOLDERS fijos (no los reales de
# javier); los secretos/tokens/tickets NUNCA se copian. Los campos
# temporales se sustituyen en cada respuesta (tokens {{...}}).
CAPTURA_PRO_PATH = ROOT / "datos" / "captura-pro-bodies.json"
CAPTURA_PRO = _load_json(CAPTURA_PRO_PATH)
assert len(CAPTURA_PRO) == 37, \
    f"captura-pro-bodies.json debe tener 37, tiene {len(CAPTURA_PRO)}"
# Endpoints con puerta por Authorization (dualidad observada §2):
# sin Authorization -> 200 sin autenticar (B01: 24 B; resto: 40 B);
# con Authorization -> cuerpo real. En STRICT_AUTH el JWT se verifica.
CAPTURA_PRO_GATED = {
    "B01", "B07", "B08", "B37", "B142", "B152", "B217", "B221",
}
# Endpoints servidos por _captura_pro (en ESPECIAL). B196 se sirve en
# _billing y B01/B07/B08/B37/B142/B152/B217/B221 en las ramas de
# arriba; B90/B91/B109/N06 tienen su propia rama en _especial.
CAPTURA_PRO_ESPECIAL = {
    "B135", "B139", "B214", "B47", "B48", "B85", "B82", "B76", "B75",
    "B175", "B174", "B190", "B125", "B49", "B226", "B74", "B122",
    "B126", "B253", "B254", "B172", "B33", "B34", "B162", "B164",
    "B169", "B231", "B20", "B246",
}
CP_UUID_USER = "2b26c000-8efc-4601-859e-430a8e582649"
CP_UUID_SESSION = "284269f0-2caa-4556-b551-39b730675601"
CP_UUID_CHAT_USER = "10f06da1-79c1-42dc-a0e9-fd1406d99cbe"
CP_UUID_WORKFLOW = "51054761-dab2-4a94-86f9-147224730a60"
PREVIEWS_DIR = ROOT / "datos" / "captura-pro" / "previews"


def _cp_ahora_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S.", time.gmtime()) + \
        f"{int(time.time() * 1000) % 1000:03d}Z"


def _cp_token(v: str) -> str:
    now = time.time()
    ahora_z = _cp_ahora_iso()
    ahora_tz = ahora_z[:-1] + "+00:00"
    fin_z = time.strftime("%Y-%m-%dT%H:%M:%S.000Z",
                          time.gmtime(now + 3 * 86400))
    fin_tz = fin_z[:-1] + "+00:00"
    lunes = time.strftime("%Y-%m-%dT00:00:00.000Z", time.gmtime(
        now + ((7 - time.gmtime(now).tm_wday) % 7 or 7) * 86400))
    repl = {
        "{{UUID_USER}}": CP_UUID_USER,
        "{{UUID_SESSION}}": CP_UUID_SESSION,
        "{{UUID_CHAT_USER}}": CP_UUID_CHAT_USER,
        "{{UUID_WORKFLOW}}": CP_UUID_WORKFLOW,
        "{{NOW_ISO}}": ahora_z,
        "{{TRIAL_START_Z}}": ahora_z,
        "{{TRIAL_START_TZ}}": ahora_tz,
        "{{TRIAL_END_Z}}": fin_z,
        "{{TRIAL_END_TZ}}": fin_tz,
        "{{NEXT_MONDAY}}": lunes,
        "{{TODAY}}": time.strftime("%Y-%m-%d", time.gmtime(now)),
        "{{TODAY_MINUS_6}}": time.strftime(
            "%Y-%m-%d", time.gmtime(now - 6 * 86400)),
    }
    for k, r in repl.items():
        v = v.replace(k, r)
    return v


def _cp_render(obj):
    if isinstance(obj, str):
        return _cp_token(obj)
    if isinstance(obj, list):
        return [_cp_render(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _cp_render(v) for k, v in obj.items()}
    return obj


def _cp_body(eid: str):
    # Copia profunda via JSON (sin importar copy): los cuerpos son
    # solo JSON y los tokens se sustituyen en la copia, nunca en
    # CAPTURA_PRO.
    return _cp_render(json.loads(json.dumps(CAPTURA_PRO[eid])))


# --- PARTE B (metodo de Handler; insertar antes de def _generico) ---

    def _captura_pro(self, eid: str, params: dict, query: dict):
        # v37: cuerpos reales de la captura Pro autenticada
        # (captura-pro-implementacion-v37.md). Los estaticos se sirven
        # tal cual (tokens dinamicos sustituidos); B47/B48/B162/B164/
        # B246 tienen logica propia. Las rutas con validacion Zod
        # (B74/B75/B174/B175/B164) ya pasaron VALIDACION antes de
        # llegar aqui.
        if eid == "B47":  # GET /v1/chat-assist (OBSERVADO)
            body = _cp_body("B47")
            for ft in body["features"]:
                ov = recurso_get("chat_assist_feature", ft["feature"])
                if ov:
                    ft["config"] = ov.get("config", ft["config"])
                    ft["revision"] = ov.get("revision", ft["revision"])
                    ft["updated_at"] = ov.get("updated_at", ft["updated_at"])
                    ft["status"] = ov.get("status", ft["status"])
            self._send_json(200, body)
            return
        if eid == "B48":  # PATCH /v1/chat-assist/{id} (OBSERVADO)
            rid = params.get("p0", "")
            payload, _ = self._read_json()
            body = _cp_body("B47")
            feat = next((f for f in body["features"]
                         if f["feature"] == rid), None)
            if feat is None:
                self._send_json(404, {"ok": False,
                                      "error": "recurso_no_encontrado",
                                      "kind": "chat_assist_feature",
                                      "id": rid})
                return
            ov = recurso_get("chat_assist_feature", rid) or {}
            if ov:
                feat["config"] = ov.get("config", feat["config"])
                feat["revision"] = ov.get("revision", feat["revision"])
                feat["updated_at"] = ov.get("updated_at",
                                            feat["updated_at"])
                feat["status"] = ov.get("status", feat["status"])
            if isinstance(payload, dict):
                patch = payload.get("patch")
                if isinstance(patch, dict) and patch:
                    cfg = dict(feat["config"])
                    cfg.update(patch)
                    feat["config"] = cfg
                    feat["revision"] = feat["revision"] + 1
                    feat["updated_at"] = _cp_ahora_iso()
                    # Twitch siempre desconectado en lo observado
                    # (B07): enabled=true -> "unavailable", no "on".
                    feat["status"] = ("unavailable" if cfg.get("enabled")
                                      else "off")
                    recurso_put("chat_assist_feature", rid, {
                        "feature": rid, "config": cfg,
                        "revision": feat["revision"],
                        "updated_at": feat["updated_at"],
                        "status": feat["status"]})
            self._send_json(200, feat)
            return
        if eid == "B162":  # GET /v1/workflows (OBSERVADO)
            self._send_json(200, _cp_body("B162"))
            return
        if eid == "B164":  # GET /v1/workflows/{id} (OBSERVADO)
            rid = params.get("p0", "")
            if rid == CP_UUID_WORKFLOW:
                self._send_json(200, _cp_body("B164"))
            else:
                self._send_json(404, {"ok": False,
                                      "error": "recurso_no_encontrado",
                                      "kind": "workflows",
                                      "id": rid})
            return
        if eid == "B246":  # GET /v1/designer/templates/{id}/preview
            # OBSERVADO: el fichero ES el cuerpo real (JSON compacto
            # con srcdoc + width/height), byte-identico al .mitm.
            rid = params.get("p0", "")
            ruta = PREVIEWS_DIR / (rid + ".html")
            if ruta.is_file():
                self._send_bytes(200, ruta.read_bytes(),
                                 "application/json; charset=utf-8")
            else:
                self._send_json(404, {"ok": False,
                                      "error": "recurso_no_encontrado",
                                      "kind": "designer_preview",
                                      "id": rid})
            return
        self._send_json(200, _cp_body(eid))

