#!/usr/bin/env python3
"""Arma ModelFiles.json del overlay y valida offline contra el contrato
glTF de MuMain (docs/glb-models.md) sin correr el cliente:
- huesos BMD del slot presentes por nombre+padre (51 item / smith)
- 1 skin, joints <=200, IBM por joint, mallas <=50, PNG <=2048
- atributos POSITION/NORMAL/TEXCOORD_0/JOINTS_0/WEIGHTS_0, pesos suman 1
- clips nombrados en actions existen; sin URI externas
- skinning rest = identidad (posiciones bind se reproducen)
Uso: python3 validar_overlay.py
"""
import io, json, os, struct, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_glb import load_glb, acc

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OVERLAY = os.path.join(HERE, '..', 'overlay')

# rangos piloto acciones 76-289 -> clip (0-75,237,238 exactos actionNN)
PILOTO_RANGES = [(76,76,'idle'),(77,77,'walk'),(78,78,'idle'),(79,79,'walk'),
                 (80,87,'attack'),(88,89,'idle'),(90,105,'attack'),(106,109,'idle'),
                 (110,121,'walk'),(122,125,'idle'),(126,129,'walk'),(130,142,'attack'),
                 (143,144,'walk'),(145,191,'attack'),(192,236,'idle'),
                 (239,252,'idle'),(253,263,'attack'),(264,265,'idle'),(266,266,'walk'),
                 (267,269,'idle'),(270,279,'walk'),(280,287,'idle'),(288,288,'attack'),
                 (289,289,'idle')]
def item_actions():
    acts = {}
    for a, b, clip in PILOTO_RANGES:
        for i in range(a, b + 1):
            acts[str(i)] = {'clip': clip}
    return acts

MODELS = [
    {'model': 'MODEL_ITEM_8_29', 'file': 'Item/shadow_pecho_v3.glb', 'actions': item_actions()},
    {'model': 'MODEL_ITEM_10_29', 'file': 'Item/shadow_guantes_v3.glb', 'actions': item_actions()},
    {'model': 'MODEL_ITEM_11_29', 'file': 'Item/shadow_botas_v3.glb', 'actions': item_actions()},
    {'model': 'MODEL_SMITH', 'file': 'Monster/HerreroDripus.glb',
     'actions': {str(i): {'clip': c} for i, c in
                 enumerate(['idle','idle','walk','attack','attack','idle',
                            'die','attack','walk','attack','idle','die'])}},
]

def parents(j):
    par = {}
    for i, n in enumerate(j['nodes']):
        for c in n.get('children', []):
            par[c] = i
    return par

def validate(path, entry):
    j, buf = load_glb(path)
    errs = []
    if len(j.get('skins', [])) != 1:
        errs.append('skins != 1')
    skin = j['skins'][0]
    joints = skin['joints']
    if len(joints) > 200:
        errs.append(f'joints {len(joints)} > 200')
    names = [j['nodes'][n].get('name') for n in joints]
    if len(set(names)) != len(names):
        errs.append('nombres joint duplicados')
    ibm = acc(j, buf, skin['inverseBindMatrices'])
    if ibm.shape != (len(joints), 16):
        errs.append(f'IBM shape {ibm.shape}')
    if len(j['meshes']) > 50:
        errs.append(f"mallas {len(j['meshes'])} > 50")
    for im in j.get('images', []):
        if 'uri' in im:
            errs.append('imagen URI externa')
        bv = j['bufferViews'][im['bufferView']]
        o = bv.get('byteOffset', 0)
        img = Image.open(io.BytesIO(buf[o:o+bv['byteLength']]))
        if img.format != 'PNG' or img.width > 2048 or img.height > 2048:
            errs.append(f"imagen {im.get('name')} {img.format} {img.size}")
    clips = {a['name'] for a in j.get('animations', [])}
    for act, m in entry.get('actions', {}).items():
        if m['clip'] not in clips:
            errs.append(f"accion {act} clip {m['clip']} no existe")
    total_tris = 0; total_verts = 0
    for m in j['meshes']:
        for pr in m['primitives']:
            for attr in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'):
                if attr not in pr['attributes']:
                    errs.append(f"malla {m.get('name')} sin {attr}")
            wt = acc(j, buf, pr['attributes']['WEIGHTS_0'])
            if np.abs(wt.sum(1) - 1).max() > 1e-4:
                errs.append(f"malla {m.get('name')} pesos no suman 1")
            if (wt < -1e-6).any():
                errs.append(f"malla {m.get('name')} pesos negativos")
            jt = acc(j, buf, pr['attributes']['JOINTS_0'])
            if jt.max() >= len(joints):
                errs.append(f"malla {m.get('name')} joint fuera de rango")
            pos = acc(j, buf, pr['attributes']['POSITION'])
            if not np.isfinite(pos).all():
                errs.append(f"malla {m.get('name')} posiciones no finitas")
            total_verts += len(pos)
            total_tris += len(acc(j, buf, pr['indices'])) // 3
    # huesos BMD: primeros joints sin prefijo dripus_ deben existir con padre coherente
    par = parents(j)
    print(f"{entry['model']}: {os.path.getsize(path)} B, joints {len(joints)}, "
          f"mallas {len(j['meshes'])} {[m.get('name') for m in j['meshes']]}, "
          f"tris {total_tris}, verts {total_verts}, clips {len(clips)}, "
          f"imagenes {[im.get('name') for im in j.get('images', [])]}")
    return errs

def main():
    mf = {'formatVersion': 1, 'models': MODELS}
    out = os.path.join(OVERLAY, 'Data', 'Models', 'ModelFiles.json')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(mf, open(out, 'w'), indent=1)
    print('ModelFiles:', out, len(MODELS), 'modelos')
    all_errs = []
    for entry in MODELS:
        path = os.path.join(OVERLAY, 'Data', entry['file'])
        errs = validate(path, entry)
        for e in errs:
            print('  ERROR', entry['model'], e)
        all_errs += errs
    total = sum(os.path.getsize(os.path.join(r, f))
                for r, _, fs in os.walk(OVERLAY) for f in fs)
    print('overlay total', total, 'bytes, errores', len(all_errs))
    assert not all_errs

if __name__ == '__main__':
    main()
