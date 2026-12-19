-- DRIPUS / Shadow Knight: renombrar los 10 poderes en la BD local (config."Skill").
-- NO EJECUTADO por el frente C: se aplica en la corrida serial, con el servidor
-- OpenMU DETENIDO (la configuracion se carga al arrancar; renombrar con el
-- servidor vivo no se ve hasta reiniciar y puede pisarse al guardar).
-- Idempotente: el respaldo se crea una sola vez (conserva el nombre original
-- aunque se re-ejecute) y cada UPDATE solo toca filas cuyo nombre difiere.
-- Name es LocalizedString serializado: "Neutro||es=Texto||@src=...||@stamp=...".
-- Se escribe neutro+es en ingles (nombre visible Dripus) y SIN @src/@stamp,
-- para que una resincronizacion desde recursos no revierta el nombre propio.
-- OJO: esto renombra solo el lado servidor. El nombre que ve el jugador en
-- barra/ventana/tooltip lo pone el cliente (Data/Skills/Skills.json displayName):
-- sin ese cambio, en pantalla seguira el nombre en espanol de plantilla.

BEGIN;

-- Respaldo una sola vez: Id+Number+Name originales de las 10 filas.
CREATE TABLE IF NOT EXISTS config."Skill_backup_poderes_sk" AS
SELECT "Id", "Number", "Name"
FROM config."Skill"
WHERE "Number" IN (23, 19, 22, 48, 41, 43, 42, 232, 44, 344);

-- Freno: deben existir exactamente las 10 filas, sin duplicados por Number.
DO $$
DECLARE n int; d int;
BEGIN
    SELECT count(*) INTO n FROM config."Skill"
    WHERE "Number" IN (23, 19, 22, 48, 41, 43, 42, 232, 44, 344);
    SELECT count(*) INTO d FROM (
        SELECT "Number" FROM config."Skill"
        WHERE "Number" IN (23, 19, 22, 48, 41, 43, 42, 232, 44, 344)
        GROUP BY "Number" HAVING count(*) > 1
    ) dup;
    IF n <> 10 OR d <> 0 THEN
        RAISE EXCEPTION 'Skill: se esperaban 10 filas unicas, hay % (duplicados: %)', n, d;
    END IF;
END $$;

-- Renombrado (mapa de ARQUITECTURA-LORE-Y-PODERES.md 4.1).
-- 42: "Rageful Blow" es el nombre de plantilla tal cual; se deja marcado con
--     el nombre del plan, pero hay que decidir uno propio antes de mostrarlo.
UPDATE config."Skill" SET "Name" = 'Crimson Slash||es=Crimson Slash'
 WHERE "Number" = 23 AND "Name" IS DISTINCT FROM 'Crimson Slash||es=Crimson Slash';
UPDATE config."Skill" SET "Name" = 'Falling Oath||es=Falling Oath'
 WHERE "Number" = 19 AND "Name" IS DISTINCT FROM 'Falling Oath||es=Falling Oath';
UPDATE config."Skill" SET "Name" = 'Cyclone Guard||es=Cyclone Guard'
 WHERE "Number" = 22 AND "Name" IS DISTINCT FROM 'Cyclone Guard||es=Cyclone Guard';
UPDATE config."Skill" SET "Name" = 'Swell of the Drop||es=Swell of the Drop'
 WHERE "Number" = 48 AND "Name" IS DISTINCT FROM 'Swell of the Drop||es=Swell of the Drop';
UPDATE config."Skill" SET "Name" = 'Blood Storm||es=Blood Storm'
 WHERE "Number" = 41 AND "Name" IS DISTINCT FROM 'Blood Storm||es=Blood Storm';
UPDATE config."Skill" SET "Name" = 'Death Mark||es=Death Mark'
 WHERE "Number" = 43 AND "Name" IS DISTINCT FROM 'Death Mark||es=Death Mark';
UPDATE config."Skill" SET "Name" = 'Rageful Blow||es=Rageful Blow'
 WHERE "Number" = 42 AND "Name" IS DISTINCT FROM 'Rageful Blow||es=Rageful Blow';
UPDATE config."Skill" SET "Name" = 'Sovereign Fall||es=Sovereign Fall'
 WHERE "Number" = 232 AND "Name" IS DISTINCT FROM 'Sovereign Fall||es=Sovereign Fall';
UPDATE config."Skill" SET "Name" = 'Crescent Eclipse||es=Crescent Eclipse'
 WHERE "Number" = 44 AND "Name" IS DISTINCT FROM 'Crescent Eclipse||es=Crescent Eclipse';
UPDATE config."Skill" SET "Name" = 'Ruby Judgment||es=Ruby Judgment'
 WHERE "Number" = 344 AND "Name" IS DISTINCT FROM 'Ruby Judgment||es=Ruby Judgment';

-- Verificacion dentro de la misma transaccion: 10 nombres nuevos.
SELECT "Number", "Name" FROM config."Skill"
WHERE "Number" IN (23, 19, 22, 48, 41, 43, 42, 232, 44, 344)
ORDER BY "Number";

COMMIT;
-- Despues: arrancar el servidor y confirmar en cliente (state + ventana de
-- skills). Para revertir: 02-revertir-renombrado.sql.
