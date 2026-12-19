-- DRIPUS / Shadow Knight: revertir el renombrado desde el respaldo.
-- Con el servidor OpenMU detenido. Idempotente: re-ejecutar no cambia nada.
-- No borra el respaldo (queda como evidencia; borrarlo es decision aparte).

BEGIN;

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM information_schema.tables
                   WHERE table_schema = 'config'
                     AND table_name = 'Skill_backup_poderes_sk') THEN
        RAISE EXCEPTION 'No existe config."Skill_backup_poderes_sk": nada que revertir';
    END IF;
END $$;

UPDATE config."Skill" s
SET "Name" = b."Name"
FROM config."Skill_backup_poderes_sk" b
WHERE b."Id" = s."Id"
  AND s."Name" IS DISTINCT FROM b."Name";

SELECT "Number", "Name" FROM config."Skill"
WHERE "Number" IN (23, 19, 22, 48, 41, 43, 42, 232, 44, 344)
ORDER BY "Number";

COMMIT;
