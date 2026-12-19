BEGIN;
CREATE TABLE IF NOT EXISTS config."GameConfiguration_backup_20261218_reglas" AS TABLE config."GameConfiguration";
CREATE TABLE IF NOT EXISTS config."DropItemGroup_backup_20261218_reglas" AS TABLE config."DropItemGroup";
CREATE TABLE IF NOT EXISTS config."PlugInConfiguration_backup_20261218_reglas" AS TABLE config."PlugInConfiguration";
CREATE TABLE IF NOT EXISTS config."MiniGameDefinition_backup_20261218_reglas" AS TABLE config."MiniGameDefinition";
CREATE TABLE IF NOT EXISTS config."GameServerDefinition_backup_20261218_reglas" AS TABLE config."GameServerDefinition";
UPDATE config."GameConfiguration" SET "ExperienceRate"=100, "MasterExperienceRate"=50, "MaximumItemOptionLevelDrop"=4;
UPDATE config."DropItemGroup" SET "Chance"=LEAST(1,"Chance"*2) WHERE "Chance">0 AND "Chance"<1;
UPDATE config."GameServerDefinition" SET "PvpEnabled"=true;
UPDATE config."PlugInConfiguration" SET "IsActive"=true,
 "CustomConfiguration"=replace(replace("CustomConfiguration",'"RequiredMoney": 1,','"RequiredMoney": 1000000,'),'"LevelAfterReset": 10,','"LevelAfterReset": 1,')
 WHERE lower("TypeId"::text)='6a9d585d-79d7-4674-b6ea-7e87392fa501';
UPDATE config."MiniGameDefinition" SET "IsActive"=true, "Name"=split_part("Name",'||',1);
UPDATE config."MiniGameDefinition" SET "Name"=replace("Name",'Blood Castle','Castillo Carmesí');
UPDATE config."MiniGameDefinition" SET "Name"=replace("Name",'Devil Square','Plaza del Juicio');
UPDATE config."MiniGameDefinition" SET "Name"=replace("Name",'Chaos Castle','Castillo del Caos');
UPDATE config."MiniGameDefinition" SET "Name"=replace("Name",'Doppelganger','La Caída de la Gota');
UPDATE config."MiniGameDefinition" SET "Name"=replace("Name",'Imperial Guardian','Guardia Imperial');
UPDATE config."MiniGameDefinition" SET "Name"=replace("Name",'Kanturu Refinery Tower','Torre de la Fragua');
UPDATE config."MiniGameDefinition" SET "Name"=replace(replace(replace(replace(replace(replace(replace("Name",'Monday','Lunes'),'Tuesday','Martes'),'Wednesday','Miércoles'),'Thursday','Jueves'),'Friday','Viernes'),'Saturday','Sábado'),'Sunday','Domingo');
COMMIT;
