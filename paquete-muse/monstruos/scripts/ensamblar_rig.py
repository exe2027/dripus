"""TripoSR pieza.glb -> GLB hibrido con textura frontal + rig zonas + clips.
Uso: blender -b --python ensamblar_rig.py -- <slug>"""
import bpy, os, sys
import numpy as np
from mathutils import Vector
slug=sys.argv[sys.argv.index('--')+1]
ROOT=os.path.expanduser('~/workspace/openmu-test'); OUT=f'{ROOT}/hibrido-monstruos/{slug}'
# slug: (ancho, alto)
SIZE={'golem_piedra':(2.2,3.0),'golem_lava':(2.2,3.0),'caballero_esqueleto':(1.6,2.5),
'arquero_esqueleto':(1.5,2.5),'orco_guerrero':(1.9,2.6),'goblin':(1.2,1.8),'trol':(2.1,3.1),
'ogro':(2.2,3.1),'minotauro':(2.0,3.0),'hombre_lobo':(1.7,2.6),'vampiro':(2.6,2.6),
'dragon_joven':(3.4,2.7),'arana_gigante':(3.4,1.7),'escorpion_gigante':(3.2,1.9),
'slime':(1.7,1.5),'murcielago_gigante':(3.6,2.1),'herrero':(1.5,2.4),'mercader':(1.4,2.4),
'guardia':(1.5,2.45),'sacerdote':(1.4,2.45)}
W,H=SIZE[slug]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f'{OUT}/triposr/pieza.glb')
objs=[o for o in bpy.data.objects if o.type=='MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in objs: o.select_set(True)
bpy.context.view_layer.objects.active=objs[0]
if len(objs)>1: bpy.ops.object.join()
o=bpy.context.view_layer.objects.active; o.name=slug
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
# limpiar fragmentos <2%
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT')
parts=[p for p in bpy.context.selected_objects if p.type=='MESH'] or [o]
total=sum(len(p.data.vertices) for p in parts)
keep=[p for p in parts if len(p.data.vertices)>=0.02*total]
for p in parts:
    if p not in keep: bpy.data.objects.remove(p,do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for p in keep: p.select_set(True)
bpy.context.view_layer.objects.active=keep[0]
if len(keep)>1: bpy.ops.object.join()
o=bpy.context.view_layer.objects.active; o.name=slug
n=len(o.data.vertices); co=np.empty(n*3); o.data.vertices.foreach_get('co',co); co=co.reshape(n,3)
co=co[:,[2,1,0]]  # TripoSR glb -> blender, frente -Y (como ensamblar_clase)
mn,mx=co.min(0),co.max(0)
sx=W/max(mx[0]-mn[0],1e-6); sz=H/max(mx[2]-mn[2],1e-6); sy=(sx+sz)/2
co[:,0]=(co[:,0]-(mn[0]+mx[0])/2)*sx
co[:,1]=(co[:,1]-(mn[1]+mx[1])/2)*sy
co[:,2]=(co[:,2]-mn[2])*sz
o.data.vertices.foreach_set('co',co.ravel()); o.data.update()
# UV frontal + textura pintada de la referencia
nl=len(o.data.loops); vi=np.empty(nl,dtype=np.int64); o.data.loops.foreach_get('vertex_index',vi)
xs,zs=co[:,0],co[:,2]
uv=np.stack([(xs[vi]-xs.min())/max(xs.ptp(),1e-6),(zs[vi]-zs.min())/max(zs.ptp(),1e-6)],axis=1)
layer=o.data.uv_layers.new(name='frontal'); layer.data.foreach_set('uv',uv.ravel().astype(np.float32))
mat=bpy.data.materials.new(slug); mat.use_nodes=True
bsdf=mat.node_tree.nodes['Principled BSDF']
bsdf.inputs['Roughness'].default_value=0.55; bsdf.inputs['Metallic'].default_value=0.25
node=mat.node_tree.nodes.new('ShaderNodeTexImage'); node.image=bpy.data.images.load(f'{OUT}/textura.png')
mat.node_tree.links.new(node.outputs['Color'],bsdf.inputs['Base Color'])
o.data.materials.clear(); o.data.materials.append(mat)
o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),dtype=bool))
# rig por zonas (fracciones de H), mismo contrato que rig_clase
bpy.ops.object.armature_add(location=(0,0,0)); arm=bpy.context.object; arm.name='rig_dripus'
bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT')
eb=arm.data.edit_bones; eb.remove(eb[0])
u=H/2.45
bones={'root':((0,0,0),(0,0,.25*u),None),'hips':((0,0,1.18*u),(0,0,1.38*u),'root'),
 'torso':((0,0,1.38*u),(0,0,2.02*u),'hips'),'head':((0,0,2.02*u),(0,0,2.42*u),'torso'),
 'upperarm.L':((-.24*u,0,1.98*u),(-.38*u,-.02,1.48*u),'torso'),'forearm.L':((-.38*u,-.02,1.48*u),(-.40*u,-.05,1.02*u),'upperarm.L'),
 'wing.L':((-.16*u,.16,2.18*u),(-1.56*u,.44,3.26*u),'torso'),
 'upperarm.R':((.24*u,0,1.98*u),(.38*u,-.02,1.48*u),'torso'),'forearm.R':((.38*u,-.02,1.48*u),(.40*u,-.05,1.02*u),'upperarm.R'),
 'wing.R':((.16*u,.16,2.18*u),(1.56*u,.44,3.26*u),'torso'),
 'thigh.L':((-.14*u,0,1.18*u),(-.17*u,-.01,.62*u),'hips'),'shin.L':((-.17*u,-.01,.62*u),(-.185*u,-.01,.08*u),'thigh.L'),
 'thigh.R':((.14*u,0,1.18*u),(.17*u,-.01,.62*u),'hips'),'shin.R':((.17*u,-.01,.62*u),(.185*u,-.01,.08*u),'thigh.R')}
for nm,(h,t,p) in bones.items():
    b=eb.new(nm); b.head=h; b.tail=t
    if p: b.parent=eb[p]
bpy.ops.object.mode_set(mode='OBJECT')
x,z=co[:,0],co[:,2]; side=np.where(x<0,'L','R'); assign=np.empty(n,dtype=object)
winged=slug in ('dragon_joven','murcielago_gigante','vampiro')
for i in range(n):
    if winged and abs(x[i])>0.30*W and z[i]>0.45*H: assign[i]=f'wing.{side[i]}'
    elif z[i]>0.82*H: assign[i]='head'
    elif abs(x[i])>0.16*W and z[i]>0.60*H: assign[i]=f'upperarm.{side[i]}'
    elif abs(x[i])>0.20*W and z[i]<=0.60*H and z[i]>0.38*H: assign[i]=f'forearm.{side[i]}'
    elif z[i]>0.53*H: assign[i]='torso'
    elif z[i]>0.43*H: assign[i]='hips'
    elif z[i]>0.24*H: assign[i]=f'thigh.{side[i]}'
    else: assign[i]=f'shin.{side[i]}'
for bn in bones:
    idx=np.where(assign==bn)[0].tolist(); g=o.vertex_groups.new(name=bn)
    if idx: g.add(idx,1.0,'REPLACE')
mod=o.modifiers.new('rig','ARMATURE'); mod.object=arm; o.parent=arm
def action(name,frames):
    act=bpy.data.actions.new(name); arm.animation_data_create(); arm.animation_data.action=act
    for fr,rots in frames:
        bpy.context.scene.frame_set(fr)
        for bn,r in rots.items():
            pb=arm.pose.bones[bn]; pb.rotation_mode='XYZ'; pb.rotation_euler=r
            pb.keyframe_insert('rotation_euler',frame=fr)
    return act
acts=[action('idle',[(1,{'torso':(0,0,0),'wing.L':(0,0,0),'wing.R':(0,0,0)}),(24,{'torso':(.03,0,0),'wing.L':(0,0,.08),'wing.R':(0,0,-.08)}),(48,{'torso':(0,0,0),'wing.L':(0,0,0),'wing.R':(0,0,0)})]),
action('walk',[(1,{'thigh.L':(.5,0,0),'thigh.R':(-.5,0,0),'upperarm.L':(-.35,0,0),'upperarm.R':(.35,0,0),'wing.L':(0,0,.15),'wing.R':(0,0,-.15)}),(12,{'thigh.L':(-.5,0,0),'thigh.R':(.5,0,0),'upperarm.L':(.35,0,0),'upperarm.R':(-.35,0,0),'wing.L':(0,0,-.1),'wing.R':(0,0,.1)}),(24,{'thigh.L':(.5,0,0),'thigh.R':(-.5,0,0),'upperarm.L':(-.35,0,0),'upperarm.R':(.35,0,0),'wing.L':(0,0,.15),'wing.R':(0,0,-.15)})]),
action('attack',[(1,{'upperarm.L':(0,0,0),'upperarm.R':(0,0,0),'torso':(0,0,0)}),(10,{'upperarm.L':(-1.9,0,.4),'upperarm.R':(-1.9,0,-.4),'torso':(0,0,-.3)}),(20,{'upperarm.L':(.7,0,-.2),'upperarm.R':(.7,0,.2),'torso':(0,0,.25)}),(32,{'upperarm.L':(0,0,0),'upperarm.R':(0,0,0),'torso':(0,0,0)})]),
action('die',[(1,{'root':(0,0,0),'torso':(0,0,0)}),(30,{'root':(1.35,0,0),'torso':(.4,0,0)})])]
arm.animation_data.action=None
for a in acts:
    tr=arm.animation_data.nla_tracks.new(); tr.name=a.name; tr.strips.new(a.name,1,a)
bpy.context.scene.frame_set(1)
os.makedirs(f'{OUT}/glb',exist_ok=True)
bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); o.select_set(True)
bpy.context.view_layer.objects.active=arm
bpy.ops.export_scene.gltf(filepath=f'{OUT}/glb/{slug}.glb',export_format='GLB',use_selection=True,export_animations=True,export_skins=True,export_apply=False)
# render frente validacion
scene=bpy.context.scene; scene.render.engine='CYCLES'; scene.cycles.samples=16
scene.cycles.device='CPU'; scene.cycles.use_denoising=False
scene.render.resolution_x=700; scene.render.resolution_y=800
world=bpy.data.worlds.new('w'); scene.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(0.02,0.025,0.04,1)
def luz(loc,e,c):
    d=bpy.data.lights.new('l','POINT'); d.energy=e; d.color=c
    ob=bpy.data.objects.new('l',d); ob.location=loc; scene.collection.objects.link(ob)
luz((-3,-4,4),900,(1,.75,.5)); luz((3,-2,3),500,(.6,.75,1)); luz((0,3,4),700,(1,.5,.35))
cam=bpy.data.cameras.new('cam'); cam.lens=55
co2=bpy.data.objects.new('cam',cam); scene.collection.objects.link(co2); scene.camera=co2
co2.location=(0,-7.6,1.9); d=Vector((0,0,H*0.5))-Vector(co2.location)
co2.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
scene.render.filepath=f'{OUT}/render-frente.png'; bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{slug}-hibrido.blend')
print('MONSTRUO OK',slug,'verts',n)
