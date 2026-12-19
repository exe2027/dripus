#!/usr/bin/env python3
"""Adapta un .glb propio (rig simple idle/walk/attack/die) al contrato glTF de
MuMain para un monstruo BMD:

- Todos los huesos del BMD van como joints con su nombre y padre exactos
  (dummy<index> para dummies), bajo un nodo mu_root Rx(-90), locales = accion 0
  del BMD, igual que el exportador de los GLB de test.
- Nuestro rig va como joints extra (el contrato los permite, appendidos tras
  los del BMD), colgando de la raiz de la escena: el loader aplica
  base=GltfToMu a esa raiz, asi nuestro espacio glTF (y-up) cae en espacio MU
  (x, -z, y). Escala horneada en traslaciones y vertices.
- Clips propios renombrados por accion via ModelFiles.json (idle/walk/...).
- Materiales sin textura -> PNG embebida generada desde baseColorFactor
  (el loader no lee baseColorFactor, solo textura embebida o nombrada).
"""
import argparse, io, json, math, struct, sys
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/hatch/workspace/openmu-test/fase2-gltf/scripts')
from bmd import parse_bmd, euler_quat

def load_glb(path):
    d = open(path, 'rb').read()
    ln = struct.unpack('<I', d[12:16])[0]
    g = json.loads(d[20:20+ln])
    off = 20 + ln
    bln = struct.unpack('<I', d[off:off+4])[0]
    return g, d[off+8:off+8+bln]

DT = {5126: 'f', 5123: 'H', 5125: 'I', 5121: 'B'}
NT = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
def acc(g, buf, i):
    a = g['accessors'][i]; bv = g['bufferViews'][a['bufferView']]
    o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    n = NT[a['type']]
    return np.array(struct.unpack_from('<%d%s' % (a['count']*n, DT[a['componentType']]), buf, o),
                    dtype=np.float64).reshape(a['count'], n)

def quat_m(q):
    x, y, z, w = q
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
                     [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                     [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])

class Builder:
    def __init__(self):
        self.bin = bytearray(); self.views = []; self.accessors = []
    def add(self, arr, typ, comp=5126, minmax=False):
        arr = np.asarray(arr)
        raw = arr.astype({5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: '<u1'}[comp]).tobytes()
        while len(self.bin) % 4: self.bin.append(0)
        off = len(self.bin); self.bin += raw
        self.views.append({'buffer': 0, 'byteOffset': off, 'byteLength': len(raw)})
        a = {'bufferView': len(self.views)-1, 'componentType': comp,
             'count': int(arr.shape[0]), 'type': typ}
        if minmax:
            a['min'] = [float(x) for x in arr.min(0)]; a['max'] = [float(x) for x in arr.max(0)]
        self.accessors.append(a)
        return len(self.accessors)-1
    def add_bytes(self, raw):
        while len(self.bin) % 4: self.bin.append(0)
        off = len(self.bin); self.bin += raw
        self.views.append({'buffer': 0, 'byteOffset': off, 'byteLength': len(raw)})
        return len(self.views)-1

def noise_png(rgb, size=128, seed=7, contrast=0.35):
    rng = np.random.default_rng(seed)
    base = np.array(rgb[:3], dtype=float)
    n = rng.random((size//8, size//8))
    n = np.kron(n, np.ones((8, 8)))
    n = (n + np.roll(n, 4, 0) + np.roll(n, 4, 1)) / 3
    img = np.clip(base[None, None, :] * (1 - contrast/2 + contrast*n[:, :, None]), 0, 1)
    im = Image.fromarray((img*255).astype(np.uint8))
    b = io.BytesIO(); im.save(b, 'PNG')
    return b.getvalue()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('bmd'); ap.add_argument('out')
    ap.add_argument('--scale', type=float, default=100.0)
    ap.add_argument('--prefix', default='dripus_')
    args = ap.parse_args()
    g, buf = load_glb(args.src)
    bmd = parse_bmd(args.bmd)
    S = args.scale
    B = Builder()
    nodes = []
    # --- huesos BMD bajo mu_root ---
    mu_root = len(nodes)
    nodes.append({'name': 'mu_root', 'rotation': [-0.7071067811865476, 0, 0, 0.7071067811865476], 'children': []})
    bmd_node = []
    for i, bone in enumerate(bmd['bones']):
        n = {'name': bone['name']}
        if not bone['dummy']:
            n['translation'] = [float(x) for x in bone['actions'][0]['pos'][0]]
            n['rotation'] = [float(x) for x in euler_quat(bone['actions'][0]['rot'][0])]
        bmd_node.append(len(nodes)); nodes.append(n)
    for i, bone in enumerate(bmd['bones']):
        p = bone['parent']
        if p >= 0:
            nodes[bmd_node[p]].setdefault('children', []).append(bmd_node[i])
        else:
            nodes[mu_root]['children'].append(bmd_node[i])
    # --- nuestro rig como joints extra ---
    src_joints = g['skins'][0]['joints']
    src_parent = {}
    for i, n in enumerate(g['nodes']):
        for c in n.get('children', []):
            src_parent[c] = i
    our_node = {}
    # padres primero: ordenar por profundidad
    def depth(j):
        d = 0
        while src_parent.get(j) in src_joints:
            j = src_parent[j]; d += 1
        return d
    for j in sorted(src_joints, key=depth):
        sn = g['nodes'][j]
        n = {'name': args.prefix + sn['name']}
        if 'translation' in sn:
            n['translation'] = [float(x)*S for x in sn['translation']]
        if 'rotation' in sn:
            n['rotation'] = [float(x) for x in sn['rotation']]
        our_node[j] = len(nodes); nodes.append(n)
    our_roots = []
    for j in src_joints:
        p = src_parent.get(j)
        if p in src_joints:
            nodes[our_node[p]].setdefault('children', []).append(our_node[j])
        else:
            our_roots.append(our_node[j])
    # mundo rest de nuestro rig (escalado) para IBM
    world = {}
    def W(j):
        if j in world: return world[j]
        sn = g['nodes'][j]
        M = np.eye(4)
        M[:3, :3] = quat_m(sn.get('rotation', [0, 0, 0, 1]))
        M[:3, 3] = np.array(sn.get('translation', [0, 0, 0])) * S
        p = src_parent.get(j)
        if p in src_joints:
            M = W(p) @ M
        world[j] = M
        return M
    # IBM: huesos BMD = inversa de su mundo rest (no se usan para skinning,
    # pero el contrato exige una por joint); nuestros = inversa real.
    bmd_world = {}
    for i, bone in enumerate(bmd['bones']):
        if bone['dummy']:
            bmd_world[i] = np.eye(4); continue
        M = np.eye(4)
        M[:3, :3] = quat_m(euler_quat(bone['actions'][0]['rot'][0]))
        M[:3, 3] = bone['actions'][0]['pos'][0]
        if bone['parent'] >= 0:
            M = bmd_world[bone['parent']] @ M
        bmd_world[i] = M
    ibms = []
    for i in range(len(bmd['bones'])):
        ibms.append(np.linalg.inv(bmd_world[i]).T.flatten())  # column-major
    joint_order = list(bmd_node)  # skin joint indices -> node index
    for j in sorted(src_joints, key=depth):
        ibms.append(np.linalg.inv(W(j)).T.flatten())
        joint_order.append(our_node[j])
    skin_joint_of_src = {j: len(bmd['bones']) + k for k, j in enumerate(sorted(src_joints, key=depth))}
    ibm_acc = B.add(np.array(ibms), 'MAT4')
    # --- materiales con PNG embebida ---
    materials, images, textures = [], [], []
    for mi, m in enumerate(g.get('materials', [])):
        pbr = m.get('pbrMetallicRoughness', {})
        rgba = pbr.get('baseColorFactor', [1, 1, 1, 1])
        emis = m.get('emissiveFactor')
        rgb = emis if emis and max(emis) > 0.05 else rgba[:3]
        png = noise_png(rgb, seed=100+mi, contrast=0.15 if emis else 0.4)
        view = B.add_bytes(png)
        images.append({'bufferView': view, 'mimeType': 'image/png', 'name': m.get('name', f'mat{mi}')})
        textures.append({'source': len(images)-1})
        materials.append({'name': m.get('name', f'mat{mi}'), 'doubleSided': True,
                          'pbrMetallicRoughness': {'baseColorTexture': {'index': len(textures)-1},
                                                   'metallicFactor': 0.0, 'roughnessFactor': 0.9}})
    # --- mallas ---
    meshes = []
    for m in g['meshes']:
        prims = []
        for pr in m['primitives']:
            pos = acc(g, buf, pr['attributes']['POSITION']) * S
            nor = acc(g, buf, pr['attributes']['NORMAL'])
            uv = acc(g, buf, pr['attributes']['TEXCOORD_0'])
            jt = acc(g, buf, pr['attributes']['JOINTS_0']).astype(int)
            wt = acc(g, buf, pr['attributes']['WEIGHTS_0'])
            jt_new = np.vectorize(lambda x: skin_joint_of_src[src_joints[int(x)]])(jt)
            idx = acc(g, buf, pr['indices']).flatten().astype(np.uint32)
            prims.append({'attributes': {
                              'POSITION': B.add(pos, 'VEC3', minmax=True),
                              'NORMAL': B.add(nor, 'VEC3'),
                              'TEXCOORD_0': B.add(uv, 'VEC2'),
                              'JOINTS_0': B.add(jt_new, 'VEC4', comp=5123),
                              'WEIGHTS_0': B.add(wt, 'VEC4')},
                          'indices': B.add(idx.reshape(-1, 1), 'SCALAR', comp=5125),
                          'material': pr.get('material', 0)})
        meshes.append({'primitives': prims})
    mesh_node = len(nodes)
    nodes.append({'name': 'LOD0', 'mesh': 0, 'skin': 0, 'extras': {'lod': 0}})
    # una malla por nodo: el loader junta primitivas de nodos LOD0
    mesh_nodes = [mesh_node]
    for mi in range(1, len(meshes)):
        mesh_nodes.append(len(nodes))
        nodes.append({'name': f'LOD0_{mi}', 'mesh': mi, 'skin': 0, 'extras': {'lod': 0}})
    # --- clips propios (sin scale, traslaciones escaladas) ---
    animations = []
    for a in g.get('animations', []):
        samplers, channels = [], []
        for c in a['channels']:
            node = c['target']['node']; path = c['target']['path']
            if node not in src_joints or path == 'scale':
                continue
            s = a['samplers'][c['sampler']]
            times = acc(g, buf, s['input'])
            vals = acc(g, buf, s['output'])
            if path == 'translation':
                vals = vals * S
            samplers.append({'input': B.add(times, 'SCALAR', minmax=True),
                             'output': B.add(vals, 'VEC3' if path == 'translation' else 'VEC4'),
                             'interpolation': 'LINEAR'})
            channels.append({'sampler': len(samplers)-1,
                             'target': {'node': our_node[node], 'path': path}})
        animations.append({'name': a['name'], 'samplers': samplers, 'channels': channels})
    out = {'asset': {'version': '2.0', 'generator': 'dripus-fase2 adapt_glb'},
           'scene': 0,
           'scenes': [{'name': 'dripus', 'nodes': [mu_root] + our_roots + mesh_nodes}],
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
    with open(args.out, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, total))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(binb), 0x004E4942)); f.write(binb)
    print(f"{args.out}: {total} bytes, huesos BMD {len(bmd['bones'])}, joints extra {len(src_joints)}, "
          f"mallas {len(meshes)}, clips {[a['name'] for a in animations]}, escala {S}")

if __name__ == '__main__':
    main()
