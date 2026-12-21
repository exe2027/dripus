#!/usr/bin/env python3
"""Dripus arte offline 21-dic: piezas procedurales Shadow v3 -> GLB cliente.

Convierte faldon de placas / hombreras 3 capas / capa separada / manos con
dedos / botas de piloto-shadow-plantilla-v3 (solo existian en el rasterizador
offline) a overlay glTF que MuMain carga, mismo contrato que el overlay NPC
minimo que funciono en la corrida serial (MODEL_* en Data/Models/ModelFiles.json):

- MODEL_ITEM_8_29  pecho: plantilla ArmorMale29 repintada v3 + faldon +
  hombreras 3 capas + capa (malla separada capa_separada) + filigrana/gemas.
- MODEL_ITEM_10_29 guantes: plantilla GloveMale29 + manos piel dedos.
- MODEL_ITEM_11_29 botas: plantilla BootMale29 + puntera/suela/cana/talon.
- MODEL_SMITH herrero: GLB serial con textura corregida (ver corregir_herrero).

Contrato loader (MuMain/docs/glb-models.md): huesos BMD del slot (HDK_*Male01,
51, nombre+padre+locales accion 0) bajo mu_root; rig propio como joints extra
espejo de esos huesos (prefijo dripus_), posado por clips. Clips = acciones
exactas de player.bmd (action00..action283, huesos usados+ancestros), asi el
equipo sigue al cuerpo por fase; acciones 284-289 mapeadas idle/walk/attack
como el piloto. Sin alas/arma/escudo pegados. Texturas PNG embebidas
(repintadas derivadas de plantilla: NO SUBIR a GitHub, solo overlay local).

Uso: python3 construir_overlay.py
"""
import io, json, math, os, struct, sys
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
DATA = os.path.join(ROOT, 'MuMain', 'src', 'bin', 'Data')
TEXDIR = os.path.join(ROOT, 'piloto-shadow-plantilla-v3', 'texturas-locales-NO-SUBIR')
OUT = os.path.join(HERE, '..', 'overlay')
sys.path.insert(0, os.path.join(ROOT, 'fase2-gltf', 'scripts'))
from bmd import parse_bmd, euler_quat

# ---------------- BMD plantilla (geometria + huesos) ----------------
def parse_bmd_full(path):
    d = open(path, 'rb').read()
    if d[3] == 12:
        enc_size, = struct.unpack_from('<i', d, 4); enc = d[8:8 + enc_size]
        key = [0xD1,0x73,0x52,0xF6,0xD2,0x9A,0xCB,0x27,0x3E,0xAF,0x59,0x31,0x37,0xB3,0xE7,0xA2]
        out = bytearray(); w = 0x5E
        for i, b in enumerate(enc):
            out.append(((b ^ key[i % 16]) - w) & 0xFF); w = (b + 0x3D) & 0xFF
        d = b'BMD\x0a' + bytes(out)
    nm, nb, na = struct.unpack_from('<hhh', d, 36); p = 42; meshes = []
    for _ in range(nm):
        nv, nn, nt, ntr, _tex = struct.unpack_from('<hhhhh', d, p); p += 10
        verts = []
        for _ in range(nv):
            node, = struct.unpack_from('<h', d, p)
            verts.append((node, struct.unpack_from('<3f', d, p + 4))); p += 16
        norms = []
        for _ in range(nn):
            node, = struct.unpack_from('<h', d, p)
            norms.append((node, struct.unpack_from('<3f', d, p + 4))); p += 20
        uvs = [struct.unpack_from('<2f', d, p + 8 * j) for j in range(nt)]; p += nt * 8
        tris = []
        for _ in range(ntr):
            s = struct.unpack_from('<16h', d, p)
            tris.append((s[1:4], s[5:8], s[9:12])); p += 64
        texname = d[p:p + 32].split(b'\0')[0].decode('latin1'); p += 32
        meshes.append(dict(verts=verts, norms=norms, uvs=uvs, tris=tris, texname=texname))
    acts = []
    for _ in range(na):
        keys, lock = struct.unpack_from('<hB', d, p); p += 3
        if lock and keys > 0:
            p += keys * 12
        acts.append(keys)
    bones = []
    for i in range(nb):
        dummy = d[p]; p += 1
        if dummy:
            bones.append(dict(name=f'dummy{i}', parent=-2, dummy=True, pos=(0,0,0), rot=(0,0,0))); continue
        name = d[p:p+32].split(b'\0')[0].decode('latin1'); p += 32
        parent, = struct.unpack_from('<h', d, p); p += 2
        pos = rot = (0, 0, 0)
        for ai, k in enumerate(acts):
            if k > 0:
                if ai == 0:
                    pos = struct.unpack_from('<3f', d, p)
                    rot = struct.unpack_from('<3f', d, p + k * 12)
                p += k * 24
        bones.append(dict(name=name, parent=parent, dummy=False, pos=pos, rot=rot))
    return meshes, bones

def bone_world(bones):
    world = [None] * len(bones)
    def mat(i):
        if world[i] is not None:
            return world[i]
        b = bones[i]; ax, ay, az = b['rot']
        Rx = np.array([[1,0,0],[0,math.cos(ax),-math.sin(ax)],[0,math.sin(ax),math.cos(ax)]])
        Ry = np.array([[math.cos(ay),0,math.sin(ay)],[0,1,0],[-math.sin(ay),0,math.cos(ay)]])
        Rz = np.array([[math.cos(az),-math.sin(az),0],[math.sin(az),math.cos(az),0],[0,0,1]])
        M = np.eye(4); M[:3, :3] = Rz @ Ry @ Rx; M[:3, 3] = b['pos']
        if 0 <= b['parent'] < len(bones):
            M = mat(b['parent']) @ M
        world[i] = M
        return M
    return [mat(i) for i in range(len(bones))]

# indices hueso (51, iguales Male29/HDK/player)
PELVIS, SPINE, SPINE1 = 2, 17, 18
L_THIGH, L_CALF, L_FOOT = 3, 4, 5
R_THIGH, R_CALF, R_FOOT = 10, 11, 12
R_UPPER, R_FORE, R_HAND = 26, 27, 28
L_UPPER, L_FORE, L_HAND = 35, 36, 37
# lado x>0 = L (LHand x=+35.9), x<0 = R
def side_bone(sx, l, r):
    return l if sx > 0 else r

# ---------------- texturas procedurales (de mejorar_v3.py) ----------------
def solid_tex(rgb, trim=None):
    im = Image.new('RGB', (128, 128), rgb); d = ImageDraw.Draw(im)
    if trim:
        for i in range(0, 128, 16):
            d.line([(i, 128), (i + 64, 0)], fill=trim, width=3)
    return im

def plate_tex(base=(228, 208, 172), inset=(150, 22, 38)):
    im = Image.new('RGB', (256, 256), base); d = ImageDraw.Draw(im)
    for yy in range(256):
        d.line([(0, yy), (256, yy)], fill=tuple(int(c * (1 - yy / 1100)) for c in base))
    d.polygon([(128,8),(240,70),(218,240),(128,252),(38,240),(16,70)], outline=(198,140,42), width=6)
    d.polygon([(128,74),(162,128),(128,182),(94,128)], fill=inset, outline=(215,165,65), width=5)
    d.polygon([(128,102),(144,128),(128,154),(112,128)], fill=base, outline=(198,140,42), width=3)
    for sx in (-1, 1):
        for r in (40, 27, 15):
            d.arc([128+sx*66-r,128-r,128+sx*66+r,128+r],
                  start=290 if sx > 0 else 110, end=150 if sx > 0 else -70,
                  fill=(198,140,42), width=4)
        d.line([(128,40),(128+sx*66,88)], fill=(198,140,42), width=3)
        d.line([(128,216),(128+sx*66,168)], fill=(198,140,42), width=3)
    d.ellipse([122,122,134,134], fill=(215,165,65))
    return im

def cape_tex():
    im = Image.new('RGB', (256, 256), (128, 18, 32)); dc = ImageDraw.Draw(im)
    for yy in range(256):
        dc.line([(0, yy), (256, yy)], fill=(128 - int(yy * 0.18), 18, 32))
    for fx in range(8, 256, 24):
        dc.line([(fx, 0), (fx - 18, 256)], fill=(104, 13, 27), width=8)
    for fx in range(20, 256, 24):
        dc.line([(fx, 0), (fx - 18, 256)], fill=(150, 30, 46), width=3)
    dc.rectangle([4,4,251,251], outline=(230,170,50), width=7)
    dc.rectangle([16,16,239,239], outline=(190,130,45), width=3)
    for fx in range(28, 240, 24):
        dc.ellipse([fx-4,228,fx+4,236], fill=(230,170,50))
    dc.polygon([(128,36),(184,128),(128,220),(72,128)], outline=(230,170,50), width=6)
    dc.polygon([(128,58),(164,128),(128,198),(92,128)], outline=(190,130,45), width=3)
    dc.ellipse([106,106,150,150], fill=(20,220,195), outline=(230,170,50), width=5)
    dc.ellipse([118,116,138,140], fill=(190,255,240))
    return im

TEX = {
    'placa_marfil': plate_tex(),
    'placa_carmesi': plate_tex((150,22,38), (226,206,170)),
    'capa_carmesi': cape_tex(),
    'piel': solid_tex((232,180,150), (200,145,115)),
    'dorado': solid_tex((215,160,60), (160,105,30)),
    'gema_turquesa': solid_tex((16,205,180), (190,255,240)),
    'oscuro': solid_tex((70,52,44), (45,32,28)),
    'plantilla_upper': Image.open(os.path.join(TEXDIR, 'blackdrager_upper.png')).convert('RGB'),
    'plantilla_lower': Image.open(os.path.join(TEXDIR, 'blackdrager_lower.png')).convert('RGB'),
    'plantilla_gloves': Image.open(os.path.join(TEXDIR, 'blackdrager_gloves.png')).convert('RGB'),
    'plantilla_boots': Image.open(os.path.join(TEXDIR, 'blackdrager_boots.png')).convert('RGB'),
}

# ---------------- geometria: tris con hueso por vertice ----------------
# tri = (pts MU (3,3), uvs (3,2), normal MU, material, joints (3,2) [(hueso,peso)x2], grupo)
TRIS = {'pecho': [], 'guantes': [], 'botas': []}
def add_tri(slot, pts, uvs, tex, joints, grupo):
    pts = np.asarray(pts, float)
    n = np.cross(pts[1] - pts[0], pts[2] - pts[0])
    ln = np.linalg.norm(n)
    n = n / ln if ln > 1e-9 else np.array([0., -1., 0.])
    TRIS[slot].append((pts, np.asarray(uvs, float), n, tex, joints, grupo))

def rigid(bone):
    return [((bone, 1.0), (bone, 0.0))] * 3

# plantilla Male29 repintada, ensanchada como v3 (x1.18 / y1.30, cabeza 1.06)
PIECES = [
    ('pecho', 'ArmorMale29.bmd', {'KSup.jpg': 'plantilla_upper', 'KSlp.jpg': 'plantilla_lower'}),
    ('guantes', 'GloveMale29.bmd', {'KSgp.jpg': 'plantilla_gloves'}),
    ('botas', 'BootMale29.bmd', {'KSbp.jpg': 'plantilla_boots'}),
]
allpts_list = []
for slot, fname, texmap in PIECES:
    meshes, bones = parse_bmd_full(os.path.join(DATA, 'Player', fname))
    world = bone_world(bones)
    for mesh in meshes:
        tex = texmap.get(mesh['texname'])
        if tex is None:
            print('malla plantilla omitida (sin repintar v3):', fname, mesh['texname'])
            continue
        V = np.array([(world[n] @ np.array([*pos, 1.0]))[:3] for n, pos in mesh['verts']])
        nodes = [n for n, _ in mesh['verts']]
        for vi, ni, ti in mesh['tris']:
            if max(vi) >= len(V) or max(ti) >= len(mesh['uvs']):
                continue
            pts = V[list(vi)].copy()
            zc = pts[:, 2].mean()
            pts[:, 0] *= 1.06 if zc > 150 else 1.18
            pts[:, 1] *= 1.30
            low = pts[:, 2] < 28
            pts[low, 1] = np.maximum(pts[low, 1], -30)
            joints = [((nodes[v], 1.0), (nodes[v], 0.0)) for v in vi]
            add_tri(slot, pts, [mesh['uvs'][t] for t in ti], tex, joints, 'plantilla')
            allpts_list.append(pts)
allpts = np.vstack(allpts_list)
zmax = float(allpts[:, 2].max()); Z = zmax
print('bbox plantilla v3 min', allpts.min(0).round(1), 'max', allpts.max(0).round(1), 'zmax', round(zmax, 1))

def front_y(cz, cx=0):
    m = (np.abs(allpts[:, 2] - cz) < 10) & (np.abs(allpts[:, 0] - cx) < 12)
    return float(allpts[m, 1].min()) if m.any() else float(allpts[:, 1].min())

# --- primitivas procedurales (de mejorar_v3.py, con hueso) ---
def add_tube(slot, path, r0, r1, tex, bone, grupo):
    rings = []
    for i, (cx, cy, cz) in enumerate(path):
        r = r0 + (r1 - r0) * i / (len(path) - 1); ring = []
        for k in range(8):
            a = 2 * math.pi * k / 8
            ring.append([cx + r * math.cos(a), cy + r * math.sin(a) * 0.8, cz + r * math.sin(a) * 0.35])
        rings.append(np.array(ring, float))
    for i in range(len(rings) - 1):
        for k in range(8):
            k2 = (k + 1) % 8
            quad = [rings[i][k], rings[i][k2], rings[i+1][k2], rings[i+1][k]]
            for tri in [(0,1,2), (0,2,3)]:
                add_tri(slot, [quad[j] for j in tri], [(0.2,0.2),(0.8,0.2),(0.5,0.8)],
                        tex, rigid(bone), grupo)

def add_plate(slot, cx, cy, cz, w, h, tex, bone, grupo, depth=2.2):
    pts2 = [(cx, cz+h), (cx+w, cz), (cx, cz-h), (cx-w, cz)]
    front = [np.array([x, cy-depth, z], float) for x, z in pts2]
    back = [np.array([x, cy, z], float) for x, z in pts2]
    cen = np.array([cx, cy-depth-1.2, cz], float)
    for k in range(4):
        k2 = (k + 1) % 4
        for tri_pts in [(front[k], front[k2], cen), (front[k], back[k], back[k2]),
                        (front[k], back[k2], front[k2])]:
            add_tri(slot, tri_pts, [(0.5,0.1),(0.9,0.5),(0.5,0.9)], tex, rigid(bone), grupo)

def add_poly_plate(slot, pts_xz, y, tex, bone, grupo, depth=2.4, tilt_y=0.0):
    front = [np.array([x, y-depth+tilt_y*(z-pts_xz[0][1]), z], float) for x, z in pts_xz]
    back = [np.array([x, y+tilt_y*(z-pts_xz[0][1]), z], float) for x, z in pts_xz]
    xs = [q[0] for q in pts_xz]; zs = [q[1] for q in pts_xz]
    def uv(q):
        return ((q[0]-min(xs))/max(max(xs)-min(xs),1e-6),
                1-(q[2]-min(zs))/max(max(zs)-min(zs),1e-6))
    cen_f = np.mean(front, 0); cen_b = np.mean(back, 0)
    for k in range(len(pts_xz)):
        k2 = (k + 1) % len(pts_xz)
        for tri_pts in [(cen_f, front[k], front[k2]), (cen_b, back[k2], back[k]),
                        (front[k], back[k], back[k2]), (front[k], back[k2], front[k2])]:
            add_tri(slot, tri_pts, [uv(q) for q in tri_pts], tex, rigid(bone), grupo)

def add_side_plate(slot, x, pts_yz, tex, bone, grupo):
    for sgn in (0, 2.4 if x > 0 else -2.4):
        pts3 = [np.array([x+sgn, y, z], float) for y, z in pts_yz]
        cen = np.mean(pts3, 0)
        ys = [q[0] for q in pts_yz]; zs = [q[1] for q in pts_yz]
        def uv2(q):
            return ((q[1]-min(ys))/max(max(ys)-min(ys),1e-6),
                    1-(q[2]-min(zs))/max(max(zs)-min(zs),1e-6))
        for k in range(len(pts3)):
            k2 = (k + 1) % len(pts3)
            tri = [cen, pts3[k], pts3[k2]]
            add_tri(slot, tri, [uv2(q) for q in tri], tex, rigid(bone), grupo)

def add_prism_xy(slot, pts_xy, z0, z1, tex, bone, grupo):
    bot = [np.array([x, y, z0], float) for x, y in pts_xy]
    top = [np.array([x, y, z1], float) for x, y in pts_xy]
    cen_t = np.mean(top, 0)
    for k in range(len(pts_xy)):
        k2 = (k + 1) % len(pts_xy)
        for tri_pts in [(cen_t, top[k], top[k2]), (bot[k], top[k], top[k2]),
                        (bot[k], top[k2], bot[k2])]:
            add_tri(slot, tri_pts, [(0.2,0.2),(0.8,0.2),(0.5,0.8)], tex, rigid(bone), grupo)

# --- capa separada (malla propia en slot pecho; pesos Spine1->Pelvis) ---
rows, cols = 10, 9; grid = []
for i in range(rows):
    t = i / (rows - 1); row = []
    for j in range(cols):
        u = j / (cols - 1)
        x = (u-0.5) * (25 + 21*t) * (0.9 + 0.1*math.sin(math.pi*t))
        y = 14 + 6*math.sin(math.pi*u) + 13*t + 4.5*math.sin(u*12.6 + t*3)
        z = Z*(0.87 - 0.58*t) - (14*(1-abs(u-0.5)*2) if t > 0.85 else 0) \
            + 8*abs(u-0.5)*t - 10*abs(u-0.5)*max(0, 1-t*3)
        row.append([x, y, z])
    grid.append(row)
for i in range(rows - 1):
    for j in range(cols - 1):
        quad = [grid[i][j], grid[i][j+1], grid[i+1][j+1], grid[i+1][j]]
        ts = [i/(rows-1), i/(rows-1), (i+1)/(rows-1), (i+1)/(rows-1)]
        uvs = [(j/(cols-1), i/(rows-1)), ((j+1)/(cols-1), i/(rows-1)),
               ((j+1)/(cols-1), (i+1)/(rows-1)), (j/(cols-1), (i+1)/(rows-1))]
        for tri in [(0,1,2), (0,2,3)]:
            joints = []
            for k in tri:
                w = min(max((ts[k] - 0.25) / 0.6, 0.0), 1.0)  # abajo sigue pelvis
                joints.append(((SPINE1, 1-w), (PELVIS, w)))
            add_tri('pecho', [quad[k] for k in tri], [uvs[k] for k in tri],
                    'capa_carmesi', joints, 'capa_separada')

# --- gemas pecho/cintura + filigrana V + cinturon ---
add_plate('pecho', 0, front_y(Z*0.72)+2, Z*0.72, 5.5, 9, 'gema_turquesa', SPINE1, 'gema_pecho', 3)
add_plate('pecho', 0, front_y(Z*0.50)+2, Z*0.50, 4, 6.5, 'gema_turquesa', PELVIS, 'gema_cintura', 3)
for sx in (-1, 1):
    add_tube('pecho', [(sx*3, front_y(Z*0.76)+0.5, Z*0.76),
                       (sx*13, front_y(Z*0.70, sx*13)+0.5, Z*0.70),
                       (sx*17, front_y(Z*0.63, sx*17)+0.5, Z*0.63)], 0.85, 0.85,
             'dorado', SPINE1, 'filigrana_pecho')
    add_tube('pecho', [(sx*2, front_y(Z*0.60)+0.5, Z*0.60),
                       (sx*12, front_y(Z*0.565, sx*12)+0.5, Z*0.565)], 0.9, 0.9,
             'dorado', SPINE, 'filigrana_pecho')
add_tube('pecho', [(-19, front_y(Z*0.555)+1, Z*0.555), (0, front_y(Z*0.545)+0.5, Z*0.545),
                   (19, front_y(Z*0.555)+1, Z*0.555)], 1.5, 1.5, 'dorado', PELVIS, 'cinturon')

# --- faldon de placas 3 niveles (centro pelvis, laterales muslo, trasero pelvis) ---
for tier, (zt, zb, wc, ws) in enumerate([(0.545,0.44,10,13), (0.478,0.372,9,12), (0.41,0.305,7.5,10.5)]):
    y = front_y(Z*zt) + 3.5 - tier*1.6
    add_poly_plate('pecho', [(-wc,Z*zt),(wc,Z*zt),(wc*0.8,Z*(zt+zb)/2),(0,Z*zb),(-wc*0.8,Z*(zt+zb)/2)],
                   y, 'placa_carmesi' if tier == 1 else 'placa_marfil', PELVIS,
                   'faldon_centro', 2.6, tilt_y=0.16)
    for sx in (-1, 1):
        x0, x1 = sx*(wc-1), sx*(wc+ws)
        pts = [(x0,Z*zt),(x1,Z*(zt-0.015)),(x1-sx*2,Z*(zb+0.045)),(sx*(wc+ws*0.45),Z*zb),(x0+sx*1,Z*(zb+0.05))]
        add_poly_plate('pecho', pts, y+2.2, 'placa_marfil',
                       side_bone(sx, L_THIGH, R_THIGH), 'faldon_lateral', 2.4, tilt_y=0.16)
        add_poly_plate('pecho', pts, 15.5+tier*1.2,
                       'placa_marfil' if tier % 2 == 0 else 'placa_carmesi', PELVIS,
                       'faldon_trasero', 2.4)
    add_poly_plate('pecho', [(-wc,Z*zt),(wc,Z*zt),(wc*0.82,Z*(zt+zb)/2),(0,Z*zb),(-wc*0.82,Z*(zt+zb)/2)],
                   16.5+tier*1.2, 'placa_carmesi' if tier % 2 == 0 else 'placa_marfil',
                   PELVIS, 'faldon_trasero', 2.6)
for sx in (-1, 1):
    add_side_plate('pecho', sx*23, [(-13,Z*0.53),(11,Z*0.53),(13,Z*0.42),(0,Z*0.335),(-14,Z*0.42)],
                   'placa_marfil', side_bone(sx, L_THIGH, R_THIGH), 'faldon_lateral_yz')

# --- hombreras 3 capas por hombro (UpperArm) + borde dorado + gema + lateral YZ ---
for sx in (-1, 1):
    bone = side_bone(sx, L_UPPER, R_UPPER)
    for i, (zt, zb, xin, xout) in enumerate([(0.885,0.82,15,37), (0.848,0.782,17,40), (0.81,0.745,19,39)]):
        y = front_y(Z*zt, sx*28) + 4.5 - i*1.8
        add_poly_plate('pecho', [(sx*xin,Z*zt),(sx*(xout-7),Z*(zt+0.014)),(sx*xout,Z*(zt-0.035)),
                                 (sx*(xout-9),Z*zb),(sx*(xin+5),Z*(zb+0.012))],
                       y, 'placa_marfil', bone, 'hombrera_3capas', 3.0, tilt_y=0.10)
    add_tube('pecho', [(sx*17, front_y(Z*0.885, sx*28)+1, Z*0.885),
                       (sx*34, front_y(Z*0.885, sx*28)+1, Z*0.897),
                       (sx*41, front_y(Z*0.86, sx*28)+2, Z*0.855)], 1.1, 0.7,
             'dorado', bone, 'hombrera_borde')
    add_plate('pecho', sx*29, front_y(Z*0.815, sx*29)-0.5, Z*0.815, 3.6, 5.4,
              'gema_turquesa', bone, 'hombrera_gema', 2.6)
    add_side_plate('pecho', sx*35, [(-11,Z*0.875),(10,Z*0.875),(12,Z*0.80),(0,Z*0.745),(-12,Z*0.80)],
                   'placa_marfil', bone, 'hombrera_lateral_yz')

# --- manos con dedos (Hand) ---
for sx in (-1, 1):
    band = allpts[(np.sign(allpts[:,0]) == sx) & (np.abs(allpts[:,0]) > 26)
                  & (allpts[:,2] > Z*0.38) & (allpts[:,2] < Z*0.54)]
    hx = float(np.median(band[:,0])) if len(band) else sx*36
    hy = float(np.median(band[:,1])) if len(band) else 0
    hz = float(band[:,2].min()) if len(band) else Z*0.44
    bone = side_bone(sx, L_HAND, R_HAND)
    print('mano', sx, 'centro', round(hx,1), round(hy,1), round(hz,1), 'hueso', bone)
    add_poly_plate('guantes', [(hx-4.2,hz+7),(hx+4.2,hz+7),(hx+3.8,hz-1),(hx-3.8,hz-1)],
                   hy+2.6, 'piel', bone, 'mano_palma', 3.4)
    for fi, off in enumerate([-3.1, -1.05, 1.05, 3.1]):
        ln = 8.5 - abs(fi-1.5)*1.1
        add_tube('guantes', [(hx+off, hy-0.5, hz-0.5), (hx+off*1.12, hy-1.2, hz-ln*0.55),
                             (hx+off*1.2, hy-0.6, hz-ln)], 1.05, 0.72, 'piel', bone, 'mano_dedos')
    add_tube('guantes', [(hx-sx*3.8, hy-0.5, hz+3.5), (hx-sx*6.2, hy-1.4, hz-0.5),
                         (hx-sx*6.6, hy-0.8, hz-4.2)], 1.15, 0.8, 'piel', bone, 'mano_pulgar')

# --- botas: puntera + suela + cana + talon ---
for sx in (-1, 1):
    band = allpts[(np.sign(allpts[:,0]) == sx) & (allpts[:,2] < Z*0.16)]
    bx = float(np.median(band[:,0])) if len(band) else sx*13
    foot = side_bone(sx, L_FOOT, R_FOOT); calf = side_bone(sx, L_CALF, R_CALF)
    print('bota', sx, 'cx', round(bx,1), 'pie', foot, 'cana', calf)
    add_prism_xy('botas', [(bx-7.5,-6),(bx+7.5,-6),(bx+8.5,-18),(bx+5,-26),(bx-5,-26),(bx-8.5,-18)],
                 0.5, 7.5, 'placa_marfil', foot, 'bota_puntera')
    add_prism_xy('botas', [(bx-8.5,9),(bx+8.5,9),(bx+9,-18),(bx+5.5,-27),(bx-5.5,-27),(bx-9,-18)],
                 0.0, 2.2, 'oscuro', foot, 'bota_suela')
    add_poly_plate('botas', [(bx-7,Z*0.20),(bx+7,Z*0.20),(bx+6,Z*0.085),(bx,Z*0.045),(bx-6,Z*0.085)],
                   front_y(Z*0.15, bx)+3.2, 'placa_marfil', calf, 'bota_cana', 2.6)
    add_prism_xy('botas', [(bx-6.5,4),(bx+6.5,4),(bx+7,18),(bx-7,18)], 0.0, 20.0,
                 'placa_marfil', foot, 'bota_talon')
    add_tube('botas', [(bx-7, front_y(Z*0.20, bx)+0.8, Z*0.20),
                       (bx, front_y(Z*0.205, bx)+0.4, Z*0.208),
                       (bx+7, front_y(Z*0.20, bx)+0.8, Z*0.20)], 0.9, 0.9,
             'dorado', calf, 'bota_borde')

for slot in TRIS:
    from collections import Counter
    print(slot, 'tris', len(TRIS[slot]), dict(Counter(t[5] for t in TRIS[slot])))

# ---------------- GLB writer ----------------
class Builder:
    def __init__(self):
        self.bin = bytearray(); self.views = []; self.accessors = []
    def add(self, arr, typ, comp=5126, minmax=False):
        arr = np.asarray(arr)
        raw = arr.astype({5126:'<f4', 5123:'<u2', 5125:'<u4', 5121:'<u1'}[comp]).tobytes()
        while len(self.bin) % 4: self.bin.append(0)
        off = len(self.bin); self.bin += raw
        self.views.append({'buffer': 0, 'byteOffset': off, 'byteLength': len(raw)})
        a = {'bufferView': len(self.views)-1, 'componentType': comp,
             'count': int(arr.shape[0]), 'type': typ}
        if minmax:
            a['min'] = [float(x) for x in arr.min(0)]; a['max'] = [float(x) for x in arr.max(0)]
        self.accessors.append(a)
        return len(self.accessors) - 1
    def add_bytes(self, raw):
        while len(self.bin) % 4: self.bin.append(0)
        off = len(self.bin); self.bin += raw
        self.views.append({'buffer': 0, 'byteOffset': off, 'byteLength': len(raw)})
        return len(self.views) - 1

def quat_mul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return (aw*bx + ax*bw + ay*bz - az*by,
            aw*by - ax*bz + ay*bw + az*bx,
            aw*bz + ax*by - ay*bx + az*bw,
            aw*bw - ax*bx - ay*by - az*bz)
C_QUAT = (-math.sin(math.pi/4), 0, 0, math.cos(math.pi/4))      # Rx(-90): (x,y,z)MU->(x,z,-y)glTF
C_QUAT_INV = (math.sin(math.pi/4), 0, 0, math.cos(math.pi/4))
def mu_pos_to_gltf(p):
    return (p[0], p[2], -p[1])
def mu_quat_to_gltf(q):
    return quat_mul(quat_mul(C_QUAT, q), C_QUAT_INV)
def quat_m(q):
    x, y, z, w = q
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
                     [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                     [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])

PLAYER = parse_bmd(os.path.join(DATA, 'Player', 'player.bmd'))

def build_glb(slot, hdk_file, out_path):
    """GLB slot: huesos BMD HDK (contrato) + rig extra espejo + clips player.bmd."""
    _, hdk_bones = parse_bmd_full(os.path.join(DATA, 'Player', hdk_file))
    assert len(hdk_bones) == 51
    tris = TRIS[slot]
    used = sorted({b for t in tris for v in t[4] for b, w in v if w > 0})
    # ancestros de usados (para clips)
    anim_bones = set(used)
    for b in used:
        p = hdk_bones[b]['parent']
        while p >= 0:
            anim_bones.add(p); p = hdk_bones[p]['parent']
    anim_bones = sorted(b for b in anim_bones if not hdk_bones[b]['dummy'] and b != 1)  # Footsteps: sin uso
    B = Builder(); nodes = []
    mu_root = len(nodes)
    nodes.append({'name': 'mu_root',
                  'rotation': [-0.7071067811865476, 0, 0, 0.7071067811865476], 'children': []})
    bmd_node = []
    for bone in hdk_bones:
        n = {'name': bone['name']}
        if not bone['dummy']:
            n['translation'] = [float(x) for x in bone['pos']]
            n['rotation'] = [float(x) for x in euler_quat(bone['rot'])]
        bmd_node.append(len(nodes)); nodes.append(n)
    for i, bone in enumerate(hdk_bones):
        p = bone['parent']
        if p >= 0:
            nodes[bmd_node[p]].setdefault('children', []).append(bmd_node[i])
        else:
            nodes[mu_root]['children'].append(bmd_node[i])
    # rig extra espejo en espacio glTF
    extra_node = []
    for bone in hdk_bones:
        n = {'name': 'dripus_' + bone['name']}
        if not bone['dummy']:
            n['translation'] = [float(x) for x in mu_pos_to_gltf(bone['pos'])]
            n['rotation'] = [float(x) for x in mu_quat_to_gltf(euler_quat(bone['rot']))]
        extra_node.append(len(nodes)); nodes.append(n)
    extra_roots = []
    for i, bone in enumerate(hdk_bones):
        p = bone['parent']
        if p >= 0:
            nodes[extra_node[p]].setdefault('children', []).append(extra_node[i])
        else:
            extra_roots.append(extra_node[i])
    # mundo rest extra (glTF) para IBM
    world_g = {}
    def W(i):
        if i in world_g: return world_g[i]
        bone = hdk_bones[i]; M = np.eye(4)
        if not bone['dummy']:
            M[:3, :3] = quat_m(mu_quat_to_gltf(euler_quat(bone['rot'])))
            M[:3, 3] = mu_pos_to_gltf(bone['pos'])
        if bone['parent'] >= 0:
            M = W(bone['parent']) @ M
        world_g[i] = M
        return M
    # IBM por joint: huesos BMD (mundo MU accion 0, como adapt_glb) + extra (glTF)
    bmd_world = bone_world(hdk_bones)
    ibms = [np.linalg.inv(bmd_world[i]).T.flatten() for i in range(51)]
    ibms += [np.linalg.inv(W(i)).T.flatten() for i in range(51)]
    ibm_acc = B.add(np.array(ibms), 'MAT4')
    joint_order = bmd_node + extra_node  # skin: 0-50 BMD, 51-101 extra
    # materiales por textura usada
    mats_used = sorted({t[3] for t in tris})
    materials, images, textures, mat_index = [], [], [], {}
    for name in mats_used:
        buf = io.BytesIO(); TEX[name].save(buf, 'PNG')
        view = B.add_bytes(buf.getvalue())
        images.append({'bufferView': view, 'mimeType': 'image/png', 'name': name})
        textures.append({'source': len(images) - 1})
        mat_index[name] = len(materials)
        materials.append({'name': name, 'doubleSided': True,
                          'pbrMetallicRoughness': {'baseColorTexture': {'index': len(textures)-1},
                                                   'metallicFactor': 0.0, 'roughnessFactor': 0.9}})
    # mallas por (grupo, material): capa queda malla separada nombrada
    from collections import defaultdict
    groups = defaultdict(list)
    for t in tris:
        groups[(t[5], t[3])].append(t)
    meshes = []; mesh_nodes = []
    for (grupo, tex), gtris in sorted(groups.items()):
        pos, nor, uv, jt, wt = [], [], [], [], []
        for pts, uvs, n, _tex, joints, _g in gtris:
            for k in range(3):
                pos.append(mu_pos_to_gltf(pts[k]))
                nor.append(mu_pos_to_gltf(n))
                uv.append(uvs[k])
                (b1, w1), (b2, w2) = joints[k]
                jt.append([51 + b1, 51 + b2, 51 + b1, 51 + b1])
                wt.append([w1, w2, 0.0, 0.0])
        pos = np.array(pos); nor = np.array(nor)
        nor = nor / np.maximum(np.linalg.norm(nor, axis=1, keepdims=True), 1e-9)
        idx = np.arange(len(pos), dtype=np.uint32)
        meshes.append({'name': grupo, 'primitives': [{'attributes': {
            'POSITION': B.add(pos, 'VEC3', minmax=True),
            'NORMAL': B.add(nor, 'VEC3'),
            'TEXCOORD_0': B.add(np.array(uv), 'VEC2'),
            'JOINTS_0': B.add(np.array(jt), 'VEC4', comp=5123),
            'WEIGHTS_0': B.add(np.array(wt), 'VEC4')},
            'indices': B.add(idx.reshape(-1, 1), 'SCALAR', comp=5125),
            'material': mat_index[tex]}]})
        mesh_nodes.append(len(nodes))
        nodes.append({'name': 'LOD0_' + grupo, 'mesh': len(meshes) - 1, 'skin': 0,
                      'extras': {'lod': 0}})
    # clips exactos player.bmd + alias idle/walk/attack/die
    def clip(name, action):
        samplers, channels = [], []
        keys = PLAYER['actions'][action]['keys']
        times = np.array([[k * 0.04] for k in range(max(keys, 1))])
        time_acc = B.add(times, 'SCALAR', minmax=True)
        for b in anim_bones:
            ba = PLAYER['bones'][b]['actions'][action]
            if keys == 0 or not ba['pos']:
                continue
            raw = np.array(ba['pos'], float)
            if b == 0:  # Bip01: sin root motion horizontal (lo pone el objeto), queda el bob z
                raw[:, 0] = 0; raw[:, 1] = 0
            pos = np.array([mu_pos_to_gltf(p) for p in raw])
            rot = np.array([mu_quat_to_gltf(euler_quat(r)) for r in ba['rot']])
            # continuidad de signo quaternion
            for k in range(1, len(rot)):
                if np.dot(rot[k], rot[k-1]) < 0:
                    rot[k] = -rot[k]
            samplers.append({'input': time_acc, 'output': B.add(pos, 'VEC3'),
                             'interpolation': 'LINEAR'})
            channels.append({'sampler': len(samplers)-1,
                             'target': {'node': extra_node[b], 'path': 'translation'}})
            samplers.append({'input': time_acc, 'output': B.add(rot, 'VEC4'),
                             'interpolation': 'LINEAR'})
            channels.append({'sampler': len(samplers)-1,
                             'target': {'node': extra_node[b], 'path': 'rotation'}})
        return {'name': name, 'samplers': samplers, 'channels': channels}
    # clips exactos acciones nucleo (stop/walk/run/attack/skills/muerte);
    # el resto se mapea idle/walk/attack en ModelFiles (rangos piloto)
    animations = [clip(f'action{a:02d}', a) for a in list(range(76)) + [237, 238]]
    animations += [clip('idle', 4), clip('walk', 17), clip('attack', 38), clip('die', 237)]
    out = {'asset': {'version': '2.0', 'generator': 'dripus arte-offline-20261221'},
           'scene': 0,
           'scenes': [{'name': 'dripus', 'nodes': [mu_root] + extra_roots + mesh_nodes}],
           'nodes': nodes, 'meshes': meshes, 'materials': materials,
           'images': images, 'textures': textures,
           'skins': [{'name': 'dripus_skin', 'skeleton': mu_root,
                      'joints': joint_order, 'inverseBindMatrices': ibm_acc}],
           'animations': animations,
           'accessors': B.accessors, 'bufferViews': B.views,
           'buffers': [{'byteLength': len(B.bin)}]}
    js = json.dumps(out).encode()
    js += b' ' * ((4 - len(js) % 4) % 4)
    binb = bytes(B.bin); binb += b'\0' * ((4 - len(binb) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(binb)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, total))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(binb), 0x004E4942)); f.write(binb)
    print(out_path, total, 'bytes, mallas', len(meshes), 'clips', len(animations),
          'huesos anim', len(anim_bones), 'usados', used)
    return total

if __name__ == '__main__':
    build_glb('pecho', 'HDK_ArmorMale01.bmd',
              os.path.join(OUT, 'Data', 'Item', 'shadow_pecho_v3.glb'))
    build_glb('guantes', 'HDK_GloveMale01.bmd',
              os.path.join(OUT, 'Data', 'Item', 'shadow_guantes_v3.glb'))
    build_glb('botas', 'HDK_BootMale01.bmd',
              os.path.join(OUT, 'Data', 'Item', 'shadow_botas_v3.glb'))
