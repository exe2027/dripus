-- DRIPUS alas por evolución (vía A) + restauración poda/reglas tras reinicio de VM.
-- Idempotente: se puede correr de nuevo sin duplicar.
BEGIN;

-- Respaldos
CREATE TABLE IF NOT EXISTS config."WarpInfo_backup_20261218" AS TABLE config."WarpInfo";
CREATE TABLE IF NOT EXISTS config."ItemDefinition_backup_20261218_alas" AS TABLE config."ItemDefinition";
CREATE TABLE IF NOT EXISTS config."QuestReward_backup_20261218_alas" AS TABLE config."QuestReward";
CREATE TABLE IF NOT EXISTS config."QuestDefinition_backup_20261218_alas" AS TABLE config."QuestDefinition";

-- Poda a 8 mapas (nombres Dripus)
DELETE FROM config."WarpInfo" WHERE "Index" NOT IN (2,4,8,11,21,23,25,30);
UPDATE config."WarpInfo" SET "Name" = CASE "Index"
  WHEN 2 THEN 'Valle de las Quests — Capital' WHEN 4 THEN 'Cumbres Heladas'
  WHEN 8 THEN 'Mazmorra del Inframundo' WHEN 11 THEN 'Ciudad Sumergida'
  WHEN 21 THEN 'Desierto de Ceniza' WHEN 23 THEN 'Islas del Cielo'
  WHEN 25 THEN 'Selva Oscura' WHEN 30 THEN 'Volcán Infernal' END;

-- 14 alas propias: clon de la definición equivalente por clase (mismo
-- Group/Number para que el cliente use el glTF del pack por capas ya mapeado),
-- nombre en español, ligadas al personaje: sin trade, sin venta NPC/personal,
-- sin drop, sin drop de monstruos.
INSERT INTO config."ItemDefinition"
SELECT gen_random_uuid(), d."ItemSlotId", d."ConsumeEffectId", d."SkillId",
  d."GameConfigurationId", d."Number", d."Width", d."Height", false,
  d."IsAmmunition", true, v.nombre, d."DropLevel", d."MaximumItemLevel",
  d."Durability", d."Group", 0, d."MaximumSockets", d."PetExperienceFormula",
  d."StorageLimitPerCharacter", d."MaximumDropLevel", false, false, false,
  d."IsRepairable", false, d."IsStorable", false, d."IntroducedIn", true,
  d."PriceDefinitionId", d."ExcellentBonus", d."ExcellentRaisesLevel", d."StatProfileId"
FROM (VALUES
  (12,1,'Alas de evolución — Mago Oscuro'),(12,37,'Alas épicas — Mago Oscuro'),
  (12,2,'Alas de evolución — Caballero Oscuro'),(12,36,'Alas épicas — Caballero Oscuro'),
  (12,0,'Alas de evolución — Elfa'),(12,38,'Alas épicas — Elfa'),
  (12,6,'Alas de evolución — Caballero de Hielo'),(12,39,'Alas épicas — Caballero de Hielo'),
  (13,30,'Capa de evolución — Vikingo'),(12,40,'Alas épicas — Vikingo'),
  (12,41,'Alas de evolución — Bruja'),(12,43,'Alas épicas — Bruja'),
  (12,49,'Capa de evolución — Orco'),(12,50,'Alas épicas — Orco')
) AS v(grupo,numero,nombre)
JOIN config."ItemDefinition" d ON d."Group"=v.grupo AND d."Number"=v.numero
  AND d."Name" NOT LIKE 'Alas %' AND d."Name" NOT LIKE 'Capa de evolución%'
WHERE NOT EXISTS (SELECT 1 FROM config."ItemDefinition" x WHERE x."Name"=v.nombre);

-- Clases permitidas: copiar las del ítem fuente (mismo Group/Number, nombre original)
INSERT INTO config."ItemDefinitionCharacterClass" ("ItemDefinitionId","CharacterClassId")
SELECT n."Id", c."CharacterClassId"
FROM config."ItemDefinition" n
JOIN config."ItemDefinition" d ON d."Group"=n."Group" AND d."Number"=n."Number" AND d."Id"<>n."Id"
JOIN config."ItemDefinitionCharacterClass" c ON c."ItemDefinitionId"=d."Id"
WHERE (n."Name" LIKE 'Alas %' OR n."Name" LIKE 'Capa de evolución%')
ON CONFLICT DO NOTHING;

-- Instancias plantilla de recompensa (ItemReward apunta a data.Item)
INSERT INTO data."Item" ("Id","DefinitionId","ItemSlot","Durability","Level","HasSkill","SocketCount","PetExperience")
SELECT gen_random_uuid(), n."Id", 0, n."Durability", 0, false, 0, 0
FROM config."ItemDefinition" n
WHERE (n."Name" LIKE 'Alas %' OR n."Name" LIKE 'Capa de evolución%')
  AND NOT EXISTS (SELECT 1 FROM data."Item" i WHERE i."DefinitionId"=n."Id");

-- Épica: clonar la quest final de tercera clase (grupo 0 núm 6, sin clase)
-- en 7 copias calificadas por clase maestra, copiar requisitos/recompensas
-- y borrar la original, para que cada clase reciba sus alas épicas.
DO $$
DECLARE orig uuid; clase record; nueva uuid; ala text;
BEGIN
  SELECT "Id" INTO orig FROM config."QuestDefinition"
   WHERE "Group"=0 AND "Number"=6 AND "QualifiedCharacterId" IS NULL;
  IF orig IS NOT NULL THEN
    FOR clase IN SELECT * FROM (VALUES
      ('Blade Master','Alas épicas — Caballero Oscuro'),
      ('Grand Master','Alas épicas — Mago Oscuro'),
      ('High Elf','Alas épicas — Elfa'),
      ('Duel Master','Alas épicas — Caballero de Hielo'),
      ('Lord Emperor','Alas épicas — Vikingo'),
      ('Dimension Master','Alas épicas — Bruja'),
      ('Fist Master','Alas épicas — Orco')) AS v(nombre,ala)
    LOOP
      nueva := gen_random_uuid();
      INSERT INTO config."QuestDefinition"
      SELECT nueva, q."QuestGiverId", cc."Id", q."MonsterDefinitionId", q."Name",
        q."Group", q."Number", q."StartingNumber", q."RefuseNumber", q."Repeatable",
        q."RequiresClientAction", q."RequiredStartMoney", q."MinimumCharacterLevel",
        q."MaximumCharacterLevel"
      FROM config."QuestDefinition" q, config."CharacterClass" cc
      WHERE q."Id"=orig AND split_part(cc."Name",'||',1)=clase.nombre;
      INSERT INTO config."QuestMonsterKillRequirement"
        SELECT gen_random_uuid(), "MonsterId", nueva, "MinimumNumber"
        FROM config."QuestMonsterKillRequirement" WHERE "QuestDefinitionId"=orig;
      INSERT INTO config."QuestItemRequirement"
        SELECT gen_random_uuid(), "ItemId", "DropItemGroupId", nueva, "MinimumNumber"
        FROM config."QuestItemRequirement" WHERE "QuestDefinitionId"=orig;
      INSERT INTO config."QuestReward"
        SELECT gen_random_uuid(), "ItemRewardId", "AttributeRewardId", "SkillRewardId",
          nueva, "RewardType", "Value"
        FROM config."QuestReward" WHERE "QuestDefinitionId"=orig;
      INSERT INTO config."QuestReward" ("Id","ItemRewardId","QuestDefinitionId","RewardType","Value")
        SELECT gen_random_uuid(), i."Id", nueva, 3, 1
        FROM data."Item" i JOIN config."ItemDefinition" d ON d."Id"=i."DefinitionId"
        WHERE d."Name"=clase.ala;
    END LOOP;
    DELETE FROM config."QuestReward" WHERE "QuestDefinitionId"=orig;
    DELETE FROM config."QuestMonsterKillRequirement" WHERE "QuestDefinitionId"=orig;
    DELETE FROM config."QuestItemRequirement" WHERE "QuestDefinitionId"=orig;
    DELETE FROM config."QuestDefinition" WHERE "Id"=orig;
  END IF;
END $$;

-- Recompensas evo1: Gain Hero Status (grupo 0 núm 2) para DK/DW/Elfa/Bruja;
-- Clearing a Path to Icarus (grupo 18 núm 88) para Hielo/Vikingo/Orco.
INSERT INTO config."QuestReward" ("Id","ItemRewardId","QuestDefinitionId","RewardType","Value")
SELECT gen_random_uuid(), i."Id", q."Id", 3, 1
FROM (VALUES
  (0,2,'Blade Knight','Alas de evolución — Caballero Oscuro'),
  (0,2,'Soul Master','Alas de evolución — Mago Oscuro'),
  (0,2,'Muse Elf','Alas de evolución — Elfa'),
  (0,2,'Bloody Summoner','Alas de evolución — Bruja'),
  (18,88,'Magic Gladiator','Alas de evolución — Caballero de Hielo'),
  (18,88,'Dark Lord','Capa de evolución — Vikingo'),
  (18,88,'Rage Fighter','Capa de evolución — Orco')
) AS v(grupo,numero,clase,ala)
JOIN config."CharacterClass" cc ON split_part(cc."Name",'||',1)=v.clase
JOIN config."QuestDefinition" q ON q."Group"=v.grupo AND q."Number"=v.numero
  AND q."QualifiedCharacterId"=cc."Id"
JOIN data."Item" i ON i."DefinitionId"=(SELECT "Id" FROM config."ItemDefinition" WHERE "Name"=v.ala)
WHERE NOT EXISTS (SELECT 1 FROM config."QuestReward" r
  WHERE r."QuestDefinitionId"=q."Id" AND r."ItemRewardId"=i."Id");

COMMIT;
