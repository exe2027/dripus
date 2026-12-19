#!/usr/bin/env python3
"""
DRIPUS — Prepara los 5 slots anatómicos (Helm, Armor, Pant, Glove, Boot) por evolución
desde los .glb finales validados en Blender 5.3.1, con decimate limpio que preserva UVs
para exportarlos a BMD v10 nativo de MuMain (< 750 verts / < 1300 tris por slot).
"""

import json
import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

HERE = Path(__file__).resolve().parent
GLB_DIR = HERE / "out" / "glb_final"
OUT_DIR = HERE.parent / "tools" / "bmd_debug"
OUT_DIR.mkdir(parents=True, exist_ok=True)

SLOTS = ("Helm", "Armor", "Pant", "Glove", "Boot")
TARGET_HEIGHT = 186.0  # Unidades MU (Action 1 player.bmd pies=0, coronilla~188)


def classify_triangle_slot(cx: float, cy: float, cz: float) -> str:
    ax = abs(cx)
    # 1. Cabeza y cuello alto -> Helm
    if cz >= 152.0 and ax < 18.0:
        return "Helm"
    # 2. Botas / pantorrilla baja -> Boot
    if cz < 55.0:
        return "Boot"
    # 3. Antebrazos y manos (fuera del torso / caderas) -> Glove
    if (ax > 31.0 and 68.0 <= cz <= 132.0) or (ax > 25.0 and 68.0 <= cz < 110.0):
        return "Glove"
    # 4. Pelvis, faldón corto, muslos, rodillas -> Pant
    if 55.0 <= cz < 103.5:
        return "Pant"
    # 5. Resto (torso, hombreras, brazos superiores, cuello bajo) -> Armor
    return "Armor"


def export_slot_obj(src_obj, face_indices, slot_name: str, max_tris: int = 1150, max_verts: int = 720):
    # Duplicar mesh y conservar solo las caras asignadas al slot
    dup_mesh = src_obj.data.copy()
    dup_obj = bpy.data.objects.new(f"slot_{slot_name}", dup_mesh)
    bpy.context.collection.objects.link(dup_obj)

    bm = bmesh.new()
    bm.from_mesh(dup_mesh)
    bm.faces.ensure_lookup_table()
    keep = set(face_indices)
    del_faces = [f for f in bm.faces if f.index not in keep]
    bmesh.ops.delete(bm, geom=del_faces, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(dup_mesh)
    bm.free()

    # Decimar preservando UVs para quedar seguros bajo MAX_VERTICES de MuMain
    for attempt in range(4):
        n_tris = len(dup_mesh.polygons)
        n_verts = len(dup_mesh.vertices)
        if n_tris <= max_tris and n_verts <= max_verts:
            break
        ratio_t = max_tris / max(n_tris, 1)
        ratio_v = max_verts / max(n_verts, 1)
        ratio = max(0.08, min(0.95, min(ratio_t, ratio_v) * 0.88))
        bpy.context.view_layer.objects.active = dup_obj
        mod = dup_obj.modifiers.new("Decimate", "DECIMATE")
        mod.ratio = ratio
        bpy.ops.object.modifier_apply(modifier="Decimate")

    # Triangulación estricta y extracción plana (verts, normals, uvs, tris)
    bm = bmesh.new()
    bm.from_mesh(dup_mesh)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    uv_layer = bm.loops.layers.uv.active

    verts = [[round(v.co.x, 4), round(v.co.y, 4), round(v.co.z, 4)] for v in bm.verts]
    normals = [[round(v.normal.x, 5), round(v.normal.y, 5), round(v.normal.z, 5)] for v in bm.verts]
    uvs = []
    uv_map = {}
    tris = []
    for f in bm.faces:
        if len(f.loops) != 3:
            continue
        vi = []
        ti = []
        for lp in f.loops:
            vi.append(lp.vert.index)
            if uv_layer is not None:
                u, v = lp[uv_layer].uv.x, lp[uv_layer].uv.y
            else:
                u, v = 0.5, 0.5
            key = (round(u, 4), round(v, 4))
            if key not in uv_map:
                uv_map[key] = len(uvs)
                uvs.append([key[0], key[1]])
            ti.append(uv_map[key])
        tris.append([vi[0], vi[1], vi[2], ti[0], ti[1], ti[2]])

    bm.free()
    bpy.data.objects.remove(dup_obj, do_unlink=True)
    bpy.data.meshes.remove(dup_mesh, do_unlink=True)
    return dict(verts=verts, normals=normals, uvs=uvs, tris=tris)


def process_evolution(slug: str):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    glb_path = GLB_DIR / f"{slug}.glb"
    bpy.ops.import_scene.gltf(filepath=str(glb_path))

    # Seleccionar la malla del personaje
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    assert meshes, f"Sin mesh en {glb_path}"
    obj = meshes[0]

    # Obtener geometría en espacio mundial (sin modificador armature para mantener A-pose exacta)
    for mod in list(obj.modifiers):
        if mod.type == "ARMATURE":
            obj.modifiers.remove(mod)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    obj.parent = None
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # Verificar orientación (+Z arriba, -Y frente): al importar glTF Blender ya pasa Y-up -> Z-up!
    xs = [v.co.x for v in obj.data.vertices]
    ys = [v.co.y for v in obj.data.vertices]
    zs = [v.co.z for v in obj.data.vertices]
    h = max(zs) - min(zs)
    sc = TARGET_HEIGHT / max(h, 1e-5)
    cx = 0.5 * (min(xs) + max(xs))
    cy = 0.5 * (min(ys) + max(ys))
    mz = min(zs)
    for v in obj.data.vertices:
        v.co.x = (v.co.x - cx) * sc
        v.co.y = (v.co.y - cy) * sc
        v.co.z = (v.co.z - mz) * sc
    obj.data.update()

    # Verificar bounding box escalado a unidades MU
    xs = [v.co.x for v in obj.data.vertices]
    ys = [v.co.y for v in obj.data.vertices]
    zs = [v.co.z for v in obj.data.vertices]
    print(f"[{slug}] MU bbox: X:[{min(xs):.1f},{max(xs):.1f}] Y:[{min(ys):.1f},{max(ys):.1f}] Z:[{min(zs):.1f},{max(zs):.1f}] polys={len(obj.data.polygons)}", flush=True)

    # Clasificar cada cara en exactamente 1 de los 5 slots
    slot_faces = {s: [] for s in SLOTS}
    for poly in obj.data.polygons:
        c = poly.center
        slot_faces[classify_triangle_slot(c.x, c.y, c.z)].append(poly.index)

    # Límites de triángulos por slot (total ~4000 tris -> 8x más detalle que MU DK)
    caps = {
        "Helm":  (780, 620),
        "Armor": (1250, 760),
        "Pant":  (950, 680),
        "Glove": (780, 620),
        "Boot":  (780, 620),
    }

    payload = {"slug": slug, "slots": {}}
    for s in SLOTS:
        max_t, max_v = caps[s]
        sd = export_slot_obj(obj, slot_faces[s], s, max_tris=max_t, max_verts=max_v)
        payload["slots"][s] = sd
        print(f"  {s:5s}: verts={len(sd['verts']):4d} uvs={len(sd['uvs']):4d} tris={len(sd['tris']):4d}", flush=True)

    out_json = OUT_DIR / f"{slug}_slots.json"
    out_json.write_text(json.dumps(payload), encoding="utf-8")
    print(f"[SAVED] {out_json} ({out_json.stat().st_size // 1024} KB)", flush=True)


def main():
    for slug in ("shadow_knight_base", "blade_warden_base", "blade_sovereign_base"):
        process_evolution(slug)


if __name__ == "__main__":
    main()
