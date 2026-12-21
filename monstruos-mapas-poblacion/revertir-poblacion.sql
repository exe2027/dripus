-- Reversion de la poblacion v3: restaura los spawns de los 8 mapas desde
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
WHERE m."Id" = s."GameMapId" AND m."Number" IN (0,2,7,33,8,10,38,1);
INSERT INTO config."MonsterSpawnArea"
    ("Id","MonsterDefinitionId","GameMapId","X1","Y1","X2","Y2","Direction","Quantity","SpawnTrigger","WaveNumber")
SELECT b."Id", b."MonsterDefinitionId", b."GameMapId", b."X1", b."Y1", b."X2", b."Y2",
       b."Direction", b."Quantity", b."SpawnTrigger", b."WaveNumber"
FROM config."MonsterSpawnArea_backup_poblacion_20261218" b
JOIN config."GameMapDefinition" m ON m."Id" = b."GameMapId"
WHERE m."Number" IN (0,2,7,33,8,10,38,1);
-- Quitar el clon veterano (los spawns restaurados ya no lo referencian)
DELETE FROM config."MonsterAttribute" ma USING config."MonsterDefinition" d
WHERE ma."MonsterDefinitionId"=d."Id"
  AND split_part(d."Designation",'|',1)='Skeleton Warrior Veterano';
DELETE FROM config."MonsterDefinition"
WHERE split_part("Designation",'|',1)='Skeleton Warrior Veterano';
SELECT m."Number", m."Name", count(*) AS filas, sum(s."Quantity") AS cantidad
FROM config."MonsterSpawnArea" s JOIN config."GameMapDefinition" m ON m."Id" = s."GameMapId"
WHERE m."Number" IN (0,2,7,33,8,10,38,1) GROUP BY m."Number", m."Name" ORDER BY m."Number";
COMMIT;
-- Despues: reiniciar el servidor OpenMU.
