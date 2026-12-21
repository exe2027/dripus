#!/usr/bin/env python3
"""Simula skinning offline de los GLB Shadow v3: rest identidad + pose
walk (action17) e idle (action04) a mitad de clip. Render frente pose walk.
Sin cliente MuMain."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_glb import load_glb, acc, tris_of, render

HERE = os.path.dirname(os.path.abspath(__file__))
OVERLAY = os.path.join(HERE, '..', 'overlay', 'Data', 'Item')
FILES = ['shadow_pecho_v3.glb', 'shadow_guantes_v3.glb', 'shadow_botas_v3.glb']

def quat_m(q):
    x, y, z, w = q
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
                     [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                     [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])

def node_local(j, i, clip=None, key=None):
    n = j['nodes'][i]
    t = np.array(n.get('translation', [0,0,0]), float)
    q = np.array(n.get('rotation', [0,0,0,1]), float)
    return t, q

def posed_tris(path, clip_name, phase=0.5):
    j, buf = load_glb(path)
    par = {}
    for i, n in enumerate(j['nodes']):
        for c in n.get('children', []):
            par[c] = i
    # locales con clip aplicado (interpola entre claves por fase)
    locals_ = {}
    for i in range(len(j['nodes'])):
        locals_[i] = list(node_local(j, i))
    if clip_name:
        anim = next(a for a in j['animations'] if a['name'] == clip_name)
        for ch in anim['channels']:
            s = anim['samplers'][ch['sampler']]
            times = acc(j, buf, s['input']).flatten()
            vals = acc(j, buf, s['output'])
            t = phase * times[-1] if len(times) > 1 else times[0]
            k = int(np.searchsorted(times, t))
            k = min(max(k, 1), len(times) - 1) if len(times) > 1 else 0
            if len(times) > 1:
                f = (t - times[k-1]) / max(times[k] - times[k-1], 1e-9)
                v = vals[k-1] * (1-f) + vals[k] * f
            else:
                v = vals[0]
            node = ch['target']['node']
            if ch['target']['path'] == 'translation':
                locals_[node][0] = v
            else:
                locals_[node][1] = v / np.linalg.norm(v)
    world = {}
    def W(i):
        if i in world: return world[i]
        t, q = locals_[i]
        M = np.eye(4); M[:3,:3] = quat_m(q); M[:3,3] = t
        if i in par:
            M = W(par[i]) @ M
        world[i] = M
        return M
    joints = j['skins'][0]['joints']
    ibm = acc(j, buf, j['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4)
    # IBM guardada column-major: acc la lee row-major -> transponer
    ibm = np.transpose(ibm, (0, 2, 1))
    skin_m = [W(joints[i]) @ ibm[i] for i in range(len(joints))]
    out = []
    base = tris_of(path)
    # reconstruir con posiciones posadas por primitiva en mismo orden que tris_of
    ti = 0
    for m in j['meshes']:
        for pr in m['primitives']:
            pos = acc(j, buf, pr['attributes']['POSITION'])
            jt = acc(j, buf, pr['attributes']['JOINTS_0']).astype(int)
            wt = acc(j, buf, pr['attributes']['WEIGHTS_0'])
            posed = np.zeros_like(pos)
            for v in range(len(pos)):
                p = np.array([*pos[v], 1.0])
                acc_p = np.zeros(4)
                for k in range(4):
                    if wt[v, k] > 0:
                        acc_p += wt[v, k] * (skin_m[jt[v, k]] @ p)
                posed[v] = acc_p[:3]
            idx = acc(j, buf, pr['indices']).flatten().astype(int).reshape(-1, 3)
            for tri in idx:
                _, uvs, nrm, tex = base[ti]; ti += 1
                out.append((posed[tri], uvs, nrm, tex))
    return out

def bbox(tris):
    pts = np.vstack([t[0] for t in tris])
    return pts.min(0).round(1), pts.max(0).round(1), bool(np.isfinite(pts).all())

if __name__ == '__main__':
    for clip in (None, 'action04', 'action17', 'action38'):
        tris = []
        for f in FILES:
            tris += posed_tris(os.path.join(OVERLAY, f), clip)
        print(clip or 'rest', 'bbox', bbox(tris), 'tris', len(tris))
    # render frente walk + idle
    panels = []
    for clip, label in [('action04', 'SHADOW v3 GLB idle frente'),
                        ('action17', 'SHADOW v3 GLB walk frente'),
                        ('action17', 'SHADOW v3 GLB walk perfil')]:
        tris = []
        for f in FILES:
            tris += posed_tris(os.path.join(OVERLAY, f), clip)
        view = 'perfil' if 'perfil' in label else 'frente'
        panels.append((label, render(tris, view)))
    W = sum(p[1].width for p in panels); H = panels[0][1].height + 20
    comp = Image.new('RGB', (W, H), (18,18,22)); d = ImageDraw.Draw(comp); x = 0
    for label, im in panels:
        comp.paste(im, (x, 20)); d.text((x+6, 5), label, fill=(255,255,120)); x += im.width
    out = os.path.join(HERE, '..', 'renders', 'shadow-v3-glb-poses.jpg')
    comp.save(out, quality=90)
    print(out)
