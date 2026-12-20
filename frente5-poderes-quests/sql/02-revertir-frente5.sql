-- DRIPUS frente5: revertir 01-aplicar-frente5.sql desde respaldos *_frente5.
-- Servidor detenido. Restaura Skill/SkillCharacterClass/AttributeRequirement/
-- QuestDefinition/QuestReward/SkillEntry al estado pre-frente5.
-- OJO: SkillEntry se restaura completa; si entre aplicar y revertir se
-- aprendieron skills en juego, se pierden. Usar solo en local de prueba.
BEGIN;
DELETE FROM data."SkillEntry";
INSERT INTO data."SkillEntry" SELECT * FROM data."SkillEntry_backup_frente5";
DELETE FROM config."QuestReward";
INSERT INTO config."QuestReward" SELECT * FROM config."QuestReward_backup_frente5";
UPDATE config."QuestDefinition" q SET "QualifiedCharacterId" = b."QualifiedCharacterId"
FROM config."QuestDefinition_backup_frente5" b WHERE b."Id" = q."Id";
DELETE FROM config."AttributeRequirement" ar
WHERE ar."SkillId" IN (SELECT "Id" FROM config."Skill" WHERE "Number" = 344)
   OR ar."SkillId1" IN (SELECT "Id" FROM config."Skill" WHERE "Number" = 344);
DELETE FROM config."AttributeRequirement" ar
USING config."Skill" s, config."AttributeDefinition" ad
WHERE ar."SkillId1" = s."Id" AND ar."AttributeId" = ad."Id"
  AND s."Number" IN (41,44) AND split_part(ad."Designation",'||',1) = 'Level';
UPDATE config."AttributeRequirement" ar SET "MinimumValue" = b."MinimumValue"
FROM config."AttributeRequirement_backup_frente5" b WHERE b."Id" = ar."Id";
DELETE FROM config."SkillCharacterClass" scc
WHERE scc."SkillId" IN (SELECT "Id" FROM config."Skill" WHERE "Number" = 344);
INSERT INTO config."SkillCharacterClass"
SELECT * FROM config."SkillCharacterClass_backup_frente5"
ON CONFLICT DO NOTHING;
DELETE FROM config."Skill" WHERE "Number" = 344;
UPDATE config."Skill" s SET "Name" = b."Name"
FROM config."Skill_backup_frente5" b WHERE b."Id" = s."Id";
COMMIT;
