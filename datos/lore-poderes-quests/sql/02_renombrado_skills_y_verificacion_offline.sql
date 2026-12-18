-- ============================================================================
-- DRIPUS — Renombrado offline de skills no ambiguas + auditoría de quests/alas
-- Estado: OFFLINE (NO ejecutado contra ninguna BD viva; requiere respaldo 01)
-- Rama: gemini/lore-poderes-quests
-- ============================================================================
-- Regla:
--   1. Solo se renombran aquí números internos de plantilla SIN ambigüedad
--      (1 a 1 con un único poder Dripus y sin asterisco de confirmación).
--   2. Los números compartidos entre clases (22, 51, 62, 76, 215, 224, 237)
--      o marcados con * en ARQUITECTURA-LORE-Y-PODERES.md (344, 40, 30-36,
--      426, 77, 16, 495, 39, 521) NO se sobrescriben a ciegas: se auditan
--      con las consultas SELECT al final antes del piloto Shadow Knight.

BEGIN;

-- Shadow Knight -> Blade Warden -> Blade Sovereign (piloto prioritario)
UPDATE config."Skill" SET "Name" = 'Crimson Slash'    WHERE "Number" = 23;
UPDATE config."Skill" SET "Name" = 'Falling Oath'     WHERE "Number" = 19;
UPDATE config."Skill" SET "Name" = 'Swell of the Drop' WHERE "Number" = 48;
UPDATE config."Skill" SET "Name" = 'Blood Storm'      WHERE "Number" = 41;
UPDATE config."Skill" SET "Name" = 'Death Mark'       WHERE "Number" = 43;
UPDATE config."Skill" SET "Name" = 'Rageful Blow'     WHERE "Number" = 42;
UPDATE config."Skill" SET "Name" = 'Sovereign Fall'   WHERE "Number" = 232;
UPDATE config."Skill" SET "Name" = 'Crescent Eclipse' WHERE "Number" = 44;

-- Dark Sage -> Soul Sage -> Archmage
UPDATE config."Skill" SET "Name" = 'Void Bolt'        WHERE "Number" = 17;
UPDATE config."Skill" SET "Name" = 'Ember Word'       WHERE "Number" = 4;
UPDATE config."Skill" SET "Name" = 'Frost Script'     WHERE "Number" = 7;
UPDATE config."Skill" SET "Name" = 'Hellfire Lecture' WHERE "Number" = 10;

-- Elf Huntress -> Elf Muse -> Elf Queen
UPDATE config."Skill" SET "Name" = 'Piercing Arrow'    WHERE "Number" = 52;
UPDATE config."Skill" SET "Name" = 'Triple Bloom Shot' WHERE "Number" = 24;
UPDATE config."Skill" SET "Name" = 'Healing Bloom'     WHERE "Number" = 26;
UPDATE config."Skill" SET "Name" = 'Guardian Blessing' WHERE "Number" = 27;
UPDATE config."Skill" SET "Name" = 'Muse''s Damage'    WHERE "Number" = 28;
UPDATE config."Skill" SET "Name" = 'Arrow Rain'        WHERE "Number" = 235;

-- Ice Knight -> Frost Duelist
UPDATE config."Skill" SET "Name" = 'Frost Strike'      WHERE "Number" = 56;
UPDATE config."Skill" SET "Name" = 'Spiral Frost'      WHERE "Number" = 57;
UPDATE config."Skill" SET "Name" = 'Fire Slash Denied' WHERE "Number" = 55;

-- Viking -> Wolf Emperor
UPDATE config."Skill" SET "Name" = 'Wolf Charge'    WHERE "Number" = 60;
UPDATE config."Skill" SET "Name" = 'War Howl'       WHERE "Number" = 64;
UPDATE config."Skill" SET "Name" = 'Force Wave'     WHERE "Number" = 66;
UPDATE config."Skill" SET "Name" = 'Fire Burst Axe' WHERE "Number" = 61;
UPDATE config."Skill" SET "Name" = 'Stun Roar'      WHERE "Number" = 67;
UPDATE config."Skill" SET "Name" = 'Fire Scream'    WHERE "Number" = 78;

-- Orc Brute -> Fist Tyrant
UPDATE config."Skill" SET "Name" = 'Bone Crush'       WHERE "Number" = 260;
UPDATE config."Skill" SET "Name" = 'Beast Uppercut'   WHERE "Number" = 261;
UPDATE config."Skill" SET "Name" = 'Chain Drive'      WHERE "Number" = 262;
UPDATE config."Skill" SET "Name" = 'Dark Side Rush'   WHERE "Number" = 263;
UPDATE config."Skill" SET "Name" = 'Ignore Defense'   WHERE "Number" = 266;
UPDATE config."Skill" SET "Name" = 'Increase Health'  WHERE "Number" = 267;
UPDATE config."Skill" SET "Name" = 'Rage Roar'        WHERE "Number" = 264;
UPDATE config."Skill" SET "Name" = 'Dragon Slasher'   WHERE "Number" = 265;
UPDATE config."Skill" SET "Name" = 'Charge of Chains' WHERE "Number" = 269;

-- Witch -> Blood Witch -> Void Witch
UPDATE config."Skill" SET "Name" = 'Raven Curse'        WHERE "Number" = 214;
UPDATE config."Skill" SET "Name" = 'Blood Hex'          WHERE "Number" = 221;
UPDATE config."Skill" SET "Name" = 'Sleep of Ashes'     WHERE "Number" = 219;
UPDATE config."Skill" SET "Name" = 'Innovation Hex'     WHERE "Number" = 222;
UPDATE config."Skill" SET "Name" = 'Berserker Debt'     WHERE "Number" = 218;
UPDATE config."Skill" SET "Name" = 'Explosion Hex'      WHERE "Number" = 223;
UPDATE config."Skill" SET "Name" = 'Pollution of Names' WHERE "Number" = 225;

COMMIT;

-- ============================================================================
-- CONSULTAS DE AUDITORÍA (solo lectura) para confirmar antes del piloto
-- ============================================================================

-- 1) Auditar números compartidos o marcados con * (verificar QualifiedCharacters)
SELECT "Number", "Name", "SkillType", "DamageType", "Range"
FROM config."Skill"
WHERE "Number" IN (2, 13, 16, 22, 30, 31, 32, 33, 34, 35, 36, 39, 40, 51, 62, 76, 77, 215, 224, 237, 344, 426, 495, 521)
ORDER BY "Number";

-- 2) Auditar alas de evolución ligadas al personaje (regla: solo ítem en inventario)
SELECT "Group", "Number", "Name",
       "IsBoundToCharacter", "IsTradable", "IsSellableToNpc",
       "IsDroppable", "DropsFromMonsters"
FROM config."ItemDefinition"
WHERE "Name" LIKE 'Alas de evolución%'
   OR "Name" LIKE 'Capa de evolución%'
   OR "Name" LIKE 'Alas épicas%'
ORDER BY "Group", "Number", "Name";

-- 3) Auditar recompensas tipo Item (3) en quests de evolución (grupos 0 y 18)
SELECT q."Group", q."Number", q."Name" AS quest_name,
       r."RewardType", r."Value"
FROM config."QuestDefinition" q
JOIN config."QuestReward" r ON r."QuestDefinitionId" = q."Id"
WHERE q."Group" IN (0, 18)
  AND r."RewardType" = 3
ORDER BY q."Group", q."Number";
