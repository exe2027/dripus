#!/usr/bin/env python3
"""Frente 4 Dripus: auditoria estructural GLB + hojas de validacion.
No abre cliente MuMain, no lee Data de Webzen: solo GLB propios ya producidos
y el catalogo 55 de monstruos-mapas-poblacion."""
import csv, json, struct, os, hashlib
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.expanduser('~/workspace/openmu-test')
OUT = os.path.join(BASE, 'frente4-personajes-monstruos')

def glb_info(path):
    with open(path, 'rb') as f:
        magic, ver, length = struct.unpack('<III', f.read(12))
        clen, ctype = struct.unpack('<II', f.read(8))
        doc = json.loads(f.read(clen))
    nodes = [n.get('name', '') for n in doc.get('nodes', [])]
    return {
        'archivo': os.path.relpath(path, BASE),
        'bytes': os.path.getsize(path),
        'mallas': len(doc.get('meshes', [])),
        'nodos': len(nodes),
        'skins': len(doc.get('skins', [])),
        'joints': len(doc['skins'][0]['joints']) if doc.get('skins') else 0,
        'clips': [a.get('name', '') for a in doc.get('animations', [])],
        'texturas': len(doc.get('images', [])),
        'nodos_muestra': nodes[:12],
    }

def font(sz):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
              '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

# --- 1. Auditoria estructural ---
grupos = {
    'shadow_cuerpos_3etapas': sorted(
        os.path.join(BASE, 'piloto-dk/definitivo/cuerpos/glb', f)
        for f in os.listdir(os.path.join(BASE, 'piloto-dk/definitivo/cuerpos/glb'))
        if f.endswith('.glb')),
    'shadow_capas_26': sorted(
        os.path.join(BASE, 'piloto-dk/definitivo/capas/glb', f)
        for f in os.listdir(os.path.join(BASE, 'piloto-dk/definitivo/capas/glb'))
        if f.endswith('.glb')),
    'correccion_18etapas': sorted(
        os.path.join(BASE, 'correccion-personajes/glb', f)
        for f in os.listdir(os.path.join(BASE, 'correccion-personajes/glb'))
        if f.endswith('.glb')),
    'monstruos_20arquetipos': sorted(
        os.path.join(BASE, 'hibrido-monstruos', d, 'glb', d + '.glb')
        for d in os.listdir(os.path.join(BASE, 'hibrido-monstruos'))
        if os.path.exists(os.path.join(BASE, 'hibrido-monstruos', d, 'glb', d + '.glb'))),
}
auditoria = {k: [glb_info(p) for p in v] for k, v in grupos.items()}
with open(os.path.join(OUT, 'auditoria-glb.json'), 'w') as f:
    json.dump(auditoria, f, indent=1, ensure_ascii=False)
for k, v in auditoria.items():
    clips = sorted({tuple(x['clips']) for x in v})
    print(k, len(v), 'joints', sorted({x['joints'] for x in v}),
          'skins', sorted({x['skins'] for x in v}), 'clipsets', len(clips))

# --- 2. Hoja 55 monstruos/bosses: estado por tipo, sin fingir masa ---
# arquetipo_hibrido del catalogo -> carpeta render existente (o None = propia pendiente)
ARCH = {
    'slime': 'slime', 'arana_gigante': 'arana_gigante', 'hombre_lobo': 'hombre_lobo',
    'dragon_joven': 'dragon_joven', 'caballero_esqueleto': 'caballero_esqueleto',
    'minotauro': 'minotauro', 'trol': 'trol', 'golem_piedra': 'golem_piedra',
    'vampiro': 'vampiro', 'ogro': 'ogro', 'orco_guerrero': 'orco_guerrero',
    'escorpion_gigante': 'escorpion_gigante', 'goblin': 'goblin',
    'murcielago_gigante': 'murcielago_gigante', 'golem_lava': 'golem_lava',
    'arquero_esqueleto': 'arquero_esqueleto', 'sacerdote': 'sacerdote',
}
rows = list(csv.DictReader(open(os.path.join(
    BASE, 'monstruos-mapas-poblacion/catalogo-55-tipos.csv'))))
assert len(rows) == 55, len(rows)
estado = []
for r in rows:
    arch_raw = r['arquetipo_hibrido']
    key = arch_raw.split(' (')[0].strip()
    carpeta = ARCH.get(key)
    if 'propia' in arch_raw:
        est = 'PROPIA PENDIENTE (boss/elite, pieza unica)'
    elif '(' in arch_raw:
        est = 'VARIANTE PENDIENTE sobre arquetipo'
    elif carpeta:
        est = 'ARQUETIPO EXISTENTE (piloto, no final)'
    else:
        est = 'SIN ARQUETIPO'
    estado.append({**r, 'carpeta_arquetipo': carpeta or '', 'estado_frente4': est})
with open(os.path.join(OUT, 'catalogo-55-estado.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(estado[0].keys())); w.writeheader(); w.writerows(estado)
from collections import Counter
print('55 estado:', Counter(e['estado_frente4'] for e in estado))
print('bosses:', sum(1 for e in estado if e['rol'] == 'boss'))

COLS, CW, CH = 5, 360, 330
sheet = Image.new('RGB', (COLS * CW, ((55 + COLS - 1) // COLS) * CH + 60), (16, 18, 26))
d = ImageDraw.Draw(sheet)
d.text((14, 14), 'DRIPUS Frente 4 - 55 tipos usados + bosses: ESTADO (no es masa aprobada)',
       font=font(26), fill=(240, 210, 140))
for i, e in enumerate(estado):
    x, y = (i % COLS) * CW, 60 + (i // COLS) * CH
    color = (220, 80, 80) if e['rol'] == 'boss' else (200, 200, 210)
    d.rectangle([x + 4, y + 4, x + CW - 4, y + CH - 4], outline=color, width=2)
    if e['carpeta_arquetipo']:
        p = os.path.join(BASE, 'hibrido-monstruos', e['carpeta_arquetipo'], 'render-frente.png')
        if os.path.exists(p):
            im = Image.open(p).convert('RGB'); im.thumbnail((CW - 90, 190))
            sheet.paste(im, (x + (CW - im.width) // 2, y + 8))
    else:
        d.text((x + 70, y + 80), 'SIN PIEZA\nPROPIA AUN', font=font(24), fill=(220, 80, 80))
    txt = [e['nombre_dripus'][:30], f"{e['rol']} nv{e['nivel_min']}-{e['nivel_max']}",
           e['estado_frente4'].split(' (')[0][:30]]
    for j, t in enumerate(txt):
        d.text((x + 10, y + 205 + j * 34), t, font=font(17 if j else 19),
               fill=(240, 210, 140) if j == 0 else (190, 195, 205))
sheet.save(os.path.join(OUT, 'hoja-55-monstruos-bosses-estado.jpg'), quality=82)

# --- 3. Capturas cerca Shadow (crops de renders propios existentes) ---
for name in ('shadow_knight', 'blade_warden', 'blade_sovereign'):
    p = os.path.join(BASE, 'piloto-dk/definitivo/cuerpos/renders', name + '-frente.png')
    im = Image.open(p).convert('RGB')
    w, h = im.size
    im.crop((int(w * .18), 0, int(w * .82), h)).save(
        os.path.join(OUT, 'capturas-cerca', name + '-cerca.jpg'), quality=88)
for name in ('sage-stage0', 'witch-stage0', 'ice-stage0', 'viking-stage1', 'orc-stage1'):
    p = os.path.join(BASE, 'correccion-personajes/renders', name + '.png')
    Image.open(p).convert('RGB').save(
        os.path.join(OUT, 'capturas-cerca', 'correccion-' + name + '.jpg'), quality=88)
print('OK hojas y auditoria en', OUT)
