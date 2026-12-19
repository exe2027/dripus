#!/usr/bin/env python3
"""Genera el SQL que integra los 8 mapas Dripus en la BD viva de OpenMU:
TerrainData propio, nombres, spawns de diseno, NPC, portales (Enter/ExitGate),
niveles y llegadas de warp, hogares de clase a la Capital. Con respaldos.
Uso: python3 integrar_servidor.py > integracion/integrar-servidor.sql
     psql ... < integracion/integrar-servidor.sql
"""
import json, os

ROOT = os.environ.get("DRIPUS_MAPAS", os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","mapas-8"))
spawns = json.load(open(os.path.join(ROOT, "spawns.json"), encoding="utf-8"))

# slug -> (map Number, nombre, llegada segura x,y, nivel warp)
MAPS = {
    "01-valle-quests-capital": (0, "Valle de las Quests — Capital", 128, 130, 1),
    "02-cumbres-heladas": (2, "Cumbres Heladas", 128, 228, 40),
    "03-ciudad-sumergida": (7, "Ciudad Sumergida", 128, 238, 80),
    "04-selva-oscura": (33, "Selva Oscura", 48, 128, 120),
    "05-desierto-ceniza": (8, "Desierto de Ceniza", 60, 215, 150),
    "06-islas-del-cielo": (10, "Islas del Cielo", 128, 218, 180),
    "07-volcan-infernal": (38, "Volcán Infernal", 215, 235, 200),
    "08-mazmorra-inframundo": (1, "Mazmorra del Inframundo", 128, 238, 250),
}
# destino de cada portal de diseno, por (slug, indice en portales)
PORTAL_DEST = {
    "01-valle-quests-capital": ["02-cumbres-heladas", "04-selva-oscura",
                                "05-desierto-ceniza", "03-ciudad-sumergida"],
    "02-cumbres-heladas": ["01-valle-quests-capital", "03-ciudad-sumergida",
                           "06-islas-del-cielo"],
    "03-ciudad-sumergida": ["01-valle-quests-capital", "04-selva-oscura"],
    "04-selva-oscura": ["01-valle-quests-capital", "05-desierto-ceniza",
                        "08-mazmorra-inframundo"],
    "05-desierto-ceniza": ["01-valle-quests-capital", "07-volcan-infernal",
                           "06-islas-del-cielo"],
    "06-islas-del-cielo": ["01-valle-quests-capital", "07-volcan-infernal"],
    "07-volcan-infernal": ["01-valle-quests-capital", "08-mazmorra-inframundo"],
    "08-mazmorra-inframundo": ["01-valle-quests-capital"],
}
MONSTER = {  # nombre en spawns.json -> Designation plantilla (sin sufijo)
    "BudgeDragon": "Budge Dragon", "SkeletonWarrior": "Skeleton Warrior",
    "HellSpider": "Hell Spider", "PoisonBull": "Poison Bull",
    "EliteYeti": "Elite Yeti", "IceMonster": "Ice Monster", "IceQueen": "Ice Queen",
    "LizardWarrior": "Lizard Warrior", "LizardKing": "Lizard King",
    "ForestMonster": "Forest Monster", "ForestOrc": "Forest Orc",
    "DeathTree": "Death Tree", "DeathSpirit": "Death Spirit",
    "ChainScorpion": "Chain Scorpion", "BeetleMonster": "Beetle Monster",
    "EliteGoblin": "Elite Goblin", "DeathCow": "Death Cow",
    "DeathGorgon": "Death Gorgon", "SilverValkyrie": "Silver Valkyrie",
    "BeamKnight": "Beam Knight", "DeathBeamKnight": "Death Beam Knight",
    "DarkPhoenix": "Dark Phoenix", "FireGolem": "Fire Golem",
    "BurningLavaGiant": "Burning Lava Giant", "HellHound": "Hell Hound",
    "SkeletonArcher": "Skeleton Archer", "CursedWizard": "Cursed Wizard",
    "EliteSkeleton": "Elite Skeleton", "DeathKnight": "Death Knight",
}
def npc_number(name):
    n = name.lower()
    if "herrero" in n: return 251          # Hanzo The Blacksmith
    if "sacerdotisa" in n: return 235      # Sevina the Priestess (quests)
    if "marlon" in n: return 229
    if "mascotas" in n: return 226         # Pet Trainer
    if "banquero" in n or "baúl" in n: return 240  # Baz The Vault Keeper
    if "gremios" in n: return 241          # Guild Master
    if "guardia" in n: return 247          # Crossbow Guard
    if "mercader oscuro" in n: return 237  # Charon
    if "mercader" in n: return 253         # Potion Girl Amy
    if "guía" in n: return 242             # Elf Lala
    return 253

def q(s):
    return "'" + s.replace("'", "''") + "'"

out = []
out.append("BEGIN;")
out.append("-- respaldos (una vez)")
for tbl in ["MonsterSpawnArea", "EnterGate", "ExitGate", "GameMapDefinition"]:
    out.append(f'CREATE TABLE IF NOT EXISTS config."{tbl}_backup_mapas8" AS TABLE config."{tbl}";')
ids = ",".join(str(v[0]) for v in MAPS.values())
out.append(f'-- mapas: {ids}')

# nombres + TerrainData
for slug, (num, name, ax, ay, lvl) in MAPS.items():
    att = open(os.path.join(ROOT, "integracion", f"terrain_map{num}_server.att"), "rb").read()
    assert len(att) == 65539
    out.append(
        f'UPDATE config."GameMapDefinition" SET "Name"={q(name)}, '
        f'"TerrainData"=decode({q(att.hex())},\'hex\') WHERE "Number"={num};')

# llegada segura por mapa (ExitGate nueva, marcada spawn)
for slug, (num, name, ax, ay, lvl) in MAPS.items():
    out.append(
        f'INSERT INTO config."ExitGate" ("Id","MapId","X1","Y1","X2","Y2","Direction","IsSpawnGate") '
        f'SELECT gen_random_uuid(), "Id", {ax-2},{ay-2},{ax+2},{ay+2},0,true '
        f'FROM config."GameMapDefinition" WHERE "Number"={num} '
        f'AND NOT EXISTS (SELECT 1 FROM config."ExitGate" g JOIN config."GameMapDefinition" m '
        f'ON m."Id"=g."MapId" WHERE m."Number"={num} AND g."X1"={ax-2} AND g."Y1"={ay-2} AND g."IsSpawnGate");')
# gates viejas de los 8 dejan de ser spawn (coordenadas de plantilla)
out.append(
    f'UPDATE config."ExitGate" g SET "IsSpawnGate"=false FROM config."GameMapDefinition" m '
    f'WHERE m."Id"=g."MapId" AND m."Number" IN ({ids}) AND NOT ('
    + " OR ".join(f'(m."Number"={v[0]} AND g."X1"={v[2]-2} AND g."Y1"={v[3]-2})' for v in MAPS.values())
    + ');')

# portales: borrar EnterGate de los 8 y crear los de diseno (Number 400-419, rango cliente gate.bmd)
out.append(f'DELETE FROM config."EnterGate" g USING config."GameMapDefinition" m '
           f'WHERE m."Id"=g."GameMapDefinitionId" AND m."Number" IN ({ids});')
gate_no = 399
for slug, dests in PORTAL_DEST.items():
    num = MAPS[slug][0]
    for portal, dest in zip(spawns[slug]["portales"], dests):
        gate_no += 1
        dnum, _, dax, day, _ = MAPS[dest]
        x, y = portal["x"], portal["y"]
        out.append(
            f'INSERT INTO config."EnterGate" ("Id","TargetGateId","GameMapDefinitionId",'
            f'"X1","Y1","X2","Y2","LevelRequirement","Number") '
            f'SELECT gen_random_uuid(), tg."Id", m."Id", {max(x-1,0)},{max(y-1,0)},'
            f'{min(x+1,255)},{min(y+1,255)},{portal["nivel_requerido"]},{gate_no} '
            f'FROM config."GameMapDefinition" m '
            f'JOIN config."GameMapDefinition" dm ON dm."Number"={dnum} '
            f'JOIN config."ExitGate" tg ON tg."MapId"=dm."Id" AND tg."IsSpawnGate" '
            f'AND tg."X1"={dax-2} AND tg."Y1"={day-2} '
            f'WHERE m."Number"={num};')
# gates de otros mapas que caian en los 8: reapuntar a la llegada nueva
for slug, (num, name, ax, ay, lvl) in MAPS.items():
    out.append(
        f'UPDATE config."EnterGate" g SET "TargetGateId"=tg."Id" '
        f'FROM config."ExitGate" og JOIN config."GameMapDefinition" om ON om."Id"=og."MapId", '
        f'config."ExitGate" tg JOIN config."GameMapDefinition" dm ON dm."Id"=tg."MapId" '
        f'WHERE g."TargetGateId"=og."Id" AND om."Number"={num} AND dm."Number"={num} '
        f'AND tg."IsSpawnGate" AND tg."X1"={ax-2} AND tg."Y1"={ay-2};')

# warps: nivel de diseno + llegada nueva
warp_index = {0: 2, 2: 4, 1: 8, 7: 11, 8: 21, 10: 23, 33: 25, 38: 30}
for slug, (num, name, ax, ay, lvl) in MAPS.items():
    out.append(
        f'UPDATE config."WarpInfo" w SET "LevelRequirement"={lvl}, "GateId"=tg."Id" '
        f'FROM config."ExitGate" tg JOIN config."GameMapDefinition" dm ON dm."Id"=tg."MapId" '
        f'WHERE w."Index"={warp_index[num]} AND dm."Number"={num} AND tg."IsSpawnGate" '
        f'AND tg."X1"={ax-2} AND tg."Y1"={ay-2};')

# spawns + NPC de diseno
out.append(f'DELETE FROM config."MonsterSpawnArea" s USING config."GameMapDefinition" m '
           f'WHERE m."Id"=s."GameMapId" AND m."Number" IN ({ids});')
for slug, (num, name, ax, ay, lvl) in MAPS.items():
    for z in spawns[slug]["zonas_spawn"]:
        desig = MONSTER.get(z["monstruo_openmu"], z["monstruo_openmu"])
        half = 3 if z["cantidad"] == 1 else max(5, int(z["radio_tiles"] * 0.65))
        x1, x2 = max(z["x"] - half, 1), min(z["x"] + half, 254)
        y1, y2 = max(z["y"] - half, 1), min(z["y"] + half, 254)
        out.append(
            f'INSERT INTO config."MonsterSpawnArea" ("Id","MonsterDefinitionId","GameMapId",'
            f'"X1","Y1","X2","Y2","Direction","Quantity","SpawnTrigger","WaveNumber") '
            f'SELECT gen_random_uuid(), d."Id", m."Id", {x1},{y1},{x2},{y2},0,'
            f'{z["cantidad"]},0,0 FROM config."GameMapDefinition" m, '
            f'(SELECT "Id" FROM config."MonsterDefinition" '
            f'WHERE split_part("Designation",\'|\',1)={q(desig)} ORDER BY "Number" LIMIT 1) d '
            f'WHERE m."Number"={num};')
    for n in spawns[slug]["npc"]:
        out.append(
            f'INSERT INTO config."MonsterSpawnArea" ("Id","MonsterDefinitionId","GameMapId",'
            f'"X1","Y1","X2","Y2","Direction","Quantity","SpawnTrigger","WaveNumber") '
            f'SELECT gen_random_uuid(), d."Id", m."Id", {n["x"]},{n["y"]},{n["x"]},{n["y"]},'
            f'2,1,0,0 FROM config."GameMapDefinition" m, '
            f'(SELECT "Id" FROM config."MonsterDefinition" WHERE "Number"={npc_number(n["npc"])} '
            f'ORDER BY "Number" LIMIT 1) d WHERE m."Number"={num};')

# hogares de clase (elfa 3, bruja 51) -> Capital
out.append(
    'UPDATE config."CharacterClass" c SET "HomeMapId"=m."Id" '
    'FROM config."GameMapDefinition" m, config."GameMapDefinition" old '
    'WHERE m."Number"=0 AND old."Id"=c."HomeMapId" AND old."Number" IN (3,51);')
out.append("COMMIT;")
print("\n".join(out))
