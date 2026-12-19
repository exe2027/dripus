-- OPCIONAL Y APARTE del renombrado: otorgar la skill 344 (Ruby Judgment) a
-- testgmDk solo para poder PROBAR el casteo en el piloto.
-- Por que hace falta: AddAllSkills del inicializador excluye Number>=300 y
-- 344 no tiene MasterSkillDefinition en el inicializador S6 ni nodo en
-- MasterSkillTree.json del cliente, asi que hoy no hay via normal de
-- aprendizaje verificada. Esto es un atajo de prueba local, NO el diseno
-- final de desbloqueo (ultimate tras evolucion final + arbol maestro).
-- Con el servidor detenido. Idempotente. Respaldo de SkillEntry del personaje.
-- Riesgo a verificar en cliente: el cliente marca 344 como masterTreeCast
-- con delay 10000 ms; puede que el casteo se rechace igual (skill_refused /
-- no_such_skill). Si pasa, el bloqueador es de cliente/arbol, no de este SQL.

BEGIN;

CREATE TABLE IF NOT EXISTS data."SkillEntry_backup_poderes_sk" AS
SELECT se.*
FROM data."SkillEntry" se
JOIN data."Character" c ON c."Id" = se."CharacterId"
WHERE c."Name" = 'testgmDk';

INSERT INTO data."SkillEntry" ("Id", "SkillId", "CharacterId", "Level")
SELECT gen_random_uuid(), s."Id", c."Id", 1
FROM data."Character" c, config."Skill" s
WHERE c."Name" = 'testgmDk' AND s."Number" = 344
  AND NOT EXISTS (
      SELECT 1 FROM data."SkillEntry" se
      WHERE se."CharacterId" = c."Id" AND se."SkillId" = s."Id"
  );

SELECT c."Name", s."Number", s."Name", se."Level"
FROM data."Character" c
JOIN data."SkillEntry" se ON se."CharacterId" = c."Id"
JOIN config."Skill" s ON s."Id" = se."SkillId"
WHERE c."Name" = 'testgmDk' AND s."Number" = 344;

COMMIT;
-- Revertir: DELETE FROM data."SkillEntry" se USING data."Character" c,
-- config."Skill" s WHERE se."CharacterId"=c."Id" AND se."SkillId"=s."Id"
-- AND c."Name"='testgmDk' AND s."Number"=344;
-- (solo si el respaldo muestra que antes no la tenia).
