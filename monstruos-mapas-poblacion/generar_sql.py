#!/usr/bin/env python3
"""Genera aplicar-poblacion.sql y revertir-poblacion.sql desde poblacion.json.
OFFLINE: solo escribe archivos, no se conecta a ninguna BD.
Mecanismo identico al ya integrado (../mapas-8/integrar_servidor.py):
MonsterSpawnArea por Designation de plantilla / Number de NPC, rectangulo
half=max(5, radio*0.65), boss half=3, NPC Direction=2 Quantity=1.
"""
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
pob = json.load(open(os.path.join(ROOT, "poblacion.json"), encoding="utf-8"))

MONSTER = {  # slot -> Designation plantilla (copiado de integrar_servidor.py)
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
    # Kundun no existe como MonsterDefinition en la plantilla OpenMU
    # (el spawn del boss final nunca se creo): la definicion del boss es
    # Illusion of Kundun 7 (nv 140, HP 140000), la mas fuerte de la serie.
    "Kundun": "Illusion of Kundun 7",
}


def npc_number(rol):
    n = rol.lower()
    if "herrero" in n:
        return 251
    if "sacerdotisa" in n:
        return 235
    if "marlon" in n:
        return 229
    if "mascotas" in n:
        return 226
    if "banquero" in n or "baúl" in n:
        return 240
    if "gremios" in n:
        return 241
    if "guardia" in n:
        return 247
    if "mercader oscuro" in n:
        return 237
    if "guía" in n:
        return 242
    return 253  # mercader


def q(s):
    return "'" + s.replace("'", "''") + "'"


mapas = pob["mapas"]
ids = ",".join(str(m["numero_servidor"]) for m in mapas.values())
zonas = sum(len(m["zonas_spawn"]) for m in mapas.values())
npc = sum(len(m["npc"]) for m in mapas.values())
spawns = sum(z["cantidad"] for m in mapas.values() for z in m["zonas_spawn"])
designations = sorted({z.get("definicion_clon") or
                       MONSTER.get(z["monstruo_openmu"], z["monstruo_openmu"])
                       for m in mapas.values() for z in m["zonas_spawn"]})
npc_numbers = sorted({npc_number(n["npc"]) for m in mapas.values() for n in m["npc"]})

L = [f"""-- Dripus poblacion v3 (avisos corregidos): {zonas} zonas, {spawns} spawns, {npc} NPC en los 8 mapas.
-- NO aplicado automaticamente: correr via aplicar.sh (respaldo pg_dump previo)
-- o a mano con psql -v ON_ERROR_STOP=1. Todo va en una transaccion.
BEGIN;
-- 1) Respaldo previo de la tabla completa (una vez; si ya existe, se respeta)
CREATE TABLE IF NOT EXISTS config."MonsterSpawnArea_backup_poblacion_20261218"
    AS TABLE config."MonsterSpawnArea";

-- 1b) Clon escalado Skeleton Warrior Veterano (Mazmorra nv 255 vs Capital
-- nv 22, misma MonsterDefinition era el aviso): mismo Number/modelo que
-- Skeleton Warrior, Designation propia y stats de entrada endgame
-- (nv 75, HP 9000, dano 240-255, defensa 170; referencia Balrog nv66).
-- Idempotente: si el clon ya existe, solo reaplica los stats.
INSERT INTO config."MonsterDefinition"
    ("Id","AttackSkillId","MerchantStoreId","GameConfigurationId","Number","Designation",
     "MoveRange","AttackRange","ViewRange","MoveDelay","AttackDelay","RespawnDelay",
     "Attribute","NumberOfMaximumItemDrops","NpcWindow","ObjectKind",
     "IntelligenceTypeName","IntroducedIn","IsActive")
SELECT gen_random_uuid(), "AttackSkillId","MerchantStoreId","GameConfigurationId","Number",
       'Skeleton Warrior Veterano',
       "MoveRange","AttackRange","ViewRange","MoveDelay","AttackDelay","RespawnDelay",
       "Attribute","NumberOfMaximumItemDrops","NpcWindow","ObjectKind",
       "IntelligenceTypeName","IntroducedIn","IsActive"
FROM config."MonsterDefinition"
WHERE split_part("Designation",'|',1)='Skeleton Warrior'
  AND NOT EXISTS (SELECT 1 FROM config."MonsterDefinition"
                  WHERE split_part("Designation",'|',1)='Skeleton Warrior Veterano');
INSERT INTO config."MonsterAttribute" ("Id","AttributeDefinitionId","MonsterDefinitionId","Value")
SELECT gen_random_uuid(), ma."AttributeDefinitionId", clon."Id", ma."Value"
FROM config."MonsterAttribute" ma
JOIN config."MonsterDefinition" orig ON orig."Id"=ma."MonsterDefinitionId"
  AND split_part(orig."Designation",'|',1)='Skeleton Warrior'
JOIN config."MonsterDefinition" clon
  ON split_part(clon."Designation",'|',1)='Skeleton Warrior Veterano'
WHERE NOT EXISTS (SELECT 1 FROM config."MonsterAttribute" x
                  WHERE x."MonsterDefinitionId"=clon."Id"
                    AND x."AttributeDefinitionId"=ma."AttributeDefinitionId");
UPDATE config."MonsterAttribute" ma SET "Value"=v.valor
FROM config."MonsterDefinition" clon
JOIN config."AttributeDefinition" a ON true
JOIN (VALUES ('Level',75),('Maximum Health',9000),
             ('Minimum Physical Base Damage',240),
             ('Maximum Physical Base Damage',255),
             ('Base Defense',170),('Attack Rate (PvM)',340),
             ('Defense Rate (PvM)',110)) AS v(nombre,valor)
  ON v.nombre=a."Designation"
WHERE ma."MonsterDefinitionId"=clon."Id"
  AND split_part(clon."Designation",'|',1)='Skeleton Warrior Veterano'
  AND ma."AttributeDefinitionId"=a."Id";
-- 2) Verificaciones previas: aborta sin tocar nada si algo no resuelve
DO $$
BEGIN
    IF (SELECT count(*) FROM config."GameMapDefinition" WHERE "Number" IN ({ids})) <> 8 THEN
        RAISE EXCEPTION 'No estan los 8 mapas Dripus ({ids})';
    END IF;
    IF (SELECT count(DISTINCT split_part("Designation", '|', 1))
        FROM config."MonsterDefinition"
        WHERE split_part("Designation", '|', 1) IN ({",".join(q(d) for d in designations)}))
       <> {len(designations)} THEN
        RAISE EXCEPTION 'Algun tipo de monstruo no resuelve en MonsterDefinition';
    END IF;
    IF (SELECT count(DISTINCT "Number") FROM config."MonsterDefinition"
        WHERE "Number" IN ({",".join(str(n) for n in npc_numbers)})) <> {len(npc_numbers)} THEN
        RAISE EXCEPTION 'Algun NPC no resuelve en MonsterDefinition';
    END IF;
END $$;
-- 3) Reemplazar solo los spawns de los 8 mapas (monstruos + NPC van en la misma tabla)
DELETE FROM config."MonsterSpawnArea" s USING config."GameMapDefinition" m
WHERE m."Id" = s."GameMapId" AND m."Number" IN ({ids});"""]

for slug, m in mapas.items():
    num = m["numero_servidor"]
    L.append(f"-- {m['nombre']} (mapa {num}, nv {m['nivel_min']}-{m['nivel_max']})")
    for z in m["zonas_spawn"]:
        desig = z.get("definicion_clon") or MONSTER.get(z["monstruo_openmu"], z["monstruo_openmu"])
        x1, y1, x2, y2 = z["rect_spawn"]
        L.append(
            f"INSERT INTO config.\"MonsterSpawnArea\" (\"Id\",\"MonsterDefinitionId\",\"GameMapId\","
            f"\"X1\",\"Y1\",\"X2\",\"Y2\",\"Direction\",\"Quantity\",\"SpawnTrigger\",\"WaveNumber\") "
            f"SELECT gen_random_uuid(), d.\"Id\", m.\"Id\", {x1},{y1},{x2},{y2},0,{z['cantidad']},0,0 "
            f"FROM config.\"GameMapDefinition\" m, "
            f"(SELECT \"Id\" FROM config.\"MonsterDefinition\" "
            f"WHERE split_part(\"Designation\",'|',1)={q(desig)} ORDER BY \"Number\" LIMIT 1) d "
            f"WHERE m.\"Number\"={num}; -- {z['nombre_dripus']} nv{z['nivel_sugerido']}"
            + (" BOSS" if z["boss"] else " NUEVA" if z["nueva"] else ""))
    for n in m["npc"]:
        L.append(
            f"INSERT INTO config.\"MonsterSpawnArea\" (\"Id\",\"MonsterDefinitionId\",\"GameMapId\","
            f"\"X1\",\"Y1\",\"X2\",\"Y2\",\"Direction\",\"Quantity\",\"SpawnTrigger\",\"WaveNumber\") "
            f"SELECT gen_random_uuid(), d.\"Id\", m.\"Id\", {n['x']},{n['y']},{n['x']},{n['y']},2,1,0,0 "
            f"FROM config.\"GameMapDefinition\" m, "
            f"(SELECT \"Id\" FROM config.\"MonsterDefinition\" WHERE \"Number\"={npc_number(n['npc'])} "
            f"ORDER BY \"Number\" LIMIT 1) d WHERE m.\"Number\"={num}; -- NPC {n['nombre_dripus']}"
            + (" NUEVO" if n["nuevo"] else ""))

L.append(f"""-- 4) Verificacion de conteos dentro de la transaccion (aborta si no cuadra)
DO $$
DECLARE filas int; cantidad int;
BEGIN
    SELECT count(*), coalesce(sum(s."Quantity"), 0) INTO filas, cantidad
    FROM config."MonsterSpawnArea" s JOIN config."GameMapDefinition" m ON m."Id" = s."GameMapId"
    WHERE m."Number" IN ({ids});
    IF filas <> {zonas + npc} OR cantidad <> {spawns + npc} THEN
        RAISE EXCEPTION 'Conteos no cuadran: filas=% cantidad=% (esperado {zonas + npc}/{spawns + npc})', filas, cantidad;
    END IF;
END $$;
SELECT m."Number", m."Name", count(*) AS filas, sum(s."Quantity") AS cantidad
FROM config."MonsterSpawnArea" s JOIN config."GameMapDefinition" m ON m."Id" = s."GameMapId"
WHERE m."Number" IN ({ids}) GROUP BY m."Number", m."Name" ORDER BY m."Number";
COMMIT;
-- Despues: reiniciar el servidor OpenMU y validar en cliente serial por mapa.""")
open(os.path.join(ROOT, "aplicar-poblacion.sql"), "w", encoding="utf-8").write("\n".join(L) + "\n")

R = f"""-- Reversion de la poblacion v3: restaura los spawns de los 8 mapas desde
-- config."MonsterSpawnArea_backup_poblacion_20261218" (creada por aplicar).
BEGIN;
CREATE TABLE IF NOT EXISTS config."MonsterSpawnArea_backup_antes_revertir_20261218"
    AS TABLE config."MonsterSpawnArea";
DO $$
BEGIN
    IF to_regclass('config."MonsterSpawnArea_backup_poblacion_20261218"') IS NULL THEN
        RAISE EXCEPTION 'No existe la tabla respaldo de poblacion; nada que revertir';
    END IF;
END $$;
DELETE FROM config."MonsterSpawnArea" s USING config."GameMapDefinition" m
WHERE m."Id" = s."GameMapId" AND m."Number" IN ({ids});
INSERT INTO config."MonsterSpawnArea"
    ("Id","MonsterDefinitionId","GameMapId","X1","Y1","X2","Y2","Direction","Quantity","SpawnTrigger","WaveNumber")
SELECT b."Id", b."MonsterDefinitionId", b."GameMapId", b."X1", b."Y1", b."X2", b."Y2",
       b."Direction", b."Quantity", b."SpawnTrigger", b."WaveNumber"
FROM config."MonsterSpawnArea_backup_poblacion_20261218" b
JOIN config."GameMapDefinition" m ON m."Id" = b."GameMapId"
WHERE m."Number" IN ({ids});
-- Quitar el clon veterano (los spawns restaurados ya no lo referencian)
DELETE FROM config."MonsterAttribute" ma USING config."MonsterDefinition" d
WHERE ma."MonsterDefinitionId"=d."Id"
  AND split_part(d."Designation",'|',1)='Skeleton Warrior Veterano';
DELETE FROM config."MonsterDefinition"
WHERE split_part("Designation",'|',1)='Skeleton Warrior Veterano';
SELECT m."Number", m."Name", count(*) AS filas, sum(s."Quantity") AS cantidad
FROM config."MonsterSpawnArea" s JOIN config."GameMapDefinition" m ON m."Id" = s."GameMapId"
WHERE m."Number" IN ({ids}) GROUP BY m."Number", m."Name" ORDER BY m."Number";
COMMIT;
-- Despues: reiniciar el servidor OpenMU."""
open(os.path.join(ROOT, "revertir-poblacion.sql"), "w", encoding="utf-8").write(R + "\n")
print(f"aplicar-poblacion.sql: {zonas} zonas + {npc} NPC = {zonas + npc} inserts, "
      f"cantidad total {spawns + npc}; revertir-poblacion.sql listo")
