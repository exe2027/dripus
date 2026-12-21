#!/usr/bin/env python3
"""Rasterizador offline de GLB (pose rest, posiciones bind) frente/perfil/espalda.
Espacio glTF: y arriba, frente +z (se verifica visualmente). Sin cliente."""
import io, json, struct, sys
import numpy as np
from PIL import Image, ImageDraw

DT = {5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: '<u1'}
NT = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

def load_glb(path):
    d = open(path, 'rb').read()
    ln = struct.unpack_from('<I', d, 12)[0]
    j = json.loads(d[20:20 + ln])
    off = 20 + ln
    bln = struct.unpack_from('<I', d, off)[0]
    return j, d[off + 8:off + 8 + bln]

def acc(j, buf, i):
    a = j['accessors'][i]; bv = j['bufferViews'][a['bufferView']]
    o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(buf, dtype=DT[a['componentType']],
                         count=a['count'] * NT[a['type']], offset=o
                         ).reshape(a['count'], NT[a['type']]).astype(float)

def tris_of(path):
    """[(pts3 glTF, uvs, normal3, PIL textura)] de todas las mallas LOD0."""
    j, buf = load_glb(path)
    texs = []
    for im in j.get('images', []):
        bv = j['bufferViews'][im['bufferView']]
        o = bv.get('byteOffset', 0)
        texs.append(Image.open(io.BytesIO(buf[o:o + bv['byteLength']])).convert('RGB'))
    out = []
    for m in j['meshes']:
        for pr in m['primitives']:
            pos = acc(j, buf, pr['attributes']['POSITION'])
            nor = acc(j, buf, pr['attributes']['NORMAL'])
            uv = acc(j, buf, pr['attributes']['TEXCOORD_0'])
            idx = acc(j, buf, pr['indices']).flatten().astype(int).reshape(-1, 3)
            mat = j['materials'][pr['material']] if 'material' in pr else {}
            bct = mat.get('pbrMetallicRoughness', {}).get('baseColorTexture')
            tex = texs[j['textures'][bct['index']]['source']] if bct else Image.new('RGB', (8, 8), (200, 200, 200))
            for tri in idx:
                out.append((pos[tri], uv[tri], nor[tri].mean(0), tex))
    return out

_TEXCACHE = {}
def render(tris, view, size=(440, 640), bbox=None):
    # frente: x->pantalla, profundidad +z cerca; perfil: z->pantalla (frente a la izq), +x cerca
    axes = {'frente': (0, 2, 1), 'perfil': (2, 0, -1), 'espalda': (0, 2, -1)}[view]
    ax, ad, sgn = axes
    allpts = np.vstack([t[0] for t in tris]) if bbox is None else bbox
    img = np.full((size[1], size[0], 3), (24, 24, 30), float)
    zbuf = np.full((size[1], size[0]), -1e18)
    lo = np.array([allpts[:, ax].min(), allpts[:, 1].min()])
    hi = np.array([allpts[:, ax].max(), allpts[:, 1].max()])
    scale = min((size[0] - 30) / max(hi[0] - lo[0], 1e-6), (size[1] - 30) / max(hi[1] - lo[1], 1e-6))
    cx = size[0] / 2 - (lo[0] + hi[0]) / 2 * scale * (1 if view != 'espalda' else -1)
    light = np.array([0.4, 0.7, 0.6]); light /= np.linalg.norm(light)
    for pts, uvs, nrm, tex in tris:
        xs = pts[:, ax] * scale * (1 if view != 'espalda' else -1) + cx
        xy = np.column_stack([xs, size[1] - 15 - (pts[:, 1] - lo[1]) * scale])
        depth = pts[:, ad] * sgn
        x0, x1 = int(max(xy[:, 0].min(), 0)), int(min(xy[:, 0].max() + 1, size[0]))
        y0, y1 = int(max(xy[:, 1].min(), 0)), int(min(xy[:, 1].max() + 1, size[1]))
        if x1 <= x0 or y1 <= y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
        (ax_, ay_), (bx, by), (cx_, cy_) = xy
        den = (by - cy_) * (ax_ - cx_) + (cx_ - bx) * (ay_ - cy_)
        if abs(den) < 1e-9:
            continue
        w0 = ((by - cy_) * (gx - cx_) + (cx_ - bx) * (gy - cy_)) / den
        w1 = ((cy_ - ay_) * (gx - cx_) + (ax_ - cx_) * (gy - cy_)) / den
        w2 = 1 - w0 - w1
        inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        if not inside.any():
            continue
        dep = w0 * depth[0] + w1 * depth[1] + w2 * depth[2]
        sub = zbuf[y0:y1, x0:x1]
        take = inside & (dep > sub)
        if not take.any():
            continue
        u = w0 * uvs[0][0] + w1 * uvs[1][0] + w2 * uvs[2][0]
        v = w0 * uvs[0][1] + w1 * uvs[1][1] + w2 * uvs[2][1]
        tarr = _TEXCACHE.get(id(tex))
        if tarr is None:
            tarr = np.asarray(tex).astype(float); _TEXCACHE[id(tex)] = tarr
        tx = np.clip((u % 1.0) * (tex.width - 1), 0, tex.width - 1).astype(int)
        ty = np.clip((v % 1.0) * (tex.height - 1), 0, tex.height - 1).astype(int)
        shade = 0.68 + 0.32 * max(float(nrm @ light) / (np.linalg.norm(nrm) + 1e-9), 0.0)
        img[y0:y1, x0:x1][take] = tarr[ty, tx][take] * shade
        sub[take] = dep[take]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

def sheet(paths_labels, out, bbox=None):
    panels = []
    for path, label in paths_labels:
        tris = tris_of(path)
        for view in ('frente', 'perfil', 'espalda'):
            panels.append((f'{label} {view}', render(tris, view, bbox=bbox)))
    W = sum(p[1].width for p in panels); H = panels[0][1].height + 20
    comp = Image.new('RGB', (W, H), (18, 18, 22)); d = ImageDraw.Draw(comp); x = 0
    for label, im in panels:
        comp.paste(im, (x, 20)); d.text((x + 6, 5), label, fill=(255, 255, 120)); x += im.width
    comp.save(out, quality=90)
    print(out, comp.size)

if __name__ == '__main__':
    sheet([(sys.argv[1], sys.argv[2])], sys.argv[3])
