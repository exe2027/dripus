# Armas emblematicas low-poly -> .glb + preview PNG. Uso: blender -b --python build_armas.py
import bpy, math, os
from mathutils import Vector

BASE = os.path.expanduser("~/workspace/openmu-test/items")
os.makedirs(f"{BASE}/modelos", exist_ok=True); os.makedirs(f"{BASE}/previews", exist_ok=True)

def mat(nombre, rgb, metal=0.6, rough=0.35, emisivo=None, fuerza=0):
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    m.diffuse_color = (*[c/255 for c in rgb], 1)  # color viewport/workbench
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*[c/255 for c in rgb], 1)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    if emisivo:
        bsdf.inputs["Emission Color"].default_value = (*[c/255 for c in emisivo], 1)
        bsdf.inputs["Emission Strength"].default_value = fuerza
    return m

def caja(loc, escala, material, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.scale = escala
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(material); return o

def cono(loc, r, h, material, rot=(0,0,0), verts=8):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=0, depth=h, location=loc, rotation=rot)
    o = bpy.context.object; o.data.materials.append(material); return o

def cilindro(loc, r, h, material, rot=(0,0,0), verts=10):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.object; o.data.materials.append(material); return o

def esfera(loc, escala, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, location=loc)
    o = bpy.context.object; o.scale = escala
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(material); return o

def limpiar():
    for o in list(bpy.data.objects):
        if o.name not in ('Cam', 'Sol', 'Relleno'):
            bpy.data.objects.remove(o, do_unlink=True)

# paletas por arma: (color, acento, metal)
ARMAS = {
 "espada_caballero_oscuro": ((40,42,52),(220,40,55),(165,170,185)),
 "baston_mago_oscuro":      ((30,28,40),(140,95,255),(205,175,95)),
 "arco_elfa":               ((60,90,70),(85,225,145),(215,220,225)),
 "espada_caballero_hielo":  ((90,120,150),(95,215,255),(205,225,240)),
 "escudo_caballero_hielo":  ((90,120,150),(95,215,255),(205,225,240)),
 "hacha_vikingo":           ((110,80,55),(235,145,60),(175,180,190)),
 "espada_orco":             ((80,110,60),(195,165,95),(150,145,130)),
 "baston_bruja":            ((45,30,60),(205,85,255),(165,145,195)),
}

def espada(m_color, m_acento, m_metal, epico, dentada=False, hielo=False):
    ancho = 0.075 if epico else 0.06
    caja((0, 0, 0.72), (ancho, 0.018, 0.55), m_metal)                      # hoja
    cono((0, 0, 1.38), ancho*1.35, 0.24, m_metal, verts=4)                # punta
    bpy.context.object.scale.y = 0.28; bpy.ops.object.transform_apply(scale=True)
    caja((0, 0.021, 0.72), (0.016, 0.006, 0.5), m_acento)                  # filo/runas
    if dentada:
        for i in range(6):
            z = 0.35 + i*0.15
            cono((ancho+0.035, 0, z), 0.035, 0.11, m_metal, rot=(0, math.radians(90), 0), verts=4)
    if hielo:
        for i, z in enumerate((0.5, 0.8, 1.1)):
            for s in (1, -1):
                cono((s*(ancho+0.04), 0, z), 0.03, 0.16, m_acento, rot=(0, s*math.radians(65), 0), verts=5)
    caja((0, 0, 0.14), (0.20 if epico else 0.16, 0.035, 0.035), m_color)  # guarda
    for s in (1, -1):
        esfera((s*(0.20 if epico else 0.16), 0, 0.14), (0.045,)*3, m_acento)
    cilindro((0, 0, -0.02), 0.035, 0.30, m_color)                          # empunadura
    esfera((0, 0, -0.20), (0.06,)*3, m_acento)                            # pomo

def baston(m_color, m_acento, m_metal, epico, bruja=False):
    cilindro((0, 0, 0.45), 0.032, 1.5, m_color)
    cilindro((0, 0, 0.45), 0.012, 1.5, m_metal)
    r = 0.20 if epico else 0.155
    cono((0, 0, 1.32), r, 0.34, m_acento, verts=6)                         # cristal arriba
    cono((0, 0, 1.10), r, 0.22, m_acento, rot=(math.pi, 0, 0), verts=6)   # cristal abajo
    for a in range(4):
        ang = a*math.pi/2 + 0.4
        cono((math.cos(ang)*0.15, math.sin(ang)*0.15, 1.18), 0.035, 0.30, m_metal,
             rot=(math.sin(ang)*0.5, -math.cos(ang)*0.5, 0), verts=5)     # garras
    esfera((0, 0, -0.34), (0.055,)*3, m_metal)
    if bruja:
        for i in range(4):
            esfera((0.10, 0, 0.95 - i*0.13), (0.028,)*3, m_metal)         # cadena
        cono((0.10, 0, 0.32), 0.06, 0.16, m_acento, rot=(math.pi, 0, 0), verts=6)

def arco(m_color, m_acento, m_metal, epico):
    # arco en plano XZ con curva de segmentos
    pts = []
    for i in range(13):
        t = i/12
        pts.append((0.30*math.sin(math.pi*t), 0, -0.05 + 1.35*t))
    for a, b in zip(pts, pts[1:]):
        mid = ((a[0]+b[0])/2, 0, (a[2]+b[2])/2)
        largo = math.dist(a, b)
        ang = math.atan2(b[0]-a[0], b[2]-a[2])
        cilindro(mid, 0.035 if epico else 0.028, largo+0.02,
                 m_metal if epico else m_color, rot=(0, ang, 0), verts=8)
    cilindro((0, 0, 0.625), 0.006, 1.35, m_metal, verts=5)  # cuerda
    # flecha horizontal
    cilindro((0.10, 0, 0.625), 0.016, 1.15, m_color, rot=(0, math.radians(90), 0), verts=8)
    cono((0.72, 0, 0.625), 0.05, 0.18, m_metal, rot=(0, math.radians(90), 0), verts=4)
    caja((-0.48, 0, 0.68), (0.09, 0.008, 0.05), m_acento)
    caja((-0.48, 0, 0.58), (0.09, 0.008, 0.05), m_acento)
    if epico: esfera((0.30, 0, 0.625), (0.07,)*3, m_acento)

def hacha(m_color, m_acento, m_metal, epico):
    cilindro((0, 0, 0.45), 0.04, 1.5, m_color)
    for s in (1, -1):
        caja((s*0.24, 0, 1.02), (0.22, 0.025, 0.30), m_metal, rot=(0, s*0.35, 0))
        caja((s*0.44, 0, 1.02), (0.03, 0.028, 0.36), m_acento if epico else m_metal, rot=(0, s*0.35, 0))
    cono((0, 0, 1.38), 0.05, 0.24, m_metal, verts=6)
    esfera((0, 0, 1.02), (0.085, 0.06, 0.085), m_acento)
    cilindro((0, 0, -0.32), 0.05, 0.10, m_metal)

def escudo(m_color, m_acento, m_metal, epico):
    caja((0, 0, 0.62), (0.42, 0.045, 0.52), m_color)
    cono((0, 0, 0.02), 0.42, 0.34, m_color, rot=(math.pi, 0, 0), verts=4)
    bpy.context.object.scale.y = 0.11; bpy.ops.object.transform_apply(scale=True)
    caja((0, -0.055, 0.62), (0.36, 0.012, 0.46), m_metal)
    caja((0, -0.07, 0.62), (0.035, 0.012, 0.46), m_acento)
    esfera((0, -0.09, 0.62), (0.13, 0.06, 0.13), m_acento)
    if epico:
        for x, z in ((-0.36, 1.08), (0.36, 1.08), (0, 0.16)):
            esfera((x, -0.07, z), (0.055,)*3, m_acento)

CONSTRUCTORES = {
 "espada_caballero_oscuro": lambda a, b, c, e: espada(a, b, c, e),
 "espada_caballero_hielo":  lambda a, b, c, e: espada(a, b, c, e, hielo=True),
 "espada_orco":             lambda a, b, c, e: espada(a, b, c, e, dentada=True),
 "baston_mago_oscuro":      lambda a, b, c, e: baston(a, b, c, e),
 "baston_bruja":            lambda a, b, c, e: baston(a, b, c, e, bruja=True),
 "arco_elfa":               arco,
 "hacha_vikingo":           hacha,
 "escudo_caballero_hielo":  escudo,
}

def preparar_escena():
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'MATERIAL'
    scene.display.shading.show_cavity = True
    sol = bpy.data.objects.new('Sol', bpy.data.lights.new('Sol', 'SUN'))
    sol.data.energy = 4.0; sol.rotation_euler = (0.9, 0.2, 0.6)
    scene.collection.objects.link(sol)
    relleno = bpy.data.objects.new('Relleno', bpy.data.lights.new('Relleno', 'POINT'))
    relleno.data.energy = 60; relleno.location = (-2.0, -2.5, 2.0)
    scene.collection.objects.link(relleno)
    scene.render.resolution_x = scene.render.resolution_y = 512
    scene.render.film_transparent = False
    world = bpy.data.worlds['World']; world.use_nodes = True
    world.node_tree.nodes['Background'].inputs[0].default_value = (0.05, 0.05, 0.08, 1)
    world.node_tree.nodes['Background'].inputs[1].default_value = 0.7
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(cam); scene.camera = cam
    cam.location = (2.4, -3.4, 1.15)
    direccion = Vector((0, 0, 0.55)) - cam.location
    cam.rotation_euler = direccion.to_track_quat('-Z', 'Y').to_euler()
    return scene

scene = preparar_escena()
total = 0
for nombre, (color, acento, metal) in ARMAS.items():
    for sufijo, epico in (("base", False), ("epico", True)):
        limpiar()
        m_color = mat("color", color, metal=0.35, rough=0.5)
        m_metal = mat("metal", metal, metal=0.85, rough=0.28)
        m_acento = mat("acento", acento, metal=0.2, rough=0.3,
                       emisivo=acento if epico else None, fuerza=2.2 if epico else 0)
        CONSTRUCTORES[nombre](m_color, m_acento, m_metal, epico)
        if epico:
            for o in bpy.context.scene.objects:
                if o.type == 'MESH': o.scale = tuple(s*1.12 for s in o.scale)
        bpy.ops.object.select_all(action='SELECT')
        ruta = f"{BASE}/modelos/{nombre}_{sufijo}.glb"
        bpy.ops.export_scene.gltf(filepath=ruta, export_format='GLB', use_selection=True)
        scene.render.filepath = f"{BASE}/previews/{nombre}_{sufijo}.png"
        bpy.ops.render.render(write_still=True)
        total += 1
        print("OK", ruta)
print("TOTAL", total)
