-- DRIPUS / Shadow Knight: verificacion SOLO LECTURA (no modifica nada).
-- Ejecutar con Postgres vivo, ANTES de renombrar, y guardar la salida.
-- BD: openmu, 127.0.0.1:5432 (pgdata-live). Usuario: el admin local de siempre.

-- 1) Existen los 10 numeros? Nombre actual en BD, tipo, rango, dano base.
SELECT "Number", "Name", "SkillType", "DamageType", "Range", "AttackDamage",
       "MovesToTarget", "MovesTarget", "MasterDefinitionId"
FROM config."Skill"
WHERE "Number" IN (23, 19, 22, 48, 41, 43, 42, 232, 44, 344)
ORDER BY "Number";
-- Esperado: 10 filas. SkillType: 0=DirectHit, 3=AreaSkillAutomaticHits, 10=Buff.
-- Si falta alguna o hay duplicados por Number, NO seguir: revisar a mano.

-- 2) Que clases califican segun la BD viva (QualifiedCharacters).
SELECT s."Number", cc."Number" AS class_number, cc."Name" AS class_name
FROM config."Skill" s
JOIN config."SkillCharacterClass" scc ON scc."SkillId" = s."Id"
JOIN config."CharacterClass" cc ON cc."Id" = scc."CharacterClassId"
WHERE s."Number" IN (23, 19, 22, 48, 41, 43, 42, 232, 44, 344)
ORDER BY s."Number", cc."Number";
-- Referencia CharacterClassNumber: DarkKnight=4, BladeKnight=6, BladeMaster=7.

-- 3) Personaje de prueba y skills aprendidas de los 10 numeros.
--    El nivel NO es columna de Character: vive en StatAttribute; se confirma
--    en cliente con el comando "state" del socket de control.
SELECT c."Name", cc."Number" AS class_number, cc."Name" AS class_name,
       c."MasterLevelUpPoints"
FROM data."Character" c
LEFT JOIN config."CharacterClass" cc ON cc."Id" = c."CharacterClassId"
WHERE c."Name" IN ('testgmDk', 'test400Dk', 'test1Dk');

SELECT c."Name", s."Number", s."Name", se."Level"
FROM data."Character" c
JOIN data."SkillEntry" se ON se."CharacterId" = c."Id"
JOIN config."Skill" s ON s."Id" = se."SkillId"
WHERE c."Name" = 'testgmDk'
  AND s."Number" IN (23, 19, 22, 48, 41, 43, 42, 232, 44, 344)
ORDER BY s."Number";
-- Esperado segun inicializador (AddAllSkills, Number<300, sin weapon skills):
-- aprendidas 41,42,43,44,48,232. NO aprendidas: 19,22,23 (de arma) ni 344 (>=300).
-- Si la BD viva difiere, manda la BD viva: anotar la diferencia en el informe.
