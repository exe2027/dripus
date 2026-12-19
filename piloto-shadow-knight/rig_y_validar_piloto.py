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


def apply_projected_ref_texture(obj, input_png: Path, mat_name: str, metallic=0.22, roughness=0.48):
    """Proyecta ortográficamente la imagen frontal limpia (*_input.png de rembg/TripoSR,
    donde el foreground ocupa 85% centrado) sobre UVs XZ del personaje/ítem, obteniendo
    rostro nítido, marcas faciales, costuras y filigrana real.
    """
    # Usar bpy.data.images + numpy (sin depender de PIL dentro de Blender)
    im = bpy.data.images.load(str(input_png))
    w_im, h_im = im.size[0], im.size[1]
    pix = np.empty(w_im * h_im * 4, dtype=np.float32)
    im.pixels.foreach_get(pix)
    # En Blender pixels[0] es la fila inferior (v=0) y pixels[-1] la fila superior (v=1)!
    rgba = pix.reshape((h_im, w_im, 4))
    rgb = rgba[:, :, :3]
    # Fondo es gris neutro ~0.5
    diff = np.abs(rgb - 0.5).max(axis=-1)
    ys, xs = np.where(diff > 0.04)
    if len(xs) > 100:
        px0, px1 = int(xs.min()), int(xs.max())
        py0, py1 = int(ys.min()), int(ys.max())
    else:
        px0, px1, py0, py1 = 0, w_im - 1, 0, h_im - 1

    u_min = px0 / max(w_im - 1, 1)
    u_max = px1 / max(w_im - 1, 1)
    # Como ya estamos en coords Blender (v=0 abajo, v=1 arriba), py0 es v_min y py1 es v_max!
    v_min = py0 / max(h_im - 1, 1)
    v_max = py1 / max(h_im - 1, 1)

    crop_path = TEX_DIR / f"{mat_name}_proj.png"
    im.scale(1024, 1024)
    im.filepath_raw = str(crop_path)
    im.file_format = "PNG"
    im.save()
    im.name = mat_name
    im.pack()
    img = im

    import bmesh
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.faces.ensure_lookup_table()
    # Recalcular normales hacia afuera (el OBJ raw de TripoSR puede traer winding invertido)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # Calcular bounds REALES desde bm.verts (obj.bound_box puede estar desactualizado tras transform_apply/decimate)
    xs_v = [v.co.x for v in bm.verts]
    zs_v = [v.co.z for v in bm.verts]
    mx0, mx1 = min(xs_v), max(xs_v)
    mz0, mz1 = min(zs_v), max(zs_v)
    sx = max(mx1 - mx0, 1e-5)
    sz = max(mz1 - mz0, 1e-5)
    is_base = "base" in mat_name

    uv_layer = bm.loops.layers.uv.verify()
    for face in bm.faces:
        # Con normales hacia afuera, la cara mira a -Y y la nuca mira a +Y
        f_center_z = face.calc_center_median().z
        is_back_head = is_base and (face.normal.y > 0.35) and (f_center_z > (mz0 + 0.86 * sz))
        for loop in face.loops:
            if is_back_head:
                loop[uv_layer].uv = (0.50, max(0.0, min(1.0, v_max - 0.055)))
            else:
                co = loop.vert.co
                tx = (co.x - mx0) / sx
                tz = (co.z - mz0) / sz
                u = u_min + tx * (u_max - u_min)
                v = v_min + tz * (v_max - v_min)
                loop[uv_layer].uv = (max(0.0, min(1.0, u)), max(0.0, min(1.0, v)))
    bm.to_mesh(obj.data)
    bm.free()

    print(f"[UV-REAL] {mat_name}: mx=[{mx0:.3f},{mx1:.3f}] mz=[{mz0:.3f},{mz1:.3f}] -> u=[{u_min:.3f},{u_max:.3f}] v=[{v_min:.3f},{v_max:.3f}]", flush=True)
    mat = bpy.data.materials.new(name=f"mat_{mat_name}")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out_node = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    tex_node = nt.nodes.new("ShaderNodeTexImage")
    tex_node.image = img
    nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out_node.inputs["Surface"])

    obj.data.materials.clear()
    obj.data.materials.append(mat)
    print(f"[PROJ] {mat_name}: u=[{u_min:.3f},{u_max:.3f}] v=[{v_min:.3f},{v_max:.3f}] OK", flush=True)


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
        # Casco visible sobre la cabeza/frente; espada saliendo desde mano derecha; alas amplias sin recortar
        ("sk_casco_sovereign", 0.44, "z", 8000, 0.62, 0.32, "head", (0.0, -0.025, 1.66), (0, 0, 0), False),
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
