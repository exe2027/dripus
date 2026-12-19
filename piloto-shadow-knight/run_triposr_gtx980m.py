#!/usr/bin/env python3
"""
DRIPUS — Reconstrucción 3D local en NVIDIA GeForce GTX 980M (CUDA 11.8) con TripoSR (MIT).
Usa shim de skimage.measure.marching_cubes (sin compilar torchmcubes) y genera mallas .obj/.glb
con colores de vértice reales a partir de las 3 referencias validadas de Shadow Knight y piezas equipables.
"""
import argparse
import sys
import types
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from skimage.measure import marching_cubes

# Shim ligero para torchmcubes usando skimage (100% local, cero compilación C++)
mc_mod = types.ModuleType("torchmcubes")

def _marching_cubes_shim(vol, thresh):
    v_np = vol.detach().cpu().numpy() if hasattr(vol, "detach") else np.asarray(vol)
    verts, faces, _, _ = marching_cubes(v_np, level=float(thresh))
    verts = verts[:, ::-1].copy()
    return torch.from_numpy(verts.astype(np.float32)), torch.from_numpy(faces.astype(np.int64))

mc_mod.marching_cubes = _marching_cubes_shim
sys.modules["torchmcubes"] = mc_mod

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "TripoSR"))

from tsr.system import TSR
from tsr.utils import remove_background, resize_foreground
import rembg

REFS_DIR = Path(__file__).resolve().parent / "refs"
OUT_DIR = Path(__file__).resolve().parent / "out" / "triposr"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def find_ref(stem: str) -> Path | None:
    for ext in (".jpg", ".png", ".jpeg", ".webp"):
        p = REFS_DIR / f"{stem}{ext}"
        if p.exists():
            return p
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--resolution", type=int, default=256)
    ap.add_argument("--chunk-size", type=int, default=4096)
    ap.add_argument("--only", nargs="*", help="Slugs específicos a procesar")
    args = ap.parse_args()

    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    print(f"[TripoSR] Device: {device} ({torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'})", flush=True)

    model = TSR.from_pretrained(
        "stabilityai/TripoSR",
        config_name="config.yaml",
        weight_name="model.ckpt",
    )
    model.renderer.set_chunk_size(args.chunk_size)
    model.to(device)

    rembg_session = rembg.new_session()
    targets = [
        ("01_shadow_knight_base", "shadow_knight_base"),
        ("02_blade_warden_base", "blade_warden_base"),
        ("03_blade_sovereign_base", "blade_sovereign_base"),
        ("ref_casco_sovereign", "sk_casco_sovereign"),
        ("ref_espada_oathbreaker", "sk_espada_oathbreaker"),
        ("ref_escudo_bastion", "sk_escudo_bastion"),
        ("ref_alas_epicas", "sk_alas_epicas"),
        ("ref_pecho_sovereign", "sk_pecho_sovereign"),
        ("ref_hombreras_sovereign", "sk_hombreras_sovereign"),
        ("ref_botas_sovereign", "sk_botas_sovereign"),
    ]
    if args.only:
        targets = [t for t in targets if t[1] in args.only]

    for ref_stem, slug in targets:
        src = find_ref(ref_stem)
        if src is None:
            print(f"[SKIP] Falta referencia {ref_stem}", flush=True)
            continue
        out_glb = OUT_DIR / f"{slug}_raw.glb"
        if out_glb.exists() and not args.only:
            print(f"[SKIP] Ya existe {out_glb.name}", flush=True)
            continue
        print(f"[TripoSR] Procesando {src.name} -> {slug} (res={args.resolution})...", flush=True)
        img = Image.open(src).convert("RGB")
        img = remove_background(img, rembg_session)
        img = resize_foreground(img, 0.85)
        arr = np.array(img).astype(np.float32) / 255.0
        rgb = arr[:, :, :3] * arr[:, :, 3:4] + (1.0 - arr[:, :, 3:4]) * 0.5
        clean_img = Image.fromarray((rgb * 255.0).astype(np.uint8))
        clean_img.save(OUT_DIR / f"{slug}_input.png")

        with torch.no_grad():
            scene_codes = model([clean_img], device=device)

        meshes = model.extract_mesh(scene_codes, has_vertex_color=True, resolution=args.resolution)
        mesh = meshes[0]
        obj_path = OUT_DIR / f"{slug}_raw.obj"
        mesh.export(str(obj_path))
        mesh.export(str(out_glb))
        print(f"[OK] {slug}: verts={len(mesh.vertices)} faces={len(mesh.faces)} -> {out_glb.name}", flush=True)
        torch.cuda.empty_cache()

    print("[DONE] TripoSR completado en GTX 980M.", flush=True)


if __name__ == "__main__":
    main()
