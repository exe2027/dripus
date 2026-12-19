"""Hoja de poses: reimporta el GLB exportado (validacion de parseo) y
renderiza 3 poses por clip. El arma que se ve es el item real
caballero_oscuro_arma_base.glb importado solo para el render, con la
misma accion aplicada a su armature; NO forma parte del GLB de clips."""
import bpy, os, math
from mathutils import Vector

BASE = os.path.expanduser('~/workspace/openmu-test')
OUT = os.path.join(BASE, 'poderes-shadow-knight/animaciones')
CLIPS = ['cast_crimson_slash', 'cast_falling_oath', 'cast_cyclone_guard',
         'cast_swell_of_the_drop', 'cast_blood_storm', 'cast_death_mark',
         'cast_rageful_blow', 'cast_sovereign_fall', 'cast_crescent_eclipse',
         'cast_ruby_judgment']

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, 'shadow_knight_casts.glb'))
body_arm = bpy.data.objects['dripus_skin']
print('REIMPORT actions', sorted(a.name for a in bpy.data.actions))
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(
    BASE, 'fase3-capas/overlay/Data/Item/caballero_oscuro_arma_base.glb'))
new = [o for o in bpy.data.objects if o not in before]
arma_arm = [o for o in new if o.type == 'ARMATURE'][0]
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name.startswith('Icosphere'):
        bpy.data.objects.remove(o)

sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = 4; sc.cycles.device = 'CPU'
sc.cycles.use_denoising = False
sc.render.resolution_x = 220; sc.render.resolution_y = 280
sc.render.fps = 24
world = bpy.data.worlds.new('w'); sc.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.78, 0.82, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = 0.9
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN'))
sc.collection.objects.link(sun); sun.rotation_euler = (math.radians(55), 0, math.radians(-35))
sun.data.energy = 3
bpy.ops.mesh.primitive_plane_add(size=500, location=(0, 0, 0))
ground = bpy.context.object
mat = bpy.data.materials.new('g'); mat.use_nodes = True
mat.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (0.45, 0.47, 0.5, 1)
ground.data.materials.append(mat)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam)
sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 300
cam.location = (300, -430, 210)
cam.rotation_euler = (Vector((0, 0, 85)) - cam.location).to_track_quat('-Z', 'Y').to_euler()

os.makedirs(os.path.join(OUT, 'renders'), exist_ok=True)
for name in CLIPS:
    act = bpy.data.actions[name + '_dripus_skin']
    body_arm.animation_data_create(); body_arm.animation_data.action = act
    arma_arm.animation_data_create(); arma_arm.animation_data.action = act
    f0, f1 = act.frame_range
    for i, frac in enumerate([0.22, 0.52, 0.82]):
        f = int(round(f0 + (f1 - f0) * frac))
        sc.frame_set(f)
        sc.render.filepath = os.path.join(OUT, 'renders', f'{name}_{i}.png')
        bpy.ops.render.render(write_still=True)
        print('RENDER', name, f)
print('HOJA OK')
