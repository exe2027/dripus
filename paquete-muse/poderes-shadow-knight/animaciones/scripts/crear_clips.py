"""Dripus piloto Shadow Knight, frente B: clips de casteo por familia.
Importa el cuerpo DK del overlay fase3 (rig dripus_* + andamiaje Bip01),
autora 10 clips sobre los huesos dripus_* y exporta GLB con los 4 clips
base + 10 nuevos. Sin alas/arma en la malla: el arma es item pesado a
dripus_forearm.L y el escudo a dripus_forearm.R; el clip mueve la mano.
Convenciones medidas en Blender (frente = -Y, arma en +X):
  brazo ax0<0 sube al frente, ax0>0 va atras; uaL ax2<0 / uaR ax2>0 abren
  lateral; torso ax0>0 inclina al frente; torso ax1>0 gira lado L atras;
  muslo ax0<0 pierna al frente; canilla ax0>0 dobla rodilla;
  root location = (lateral, arriba, frente).
"""
import bpy, os, math
from mathutils import Vector

BASE = os.path.expanduser('~/workspace/openmu-test')
OUT = os.path.join(BASE, 'poderes-shadow-knight/animaciones')
SRC = os.path.join(BASE, 'fase3-capas/overlay/Data/Player/caballero_oscuro_cuerpo.glb')

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
arm = bpy.data.objects['dripus_skin']
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name == 'Icosphere':
        bpy.data.objects.remove(o)
# renombrar acciones base importadas (idle_dripus_skin -> idle)
for a in list(bpy.data.actions):
    if a.name.endswith('_dripus_skin'):
        a.name = a.name[:-len('_dripus_skin')]
    a.use_fake_user = True

BONES = ['dripus_root', 'dripus_hips', 'dripus_torso', 'dripus_head',
         'dripus_upperarm.L', 'dripus_forearm.L', 'dripus_wing.L',
         'dripus_upperarm.R', 'dripus_forearm.R', 'dripus_wing.R',
         'dripus_thigh.L', 'dripus_shin.L', 'dripus_thigh.R', 'dripus_shin.R']
S = {'root': 'dripus_root', 'hips': 'dripus_hips', 'torso': 'dripus_torso',
     'head': 'dripus_head', 'uaL': 'dripus_upperarm.L', 'faL': 'dripus_forearm.L',
     'uaR': 'dripus_upperarm.R', 'faR': 'dripus_forearm.R',
     'thL': 'dripus_thigh.L', 'shL': 'dripus_shin.L',
     'thR': 'dripus_thigh.R', 'shR': 'dripus_shin.R'}

# pose neutra de guardia (inicio/fin de cada clip)
N = {'torso': (0.06, 0, 0), 'uaL': (-0.15, 0, -0.10), 'faL': (-0.25, 0, 0),
     'uaR': (-0.15, 0, 0.10), 'faR': (-0.25, 0, 0),
     'thL': (-0.12, 0, 0), 'shL': (0.15, 0, 0), 'thR': (0.12, 0, 0), 'shR': (0.10, 0, 0)}

def P(**kw):
    d = dict(N); d.update(kw); return d

# cada clip: lista de (frame, pose, root_loc(lateral,arriba,frente))
CLIPS = {
 'cast_crimson_slash': [  # tajo horizontal
   (1, P(), (0, -2, 0)),
   (7, P(torso=(0.02, 0.55, 0), uaL=(-0.45, 0, -0.95), faL=(-0.45, 0, 0.35),
         uaR=(-0.2, 0, 0.45), thL=(-0.25, 0, 0), shL=(0.3, 0, 0)), (0, -4, 0)),
   (13, P(torso=(0.28, -0.62, 0), uaL=(-1.45, 0, 0.95), faL=(-0.15, 0, 0),
          uaR=(0.35, 0, 0.25), faR=(-0.4, 0, 0), thL=(-0.38, 0, 0), shL=(0.35, 0, 0),
          thR=(0.3, 0, 0)), (0, -5, 9)),
   (19, P(torso=(0.18, -0.4, 0), uaL=(-1.0, 0, 0.7), faL=(-0.3, 0, 0)), (0, -4, 7)),
   (25, P(), (0, -2, 2))],
 'cast_falling_oath': [  # salto y caida vertical
   (1, P(), (0, -2, 0)),
   (6, P(torso=(0.35, 0, 0), uaL=(0.5, 0, -0.3), uaR=(0.5, 0, 0.3),
         thL=(-0.55, 0, 0), shL=(0.7, 0, 0), thR=(-0.45, 0, 0), shR=(0.65, 0, 0)), (0, -14, 0)),
   (13, P(torso=(-0.16, 0, 0), head=(-0.2, 0, 0), uaL=(-2.95, 0, -0.2), faL=(-0.3, 0, 0),
          uaR=(-2.8, 0, 0.35), faR=(-0.5, 0, 0), thL=(0.25, 0, 0), shL=(0.55, 0, 0),
          thR=(0.4, 0, 0), shR=(0.7, 0, 0)), (0, 58, 8)),
   (19, P(torso=(0.58, 0, 0), head=(0.25, 0, 0), uaL=(-0.55, 0, 0.15), faL=(-0.1, 0, 0),
          uaR=(0.3, 0, 0.5), thL=(-0.6, 0, 0), shL=(0.75, 0, 0),
          thR=(0.25, 0, 0), shR=(0.5, 0, 0)), (0, -12, 16)),
   (25, P(torso=(0.4, 0, 0), uaL=(-0.4, 0, 0), thL=(-0.45, 0, 0), shL=(0.55, 0, 0)), (0, -9, 14)),
   (31, P(), (0, -2, 6))],
 'cast_cyclone_guard': [  # giro de area, brazos abiertos, 1 vuelta
   (1, P(), (0, -2, 0)),
   (7, P(torso=(0.12, 0, 0), uaL=(-0.1, 0, -1.4), faL=(-0.1, 0, 0),
         uaR=(-0.1, 0, 1.4), faR=(-0.1, 0, 0), thL=(-0.3, 0, 0), shL=(0.4, 0, 0),
         thR=(-0.25, 0, 0), shR=(0.35, 0, 0), root=(0, 1.57, 0)), (0, -6, 0)),
   (13, P(torso=(0.12, 0, 0), uaL=(-0.1, 0, -1.4), faL=(-0.1, 0, 0),
          uaR=(-0.1, 0, 1.4), faR=(-0.1, 0, 0), thL=(-0.3, 0, 0), shL=(0.4, 0, 0),
          thR=(-0.25, 0, 0), shR=(0.35, 0, 0), root=(0, 3.14, 0)), (0, -6, 0)),
   (19, P(torso=(0.12, 0, 0), uaL=(-0.1, 0, -1.4), faL=(-0.1, 0, 0),
          uaR=(-0.1, 0, 1.4), faR=(-0.1, 0, 0), thL=(-0.3, 0, 0), shL=(0.4, 0, 0),
          thR=(-0.25, 0, 0), shR=(0.35, 0, 0), root=(0, 4.71, 0)), (0, -6, 0)),
   (25, P(torso=(0.12, 0, 0), uaL=(-0.1, 0, -1.4), faL=(-0.1, 0, 0),
          uaR=(-0.1, 0, 1.4), faR=(-0.1, 0, 0), thL=(-0.3, 0, 0), shL=(0.4, 0, 0),
          thR=(-0.25, 0, 0), shR=(0.35, 0, 0), root=(0, 6.28, 0)), (0, -6, 0)),
   (31, P(uaL=(-0.4, 0, -0.7), uaR=(-0.4, 0, 0.7), root=(0, 6.28, 0)), (0, -4, 0)),
   (37, P(root=(0, 6.28, 0)), (0, -2, 0))],
 'cast_swell_of_the_drop': [  # buff: alza ambos brazos, pecho abierto
   (1, P(), (0, -2, 0)),
   (9, P(torso=(0.3, 0, 0), head=(0.3, 0, 0), uaL=(-0.7, 0, 0.55), faL=(-1.1, 0, 0),
         uaR=(-0.7, 0, -0.55), faR=(-1.1, 0, 0), thL=(-0.3, 0, 0), shL=(0.4, 0, 0),
         thR=(-0.25, 0, 0), shR=(0.35, 0, 0)), (0, -9, 0)),
   (19, P(torso=(-0.14, 0, 0), head=(-0.38, 0, 0), uaL=(-2.75, 0, -0.95), faL=(-0.25, 0, 0),
          uaR=(-2.75, 0, 0.95), faR=(-0.25, 0, 0), thL=(-0.08, 0, 0), shL=(0.1, 0, 0),
          thR=(0.08, 0, 0), shR=(0.08, 0, 0)), (0, 5, 0)),
   (27, P(torso=(-0.16, 0, 0), head=(-0.42, 0, 0), uaL=(-2.8, 0, -1.05), faL=(-0.2, 0, 0),
          uaR=(-2.8, 0, 1.05), faR=(-0.2, 0, 0)), (0, 7, 0)),
   (37, P(), (0, -2, 0))],
 'cast_blood_storm': [  # tormenta: 2 vueltas, brazo del arma extendido al frente
   (1, P(), (0, -2, 0)),
   (6, P(torso=(0.3, 0.5, 0), uaL=(-1.55, 0, -0.1), faL=(-0.05, 0, 0),
         uaR=(0.6, 0, 0.4), thL=(-0.4, 0, 0), shL=(0.5, 0, 0),
         thR=(-0.3, 0, 0), shR=(0.45, 0, 0), root=(0, 0, 0)), (0, -9, 0)),
   (12, P(torso=(0.3, 0.5, 0), uaL=(-1.55, 0, -0.1), faL=(-0.05, 0, 0),
          uaR=(0.6, 0, 0.4), thL=(-0.4, 0, 0), shL=(0.5, 0, 0),
          thR=(-0.3, 0, 0), shR=(0.45, 0, 0), root=(0, 3.14, 0)), (0, -9, 0)),
   (18, P(torso=(0.3, 0.5, 0), uaL=(-1.55, 0, -0.1), faL=(-0.05, 0, 0),
          uaR=(0.6, 0, 0.4), thL=(-0.4, 0, 0), shL=(0.5, 0, 0),
          thR=(-0.3, 0, 0), shR=(0.45, 0, 0), root=(0, 6.28, 0)), (0, -9, 0)),
   (24, P(torso=(0.3, 0.5, 0), uaL=(-1.55, 0, -0.1), faL=(-0.05, 0, 0),
          uaR=(0.6, 0, 0.4), thL=(-0.4, 0, 0), shL=(0.5, 0, 0),
          thR=(-0.3, 0, 0), shR=(0.45, 0, 0), root=(0, 9.42, 0)), (0, -9, 0)),
   (30, P(torso=(0.25, 0.3, 0), uaL=(-1.2, 0, 0.3), uaR=(0.3, 0, 0.3),
          root=(0, 12.57, 0)), (0, -7, 0)),
   (37, P(root=(0, 12.57, 0)), (0, -2, 0))],
 'cast_death_mark': [  # estocada con embestida
   (1, P(), (0, -2, 0)),
   (7, P(torso=(0.1, 0.52, 0), uaL=(0.75, 0, -0.35), faL=(-1.25, 0, 0),
         uaR=(-0.9, 0, -0.3), faR=(-0.5, 0, 0), thL=(-0.3, 0, 0), shL=(0.4, 0, 0),
         thR=(0.3, 0, 0)), (0, -6, -4)),
   (13, P(torso=(0.32, -0.38, 0), head=(0.1, 0, 0), uaL=(-1.57, 0, 0.18), faL=(-0.03, 0, 0),
          uaR=(0.65, 0, 0.45), faR=(-0.3, 0, 0), thL=(-0.72, 0, 0), shL=(0.55, 0, 0),
          thR=(0.58, 0, 0), shR=(0.15, 0, 0)), (0, -8, 19)),
   (18, P(torso=(0.28, -0.3, 0), uaL=(-1.5, 0, 0.15), faL=(-0.1, 0, 0),
          thL=(-0.65, 0, 0), shL=(0.5, 0, 0), thR=(0.5, 0, 0)), (0, -7, 18)),
   (25, P(), (0, -2, 8))],
 'cast_rageful_blow': [  # golpe pesado a dos manos contra el suelo
   (1, P(), (0, -2, 0)),
   (8, P(torso=(-0.22, 0, 0), head=(-0.25, 0, 0), uaL=(-3.0, 0, -0.18), faL=(-0.35, 0, 0),
         uaR=(-2.85, 0, 0.3), faR=(-0.55, 0, 0), thL=(-0.15, 0, 0), shL=(0.2, 0, 0),
         thR=(0.1, 0, 0), shR=(0.15, 0, 0)), (0, 7, 0)),
   (14, P(torso=(0.78, 0, 0), head=(0.35, 0, 0), uaL=(-0.3, 0, 0.12), faL=(-0.08, 0, 0),
          uaR=(-0.45, 0, -0.15), faR=(-0.15, 0, 0), thL=(-0.62, 0, 0), shL=(0.8, 0, 0),
          thR=(-0.5, 0, 0), shR=(0.7, 0, 0)), (0, -13, 11)),
   (18, P(torso=(0.72, 0, 0), uaL=(-0.35, 0, 0.12), uaR=(-0.5, 0, -0.15),
          thL=(-0.58, 0, 0), shL=(0.75, 0, 0), thR=(-0.46, 0, 0), shR=(0.65, 0, 0)), (0, -12, 11)),
   (25, P(torso=(0.35, 0, 0), uaL=(-0.5, 0, 0), uaR=(-0.5, 0, 0)), (0, -7, 8)),
   (31, P(), (0, -2, 4))],
 'cast_sovereign_fall': [  # sentencia: alza, cae y queda de rodilla
   (1, P(), (0, -2, 0)),
   (9, P(torso=(-0.18, 0.25, 0), head=(-0.3, 0, 0), uaL=(-3.1, 0, -0.12), faL=(-0.15, 0, 0),
         uaR=(-0.3, 0, 1.25), faR=(-0.2, 0, 0), thL=(0.2, 0, 0), shL=(0.5, 0, 0),
         thR=(0.35, 0, 0), shR=(0.65, 0, 0)), (0, 24, 4)),
   (16, P(torso=(-0.1, 0.15, 0), uaL=(-3.05, 0, -0.1), faL=(-0.2, 0, 0),
          uaR=(-0.4, 0, 1.1), thL=(0.3, 0, 0), shL=(0.6, 0, 0),
          thR=(0.45, 0, 0), shR=(0.75, 0, 0)), (0, 30, 8)),
   (22, P(torso=(0.66, -0.2, 0), head=(0.3, 0, 0), uaL=(-0.22, 0, 0.18), faL=(-0.05, 0, 0),
          uaR=(0.45, 0, 0.6), thL=(-0.92, 0, 0), shL=(1.12, 0, 0),
          thR=(0.42, 0, 0), shR=(0.95, 0, 0)), (0, -16, 17)),
   (29, P(torso=(0.58, -0.15, 0), head=(0.38, 0, 0), uaL=(-0.3, 0, 0.15),
          uaR=(0.4, 0, 0.55), thL=(-0.88, 0, 0), shL=(1.08, 0, 0),
          thR=(0.4, 0, 0), shR=(0.92, 0, 0)), (0, -15, 17)),
   (37, P(), (0, -2, 8))],
 'cast_crescent_eclipse': [  # arco horizontal amplio tipo luna creciente
   (1, P(), (0, -2, 0)),
   (8, P(torso=(0.05, 0.72, 0), uaL=(0.25, 0, -1.55), faL=(-0.15, 0, 0),
         uaR=(-0.6, 0, -0.5), faR=(-0.7, 0, 0), thL=(-0.3, 0, 0), shL=(0.4, 0, 0),
         thR=(0.25, 0, 0)), (0, -5, 0)),
   (15, P(torso=(0.2, -0.75, 0), uaL=(-0.85, 0, 1.35), faL=(-0.1, 0, 0),
          uaR=(0.5, 0, 0.6), faR=(-0.4, 0, 0), thL=(-0.45, 0, 0), shL=(0.5, 0, 0),
          thR=(0.35, 0, 0), root=(0, -0.55, 0)), (0, 2, 10)),
   (21, P(torso=(0.28, -0.55, 0), uaL=(-0.55, 0, 1.05), faL=(-0.35, 0, 0),
          root=(0, -0.55, 0)), (0, -3, 9)),
   (31, P(root=(0, -0.55, 0)), (0, -2, 5))],
 'cast_ruby_judgment': [  # ultimate: carga, se eleva, gira cayendo, sentencia a dos manos
   (1, P(), (0, -2, 0)),
   (9, P(torso=(0.42, 0, 0), head=(0.4, 0, 0), uaL=(-0.85, 0, 0.85), faL=(-1.0, 0, 0),
         uaR=(-0.85, 0, -0.85), faR=(-1.0, 0, 0), thL=(-0.6, 0, 0), shL=(0.8, 0, 0),
         thR=(-0.55, 0, 0), shR=(0.75, 0, 0)), (0, -15, 0)),
   (19, P(torso=(-0.2, 0, 0), head=(-0.45, 0, 0), uaL=(-2.9, 0, -0.75), faL=(-0.2, 0, 0),
          uaR=(-2.9, 0, 0.75), faR=(-0.2, 0, 0), thL=(0.3, 0, 0), shL=(0.65, 0, 0),
          thR=(0.45, 0, 0), shR=(0.8, 0, 0)), (0, 48, 4)),
   (26, P(torso=(-0.05, 0, 0), uaL=(-2.95, 0, -0.4), faL=(-0.3, 0, 0),
          uaR=(-2.7, 0, 0.5), faR=(-0.5, 0, 0), thL=(0.35, 0, 0), shL=(0.7, 0, 0),
          thR=(0.5, 0, 0), shR=(0.85, 0, 0), root=(0, 3.14, 0)), (0, 42, 9)),
   (33, P(torso=(0.72, 0, 0), head=(0.35, 0, 0), uaL=(-0.25, 0, 0.15), faL=(-0.05, 0, 0),
          uaR=(-0.4, 0, -0.15), faR=(-0.1, 0, 0), thL=(-0.9, 0, 0), shL=(1.1, 0, 0),
          thR=(0.42, 0, 0), shR=(0.95, 0, 0), root=(0, 6.28, 0)), (0, -16, 16)),
   (41, P(torso=(0.6, 0, 0), head=(0.5, 0, 0), uaL=(-0.35, 0, 0.15),
          uaR=(-0.45, 0, -0.1), thL=(-0.86, 0, 0), shL=(1.06, 0, 0),
          thR=(0.4, 0, 0), shR=(0.92, 0, 0), root=(0, 6.28, 0)), (0, -15, 16)),
   (49, P(root=(0, 6.28, 0)), (0, -2, 8))],
}

bpy.context.scene.render.fps = 24
for name, keys in CLIPS.items():
    act = bpy.data.actions.new(name); act.use_fake_user = True
    arm.animation_data_create(); arm.animation_data.action = act
    for frame, pose, loc in keys:
        bpy.context.scene.frame_set(frame)
        for bn in BONES:
            pb = arm.pose.bones[bn]; pb.rotation_mode = 'XYZ'
            pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)
        for short, e in pose.items():
            arm.pose.bones[S[short]].rotation_euler = e
        arm.pose.bones['dripus_root'].location = loc
        for bn in BONES:
            pb = arm.pose.bones[bn]
            pb.keyframe_insert('rotation_euler', frame=frame)
            pb.keyframe_insert('location', frame=frame)
    # yaw del root lineal (giros sin rebote bezier); resto bezier
    for fc in act.fcurves:
        if 'dripus_root' in fc.data_path and 'rotation' in fc.data_path:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
    print('CLIP', name, keys[-1][0], 'frames')

# trayectoria de la mano del arma (validacion numerica)
for name, keys in CLIPS.items():
    arm.animation_data.action = bpy.data.actions[name]
    pts = []
    for f in range(1, keys[-1][0] + 1):
        bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
        pts.append(Vector(arm.matrix_world @ arm.pose.bones['dripus_forearm.L'].tail))
    span = max((a - b).length for a in pts for b in pts)
    print('HANDSPAN', name, round(span, 1))

os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'shadow_knight_casts.blend'))
arm.animation_data.action = None
bpy.ops.object.select_all(action='SELECT')
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(
    filepath=os.path.join(OUT, 'shadow_knight_casts.glb'),
    export_format='GLB', use_selection=True,
    export_animations=True, export_animation_mode='ACTIONS',
    export_skins=True, export_apply=False, export_yup=True,
    export_force_sampling=True, export_frame_step=1,
    export_bake_animation=True, export_optimize_animation_size=False)  # todo LINEAR: el loader del cliente rechaza STEP
print('EXPORT OK')
