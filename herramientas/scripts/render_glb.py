import bpy,sys,os
from mathutils import Vector
glb,out,transp=sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+4]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and 'Icosphere' not in o.name]
mins=Vector((1e9,)*3);maxs=Vector((-1e9,)*3)
for o in objs:
 for c in o.bound_box:
  w=o.matrix_world@Vector(c);mins=Vector(map(min,mins,w));maxs=Vector(map(max,maxs,w))
size=maxs-mins;center=(mins+maxs)/2;R=max(size)
sc=bpy.context.scene;sc.render.engine='CYCLES'
sc.render.resolution_x=sc.render.resolution_y=640;sc.cycles.samples=24;sc.cycles.device='CPU';sc.cycles.use_denoising=False
sc.render.film_transparent=(transp=='1')
sc.world=bpy.data.worlds.new('W');sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(0.05,0.06,0.09,1)
for loc,e,col in [((center.x+R*1.5,center.y-R*2,center.z+R*2),1400,(1,.85,.65)),((center.x-R*2,center.y-R,center.z+R),600,(.6,.75,1)),((center.x,center.y+R*2,center.z+R*1.5),800,(1,.5,.4))]:
 ld=bpy.data.lights.new('L','POINT');ld.energy=e;ld.color=col
 lo=bpy.data.objects.new('L',ld);lo.location=loc;sc.collection.objects.link(lo)
camd=bpy.data.cameras.new('C');cam=bpy.data.objects.new('C',camd);sc.collection.objects.link(cam);sc.camera=cam
cam.location=center+Vector((R*0.9,-R*2.4,R*0.35));cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath=out;bpy.ops.render.render(write_still=True)
print('RENDER_OK',out,[(o.name,len(o.data.polygons)) for o in objs])
