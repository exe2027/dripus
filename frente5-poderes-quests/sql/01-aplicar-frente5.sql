-- DRIPUS frente5 (2026-12-20): poderes Shadow Knight + quests evolución/alas.
-- Idempotente, transaccional, con respaldo previo (una sola vez).
-- Requiere servidor OpenMU DETENIDO (la config se carga al arrancar).
-- Revertir: sql/02-revertir-frente5.sql
BEGIN;

-- Respaldos (conservan el estado pre-frente5 aunque se re-ejecute)
CREATE TABLE IF NOT EXISTS config."Skill_backup_frente5" AS TABLE config."Skill";
CREATE TABLE IF NOT EXISTS config."SkillCharacterClass_backup_frente5" AS TABLE config."SkillCharacterClass";
CREATE TABLE IF NOT EXISTS config."AttributeRequirement_backup_frente5" AS TABLE config."AttributeRequirement";
CREATE TABLE IF NOT EXISTS config."QuestDefinition_backup_frente5" AS TABLE config."QuestDefinition";
CREATE TABLE IF NOT EXISTS config."QuestReward_backup_frente5" AS TABLE config."QuestReward";
CREATE TABLE IF NOT EXISTS data."SkillEntry_backup_frente5" AS TABLE data."SkillEntry";

-- Freno: deben existir los 9 poderes base del piloto
DO $$
BEGIN
  IF (SELECT count(*) FROM config."Skill" WHERE "Number" IN (19,22,23,41,42,43,44,48,232)) <> 9 THEN
    RAISE EXCEPTION 'frente5: no hay exactamente 9 skills base Shadow Knight';
  END IF;
END $$;

-- 1) Renombrar los 9 a identidad Dripus (EN). 42: la arquitectura decía
--    "Rageful Blow" = nombre de plantilla; se usa "Wrath of the Oath"
--    (propuesto, pendiente juicio del dueño).
UPDATE config."Skill" SET "Name" = v.nombre || '||es=' || v.nombre
FROM (VALUES
  (23,'Crimson Slash'),(19,'Falling Oath'),(22,'Cyclone Guard'),
  (48,'Swell of the Drop'),(41,'Blood Storm'),(43,'Death Mark'),
  (42,'Wrath of the Oath'),(232,'Sovereign Fall'),(44,'Crescent Eclipse')
) AS v(numero,nombre)
WHERE config."Skill"."Number" = v.numero
  AND config."Skill"."Name" <> v.nombre || '||es=' || v.nombre;

-- 2) Crear ultimate 344 Ruby Judgment (NO existía en BD viva: hueco 339-346).
--    Base: fila 44 (DirectHit físico). Coste del inicializador plantilla
--    (AG 29 / maná 87), daño piloto 180 (> Sovereign Fall 110), rango 3.
--    Solo Blade Master (= Blade Sovereign, evolución final).
INSERT INTO config."Skill" ("Id","ElementalModifierTargetId","MagicEffectDefId",
  "MasterDefinitionId","GameConfigurationId","Number","Name","Range",
  "DamageType","SkillType","Target","ImplicitTargetRange","TargetRestriction",
  "MovesToTarget","MovesTarget","AttackDamage","AreaSkillSettingsId",
  "NumberOfHitsPerAttack","SkipElementalModifier")
SELECT gen_random_uuid(), NULL, NULL, NULL, s."GameConfigurationId", 344,
  'Ruby Judgment||es=Ruby Judgment', 3, s."DamageType", s."SkillType",
  s."Target", 0, s."TargetRestriction", false, false, 180, NULL, 1, true
FROM config."Skill" s
WHERE s."Number" = 44
  AND NOT EXISTS (SELECT 1 FROM config."Skill" x WHERE x."Number" = 344);

INSERT INTO config."SkillCharacterClass" ("SkillId","CharacterClassId")
SELECT s."Id", cc."Id" FROM config."Skill" s, config."CharacterClass" cc
WHERE s."Number" = 344 AND cc."Number" = 7  -- Blade Master
ON CONFLICT DO NOTHING;

-- Consumo 344: Current Ability 29, Current Mana 87 (SkillId = consume)
INSERT INTO config."AttributeRequirement" ("Id","AttributeId","SkillId","MinimumValue")
SELECT gen_random_uuid(), ad."Id", s."Id", v.valor
FROM config."Skill" s
JOIN (VALUES ('Current Ability',29),('Current Mana',87)) AS v(desig,valor) ON true
JOIN config."AttributeDefinition" ad ON split_part(ad."Designation",'||',1) = v.desig
WHERE s."Number" = 344
  AND NOT EXISTS (SELECT 1 FROM config."AttributeRequirement" ar
                  WHERE ar."SkillId" = s."Id" AND ar."AttributeId" = ad."Id");

-- 3) Gating por etapa (diseño aprobado): base 19/22/23/48; Warden 41/43/42;
--    Sovereign 232/44; ultimate 344 solo Sovereign.
--    41 fuera Dark Knight(4); 44 solo Blade Master(7); 232 solo Blade Master.
DELETE FROM config."SkillCharacterClass" scc
USING config."Skill" s, config."CharacterClass" cc
WHERE scc."SkillId" = s."Id" AND scc."CharacterClassId" = cc."Id"
  AND ((s."Number" = 41 AND cc."Number" = 4)
    OR (s."Number" = 44 AND cc."Number" IN (4,6))
    OR (s."Number" = 232 AND cc."Number" = 6));

-- Requisito de nivel (SkillId1 = requirement): 41→150, 44→380, 232:100→380, 344→400
INSERT INTO config."AttributeRequirement" ("Id","AttributeId","SkillId1","MinimumValue")
SELECT gen_random_uuid(), ad."Id", s."Id", v.nivel
FROM (VALUES (41,150),(44,380),(344,400)) AS v(numero,nivel)
JOIN config."Skill" s ON s."Number" = v.numero
JOIN config."AttributeDefinition" ad ON split_part(ad."Designation",'||',1) = 'Level'
WHERE NOT EXISTS (SELECT 1 FROM config."AttributeRequirement" ar
                  WHERE ar."SkillId1" = s."Id" AND ar."AttributeId" = ad."Id");
UPDATE config."AttributeRequirement" ar SET "MinimumValue" = 380
FROM config."Skill" s, config."AttributeDefinition" ad
WHERE ar."SkillId1" = s."Id" AND ar."AttributeId" = ad."Id"
  AND s."Number" = 232 AND split_part(ad."Designation",'||',1) = 'Level'
  AND ar."MinimumValue" <> 380;

-- 4) Quest final 380/400: los clones grupo0 núm6 estaban calificados por la
--    clase MAESTRA (ya evolucionada) => la segunda clase no podía tomarla
--    (PlayerQuestExtensions/TalkNpcAction filtran por QualifiedCharacter).
--    Se recalifica a la segunda clase de cada linaje; la recompensa de
--    evolución + alas épicas (ítem a inventario) queda igual.
UPDATE config."QuestDefinition" q SET "QualifiedCharacterId" = segunda."Id"
FROM (VALUES (7,6),(3,2),(11,10),(13,12),(17,16),(23,22),(25,24))
     AS v(maestra,segunda)
JOIN config."CharacterClass" cm ON cm."Number" = v.maestra
JOIN config."CharacterClass" segunda ON segunda."Number" = v.segunda
WHERE q."Group" = 0 AND q."Number" = 6 AND q."QualifiedCharacterId" = cm."Id";

-- 5) Alas evo1: estaban en quest 220 (Gain Hero Status); el diseño es
--    entregarlas al evolucionar (quest 150 Treasures, grupo0 núm1) para las
--    4 clases con primera evolución. Hielo/Vikingo/Orco (nacen 2ª clase)
--    conservan su entrega en 220 Icarus. Ítem a inventario, nunca equipado.
UPDATE config."QuestReward" r SET "QuestDefinitionId" = destino."Id"
FROM data."Item" i
JOIN config."ItemDefinition" d ON d."Id" = i."DefinitionId"
JOIN config."QuestDefinition" origen ON origen."Group" = 0 AND origen."Number" = 2
JOIN config."CharacterClass" cc ON cc."Id" = origen."QualifiedCharacterId"
JOIN (VALUES ('Blade Knight','Dark Knight'),('Soul Master','Dark Wizard'),
             ('Muse Elf','Fairy Elf'),('Bloody Summoner','Summoner'))
     AS v(segunda,base) ON v.segunda = split_part(cc."Name",'||',1)
JOIN config."CharacterClass" cb ON split_part(cb."Name",'||',1) = v.base
JOIN config."QuestDefinition" destino
  ON destino."Group" = 0 AND destino."Number" = 1
 AND destino."QualifiedCharacterId" = cb."Id"
WHERE r."ItemRewardId" = i."Id" AND r."QuestDefinitionId" = origen."Id"
  AND split_part(d."Name",'||',1) LIKE 'Alas de evolución%';

-- 6) Otorgar 344 a testgmDk (personaje de prueba) para castear el ultimate
--    en la corrida serial de cliente. No es vía de aprendizaje de diseño.
INSERT INTO data."SkillEntry" ("Id","CharacterId","SkillId","Level")
SELECT gen_random_uuid(), c."Id", s."Id", 0
FROM data."Character" c, config."Skill" s
WHERE c."Name" = 'testgmDk' AND s."Number" = 344
  AND NOT EXISTS (SELECT 1 FROM data."SkillEntry" se
                  WHERE se."CharacterId" = c."Id" AND se."SkillId" = s."Id");

COMMIT;
