import bpy, os, math, json
from mathutils import Vector

BASE = os.path.dirname(os.path.abspath(__file__))
PIEZAS = ["viking-01-casco","viking-01-guantes","viking-01-armadura","viking-01-pantalon","viking-01-botas"]
OUT = os.path.join(BASE, "renders")
os.makedirs(OUT, exist_ok=True)
stats = {}

def look(cam, loc, target):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z','Y').to_euler()

for pid in PIEZAS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(BASE,"glb-pintado",pid+".glb"))
    objs = [o for o in bpy.context.scene.objects if o.type=='MESH']
    # bbox mundo
    pts=[]
    for o in objs:
        for c in o.bound_box:
            pts.append(o.matrix_world @ Vector(c))
    mn=Vector((min(p[i] for p in pts) for i in range(3)))
    mx=Vector((max(p[i] for p in pts) for i in range(3)))
    ctr=(mn+mx)/2; size=mx-mn
    # componentes sueltos por objeto (union-find sobre aristas)
    comps=[]
    total_faces=0; total_verts=0
    for o in objs:
        me=o.data; total_faces+=len(me.polygons); total_verts+=len(me.vertices)
        parent=list(range(len(me.vertices)))
        def find(a):
            while parent[a]!=a:
                parent[a]=parent[parent[a]]; a=parent[a]
            return a
        for e in me.edges:
            ra,rb=find(e.vertices[0]),find(e.vertices[1])
            if ra!=rb: parent[ra]=rb
        from collections import defaultdict
        groups=defaultdict(list)
        for v in me.vertices:
            groups[find(v.index)].append(o.matrix_world @ v.co)
        for g in groups.values():
            gmn=[min(p[i] for p in g) for i in range(3)]
            gmx=[max(p[i] for p in g) for i in range(3)]
            comps.append({"verts":len(g),
                          "size":[round(gmx[i]-gmn[i],3) for i in range(3)],
                          "center":[round((gmx[i]+gmn[i])/2,3) for i in range(3)]})
    comps.sort(key=lambda c:-c["verts"])
    mats=[]
    for o in objs:
        for m in o.data.materials:
            if m and m.use_nodes:
                bsdf=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']
                tex=[n for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
                mats.append({"name":m.name,
                    "metallic":round(bsdf[0].inputs['Metallic'].default_value,3) if bsdf else None,
                    "roughness":round(bsdf[0].inputs['Roughness'].default_value,3) if bsdf else None,
                    "tex":[(t.image.name, list(t.image.size)) for t in tex if t.image]})
    stats[pid]={"objetos":len(objs),"caras":total_faces,"vertices":total_verts,
                "bbox_size":[round(s,3) for s in size],
                "componentes":len(comps),"componentes_detalle":comps[:12],
                "materiales":mats}
    # escena render
    sc=bpy.context.scene
    sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=16
    sc.cycles.use_denoising=True
    sc.render.resolution_x=512; sc.render.resolution_y=512
    sc.render.film_transparent=False
    world=bpy.data.worlds.new("W"); sc.world=world; world.use_nodes=True
    bg=world.node_tree.nodes["Background"]
    bg.inputs[0].default_value=(0.32,0.32,0.32,1); bg.inputs[1].default_value=1.0
    # luces
    for loc,energy in [((3,-3,4),800),((-3,-2,2),300),((0,3,3),400)]:
        ld=bpy.data.lights.new("L",'POINT'); ld.energy=energy
        lo=bpy.data.objects.new("L",ld); lo.location=Vector(loc)+ctr
        sc.collection.objects.link(lo)
    cd=bpy.data.cameras.new("cam"); cd.lens=50
    cam=bpy.data.objects.new("cam",cd); sc.collection.objects.link(cam); sc.camera=cam
    dist=max(size)*2.6+0.5
    vistas={"frente":ctr+Vector((0,-dist,0)),
            "perfil":ctr+Vector((dist,0,0)),
            "espalda":ctr+Vector((0,dist,0))}
    for vn,loc in vistas.items():
        look(cam,loc,ctr)
        sc.render.filepath=os.path.join(OUT,f"{pid}-{vn}.png")
        bpy.ops.render.render(write_still=True)
    print("OK",pid,stats[pid]["componentes"],"comp",total_faces,"caras")

with open(os.path.join(BASE,"stats-render.json"),"w") as f:
    json.dump(stats,f,indent=1,ensure_ascii=False)
print("DONE")
