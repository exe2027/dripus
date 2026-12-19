#!/usr/bin/env python3
"""
DRIPUS — Close-ups obligatorios de validación del piloto Shadow Knight (Cycles CUDA GTX 980M):
  1. closeup_pies_botas.png — Primer plano de piernas, pantalón y botas de las 3 evoluciones base.
  2. closeup_manos.png — Primer plano de manos vacías y antebrazos (sin arma ni escudo pegados).
  3. closeup_espalda.png — Vista trasera completa de las 3 evoluciones base (sin alas ni mascota).
  4. vista_seleccion_sin_armas_ni_alas.png — Escena estilo selección oscura con las 3 bases limpias.
"""

import math
from pathlib import Path
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
GLB_DIR = HERE / "out" / "glb_final"
RENDER_DIR = HERE / "out" / "renders"
RENDER_DIR.mkdir(parents=True, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def setup_gpu_cycles(res_x=1800, res_y=1050, samples=48):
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
    for dev in ("CUDA", "OPTIX"):
        try:
            prefs.compute_device_type = dev
            prefs.get_devices()
            devs = [d for d in prefs.devices if d.type == dev]
            if devs:
                for d in prefs.devices:
                    d.use = (d.type == dev)
                scene.cycles.device = "GPU"
                print(f"[GPU] Cycles {dev}: {[d.name for d in devs]}", flush=True)
                return
        except Exception:
            continue
    scene.cycles.device = "CPU"


def load_three_bases(rotate_back=False, spacing=1.22):
    bases = ["shadow_knight_base.glb", "blade_warden_base.glb", "blade_sovereign_base.glb"]
    for fname, xo in zip(bases, (-spacing, 0.0, spacing)):
        p = GLB_DIR / fname
        bpy.ops.import_scene.gltf(filepath=str(p))
        for r in [o for o in bpy.context.selected_objects if o.parent is None]:
            r.location = (xo, 0.0, 0.0)
            if rotate_back:
                r.rotation_mode = "XYZ"
                r.rotation_euler = (0.0, 0.0, math.pi)


def setup_studio(cam_loc, target_loc, lens=50, bg_rgb=(0.04, 0.036, 0.048), key_energy=420):
    scene = bpy.context.scene
    world = bpy.data.worlds.new("Studio")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*bg_rgb, 1.0)
    bg.inputs[1].default_value = 0.72

    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=10.0, depth=0.06, location=(0, 0, -0.03))
    floor = bpy.context.active_object
    fmat = bpy.data.materials.new("Floor")
    fmat.use_nodes = True
    fmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.045, 0.06, 1.0)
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

    light("Key", (2.8, -4.4, 2.8), (60, 0, 32), key_energy, (1.0, 0.93, 0.85), 2.8)
    light("Fill", (-3.4, -3.6, 1.8), (72, 0, -42), key_energy * 0.55, (0.78, 0.86, 1.0), 3.0)
    light("Rim", (0.0, 4.4, 2.6), (62, 0, 180), key_energy * 0.75, (0.85, 0.68, 0.70), 3.0)

    cd = bpy.data.cameras.new("Cam")
    cd.lens = lens
    co = bpy.data.objects.new("Cam", cd)
    bpy.context.collection.objects.link(co)
    co.location = Vector(cam_loc)
    co.rotation_euler = (Vector(target_loc) - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = co


def render_to(name):
    out = RENDER_DIR / name
    bpy.context.scene.render.filepath = str(out)
    bpy.ops.render.render(write_still=True)
    print(f"[RENDER] {out.name}", flush=True)


def main():
    # 1. Close-up pies / botas / pantalón (3 bases completas)
    clear_scene()
    setup_gpu_cycles(1800, 950, samples=48)
    load_three_bases(rotate_back=False, spacing=1.12)
    setup_studio(cam_loc=(0.0, -4.15, 0.56), target_loc=(0.0, 0.0, 0.44), lens=44)
    render_to("closeup_pies_botas.png")

    # 2. Close-up manos vacías / antebrazos (Blade Sovereign centrado + laterales)
    clear_scene()
    setup_gpu_cycles(1800, 950, samples=48)
    load_three_bases(rotate_back=False, spacing=1.22)
    setup_studio(cam_loc=(0.0, -2.05, 0.96), target_loc=(0.0, 0.0, 0.88), lens=58)
    render_to("closeup_manos.png")

    # 3. Espalda completa de las 3 bases (sin alas ni mascota, verificar nuca)
    clear_scene()
    setup_gpu_cycles(1800, 1100, samples=48)
    load_three_bases(rotate_back=True, spacing=1.22)
    setup_studio(cam_loc=(0.0, -4.75, 1.05), target_loc=(0.0, 0.0, 0.96), lens=44)
    render_to("closeup_espalda.png")

    # 4. Vista tipo pantalla de selección oscura (3 evoluciones limpias, sin armas ni alas)
    clear_scene()
    setup_gpu_cycles(1920, 1080, samples=56)
    load_three_bases(rotate_back=False, spacing=1.18)
    setup_studio(
        cam_loc=(0.0, -4.65, 1.25),
        target_loc=(0.0, 0.0, 0.96),
        lens=42,
        bg_rgb=(0.015, 0.012, 0.022),
        key_energy=360,
    )
    render_to("vista_seleccion_sin_armas_ni_alas.png")

    print("[DONE] 4 close-ups GTX 980M generados.", flush=True)


if __name__ == "__main__":
    main()
