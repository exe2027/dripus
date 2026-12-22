# Pintado hand-painted ropa sola. Uso (Blender headless, proceso nuevo por lote):
# blender -b --python pintar_ropa.py -- <tipo> <id1> [id2...]
# Entrada: proceso-3d/glb-gris/<tipo>/<id>.glb + proceso-3d/crops/<id>-diseno.npz
# Salida:  proceso-3d/pintado/<tipo>/glb-pintado/<id>.glb + renders frente/perfil/espalda
# Reglas: pairing nombre+sha, limpiar material/color_attributes, SIN rombo fijo,
# high pintada -> low decimate presupuesto tipo -> Smart UV -> rebake difusa 2048,
# Metallic 0 / Roughness 0.85, GLB final sin vertex colors.
import sys
_args=sys.argv[sys.argv.index("--")+1:]; TIPO=_args[0]; IDS=_args[1:]
CARAS={"cascos":4000,"guantes":4000,"armaduras":6000,"pantalones":5000,"botas":4000}
TARGET=CARAS[TIPO]
import bpy, os, math, json, hashlib
import numpy as np
from mathutils import Vector
from collections import Counter
ROOT=os.path.expanduser("~/workspace/openmu-test/sets-masa/ropa-sola/proceso-3d")
SRC=ROOT
BASE=os.path.join(ROOT,"pintado",TIPO)
os.makedirs(BASE+"/glb-pintado",exist_ok=True); os.makedirs(BASE+"/renders",exist_ok=True)
def srgb2lin(c):
 c=np.clip(c,0,1); return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
def look(cam,loc,target):
 cam.location=loc; cam.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
stats={}
for sid in IDS:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 glb=f"{SRC}/glb-gris/{TIPO}/{sid}.glb"; npz=f"{SRC}/crops/{sid}-diseno.npz"
 assert os.path.basename(glb)==sid+".glb" and os.path.basename(npz)==sid+"-diseno.npz"
 h=lambda p:hashlib.sha256(open(p,'rb').read()).hexdigest()[:12]
 pairing={"glb":h(glb),"diseno_npz":h(npz)}
 bpy.ops.import_scene.gltf(filepath=glb)
 objs=[o for o in bpy.context.scene.objects if o.type=="MESH"]
 bpy.ops.object.select_all(action='DESELECT')
 for o in objs:o.select_set(True)
 bpy.context.view_layer.objects.active=objs[0]
 if len(objs)>1:bpy.ops.object.join()
 ob=bpy.context.view_layer.objects.active; ob.name=sid+"_high"
 bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 me=ob.data
 # limpiar material/color_attributes heredados ANTES de proyectar (sin molde fijo)
 me.materials.clear()
 for a in list(me.color_attributes): me.color_attributes.remove(a)
 # 1) limpiar islas sueltas: conservar componente mayor + piezas >=2% verts
 n=len(me.vertices); par=list(range(n))
 def find(a):
  while par[a]!=a: par[a]=par[par[a]]; a=par[a]
  return a
 for e in me.edges:
  a,b=e.vertices; ra,rb=find(a),find(b)
  if ra!=rb:par[ra]=rb
 comp=Counter(find(i) for i in range(n)); sizes=sorted(comp.values(),reverse=True)
 keep={r for r,s in comp.items() if s>=max(sizes[0],0.02*n) or s==sizes[0]}
 # keep largest always; others >=2%
 keep={r for r,s in comp.items() if s==sizes[0] or s>=0.015*n}
 bad=[i for i in range(n) if find(i) not in keep]
 if bad:
  bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT')
  bpy.ops.object.mode_set(mode='OBJECT')
  for i in bad: me.vertices[i].select=True
  bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='VERT'); bpy.ops.object.mode_set(mode='OBJECT')
 me=ob.data
 # subdiv simple para pintar fino (alta)
 mod=ob.modifiers.new("sub","SUBSURF"); mod.subdivision_type='SIMPLE'; mod.levels=1
 bpy.ops.object.modifier_apply(modifier=mod.name)
 me=ob.data; n=len(me.vertices)
 co=np.empty(n*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3)
 no=np.empty(n*3); me.vertices.foreach_get("normal",no); no=no.reshape(-1,3)
 x,y,z=co[:,0],co[:,1],co[:,2]; zmin,zmax=z.min(),z.max(); H=zmax-zmin; t=(z-zmin)/H
 cx=(x.min()+x.max())/2; W=x.max()-x.min(); u=(x-x.min())/W
 crop=np.load(npz)["crop"].astype(np.float64)/255.0; ch,cw=crop.shape[:2]
 def sample(uu,tt):
  px=np.clip((uu*(cw-1)).astype(int),0,cw-1); py=np.clip(((1-tt)*(ch-1)).astype(int),0,ch-1); return crop[py,px]
 front=np.clip(-no[:,1],0,1); back=np.clip(no[:,1],0,1)
 cf=sample(u,t); cb=sample(1-u,t)
 wf=front**1.5; wb=back**1.5; ws=np.maximum(0.25,1-wf-wb)
 col=(cf*wf[:,None]+cb*wb[:,None]+0.5*(cf+cb)*ws[:,None])/(wf+wb+ws)[:,None]
 col=np.round(col*12)/12.0; lum=col.mean(1,keepdims=True); col=np.clip(lum+(col-lum)*1.18,0,1); col=srgb2lin(col)
 ld=np.array([0.45,-0.65,0.62]); ld/=np.linalg.norm(ld); shade=0.5+0.5*(no@ld); band=np.floor(shade*6)/6
 col*=(0.82+0.42*band)[:,None]
 # bordes por curvatura suaves, SIN rombo/gema/emblema fijo
 m=len(me.edges); ev=np.empty(m*2,dtype=np.int64); me.edges.foreach_get("vertices",ev); ev=ev.reshape(-1,2); a,b=ev[:,0],ev[:,1]
 dot=np.einsum('ij,ij->i',no[a],no[b]); sd=np.bincount(a,weights=dot,minlength=n)+np.bincount(b,weights=dot,minlength=n); cnt=np.bincount(a,minlength=n)+np.bincount(b,minlength=n); curv=1-sd/np.maximum(cnt,1)
 for _ in range(2):
  s=np.bincount(a,weights=curv[b],minlength=n)+np.bincount(b,weights=curv[a],minlength=n); curv=(curv+s)/(1+cnt)
 c_lo,c_hi=np.percentile(curv,[88,97])
 k=np.clip((curv-c_lo)/max(c_hi-c_lo,1e-6),0,1)*0.45; col=col*(1-k)[:,None]+np.array([0.002,0.002,0.003])*k[:,None]
 attr=me.color_attributes.new(name="paint",type="FLOAT_COLOR",domain="POINT")
 flat=np.empty(n*4); flat[0::4],flat[1::4],flat[2::4],flat[3::4]=col[:,0],col[:,1],col[:,2],1
 attr.data.foreach_set("color",flat); me.color_attributes.active_color=attr
 try:bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38))
 except Exception:bpy.ops.object.shade_smooth()
 mat=bpy.data.materials.new("high_emit"); mat.use_nodes=True; bsdf=mat.node_tree.nodes["Principled BSDF"]
 vc=mat.node_tree.nodes.new("ShaderNodeVertexColor"); vc.layer_name="paint"
 mat.node_tree.links.new(vc.outputs["Color"],bsdf.inputs["Emission Color"]); bsdf.inputs["Emission Strength"].default_value=1
 bsdf.inputs["Metallic"].default_value=0; bsdf.inputs["Roughness"].default_value=0.85
 me.materials.append(mat)
 # 2) copia low: decimate, UV smart, rebake difusa 2048 selected->active
 bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob
 bpy.ops.object.duplicate(); low=bpy.context.active_object; low.name=sid
 low.data=low.data.copy()
 me2=low.data; me2.materials.clear()
 for at in list(me2.color_attributes): me2.color_attributes.remove(at)
 me2.calc_loop_triangles(); tris=len(me2.loop_triangles)
 dec=low.modifiers.new("dec","DECIMATE"); dec.ratio=min(1,TARGET/max(tris,1))
 bpy.ops.object.modifier_apply(modifier=dec.name)
 bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
 bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=0.003); bpy.ops.object.mode_set(mode='OBJECT')
 mat2=bpy.data.materials.new("dripus_handpainted"); mat2.use_nodes=True; b2=mat2.node_tree.nodes["Principled BSDF"]
 img=bpy.data.images.new(sid+"_diffuse2048",2048,2048,alpha=False)
 tex=mat2.node_tree.nodes.new("ShaderNodeTexImage"); tex.image=img; mat2.node_tree.nodes.active=tex
 mat2.node_tree.links.new(tex.outputs["Color"],b2.inputs["Base Color"])
 b2.inputs["Metallic"].default_value=0; b2.inputs["Roughness"].default_value=0.85
 low.data.materials.append(mat2)
 sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=4; sc.cycles.bake_type='EMIT'
 sc.render.bake.use_selected_to_active=True; sc.render.bake.cage_extrusion=0.02; sc.render.bake.max_ray_distance=0.08; sc.render.bake.margin=8
 bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active=low
 bpy.ops.object.bake(type='EMIT')
 img.pack()
 # quitar high, exportar low SIN vertex colors
 bpy.data.objects.remove(ob,do_unlink=True)
 out=f"{BASE}/glb-pintado/{sid}.glb"
 bpy.ops.export_scene.gltf(filepath=out,export_format="GLB",export_vertex_color='NONE')
 low.data.calc_loop_triangles()
 stats[sid]={"pairing_sha12":pairing,"componentes_antes":sizes[:8],"verts_borrados_islas":len(bad),"tris_low":len(low.data.loop_triangles),"glb_bytes":os.path.getsize(out),"rombo_fijo":False,"vertex_color_final":False,"difusa":2048}
 # renders
 sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=12; sc.cycles.use_denoising=True
 sc.render.resolution_x=420; sc.render.resolution_y=560; sc.render.film_transparent=False
 world=bpy.data.worlds.new("W"); sc.world=world; world.use_nodes=True
 world.node_tree.nodes["Background"].inputs[0].default_value=(0.18,0.18,0.20,1); world.node_tree.nodes["Background"].inputs[1].default_value=0.5
 bpy.ops.mesh.primitive_plane_add(size=8,location=(cx,0,zmin-0.001)); g=bpy.context.active_object
 gm=bpy.data.materials.new("g"); gm.use_nodes=True; gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0.12,0.12,0.13,1); g.data.materials.append(gm)
 for loc,en in [((cx-2,-3,zmax+1),220),((cx+2.5,-1,zmax),110),((cx,3,zmax+0.5),150)]:
  l=bpy.data.lights.new("L",'POINT'); l.energy=en; lo=bpy.data.objects.new("L",l); sc.collection.objects.link(lo); lo.location=loc
 cd=bpy.data.cameras.new("cam"); cd.lens=55; cam=bpy.data.objects.new("cam",cd); sc.collection.objects.link(cam); sc.camera=cam
 cz=(zmin+zmax)/2; dist=H*2.05
 for vn,loc in {"frente":(cx,-dist,cz),"perfil":(cx+dist,0,cz),"espalda":(cx,dist,cz)}.items():
  look(cam,loc,(cx,0,cz)); sc.render.filepath=f"{BASE}/renders/{sid}-{vn}.png"; bpy.ops.render.render(write_still=True)
 print("OK",sid,stats[sid],flush=True)
json.dump(stats,open(f"{BASE}/stats.json","w"),indent=1); print("TODO_OK")
