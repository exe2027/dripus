#!/usr/bin/env python3
"""
DRIPUS — Segunda pasada de validación del piloto Shadow Knight (GTX 980M):
  1. Mantiene las mallas TripoSR exactas (GTX 980M) pero proyecta la textura frontal
     de ALTA RESOLUCIÓN de cada referencia aprobada (01..03_base.jpg) sobre los UVs
     frontales/laterales, devolviendo rostro nítido, marca carmesí, gema rubí,
     costuras de cuero y filigrana dorada real.
  2. Ajusta la posición/rotación de sk_espada_oathbreaker para que salga desde la mano
     derecha (sin flotar fuera del antebrazo).
  3. Abre el encuadre de validacion_capas_equipables.png para que no se recorte ninguna ala.
"""

from pathlib import Path
import math

import bpy
import numpy as np
from mathutils import Euler, Vector

HERE = Path(__file__).resolve().parent
RAW_DIR = HERE / "out" / "triposr"
REFS_DIR = HERE / "refs"
FINAL_GLB_DIR = HERE / "out" / "glb_final"
TEX_DIR = HERE / "out" / "baked_textures"
RENDER_DIR = HERE / "out" / "renders"

for d in (FINAL_GLB_DIR, TEX_DIR, RENDER_DIR):
    d.mkdir(parents=True, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def configure_cycles_gpu(samples=48, res_x=1800, res_y=1100):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = (
        "AgX"
        if "AgX" in [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items]
        else "Filmic"
    )
    scene.view_settings.exposure = 0.05

    prefs = bpy.context.preferences.addons["cycles"].preferences
    for dev_type in ("CUDA", "OPTIX"):
        try:
            prefs.compute_device_type = dev_type
            prefs.get_devices()
            devs = [d for d in prefs.devices if d.type == dev_type]
            if devs:
                for d in prefs.devices:
                    d.use = (d.type == dev_type)
                scene.cycles.device = "GPU"
                print(f"[GPU] Cycles {dev_type}: {[d.name for d in devs]}", flush=True)
                return
        except Exception:
            continue
    scene.cycles.device = "CPU"


def load_raw_obj_exact(obj_path: Path, name: str, target_dim: float, fit_axis: str, decimate_tris: int):
    verts = []
    faces = []
    with obj_path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if line.startswith("v "):
                p = line.split()
                rx, ry, rz = float(p[1]), float(p[2]), float(p[3])
                verts.append((ry, -rx, rz))
            elif line.startswith("f "):
                idx = [int(x.split("/")[0]) - 1 for x in line.split()[1:]]
                if len(idx) >= 3:
                    faces.append(idx)

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj

    bbox = [Vector(c) for c in obj.bound_box]
    dx = max(v.x for v in bbox) - min(v.x for v in bbox)
    dz = max(v.z for v in bbox) - min(v.z for v in bbox)
    sc = target_dim / max((dx if fit_axis == "x" else dz), 1e-5)
    obj.scale = (sc, sc, sc)
    bpy.ops.object.transform_apply(scale=True)

    bbox = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    cx = 0.5 * (min(v.x for v in bbox) + max(v.x for v in bbox))
    cy = 0.5 * (min(v.y for v in bbox) + max(v.y for v in bbox))
    mz = min(v.z for v in bbox)
    obj.location = (-cx, -cy, -mz)
    bpy.ops.object.transform_apply(location=True)

    cur_tris = len(obj.data.polygons)
    if cur_tris > decimate_tris:
        mod = obj.modifiers.new("Decimate", "DECIMATE")
        mod.ratio = max(0.10, min(1.0, decimate_tris / cur_tris))
        bpy.ops.object.modifier_apply(modifier="Decimate")

    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


def dilate_rgb_over_mask(rgb: np.ndarray, valid_mask: np.ndarray, iters: int = 18) -> np.ndarray:
    """Rellena píxeles de fondo/halo gris propagando el color RGB de los píxeles
    válidos más cercanos (8 vecinos), eliminando halo gris en dedos y talones.
    """
    out = rgb.copy()
    valid = valid_mask.copy()
    h, w, _ = out.shape
    shifts = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
    for _ in range(iters):
        if valid.all():
            break
        acc = np.zeros_like(out)
        cnt = np.zeros((h, w), dtype=np.float32)
        for dy, dx in shifts:
            src_y0 = max(0, -dy); src_y1 = h - max(0, dy)
            src_x0 = max(0, -dx); src_x1 = w - max(0, dx)
            dst_y0 = max(0, dy);  dst_y1 = h - max(0, -dy)
            dst_x0 = max(0, dx);  dst_x1 = w - max(0, -dx)
            mv = valid[src_y0:src_y1, src_x0:src_x1]
            acc[dst_y0:dst_y1, dst_x0:dst_x1][mv] += out[src_y0:src_y1, src_x0:src_x1][mv]
            cnt[dst_y0:dst_y1, dst_x0:dst_x1][mv] += 1.0
        fill = (~valid) & (cnt > 0)
        if not fill.any():
            break
        out[fill] = acc[fill] / cnt[fill, None]
        valid[fill] = True
    return out


def erode_mask_1px(mask: np.ndarray) -> np.ndarray:
    m = mask.copy()
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        shifted = np.zeros_like(mask)
        src_y0 = max(0, -dy); src_y1 = mask.shape[0] - max(0, dy)
        src_x0 = max(0, -dx); src_x1 = mask.shape[1] - max(0, dx)
        dst_y0 = max(0, dy);  dst_y1 = mask.shape[0] - max(0, -dy)
        dst_x0 = max(0, dx);  dst_x1 = mask.shape[1] - max(0, -dx)
        shifted[dst_y0:dst_y1, dst_x0:dst_x1] = mask[src_y0:src_y1, src_x0:src_x1]
        m &= shifted
    return m


def _resample_nearest(arr: np.ndarray, out_h: int, out_w: int) -> np.ndarray:
    sh, sw = arr.shape[:2]
    ys = np.clip((np.linspace(0, sh - 1, out_h)).astype(np.int32), 0, sh - 1)
    xs = np.clip((np.linspace(0, sw - 1, out_w)).astype(np.int32), 0, sw - 1)
    return arr[ys[:, None], xs[None, :]]


def _paint_back_half(front_512: np.ndarray, mat_name: str, rng_seed: int = 42) -> np.ndarray:
    """Construye la mitad trasera (512x1024, coords Blender v=0 abajo, v=1 arriba)
    conservando contornos exactos de brazos/manos/piernas/botas de la silueta frontal,
    pero pintando:
      - Cabello negro/oscuro con mechas en toda la parte trasera de la cabeza y nuca.
      - Espalda dorsal limpia (placas oscuras, costura de columna, sin rubí ni hebilla frontal).
      - Cinturón trasero liso y corvas oscuras detrás de las rodillas.
    """
    rng = np.random.default_rng(rng_seed)
    H, W = front_512.shape[0], front_512.shape[1]  # 1024, 512
    back = front_512.copy()

    # Paleta coherente por evolución
    if "sovereign" in mat_name:
        base_dark = np.array([0.095, 0.090, 0.095], dtype=np.float32)
        plate_mid = np.array([0.165, 0.150, 0.145], dtype=np.float32)
        trim_col  = np.array([0.62, 0.49, 0.27], dtype=np.float32)
        hair_dark = np.array([0.055, 0.048, 0.052], dtype=np.float32)
        hair_hi   = np.array([0.145, 0.125, 0.132], dtype=np.float32)
        belt_col  = np.array([0.18, 0.13, 0.10], dtype=np.float32)
    elif "warden" in mat_name:
        base_dark = np.array([0.115, 0.105, 0.110], dtype=np.float32)
        plate_mid = np.array([0.21, 0.185, 0.175], dtype=np.float32)
        trim_col  = np.array([0.46, 0.14, 0.13], dtype=np.float32)
        hair_dark = np.array([0.065, 0.055, 0.058], dtype=np.float32)
        hair_hi   = np.array([0.165, 0.138, 0.142], dtype=np.float32)
        belt_col  = np.array([0.20, 0.13, 0.11], dtype=np.float32)
    else:
        base_dark = np.array([0.115, 0.100, 0.095], dtype=np.float32)
        plate_mid = np.array([0.225, 0.175, 0.145], dtype=np.float32)
        trim_col  = np.array([0.34, 0.26, 0.20], dtype=np.float32)
        hair_dark = np.array([0.065, 0.052, 0.048], dtype=np.float32)
        hair_hi   = np.array([0.165, 0.132, 0.118], dtype=np.float32)
        belt_col  = np.array([0.21, 0.14, 0.10], dtype=np.float32)

    vv = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]  # 0 abajo, 1 arriba
    uu = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]  # 0 izq, 1 der
    dx = np.abs(uu - 0.5)

    # Ruido fino vertical de tela/cabello/cuero
    grain_x = rng.normal(0.0, 1.0, (1, W)).astype(np.float32)
    grain_xy = rng.normal(0.0, 1.0, (H, W)).astype(np.float32)
    # Suavizar ligeramente en X y Y
    strand = 0.65 * grain_x + 0.35 * grain_xy
    strand = np.clip(0.5 + 0.25 * strand + 0.12 * np.sin(uu * 240.0 + vv * 8.0), 0.0, 1.0)

    # 1. Oscurecer ligeramente la base completa para aspecto trasero coherente (manteniendo manos claras)
    lum = 0.299 * back[:, :, 0] + 0.587 * back[:, :, 1] + 0.114 * back[:, :, 2]
    is_skin_hand = (vv < 0.56) & (vv > 0.34) & (dx > 0.28) & (back[:, :, 0] > back[:, :, 2] + 0.05) & (lum > 0.20)
    dark_factor = np.where(is_skin_hand, 0.94, 0.80)[:, :, None]
    back = np.clip(back * dark_factor, 0.0, 1.0)

    # 2. CABEZA Y NUCA (v > 0.815): cubrir TODO el cráneo trasero y nuca con cabello oscuro texturizado
    # (el cuello bajo en v in [0.785..0.82] recibe transición sombreada sin rubí ni cara)
    hair_grad = np.clip((vv - 0.815) / 0.14, 0.0, 1.0)
    hair_rgb = (
        hair_dark[None, None, :] * (1.0 - strand[:, :, None] * 0.72)
        + hair_hi[None, None, :] * (strand[:, :, None] * 0.72)
    )
    # Mechas más iluminadas en la coronilla
    crown = np.exp(-((vv - 0.94) / 0.06) ** 2) * np.exp(-((dx) / 0.14) ** 2)
    hair_rgb = np.clip(hair_rgb + crown[:, :, None] * 0.075, 0.0, 1.0)
    hair_mask = np.clip((vv - 0.810) / 0.028, 0.0, 1.0) * np.clip((0.28 - dx) / 0.05, 0.0, 1.0)
    # Cero piel / cero rubí: forzar 100% cabello desde v >= 0.832 en toda la anchura de la cabeza
    hair_mask = np.where((vv >= 0.830) & (dx <= 0.24), 1.0, hair_mask)
    back = back * (1.0 - hair_mask[:, :, None]) + hair_rgb * hair_mask[:, :, None]

    # Nuca / cuello oscuro (elimina barba/mentón/rubí si algo filtró en [0.785..0.828])
    nape_col = np.array([0.36, 0.25, 0.20], dtype=np.float32) * (0.70 + 0.20 * hair_grad[:, :, None])
    nape_mask = (
        np.clip((vv - 0.778) / 0.015, 0.0, 1.0)
        * np.clip((0.832 - vv) / 0.018, 0.0, 1.0)
        * np.clip((0.125 - dx) / 0.028, 0.0, 1.0)
    )
    back = back * (1.0 - nape_mask[:, :, None]) + nape_col * nape_mask[:, :, None]

    # 3. TORSO TRASERO (v in [0.47..0.785], dx < 0.255): placas dorsales oscuras limpias, costura espinal
    torso_h = np.clip((vv - 0.48) / 0.28, 0.0, 1.0)
    # Sombreado anatómico de omóplatos
    scapula = np.exp(-((vv - 0.695) / 0.065) ** 2) * np.exp(-((dx - 0.105) / 0.065) ** 2)
    spine_groove = np.exp(-(dx / 0.012) ** 2)
    quilt = 0.03 * np.sin((vv * 22.0 + dx * 22.0) * math.pi) * np.sin((vv * 22.0 - dx * 22.0) * math.pi)
    torso_rgb = (
        base_dark[None, None, :]
        + (plate_mid - base_dark)[None, None, :] * (0.45 * torso_h + 0.55 * scapula)[:, :, None]
        + quilt[:, :, None] * 0.45
    )
    torso_rgb *= (1.0 - 0.42 * spine_groove[:, :, None])
    # Costura/ribete dorsal sobrio por evolución (sin rubí ni hebilla frontal!)
    spine_trim = np.exp(-((dx - 0.015) / 0.005) ** 2) * ((vv > 0.51) & (vv < 0.77))
    shoulder_yoke = np.exp(-((vv - 0.745 + dx * 0.12) / 0.008) ** 2) * (dx < 0.24)
    waist_seam = np.exp(-((vv - 0.525) / 0.007) ** 2) * (dx < 0.22)
    trim_mask = np.clip(0.65 * spine_trim + 0.75 * shoulder_yoke + 0.60 * waist_seam, 0.0, 1.0)
    torso_rgb = torso_rgb * (1.0 - trim_mask[:, :, None]) + trim_col[None, None, :] * trim_mask[:, :, None]
    # Cuello de la armadura arriba (v in [0.768..0.790])
    collar_mask = np.clip((vv - 0.766) / 0.008, 0.0, 1.0) * np.clip((0.795 - vv) / 0.008, 0.0, 1.0) * np.clip((0.15 - dx) / 0.03, 0.0, 1.0)
    torso_rgb = torso_rgb * (1.0 - collar_mask[:, :, None]) + (plate_mid * 0.78)[None, None, :] * collar_mask[:, :, None]

    # Máscara suave sobre el torso delantero (deja intactas mangas laterales y brazos!)
    torso_w = np.where(vv > 0.66, 0.24, np.where(vv > 0.55, 0.20, 0.215))
    torso_mask = (
        np.clip((vv - 0.485) / 0.025, 0.0, 1.0)
        * np.clip((0.790 - vv) / 0.020, 0.0, 1.0)
        * np.clip((torso_w - dx) / 0.032, 0.0, 1.0)
    )
    back = back * (1.0 - torso_mask[:, :, None]) + np.clip(torso_rgb, 0.0, 1.0) * torso_mask[:, :, None]

    # 4. CINTURÓN TRASERO LISO (v in [0.468..0.510], sin hebilla frontal!)
    belt_shade = 0.85 + 0.25 * np.exp(-((vv - 0.489) / 0.012) ** 2)
    belt_rgb = belt_col[None, None, :] * belt_shade[:, :, None]
    belt_rivet = np.exp(-((vv - 0.489) / 0.004) ** 2) * (
        np.exp(-((dx - 0.06) / 0.005) ** 2) + np.exp(-((dx - 0.14) / 0.005) ** 2)
    )
    belt_rgb = belt_rgb * (1.0 - 0.7 * belt_rivet[:, :, None]) + trim_col[None, None, :] * (0.7 * belt_rivet[:, :, None])
    belt_mask = (
        np.clip((vv - 0.466) / 0.008, 0.0, 1.0)
        * np.clip((0.512 - vv) / 0.008, 0.0, 1.0)
        * np.clip((0.205 - dx) / 0.025, 0.0, 1.0)
    )
    back = back * (1.0 - belt_mask[:, :, None]) + np.clip(belt_rgb, 0.0, 1.0) * belt_mask[:, :, None]

    # 5. FALDÓN TRASERO DE LA TÚNICA (v in [0.39..0.468]): cuero/placa lisa con abertura central trasera
    skirt_rgb = base_dark[None, None, :] * 1.06 + (plate_mid - base_dark)[None, None, :] * 0.25 + quilt[:, :, None] * 0.30
    skirt_slit = np.exp(-(dx / 0.010) ** 2)
    skirt_hem = np.exp(-((vv - 0.402) / 0.006) ** 2)
    skirt_rgb *= (1.0 - 0.55 * skirt_slit[:, :, None])
    skirt_rgb = skirt_rgb * (1.0 - 0.65 * skirt_hem[:, :, None]) + trim_col[None, None, :] * (0.65 * skirt_hem[:, :, None])
    skirt_mask = (
        np.clip((vv - 0.392) / 0.016, 0.0, 1.0)
        * np.clip((0.468 - vv) / 0.012, 0.0, 1.0)
        * np.clip((0.23 - dx) / 0.030, 0.0, 1.0)
    )
    back = back * (1.0 - skirt_mask[:, :, None]) + np.clip(skirt_rgb, 0.0, 1.0) * skirt_mask[:, :, None]

    # 6. SUAVIZAR RODILLERAS EN LA PARTE TRASERA (corvas oscuras en v in [0.18..0.34])
    knee_mask = (
        np.clip((vv - 0.17) / 0.035, 0.0, 1.0)
        * np.clip((0.36 - vv) / 0.035, 0.0, 1.0)
        * np.clip((0.24 - dx) / 0.04, 0.0, 1.0)
    )
    leg_back_rgb = base_dark[None, None, :] * 0.92 + (plate_mid - base_dark)[None, None, :] * 0.15
    crease = 0.08 * np.exp(-((vv - 0.255) / 0.018) ** 2)
    leg_back_rgb = leg_back_rgb * (1.0 - crease[:, :, None])
    back = back * (1.0 - 0.72 * knee_mask[:, :, None]) + leg_back_rgb * (0.72 * knee_mask[:, :, None])

    return np.clip(back, 0.0, 1.0)


def apply_projected_ref_texture(obj, input_png: Path, mat_name: str, metallic=0.22, roughness=0.48):
    """Genera un atlas RGB 1024x1024 limpio sin halo gris (dilatación RGB):
      - Para evoluciones base: mitad izquierda (U=[0.01,0.49]) = frontal nítido recortado y dilatado;
        mitad derecha (U=[0.51,0.99]) = espalda coherente con cabello oscuro en nuca y sin pecho espejado.
      - Para capas equipables: imagen completa dilatada contra halo gris.
    Guarda además el atlas en out/triposr/<slug>_atlas.png para el exportador nativo BMD v10.
    """
    im = bpy.data.images.load(str(input_png))
    w_im, h_im = im.size[0], im.size[1]
    pix = np.empty(w_im * h_im * 4, dtype=np.float32)
    im.pixels.foreach_get(pix)
    # Blender pixels: fila 0 abajo (v=0), fila -1 arriba (v=1)
    rgba = pix.reshape((h_im, w_im, 4))
    rgb = rgba[:, :, :3].copy()

    # Detectar fondo gris neutro rembg (~0.498) y borde halo gris desaturado
    bg = rgb[0, 0]
    diff_bg = np.abs(rgb - bg).max(axis=-1)
    lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    sat = rgb.max(axis=-1) - rgb.min(axis=-1)
    # Foreground estricto: difiere claramente del gris de fondo o tiene color/contraste propio
    fg_raw = (diff_bg > 0.065) | ((sat > 0.06) & (diff_bg > 0.035))
    # Quitar 1 px del borde para arrancar la dilatación dentro de color puro (elimina halo en dedos y talones!)
    fg_clean = erode_mask_1px(fg_raw)
    ys, xs = np.where(fg_clean)
    if len(xs) > 100:
        px0, px1 = int(xs.min()), int(xs.max())
        py0, py1 = int(ys.min()), int(ys.max())
    else:
        px0, px1, py0, py1 = 0, w_im - 1, 0, h_im - 1

    # Eliminar píxeles grises atrapados dentro de huecos entre dedos/talones (pegados al valor exacto ~0.498)
    halo_inner = (sat < 0.045) & (lum > 0.36) & (lum < 0.64) & (diff_bg < 0.11)
    fg_valid = fg_clean & (~halo_inner)
    # Dilatar color puro hacia todo el contorno exterior e interior
    rgb_dil = dilate_rgb_over_mask(rgb, fg_valid, iters=20)
    # Recortar tight bbox
    crop = rgb_dil[py0:py1 + 1, px0:px1 + 1]

    is_base = "base" in mat_name
    atlas_w, atlas_h = 1024, 1024
    if is_base:
        front_half = _resample_nearest(crop, atlas_h, 512)
        seed = 101 if "shadow" in mat_name else (202 if "warden" in mat_name else 303)
        back_half = _paint_back_half(front_half, mat_name, rng_seed=seed)
        atlas_rgb = np.concatenate([front_half, back_half], axis=1)
    else:
        atlas_rgb = _resample_nearest(crop, atlas_h, atlas_w)

    atlas_rgba = np.ones((atlas_h, atlas_w, 4), dtype=np.float32)
    atlas_rgba[:, :, :3] = np.clip(atlas_rgb, 0.0, 1.0)

    slug = mat_name.replace("tex_", "").replace("_sharp", "")
    atlas_img = bpy.data.images.new(name=mat_name, width=atlas_w, height=atlas_h, alpha=False)
    atlas_img.pixels.foreach_set(atlas_rgba.ravel())
    crop_path = TEX_DIR / f"{mat_name}_atlas.png"
    atlas_img.filepath_raw = str(crop_path)
    atlas_img.file_format = "PNG"
    atlas_img.save()
    if is_base:
        raw_atlas_path = RAW_DIR / f"{slug}_atlas.png"
        atlas_img.filepath_raw = str(raw_atlas_path)
        atlas_img.save()
    atlas_img.pack()
    bpy.data.images.remove(im)

    import bmesh
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    xs_v = [v.co.x for v in bm.verts]
    zs_v = [v.co.z for v in bm.verts]
    mx0, mx1 = min(xs_v), max(xs_v)
    mz0, mz1 = min(zs_v), max(zs_v)
    sx = max(mx1 - mx0, 1e-5)
    sz = max(mz1 - mz0, 1e-5)

    uv_layer = bm.loops.layers.uv.verify()
    for face in bm.faces:
        is_back = is_base and (face.normal.y > 0.12)
        for loop in face.loops:
            co = loop.vert.co
            tx = max(0.0, min(1.0, (co.x - mx0) / sx))
            tz = max(0.0, min(1.0, (co.z - mz0) / sz))
            v = 0.008 + tz * 0.984
            if is_base:
                if is_back:
                    # En la mitad derecha guardamos misma silueta frontal, así que usamos tx directo
                    u = 0.508 + tx * 0.484
                else:
                    u = 0.008 + tx * 0.484
            else:
                u = 0.008 + tx * 0.984
            loop[uv_layer].uv = (u, v)
    bm.to_mesh(obj.data)
    bm.free()

    print(f"[ATLAS] {mat_name}: bbox=[{px0}:{px1},{py0}:{py1}] mx=[{mx0:.3f},{mx1:.3f}] mz=[{mz0:.3f},{mz1:.3f}] is_base={is_base}", flush=True)
    mat = bpy.data.materials.new(name=f"mat_{mat_name}")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out_node = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    tex_node = nt.nodes.new("ShaderNodeTexImage")
    tex_node.image = atlas_img
    nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out_node.inputs["Surface"])

    obj.data.materials.clear()
    obj.data.materials.append(mat)


def create_humanoid_armature(name: str, include_wings: bool = False):
    arm_data = bpy.data.armatures.new(name)
    arm_obj = bpy.data.objects.new(name, arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def add_b(bname, head, tail, parent=None):
        b = eb.new(bname)
        b.head = Vector(head)
        b.tail = Vector(tail)
        if parent:
            b.parent = eb[parent]

    add_b("hips", (0, 0, 0.94), (0, 0, 1.12))
    add_b("spine", (0, 0, 1.12), (0, 0, 1.32), "hips")
    add_b("chest", (0, 0, 1.32), (0, 0, 1.56), "spine")
    add_b("neck", (0, 0, 1.56), (0, 0, 1.66), "chest")
    add_b("head", (0, 0, 1.66), (0, 0, 1.90), "neck")

    for side, sx in (("L", 1.0), ("R", -1.0)):
        add_b(f"shoulder.{side}", (sx * 0.08, 0, 1.49), (sx * 0.24, 0, 1.49), "chest")
        add_b(f"upper_arm.{side}", (sx * 0.24, 0, 1.49), (sx * 0.40, 0, 1.21), f"shoulder.{side}")
        add_b(f"forearm.{side}", (sx * 0.40, 0, 1.21), (sx * 0.49, -0.02, 0.95), f"upper_arm.{side}")
        add_b(f"hand.{side}", (sx * 0.49, -0.02, 0.95), (sx * 0.52, -0.03, 0.84), f"forearm.{side}")
        add_b(f"thigh.{side}", (sx * 0.11, 0, 0.94), (sx * 0.14, 0, 0.50), "hips")
        add_b(f"shin.{side}", (sx * 0.14, 0, 0.50), (sx * 0.15, 0.02, 0.11), f"thigh.{side}")
        add_b(f"foot.{side}", (sx * 0.15, 0.02, 0.11), (sx * 0.15, -0.14, 0.02), f"shin.{side}")
        if include_wings:
            add_b(f"wing_root.{side}", (sx * 0.08, 0.16, 1.44), (sx * 0.55, 0.26, 1.72), "chest")
            add_b(f"wing_mid.{side}", (sx * 0.55, 0.26, 1.72), (sx * 1.15, 0.34, 1.85), f"wing_root.{side}")

    bpy.ops.object.mode_set(mode="OBJECT")
    return arm_obj


def skin_to_armature(obj, arm_obj, single_bone: str | None = None):
    bpy.ops.object.select_all(action="DESELECT")
    if single_bone:
        vg = obj.vertex_groups.new(name=single_bone)
        vg.add([v.index for v in obj.data.vertices], 1.0, "REPLACE")
        mod = obj.modifiers.new("Armature", "ARMATURE")
        mod.object = arm_obj
        obj.parent = arm_obj
    else:
        obj.select_set(True)
        arm_obj.select_set(True)
        bpy.context.view_layer.objects.active = arm_obj
        try:
            bpy.ops.object.parent_set(type="ARMATURE_AUTO")
        except Exception:
            bpy.ops.object.parent_set(type="ARMATURE_ENVELOPE")


def add_clips(arm_obj, include_wings: bool = False):
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")
    pb = arm_obj.pose.bones

    def key(bname, deg, frame):
        if bname not in pb:
            return
        b = pb[bname]
        b.rotation_mode = "XYZ"
        b.rotation_euler = Euler(tuple(math.radians(a) for a in deg), "XYZ")
        b.keyframe_insert(data_path="rotation_euler", frame=frame)

    def make_act(name, fn):
        act = bpy.data.actions.new(name=name)
        if not arm_obj.animation_data:
            arm_obj.animation_data_create()
        arm_obj.animation_data.action = act
        for b in pb:
            b.rotation_mode = "XYZ"
            b.rotation_euler = (0, 0, 0)
        fn()
        trk = arm_obj.animation_data.nla_tracks.new()
        trk.name = name
        st = trk.strips.new(name, 1, act)
        st.action_frame_start = 1
        st.action_frame_end = 24

    make_act("idle", lambda: [key("chest", (2.5 if f == 12 else 0, 0, 0), f) for f in (1, 12, 24)]
             + ([key("wing_root.L", (0, 0, 8 if f == 12 else 0), f) for f in (1, 12, 24)]
                + [key("wing_root.R", (0, 0, -8 if f == 12 else 0), f) for f in (1, 12, 24)] if include_wings else []))
    make_act("walk", lambda: [(key("thigh.L", (22 * s, 0, 0), f), key("thigh.R", (-22 * s, 0, 0), f),
                               key("upper_arm.L", (-14 * s, 0, 0), f), key("upper_arm.R", (14 * s, 0, 0), f))
                              for f, s in ((1, 1), (7, 0), (13, -1), (19, 0), (24, 1))])
    make_act("attack", lambda: [(key("upper_arm.R", (a, 0, -10), f), key("chest", (a * 0.1, 0, -a * 0.18), f))
                                for f, a in ((1, 0), (8, -56), (15, 45), (24, 0))])
    make_act("die", lambda: [key("hips", (a, 0, 0), f) for f, a in ((1, 0), (12, 42), (24, 84))])
    arm_obj.animation_data.action = bpy.data.actions["idle"]
    bpy.ops.object.mode_set(mode="OBJECT")


def export_glb(path: Path):
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        export_format="GLB",
        export_animations=True,
        export_skins=True,
        export_image_format="AUTO",
        use_selection=False,
    )
    print(f"[GLB] {path.name} ({path.stat().st_size // 1024} KB)", flush=True)


def setup_studio(target_z=0.98, cam_dist=5.0, cam_x=0.0, lens=42):
    scene = bpy.context.scene
    world = bpy.data.worlds.new("Studio")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.045, 0.042, 0.055, 1.0)
    bg.inputs[1].default_value = 0.72

    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=10.0, depth=0.06, location=(cam_x, 0, -0.03))
    floor = bpy.context.active_object
    fmat = bpy.data.materials.new("Floor")
    fmat.use_nodes = True
    fmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.055, 0.05, 0.065, 1.0)
    fmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.62
    floor.data.materials.append(fmat)

    def light(name, loc, rot, energy, color, size=2.8):
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.energy = energy
        ld.color = color
        ld.size = size
        lo = bpy.data.objects.new(name=name, object_data=ld)
        bpy.context.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = tuple(math.radians(a) for a in rot)

    light("KeyWarm", (cam_x + 3.0, -4.6, 2.8), (60, 0, 32), 420, (1.0, 0.94, 0.87), 3.0)
    light("FillCool", (cam_x - 3.6, -4.0, 2.2), (68, 0, -40), 210, (0.80, 0.88, 1.0), 3.2)
    light("RimBack", (cam_x, 4.4, 2.8), (62, 0, 180), 320, (0.85, 0.72, 0.75), 3.2)

    cd = bpy.data.cameras.new("Cam")
    cd.lens = lens
    co = bpy.data.objects.new("Cam", cd)
    bpy.context.collection.objects.link(co)
    co.location = (cam_x, -cam_dist, target_z + 0.10)
    co.rotation_euler = (Vector((cam_x, 0, target_z)) - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = co


def render_sheet(path: Path):
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    print(f"[RENDER] {path.name}", flush=True)


def main():
    bases = [
        ("shadow_knight_base", 1.88, "z", 18000, 0.12, 0.56),
        ("blade_warden_base", 1.90, "z", 18000, 0.22, 0.50),
        ("blade_sovereign_base", 1.92, "z", 20000, 0.30, 0.44),
    ]
    equips = [
        # Casco visible sobre la cabeza/frente sin hundirse en el pelo; espada desde mano derecha; alas amplias
        ("sk_casco_sovereign", 0.50, "z", 8000, 0.62, 0.32, "head", (0.0, -0.012, 1.695), (0, 0, 0), False),
        ("sk_espada_oathbreaker", 1.24, "z", 5000, 0.68, 0.28, "hand.R", (-0.50, -0.07, 0.72), (15, 22, 0), False),
        ("sk_escudo_bastion", 0.72, "z", 6500, 0.65, 0.30, "forearm.L", (0.49, -0.09, 0.76), (0, 0, -14), False),
        ("sk_alas_epicas", 2.45, "x", 12000, 0.34, 0.42, "chest", (0.0, 0.20, 1.02), (0, 0, 0), True),
    ]

    for slug, dim, axis, tris, met, rgh in bases:
        raw = RAW_DIR / f"{slug}_raw.obj"
        inp = RAW_DIR / f"{slug}_input.png"
        if not raw.exists() or not inp.exists():
            continue
        clear_scene()
        obj = load_raw_obj_exact(raw, slug, dim, axis, tris)
        apply_projected_ref_texture(obj, inp, f"tex_{slug}_sharp", metallic=met, roughness=rgh)
        arm = create_humanoid_armature(f"Rig_{slug}", include_wings=False)
        skin_to_armature(obj, arm)
        add_clips(arm, include_wings=False)
        export_glb(FINAL_GLB_DIR / f"{slug}.glb")

    for slug, dim, axis, tris, met, rgh, bone, offset, rot_deg, has_wings in equips:
        raw = RAW_DIR / f"{slug}_raw.obj"
        inp = RAW_DIR / f"{slug}_input.png"
        if not raw.exists() or not inp.exists():
            continue
        clear_scene()
        obj = load_raw_obj_exact(raw, slug, dim, axis, tris)
        apply_projected_ref_texture(obj, inp, f"tex_{slug}_sharp", metallic=met, roughness=rgh)
        obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        bpy.ops.object.transform_apply(rotation=True)
        obj.location = Vector(offset)
        bpy.ops.object.transform_apply(location=True)
        arm = create_humanoid_armature(f"Rig_{slug}", include_wings=has_wings)
        skin_to_armature(obj, arm, single_bone=bone)
        add_clips(arm, include_wings=has_wings)
        export_glb(FINAL_GLB_DIR / f"{slug}.glb")

    # Render 1: 3 evoluciones base limpias (frente nítido)
    clear_scene()
    configure_cycles_gpu(samples=48, res_x=1800, res_y=1100)
    for (slug, *_), xo in zip(bases, (-1.22, 0.0, 1.22)):
        fg = FINAL_GLB_DIR / f"{slug}.glb"
        if fg.exists():
            bpy.ops.import_scene.gltf(filepath=str(fg))
            for r in [o for o in bpy.context.selected_objects if o.parent is None]:
                r.location = (xo, 0, 0)
    setup_studio(target_z=0.98, cam_dist=4.85, cam_x=0.0, lens=42)
    render_sheet(RENDER_DIR / "validacion_3_evoluciones_base.png")

    # Render 2: Progresión de capas equipables (encuadre amplio con margen en ambos lados)
    clear_scene()
    configure_cycles_gpu(samples=48, res_x=2400, res_y=1100)
    col_xs = (-2.95, -1.35, 0.25, 2.35)
    for col, xo in enumerate(col_xs):
        def place(glb_path: Path):
            bpy.ops.import_scene.gltf(filepath=str(glb_path))
            for r in [o for o in bpy.context.selected_objects if o.parent is None]:
                r.location = (xo, 0, 0)
        place(FINAL_GLB_DIR / "blade_sovereign_base.glb")
        if col >= 1:
            place(FINAL_GLB_DIR / "sk_casco_sovereign.glb")
        if col >= 2:
            place(FINAL_GLB_DIR / "sk_espada_oathbreaker.glb")
            place(FINAL_GLB_DIR / "sk_escudo_bastion.glb")
        if col >= 3:
            place(FINAL_GLB_DIR / "sk_alas_epicas.glb")
    setup_studio(target_z=1.08, cam_dist=10.2, cam_x=-0.05, lens=42)
    render_sheet(RENDER_DIR / "validacion_capas_equipables.png")

    print("[DONE] Pasada sharp-projection GTX 980M completada.", flush=True)


if __name__ == "__main__":
    main()
