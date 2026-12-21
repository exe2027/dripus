-- Reversion safezone Sumergida: restaura TerrainData del mapa 7 desde
-- config."GameMapDefinition_backup_safezone_20261220".
BEGIN;
DO $$
BEGIN
    IF to_regclass('config."GameMapDefinition_backup_safezone_20261220"') IS NULL THEN
        RAISE EXCEPTION 'No existe respaldo safezone; nada que revertir';
    END IF;
END $$;
UPDATE config."GameMapDefinition" m
SET "TerrainData"=b."TerrainData"
FROM config."GameMapDefinition_backup_safezone_20261220" b
WHERE b."Id"=m."Id" AND m."Number"=7;
COMMIT;
-- Cliente: restaurar EncTerrain8.att desde mapas-8/respaldo-antes-safezone-sumergida/
-- y terrain_map7_server.att desde el mismo respaldo.
