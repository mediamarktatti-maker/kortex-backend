#!/usr/bin/env python3
"""Descarga python:3.12-slim via registry API con curl (proxy del sandbox)
y monta un tar formato `docker save` para `docker load`.

Uso: python3 fetch_image.py
Salida: ~/workspace/dexter-clon/docker/image-blobs/python-3.12-slim.tar
"""
import hashlib
import json
import os
import subprocess
import sys
import tarfile
import tempfile

BASE = os.path.dirname(os.path.abspath(__file__))
REPO = "library/python"
TAG = "3.12-slim"
AMD64_DIGEST = "sha256:4a68d3169325c47e1bafbb86425220f03fbdff6f079a419e8d39407183288217"


def curl(url, out=None, headers=None, accept=None):
    cmd = ["curl", "-s", "--fail", "-L"]
    if accept:
        cmd += ["-H", f"Accept: {accept}"]
    for k, v in (headers or {}).items():
        cmd += ["-H", f"{k}: {v}"]
    if out:
        cmd += ["-o", out]
    cmd.append(url)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"curl {url} -> {r.returncode}: {r.stderr.strip()[:300]}")
    return r.stdout if out is None else None


def main():
    token = json.loads(curl(
        "https://auth.docker.io/token?service=registry.docker.io"
        f"&scope=repository:{REPO}:pull"))["token"]
    h = {"Authorization": f"Bearer {token}"}
    manifest_raw = curl(
        f"https://registry-1.docker.io/v2/{REPO}/manifests/{AMD64_DIGEST}",
        headers=h,
        accept="application/vnd.docker.distribution.manifest.v2+json,"
               "application/vnd.oci.image.manifest.v1+json")
    manifest = json.loads(manifest_raw)
    print("manifest mediaType:", manifest.get("mediaType"))
    print("layers:", len(manifest["layers"]))
    cfg_digest = manifest["config"]["digest"]
    blob_dir = os.path.join(BASE, "blobs")
    os.makedirs(blob_dir, exist_ok=True)

    def fetch_blob(digest):
        hexd = digest.split(":", 1)[1]
        path = os.path.join(blob_dir, hexd)
        if os.path.exists(path):
            print("ya existe", digest)
            return path
        url = f"https://registry-1.docker.io/v2/{REPO}/blobs/{digest}"
        print("descargando", digest, manifest.get("layers") and "")
        curl(url, out=path, headers=h)
        # verificar sha256
        h256 = hashlib.sha256(open(path, "rb").read()).hexdigest()
        assert h256 == hexd, f"sha256 mismatch {digest}: {h256}"
        print("  OK", os.path.getsize(path), "B")
        return path

    cfg_path = fetch_blob(cfg_digest)
    layer_paths = [fetch_blob(l["digest"]) for l in manifest["layers"]]

    # montar tar docker-save
    tar_path = os.path.join(BASE, "python-3.12-slim.tar")
    config_name = cfg_digest.split(":", 1)[1] + ".json"
    layers_tar = []
    with tempfile.TemporaryDirectory() as td:
        with tarfile.open(tar_path, "w") as tf:
            tf.add(cfg_path, arcname=config_name)
            for lp in layer_paths:
                hexd = os.path.basename(lp)
                arc = f"{hexd}/layer.tar"
                tf.add(lp, arcname=arc)
                layers_tar.append(arc)
        manifest_json = [{
            "Config": config_name,
            "RepoTags": [f"python:{TAG}"],
            "Layers": layers_tar,
        }]
        with tarfile.open(tar_path, "a") as tf:
            mp = os.path.join(td, "manifest.json")
            with open(mp, "w") as f:
                json.dump(manifest_json, f)
            tf.add(mp, arcname="manifest.json")
    print("tar listo:", tar_path, os.path.getsize(tar_path), "B")


if __name__ == "__main__":
    main()
