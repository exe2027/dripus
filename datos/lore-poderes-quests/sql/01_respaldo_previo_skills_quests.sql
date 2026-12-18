-- ============================================================================
-- DRIPUS — Respaldo previo obligatorio antes de tocar Skills o Quests en OpenMU
-- Estado: OFFLINE (NO ejecutado contra ninguna BD viva)
-- Rama: gemini/lore-poderes-quests
-- ============================================================================
-- Ejecutar SOLO en pausa del servidor OpenMU y verificar conteos antes de
-- aplicar cualquier script de cambios.

BEGIN;

CREATE TABLE IF NOT EXISTS config."Skill_backup_lore_poderes" AS
SELECT * FROM config."Skill";

CREATE TABLE IF NOT EXISTS config."QuestDefinition_backup_lore_poderes" AS
SELECT * FROM config."QuestDefinition";

CREATE TABLE IF NOT EXISTS config."QuestReward_backup_lore_poderes" AS
SELECT * FROM config."QuestReward";

CREATE TABLE IF NOT EXISTS config."ItemDefinition_backup_lore_poderes" AS
SELECT * FROM config."ItemDefinition";

COMMIT;

-- Verificación rápida de filas respaldadas:
SELECT 'Skill' AS tabla, COUNT(*) AS filas FROM config."Skill_backup_lore_poderes"
UNION ALL
SELECT 'QuestDefinition', COUNT(*) FROM config."QuestDefinition_backup_lore_poderes"
UNION ALL
SELECT 'QuestReward', COUNT(*) FROM config."QuestReward_backup_lore_poderes"
UNION ALL
SELECT 'ItemDefinition', COUNT(*) FROM config."ItemDefinition_backup_lore_poderes";
