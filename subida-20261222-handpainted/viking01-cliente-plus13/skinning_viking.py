import bpy, os
from mathutils import Vector
BASE='/home/hatch/workspace/openmu-test'
OUT=f'{BASE}/viking01-cliente-plus13/overlay/Data/Item'
os.makedirs(OUT,exist_ok=True)
SRC=f'{BASE}/sets-masa/ropa-sola/proceso-3d/piloto-pintado/glb-pintado'
# pieza: (zmin,zmax, ancho_x, prof_y, centro_y)
TARGET={
 'casco':   (156,194,36,38,-2),
 'armadura':(86,168,88,44,-3),
 'guantes': (76,130,80,20,-1),
 'pantalon':(16,114,44,30,0),
 'botas':   (0,44,48,34,-6),
}
def blend(t,a,b,t0,t1):
    if t<=t0: return [(a,1.0)]
    if t>=t1: return [(b,1.0)]
    w=(t-t0)/(t1-t0); return [(a,1-w),(b,w)]
def weights(pieza,x,t):
    side='R' if x<0 else 'L'
    if pieza=='casco': return [('Bip01 Head',1.0)]
    if pieza=='guantes': return blend(t,f'Bip01 {side} Hand',f'Bip01 {side} Forearm',0.25,0.55)
    if pieza=='botas': return blend(t,f'Bip01 {side} Foot',f'Bip01 {side} Calf',0.25,0.55)
    if pieza=='pantalon':
        if t<0.55: return blend(t,f'Bip01 {side} Calf',f'Bip01 {side} Thigh',0.35,0.55)
        return blend(t,f'Bip01 {side} Thigh','Bip01 Pelvis',0.78,0.95)
    # armadura
    ax=abs(x)
    if ax>26: return [('Bip01 '+side+' UpperArm',0.7),('Bip01 Spine1',0.3)]
    if t<0.25: return blend(t,'Bip01 Pelvis','Bip01 Spine',0.1,0.3)
    if t<0.6: return blend(t,'Bip01 Spine','Bip01 Spine1',0.4,0.65)
    return blend(t,'Bip01 Spine1','Bip01 Neck',0.8,0.97)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f'{BASE}/cliente-real-20261222/overlay/Data/Item/shadow_pecho_v3.glb')
arm=[o for o in bpy.context.scene.objects if o.type=='ARMATURE'][0]
for o in list(bpy.context.scene.objects):
    if o.type=='MESH': bpy.data.objects.remove(o,do_unlink=True)

for pieza,(z0,z1,wx,dy,cy) in TARGET.items():
    before=set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=f'{SRC}/viking-01-{pieza}.glb')
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH' and o not in before]
    for o in meshes:
        o.data.transform(o.matrix_world); o.matrix_world.identity()
        vs=[v.co for v in o.data.vertices]
        mn=Vector((min(v[i] for v in vs) for i in range(3)))
        mx=Vector((max(v[i] for v in vs) for i in range(3)))
        size=mx-mn; ctr=(mn+mx)/2
        # soldar vertices duplicados (soup) y borrar flotantes
        import bmesh as _bm
        _b=_bm.new(); _b.from_mesh(o.data)
        _bm.ops.remove_doubles(_b,verts=_b.verts,dist=0.0005)
        _b.to_mesh(o.data); _b.free()
        parent=list(range(len(o.data.vertices)))
        def find(a):
            while parent[a]!=a:
                parent[a]=parent[parent[a]]; a=parent[a]
            return a
        for e in o.data.edges:
            ra,rb=find(e.vertices[0]),find(e.vertices[1])
            if ra!=rb: parent[ra]=rb
        from collections import Counter
        cnt=Counter(find(i) for i in range(len(o.data.vertices)))
        from collections import defaultdict as _dd
        _zs=_dd(list)
        for _i,_v in enumerate(o.data.vertices): _zs[find(_i)].append(_v.co.z)
        keep={r for r,c in cnt.items() if c>=120 and (max(_zs[r])-min(_zs[r]))>0.25}
        print(pieza,'componentes',sorted(cnt.values(),reverse=True),'keep',len(keep))
        polys=[p for p in o.data.polygons if find(p.vertices[0]) in keep]
        # reconstruir caras via bmesh delete
        import bmesh
        bm=bmesh.new(); bm.from_mesh(o.data)
        bm.faces.ensure_lookup_table()
        kill=[f for f in bm.faces if find(f.verts[0].index) not in keep]
        bmesh.ops.delete(bm,geom=kill,context='FACES')
        bm.to_mesh(o.data); bm.free()
        # escalar a target
        sx=wx/size.x; sy=dy/size.y; sz=(z1-z0)/size.z
        for v in o.data.vertices:
            x=(v.co.x-ctr.x)*sx
            y=(v.co.y-ctr.y)*sy+cy
            z=z0+(v.co.z-mn.z)*sz
            v.co=Vector((x,y,z))
        o.data.update()
        o.name=f'viking_{pieza}'
        groups={}
        for v in o.data.vertices:
            t=(v.co.z-z0)/(z1-z0)
            for bone,w in weights(pieza,v.co.x,t):
                if bone not in groups: groups[bone]=o.vertex_groups.new(name=bone)
                groups[bone].add([v.index],w,'REPLACE')
        for m in o.data.materials:
            if m and m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.type=='BSDF_PRINCIPLED':
                        n.inputs['Metallic'].default_value=0.0
                        n.inputs['Roughness'].default_value=0.85
        mod=o.modifiers.new('Armature','ARMATURE'); mod.object=arm
        o.parent=arm
        print(pieza,'ok verts',len(o.data.vertices))
bpy.ops.export_scene.gltf(filepath=f'{OUT}/viking01_set.glb',export_format='GLB',
    export_animations=True,export_skins=True,export_apply=False)
print('EXPORT OK',os.path.getsize(f'{OUT}/viking01_set.glb'))
# preview offline frente/perfil/espalda
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.use_denoising=True
sc.render.resolution_x=512; sc.render.resolution_y=640
world=bpy.data.worlds.new('W'); sc.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(0.32,0.32,0.32,1)
for loc,e in [((200,-300,300),2000000),((-200,-150,200),800000),((0,300,250),1000000)]:
    ld=bpy.data.lights.new('L','POINT'); ld.energy=e
    lo=bpy.data.objects.new('L',ld); lo.location=loc; sc.collection.objects.link(lo)
cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd)
sc.collection.objects.link(cam); sc.camera=cam
ctr=Vector((0,0,97))
for name,loc in [('frente',(0,-420,110)),('perfil',(420,0,110)),('espalda',(0,420,110))]:
    cam.location=loc
    cam.rotation_euler=(ctr-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'{BASE}/viking01-cliente-plus13/preview-{name}.png'
    bpy.ops.render.render(write_still=True)
print('PREVIEW OK')
