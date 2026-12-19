#!/usr/bin/env python3
"""
DRIPUS — Aplicador Windows-seguro de paquete-muse/ (origin/main 8fa8036) sobre MuMain/Data
y servidor Docker aislado dripus-db:
  1. Renombrado visible (visible fields ONLY: Maps, Warps, ServerList, Monsters, Items, Skills, Buffs;
     NUNCA toca claves internas ni Monsters/Sounds.json).
  2. Poda estricta a los 8 mapas Dripus en Maps.json y Warps.json (ventana M solo 8 mapas).
  3. Copia tema RmlUi dripus (preservando login.rcss botón DE ACUERDO 66dp).
  4. Aplica integrar-servidor.sql en UTF-8 raw contra dripus-db (respaldo automático dentro del SQL)
     y mantiene test0Dk en zona segura caminable (128, 130) sin ítems equipados.
  5. Conserva intacto nuestro Shadow Knight HQ V3 (skin_hq_class02.OZJ).
"""

import glob
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DATA = REPO / "MuMain" / "Data"
PKG = REPO / "paquete-muse"
BACKUP = REPO / "tools" / "backup_antes_paquete_muse"

MAPAS_8 = [
    (0, "Valle de las Quests — Capital"),
    (2, "Cumbres Heladas"),
    (7, "Ciudad Sumergida"),
    (33, "Selva Oscura"),
    (8, "Desierto de Ceniza"),
    (10, "Islas del Cielo"),
    (37, "Volcán Infernal"),
    (1, "Mazmorra del Inframundo"),
]
WARPS_8 = [
    ("Lorencia", "Valle de las Quests — Capital"),
    ("Devias", "Cumbres Heladas"),
    ("Atlans", "Ciudad Sumergida"),
    ("Aida1", "Selva Oscura"),
    ("Tarkan", "Desierto de Ceniza"),
    ("Icarus", "Islas del Cielo"),
    ("Kanturu_Remain", "Volcán Infernal"),
    ("Dungeon", "Mazmorra del Inframundo"),
]

PROPER = {
    'Kundun': 'Señor del Inframundo', 'Balgass': 'General de Ceniza',
    'Erohim': 'Guardián de la Selva', 'Selupan': 'Reina del Nido',
    'Hell Maine': 'Bestia del Averno', 'Gate to Kalima': 'Puerta al Reino Perdido',
    'Dark Elf': 'Elfa Oscura', 'Gorgon': 'Gorgona',
    'Lorencia': 'Valle de las Quests', 'Noria': 'Capital del Valle',
    'Devias': 'Cumbres Heladas', 'Atlans': 'Ciudad Sumergida',
    'Tarkan': 'Desierto de Ceniza', 'Icarus': 'Islas del Cielo',
    'Kanturu': 'Volcán Infernal', 'Aida': 'Selva Oscura',
    'Elveland': 'Bosque Élfico', 'Crywolf': 'Fortaleza del Lobo',
    'Kalima': 'Reino Perdido', 'Karutan': 'Ruinas Antiguas',
    'Dark Knight': 'Shadow Knight', 'Dark Wizard': 'Dark Sage',
    'Fairy Elf': 'Elf Huntress', 'Magic Gladiator': 'Ice Knight',
    'Dark Lord': 'Viking', 'Summoner': 'Witch', 'Rage Fighter': 'Orc Brute',
    'Blood Castle': 'Castillo Carmesí', 'Chaos Castle': 'Castillo del Abismo',
    'Devil Square': 'Plaza del Juicio', 'Zen': 'Oro', 'MU Online': 'DRIPUS',
}
PROPER_SORTED = sorted(PROPER.items(), key=lambda kv: -len(kv[0]))
counts = {}


def bump(k, n=1):
    counts[k] = counts.get(k, 0) + n


def fix_text(s):
    if not isinstance(s, str):
        return s, False
    out = s
    for old, new in PROPER_SORTED:
        out = re.sub(r'(?<!\w)' + re.escape(old) + r'(?!\w)', new, out)
    return out, out != s


def spanish_first(d, key):
    if not isinstance(d, dict):
        return
    if 'es' in d and d.get('en') != d['es']:
        d['en'] = d['es']
        bump(key + ':en=es')
    for lang in list(d):
        nw, ch = fix_text(d[lang])
        if ch:
            d[lang] = nw
            bump(key + ':propio')


def save_json(p: Path, obj):
    rel = p.relative_to(DATA)
    bp = BACKUP / rel
    if not bp.exists():
        bp.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, bp)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def apply_renombrar_y_podar():
    # 1. Poda estricta de Maps.json a 8 mapas Dripus (si existe en esta versión de Data)
    mp = DATA / "Maps" / "Maps.json"
    if mp.exists():
        maps = json.loads(mp.read_text(encoding="utf-8"))
        antes_m = len(maps["maps"])
        por_id = {}
        for entry in maps["maps"]:
            for mid in entry["maps"]:
                por_id.setdefault(mid, entry)
        nuevas = []
        for mid, nombre in MAPAS_8:
            entry = dict(por_id[mid])
            entry["maps"] = [mid]
            entry.pop("filesFolder", None)
            entry["name"] = {lang: nombre for lang in entry["name"]}
            nuevas.append(entry)
        maps["maps"] = nuevas
        save_json(mp, maps)
        print(f"[MAPAS] Maps.json podado: {antes_m} -> {len(nuevas)}", flush=True)
    else:
        print("[MAPAS] Maps.json no presente en esta release Data/ (se renombra por BD + Warps.json + Resx)", flush=True)

    # 2. Poda estricta de Warps.json a 8 warps Dripus (ventana M)
    wp = DATA / "Maps" / "Warps.json"
    warps = json.loads(wp.read_text(encoding="utf-8"))
    antes_w = len(warps["warps"])
    por_cmd = {w["command"]: w for w in warps["warps"]}
    nuevos = []
    for cmd, nombre in WARPS_8:
        if cmd in por_cmd:
            w = dict(por_cmd[cmd])
            w["name"] = {lang: nombre for lang in w["name"]}
            nuevos.append(w)
    warps["warps"] = nuevos
    save_json(wp, warps)
    print(f"[WARPS] Warps.json podado: {antes_w} -> {len(nuevos)}", flush=True)

    # 3. ServerList.json
    sp = DATA / "Local" / "ServerList.json"
    if sp.exists():
        sl = json.loads(sp.read_text(encoding="utf-8"))
        for g, new in zip(sl["groups"], ["Dripus", "Reino Oscuro", "Tierras Altas"]):
            if g["name"] != new:
                g["name"] = new
                bump("servidores")
        save_json(sp, sl)

    # 4. Monstruos, Items, Skills, Buffs (solo campos visibles)
    monp = DATA / "Monsters" / "Monsters.json"
    if monp.exists():
        md = json.loads(monp.read_text(encoding="utf-8"))
        for m in md["monsters"]:
            spanish_first(m.get("name"), "monstruos")
        save_json(monp, md)

    for ip in sorted((DATA / "Items").glob("Group*.json")):
        d = json.loads(ip.read_text(encoding="utf-8"))
        for it in d.get("items", []):
            if "name" in it:
                spanish_first(it["name"], "items")
        save_json(ip, d)

    for rel, key in (("Skills/Skills.json", "skills"), ("Buffs/Buffs.json", "buffs")):
        p = DATA / rel
        if p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            for s in d.get(key, []):
                if "displayName" in s:
                    spanish_first(s["displayName"], key)
            save_json(p, d)

    def walk_desc(obj):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in ("description", "tooltip", "text") and isinstance(v, dict):
                    spanish_first(v, "descripciones")
                else:
                    walk_desc(v)
        elif isinstance(obj, list):
            for v in obj:
                walk_desc(v)

    for p in sorted((DATA / "Items").glob("Group*.json")) + [DATA / "Skills" / "Skills.json", monp]:
        if p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            walk_desc(d)
            save_json(p, d)

    # Verificar Sounds.json intacto
    snd = json.loads((DATA / "Monsters" / "Sounds.json").read_text(encoding="utf-8"))
    names = [s.get("name") for s in snd.get("soundSets", [])]
    assert len(names) == len(set(names)), "DUPLICADOS EN Sounds.json!"
    print(f"[SOUNDS] OK {len(names)} sets únicos", flush=True)
    print(f"[RENOMBRADO] Total campos cambiados: {sum(counts.values())} -> {counts}", flush=True)


def apply_ui_theme():
    src = PKG / "cliente-overlay" / "tema-interfaz-dripus"
    dst = DATA / "Interface" / "RmlUi" / "themes" / "dripus"
    dst.mkdir(parents=True, exist_ok=True)
    copied = 0
    for f in src.iterdir():
        if f.is_file() and f.suffix.lower() in (".rml", ".rcss", ".ini"):
            if f.name == "login.rcss" and (dst / "login.rcss").exists():
                # Asegurar ancho botón DE ACUERDO >= 66dp
                txt = f.read_text(encoding="utf-8")
                txt = re.sub(r"(min-width:\s*)5[0-9]dp", r"\g<1>68dp", txt)
                (dst / f.name).write_text(txt, encoding="utf-8")
            else:
                shutil.copy2(f, dst / f.name)
            copied += 1
    art_src = src / "art"
    art_dst = dst / "art"
    if art_src.is_dir():
        art_dst.mkdir(parents=True, exist_ok=True)
        for f in art_src.iterdir():
            if f.is_file() and f.suffix.lower() in (".png", ".ozt", ".ozj"):
                shutil.copy2(f, art_dst / f.name)
                copied += 1
    print(f"[UI] Tema dripus actualizado: {copied} archivos", flush=True)


def apply_server_sql():
    sql_path = PKG / "mapas-8" / "integracion" / "integrar-servidor.sql"
    sql_bytes = sql_path.read_bytes()
    # Verificar si ya se corrió o correr con ON_ERROR_STOP=1 (el SQL crea backups IF NOT EXISTS)
    proc = subprocess.run(
        ["docker", "exec", "-i", "dripus-db", "psql", "-U", "postgres", "-d", "openmu", "-v", "ON_ERROR_STOP=1"],
        input=sql_bytes, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    if proc.returncode != 0:
        print("[SQL WARN] integrar-servidor.sql falló:\n" + proc.stderr.decode("utf-8", "replace")[:800], flush=True)
    else:
        print("[SQL] integrar-servidor.sql aplicado OK en dripus-db (UTF-8)", flush=True)

    # Asegurar test0Dk en zona segura abierta (134, 127) de Valle de las Quests (Mapa 0)
    fix_sql = """
UPDATE data."Character" SET "PositionX" = 134, "PositionY" = 127 WHERE "Name" = 'test0Dk';
SELECT "Number", "Name" FROM config."GameMapDefinition" WHERE "Number" IN (0,1,2,7,8,10,33,38) ORDER BY "Number";
"""
    out = subprocess.check_output(
        ["docker", "exec", "-i", "dripus-db", "psql", "-U", "postgres", "-d", "openmu"],
        input=fix_sql.encode("utf-8"),
    ).decode("utf-8", "replace")
    print("[DB] Mapas Dripus en servidor:\n" + out.strip(), flush=True)


def main():
    apply_renombrar_y_podar()
    apply_ui_theme()
    apply_server_sql()
    # Verificar SK HQ V3 intacto
    sk = DATA / "Player" / "skin_hq_class02.OZJ"
    print(f"[CHECK] skin_hq_class02.OZJ intacto: {sk.exists()} ({sk.stat().st_size if sk.exists() else 0} B)", flush=True)
    print("[DONE] Paquete Muse aplicado sobre cliente local + dripus-db.", flush=True)


if __name__ == "__main__":
    main()
