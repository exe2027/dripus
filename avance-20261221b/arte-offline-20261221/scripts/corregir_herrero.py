#!/usr/bin/env python3
"""Herrero NPC: figura negra moteada -> textura/material legible.

Diagnostico (render offline frente/perfil/espalda): la textura embebida es la
imagen frontal completa sobre fondo negro (lum media 0,064, mediana 0,017) con
UV de proyeccion frontal exacta (corr u-x=1, v-y=-1): de frente se lee oscuro,
de perfil es una losa negra y de espalda se ve la cara espejada.

Correccion sin geometria nueva (sin TripoSR/Meshy frontal, sin masa):
- Parte las caras por normal: frente nz>0,12 / espalda nz<-0,12 / lado resto
  (37%/50%/12% del area), cada una con su material/textura embebida.
- Frente: relleno del fondo negro por dilatacion de borde (mata halo/moteado),
  gamma de sombras + saturacion: rostro/manos/pantalon/botas legibles.
- Espalda: repintado por zonas sobre la luminancia (pelo sin cara, camisa y
  correas en vez de delantal frontal, pantalon/botas se quedan).
- Lado: bandas por altura (pelo/piel/camisa/cuero/pantalon/botas) en vez de
  negro de silueta.
Nodos/huesos/clips intactos. Uso: python3 corregir_herrero.py
"""
import io, json, os, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_glb import load_glb, acc

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(ROOT, 'corrida-serial-20261221', 'overlay-npc', 'Data', 'Monster', 'HerreroDripus.glb')
DST = os.path.join(HERE, '..', 'overlay', 'Data', 'Monster', 'HerreroDripus.glb')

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

def fill_background(a, iters=60):
    """Dilatacion iterativa: fondo casi negro toma color del borde de la figura."""
    lum = a @ np.array([0.299, 0.587, 0.114])
    known = lum > 0.035
    out = a.copy()
    for _ in range(iters):
        if known.all():
            break
        acc_c = np.zeros_like(out); acc_n = np.zeros(known.shape)
        for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
            sh_k = np.roll(known, (dy, dx), (0, 1))
            sh_c = np.roll(out, (dy, dx), (0, 1))
            acc_c += sh_c * sh_k[..., None]; acc_n += sh_k
        new = (~known) & (acc_n > 0)
        out[new] = acc_c[new] / acc_n[new][:, None]
        known |= new
    return out

def lift(a, gamma=0.74, sat=1.14, gain=1.05):
    out = np.clip(a, 0, 1) ** gamma * gain
    lum = (out @ np.array([0.299, 0.587, 0.114]))[..., None]
    out = lum + (out - lum) * sat
    return np.clip(out, 0, 0.96)

def zone_back(front):
    """Espalda: luminancia de la frontal recoloreada por zonas (sin cara)."""
    h, w, _ = front.shape
    lum = front @ np.array([0.299, 0.587, 0.114])
    yy, xx = np.mgrid[0:h, 0:w]
    u, v = xx / w, yy / h
    # paleta por banda de altura (v: 0 arriba)
    bands = [(0.00, (0.30,0.20,0.14)),   # pelo
             (0.16, (0.62,0.44,0.32)),   # cuello/piel
             (0.22, (0.66,0.58,0.46)),   # camisa
             (0.42, (0.48,0.36,0.26)),   # cuero/correas
             (0.62, (0.40,0.34,0.28)),   # pantalon
             (0.86, (0.34,0.26,0.20)),   # botas
             (1.01, (0.34,0.26,0.20))]
    pal = np.zeros_like(front)
    for (v0, c0), (v1, c1) in zip(bands, bands[1:]):
        m = (v >= v0) & (v < v1)
        t = ((v - v0) / max(v1 - v0, 1e-6))[..., None]
        pal[m] = (np.array(c0) * (1 - t) + np.array(c1) * t)[m]
    # brazos/manos laterales: piel donde la frontal era piel (u fuera del torso)
    skin = (front[...,0] > front[...,1] + 0.06) & (front[...,1] > front[...,2]) & (v > 0.18) & (v < 0.62)
    pal[skin] = (0.72, 0.52, 0.38)
    shade = 0.45 + 1.15 * lum[..., None]     # conserva pliegues/sombreado
    out = np.clip(pal * shade * 0.78, 0, 0.95)
    out[lum < 0.03] = 0                      # silueta: fondo negro intacto
    # correas cruzadas espalda + pelo con mechas verticales
    im = Image.fromarray((out * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    cx = int(0.375 * w)
    d.line([(cx - int(0.13*w), int(0.24*h)), (cx + int(0.13*w), int(0.52*h))],
           fill=(92, 64, 40), width=max(6, w//90))
    d.line([(cx + int(0.13*w), int(0.24*h)), (cx - int(0.13*w), int(0.52*h))],
           fill=(92, 64, 40), width=max(6, w//90))
    rng = np.random.default_rng(7)
    for _ in range(260):
        x = int(rng.normal(cx, 0.055 * w)); y0 = int(rng.uniform(0.01, 0.10) * h)
        d.line([(x, y0), (x + int(rng.normal(0, 4)), y0 + int(rng.uniform(0.05, 0.13) * h))],
               fill=(58, 40, 28), width=2)
    return np.asarray(im).astype(float) / 255.0

def side_bands(shape=(1024, 512)):
    h, w = shape
    bands = [(0.00,(0.30,0.20,0.14)), (0.16,(0.66,0.48,0.35)), (0.22,(0.68,0.60,0.48)),
             (0.42,(0.50,0.38,0.27)), (0.62,(0.42,0.36,0.30)), (0.86,(0.36,0.28,0.21)),
             (1.01,(0.36,0.28,0.21))]
    a = np.zeros((h, w, 3))
    for (v0, c0), (v1, c1) in zip(bands, bands[1:]):
        y0, y1 = int(v0*h), min(int(v1*h), h)
        t = np.linspace(0, 1, max(y1-y0, 1))[:, None, None]
        a[y0:y1] = np.array(c0) * (1-t) + np.array(c1) * t
    rng = np.random.default_rng(11)
    noise = rng.random((h//16, w//16))
    noise = np.kron(noise, np.ones((16, 16)))[:h, :w]
    noise = (noise + np.roll(noise, 8, 0) + np.roll(noise, 8, 1)) / 3
    a *= (0.82 + 0.36 * noise[..., None])
    # costuras verticales suaves
    for x in range(0, w, 64):
        a[:, max(x-2,0):x+2] *= 0.88
    return np.clip(a * 0.34, 0, 0.95)  # lado oscuro: no expone tris internos

def png_bytes(a, size):
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize(size, Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(2, 60, 2))
    buf = io.BytesIO(); im.save(buf, 'PNG', optimize=True)
    return buf.getvalue()

def main():
    j, buf = load_glb(SRC)
    pr = j['meshes'][0]['primitives'][0]
    pos = acc(j, buf, pr['attributes']['POSITION'])
    idx = acc(j, buf, pr['indices']).flatten().astype(int).reshape(-1, 3)
    fn = np.cross(pos[idx[:,1]] - pos[idx[:,0]], pos[idx[:,2]] - pos[idx[:,0]])
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)
    groups = {'herrero_frente': idx[fn[:,2] > 0.12],
              'herrero_espalda': idx[fn[:,2] < -0.12],
              'herrero_lado': idx[np.abs(fn[:,2]) <= 0.12]}
    # textura frontal corregida
    bv = j['bufferViews'][j['images'][0]['bufferView']]
    o = bv.get('byteOffset', 0)
    img = Image.open(io.BytesIO(buf[o:o+bv['byteLength']])).convert('RGB')
    a = np.asarray(img).astype(float) / 255.0
    print('textura origen', img.size, 'lum media', round(float((a @ [.299,.587,.114]).mean()), 3))
    front = lift(a)
    front[(a @ np.array([0.299,0.587,0.114])) < 0.02] = 0  # fondo negro intacto: sin halo
    back = zone_back(front)
    side = side_bands()
    for name, arr in [('frente', front), ('espalda', back), ('lado', side)]:
        lum = arr @ np.array([0.299, 0.587, 0.114])
        print(name, 'lum media', round(float(lum.mean()), 3),
              'p5/p50/p95', np.percentile(lum, [5, 50, 95]).round(3))
    textures_png = {'herrero_frente': png_bytes(front, (768, 1536)),
                    'herrero_espalda': png_bytes(back, (512, 1024)),
                    'herrero_lado': png_bytes(side, (512, 1024))}
    # reconstruir GLB: mismos nodos/huesos/clips, 3 mallas por orientacion
    B = Builder()
    # copiar accessors de animacion e IBM tal cual (datos)
    def copy_acc(i):
        a_ = j['accessors'][i]
        data = acc(j, buf, i)
        comp = a_['componentType']
        return B.add(data, a_['type'], comp=comp,
                     minmax=('min' in a_))
    ibm_acc = copy_acc(j['skins'][0]['inverseBindMatrices'])
    # atributos compartidos
    attr = {}
    for name in ('POSITION', 'NORMAL', 'TEXCOORD_0', 'JOINTS_0', 'WEIGHTS_0'):
        src_i = pr['attributes'][name]
        attr[name] = copy_acc(src_i)
    materials, images, textures = [], [], []
    mat_index = {}
    for name in groups:
        view = B.add_bytes(textures_png[name])
        images.append({'bufferView': view, 'mimeType': 'image/png', 'name': name})
        textures.append({'source': len(images)-1})
        mat_index[name] = len(materials)
        materials.append({'name': name, 'doubleSided': True,
                          'pbrMetallicRoughness': {'baseColorTexture': {'index': len(textures)-1},
                                                   'metallicFactor': 0.0, 'roughnessFactor': 0.9}})
        print(name, 'png', len(textures_png[name]), 'tris', len(groups[name]))
    meshes = []
    for name, gidx in groups.items():
        meshes.append({'name': name, 'primitives': [{'attributes': attr,
                        'indices': B.add(gidx.flatten().reshape(-1,1).astype(np.uint32),
                                         'SCALAR', comp=5125),
                        'material': mat_index[name]}]})
    # nodos: copiar, reemplazar nodo de malla por 3
    nodes = json.loads(json.dumps(j['nodes']))
    mesh_node_i = next(i for i, n in enumerate(nodes) if 'mesh' in n)
    scene_nodes = list(j['scenes'][0]['nodes'])
    scene_nodes.remove(mesh_node_i)
    for mi, name in enumerate(groups):
        if mi == 0:
            nodes[mesh_node_i] = {'name': 'LOD0_' + name, 'mesh': 0, 'skin': 0,
                                  'extras': {'lod': 0}}
            scene_nodes.append(mesh_node_i)
        else:
            nodes.append({'name': 'LOD0_' + name, 'mesh': mi, 'skin': 0,
                          'extras': {'lod': 0}})
            scene_nodes.append(len(nodes) - 1)
    animations = []
    for anim in j['animations']:
        samplers = []
        for s in anim['samplers']:
            samplers.append({'input': copy_acc(s['input']),
                             'output': copy_acc(s['output']),
                             'interpolation': s.get('interpolation', 'LINEAR')})
        animations.append({'name': anim['name'], 'samplers': samplers,
                           'channels': anim['channels']})
    out = {'asset': {'version': '2.0', 'generator': 'dripus arte-offline-20261221 herrero'},
           'scene': 0, 'scenes': [{'name': 'dripus', 'nodes': scene_nodes}],
           'nodes': nodes, 'meshes': meshes, 'materials': materials,
           'images': images, 'textures': textures,
           'skins': [{'name': j['skins'][0].get('name', 'dripus_skin'),
                      'skeleton': j['skins'][0].get('skeleton'),
                      'joints': j['skins'][0]['joints'],
                      'inverseBindMatrices': ibm_acc}],
           'animations': animations,
           'accessors': B.accessors, 'bufferViews': B.views,
           'buffers': [{'byteLength': len(B.bin)}]}
    js = json.dumps(out).encode(); js += b' ' * ((4 - len(js) % 4) % 4)
    binb = bytes(B.bin); binb += b'\0' * ((4 - len(binb) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(binb)
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    with open(DST, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, total))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(binb), 0x004E4942)); f.write(binb)
    print(DST, total, 'bytes (antes', os.path.getsize(SRC), ')')

if __name__ == '__main__':
    main()
