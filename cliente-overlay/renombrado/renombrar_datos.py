#!/usr/bin/env python3
"""Renombrado DRIPUS por datos (JSON del cliente). Solo campos visibles
(name/displayName), nunca claves internas (model, soundSet, command, id).
Aplica a las dos copias de Data: src/bin/Data y la viva en Release/Data.
Respaldo previo en renombrado/respaldo-antes/ (solo primera vez)."""
import json, os, shutil, glob

ROOT = os.path.expanduser('~/workspace/openmu-test')
DATAS = [f'{ROOT}/MuMain/src/bin/Data',
         f'{ROOT}/MuMain/out/build/linux-x64-mueditor/src/Release/Data']
BACKUP = f'{ROOT}/renombrado/respaldo-antes'
counts = {}

def bump(k, n=1): counts[k] = counts.get(k, 0) + n

MAP_NAMES = {  # nombre MU (en) -> nombre DRIPUS
 'Lorencia': 'Valle de las Quests', 'Noria': 'Capital del Valle',
 'Devias': 'Cumbres Heladas', 'Atlans': 'Ciudad Sumergida',
 'Aida': 'Selva Oscura', 'Tarkan': 'Desierto de Ceniza',
 'Icarus': 'Islas del Cielo', 'Kanturu': 'Volcán Infernal',
 'Dungeon': 'Mazmorra del Inframundo', 'Lost Tower': 'Torre Perdida',
 'A place of exile': 'Lugar del Exilio', 'Arena': 'Arena de Duelos',
 'Devil Square': 'Plaza del Juicio', 'Blood Castle': 'Castillo Carmesí',
 'Chaos Castle': 'Castillo del Abismo', 'Kalima': 'Reino Perdido',
 'Valley of Loren': 'Valle de la Corona', 'Land of Trials': 'Tierra de Pruebas',
 'Crywolf Fortress': 'Fortaleza del Lobo', 'Lost Kalima': 'Reino Perdido Profundo',
 'Kanturu Relics': 'Ruinas del Volcán', 'Refinery Tower': 'Torre de la Forja',
 'GM summon zone': 'Zona de Invocación', "Balgass' Barrack": 'Cuartel de Ceniza',
 "Balgass' Resting Place": 'Reposo del General de Ceniza',
 'Illusion Temple': 'Templo de la Ilusión', 'Elveland': 'Bosque Élfico',
 'Swamp of Peace': 'Pantano de la Calma', 'La Cleon': 'Llanura Helada',
 'Hatchery': 'Nido de la Reina', "Santa's village": 'Aldea del Solsticio',
 'Vulcanus': 'Monte de Fuego', 'Colosseum': 'Coliseo',
 'Doppelganger': 'Espejo del Abismo', 'Varka': 'Fortaleza de Varka',
 'Loren Market': 'Mercado de la Capital', 'Karutan': 'Ruinas Antiguas',
}
PROPER = {  # nombres propios MU dentro de nombres visibles
 'Kundun': 'Señor del Inframundo', 'Balgass': 'General de Ceniza',
 'Erohim': 'Guardián de la Selva', 'Selupan': 'Reina del Nido',
 'Hell Maine': 'Bestia del Averno', 'Gate to Kalima': 'Puerta al Reino Perdido',
 'Illusion of Señor del Inframundo': 'Ilusión del Señor del Inframundo',
 'Dark Elf': 'Elfa Oscura', 'Gorgon': 'Gorgona', 'Medusa': 'Medusa',
 'Lorencia': 'Valle de las Quests', 'Noria': 'Capital del Valle',
 'Devias': 'Cumbres Heladas', 'Atlans': 'Ciudad Sumergida',
 'Tarkan': 'Desierto de Ceniza', 'Icarus': 'Islas del Cielo',
 'Kanturu': 'Volcán Infernal', 'Aida': 'Selva Oscura',
 'Elveland': 'Bosque Élfico', 'Crywolf': 'Fortaleza del Lobo',
 'Kalima': 'Reino Perdido', 'Karutan': 'Ruinas Antiguas',
 'Dark Knight': 'Caballero Oscuro', 'Dark Wizard': 'Mago Oscuro',
 'Fairy Elf': 'Elfa', 'Magic Gladiator': 'Caballero de Hielo',
 'Dark Lord': 'Vikingo', 'Summoner': 'Bruja', 'Rage Fighter': 'Orco',
 'Blood Castle': 'Castillo Carmesí', 'Chaos Castle': 'Castillo del Abismo',
 'Devil Square': 'Plaza del Juicio', 'Zen': 'Oro',
}
# orden: frases largas primero
PROPER_SORTED = sorted(PROPER.items(), key=lambda kv: -len(kv[0]))

def fix_text(s):
    if not isinstance(s, str): return s, False
    import re
    out = s
    for old, new in PROPER_SORTED:
        out = re.sub(r'(?<!\w)' + re.escape(old) + r'(?!\w)', new, out)
    return out, out != s

def spanish_first(name_dict, key):
    """en := es (visible en español con Locale=en) + nombres propios."""
    if not isinstance(name_dict, dict): return
    if 'es' in name_dict and name_dict.get('en') != name_dict['es']:
        name_dict['en'] = name_dict['es']; bump(key + ':en=es')
    for lang in list(name_dict):
        new, changed = fix_text(name_dict[lang])
        if changed: name_dict[lang] = new; bump(key + ':propio-' + lang)

def load(p):
    with open(p, encoding='utf-8') as f: return json.load(f)

def save(p, data):
    rel = p.split('/Data/', 1)[1]
    b = os.path.join(BACKUP, rel)
    if not os.path.exists(b):
        os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copy2(p, b)
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2); f.write('\n')

for D in DATAS:
    tag = 'src' if 'src/bin' in D else 'release'
    # Mapas: todos los idiomas al nombre DRIPUS
    p = f'{D}/Maps/Maps.json'; d = load(p)
    for m in d['maps']:
        new = MAP_NAMES.get(m['name'].get('en'))
        if new:
            for lang in m['name']:
                if m['name'][lang] != new: m['name'][lang] = new; bump(f'mapas[{tag}]')
    save(p, d)
    # Warps: nombre visible sí, command no (lo parsea el servidor)
    p = f'{D}/Maps/Warps.json'; d = load(p)
    for w in d['warps']:
        new = MAP_NAMES.get(w['name'].get('en'))
        if new:
            for lang in w['name']:
                if w['name'][lang] != new: w['name'][lang] = new; bump(f'warps[{tag}]')
        else: spanish_first(w['name'], f'warps[{tag}]')
    save(p, d)
    # Servidores: Valhalla -> DRIPUS
    p = f'{D}/Local/ServerList.json'; d = load(p)
    for g, new in zip(d['groups'], ['Dripus', 'Reino Oscuro', 'Tierras Altas']):
        if g['name'] != new: g['name'] = new; bump(f'servidores[{tag}]')
    save(p, d)
    # Monstruos + NPC + trampas
    p = f'{D}/Monsters/Monsters.json'; d = load(p)
    for m in d['monsters']: spanish_first(m['name'], f'monstruos-npc[{tag}]')
    save(p, d)
    # Ítems
    for p in sorted(glob.glob(f'{D}/Items/Group*.json')):
        d = load(p)
        for i in d['items']:
            if 'name' in i: spanish_first(i['name'], f'items[{tag}]')
        save(p, d)
    # Skills y buffs
    for rel, key in [('Skills/Skills.json', 'skills'), ('Buffs/Buffs.json', 'buffs')]:
        p = f'{D}/{rel}'; d = load(p)
        for s in d[key]:
            if 'displayName' in s: spanish_first(s['displayName'], f'{key}[{tag}]')
        save(p, d)

# Descripciones visibles de ítems/skills (p. ej. "Used when entering Blood Castle")
def walk_desc(obj, tag):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ('description', 'tooltip', 'text') and isinstance(v, dict):
                spanish_first(v, f'descripciones[{tag}]')
            else: walk_desc(v, tag)
    elif isinstance(obj, list):
        for v in obj: walk_desc(v, tag)

for D in DATAS:
    tag = 'src' if 'src/bin' in D else 'release'
    for p in sorted(glob.glob(f'{D}/Items/Group*.json')) + [f'{D}/Skills/Skills.json', f'{D}/Monsters/Monsters.json']:
        d = load(p); walk_desc(d, tag); save(p, d)

for k in sorted(counts): print(k, counts[k])
print('TOTAL campos cambiados:', sum(counts.values()))
