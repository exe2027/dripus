# Frente 3 Dripus — mapas 8 pulido/población (2026-12-20)

## Veredicto
PASA en población/pulido funcional; NO PASA todavía en arte/branding
final (defectos abajo, ninguno bloquea jugar los 8 mapas).

## Avisos corregidos antes de aplicar
- Tipo reutilizado Capital/Mazmorra: clon `Skeleton Warrior Veterano`
  (mismo Number/modelo 14, Designation propia) nivel 75, HP 9000,
  daño 240–255, defensa 170, rates 340/110; original Capital intacto
  (nv19). Solo se usa en la entrada de Mazmorra.
- Entradas pegadas a llegada: Sumergida, Islas y Mazmorra reubicadas
  (centro ≥16 tiles, borde rect ≥6, 0 tiles safezone en rects);
  también Cumbres/Selva/Desierto/Volcán cuyos rects solapaban safezone.
  Hallazgo en cliente: el centro Islas (128,246) era el portal a la
  Capital; rect movido al lóbulo suroeste [88,238,124,254], centro
  (106,246). Validador ahora también exige ningún portal en rects.
- Rectángulos parciales: recentrados a núcleo caminable; mínimo por
  mapa ≥0.66, todas las zonas ≥0.65 caminable.
- Ciudad Sumergida sin safezone: círculo (128,214) r25, 1929 tiles,
  cubre llegada (128,238) y NPC herrero/guardia/mercader. Aplicado a
  terreno servidor + EncTerrain8.att cliente (ambas copias Data),
  idempotente, con SQL de aplicación/reversión.
- Boss final Mazmorra: `Kundun` no existía como MonsterDefinition;
  mapeado a `Illusion of Kundun 7` (Number 275, nv140, HP 140000).

## Aplicado y validado (local)
- BD local: 113 filas / 924 cantidad (886 spawns + 38 NPC), 55 tipos,
  75 zonas, 8 bosses. Por mapa filas/cantidad: Capital 18/122,
  Mazmorra 14/144, Cumbres 15/121, Sumergida 13/102, Desierto 14/112,
  Islas 13/103, Selva 13/109, Volcán 13/111.
- `validar_poblacion.py`: TODO OK, avisos=0. Conectividad BFS 106/106.
- 8 mapas 256×256, TerrainData 65539 bytes; safe tiles: Capital 4916,
  Mazmorra 1084, Cumbres 1941, Sumergida 1929, Desierto 1649,
  Islas 1245, Selva 1369, Volcán 1617.
- Portales EnterGate 400–419 = 20; WarpInfo = 8 con nombres Dripus y
  niveles 1/40/80/120/150/180/200/250.
- Rendimiento estimado: densidad máx no-boss 2.42/100 tiles (Mazmorra),
  máx visible r=18 entre 12 y 20 por mapa. En cliente, nearby por
  vista entre 0 y 13; sin caída del cliente en 30 vistas.

## Capturas cliente (serial, flock /tmp/dripus-client.lock)
`capturas-frente3/` 29 PNG + `reporte.json` + `hoja-frente3.jpg`:
llegada/entrada/boss por mapa, NPC safezone Sumergida, ventana M,
portal físico Capital norte → Cumbres (cruzó, mapa 2).
- Ventana M: exactamente 8 warps Dripus, columna «Costo» numérica,
  sin «zen», sin Lorencia/MU Online visibles en la ventana.
- Llegadas safe_zone=true en los 8 (Sumergida incluida, nearby NPC=3
  en vista 03-npc-safezone); entradas con monstruos (nearby 5–13);
  bosses nearby≥1 en los 8 (boss Cumbres no quedó en cuadro, sí en
  nearby/minimapa; boss Mazmorra se ve parcial, capa en esquina).

## Defectos exactos (no redondear)
1. Anuncios plantilla visibles: «Elveland tiene un ilusionista…
   Marce (36,219)», «operadores de MU… Fortaleza de Crywolf»,
   aviso anti-phishing «administradores operadores de MU». No es
   Lorencia/zen, pero es branding MU sin limpiar.
2. Capital entrada/boss casi negros (iluminación nocturna): monstruos
   invisibles salvo «Miss». Selva/Volcán también muy oscuros.
3. Arte no nivel mockup (ya conocido): plaza Capital pobre, texturas
   planas, Islas verde plano con minimapa blanco diagonal incorrecto,
   Sumergida llegada vacía sin estructuras/NPC a la vista, minimapa
   Sumergida con manchas rosadas, lava Volcán pobre.
4. NPC de llegada Mazmorra apenas en bordes del cuadro; boss Cumbres
   fuera de cuadro; personaje de prueba muere con bosses (HP bajo),
   respawn en Capital en un intento (vista extra lo corrigió).
5. Cliente Release de otros frentes hoy no arranca limpio
   (SoundFiles.json con ids SOUND_DRIPUS_SK_* inválidos e
   Interface/newui_skill.OZJ que bloquea con diálogo LoadBitmap);
   capturas hechas con granja propia sobre Data de src/bin (18-dic),
   sin tocar datos ajenos. Xvfb huérfanos de otros frentes retuvieron
   el lock dos veces; se mataron solo los huérfanos (PPID 1).

## Repo
Scripts/SQL/docs propios en `monstruos-mapas-poblacion/` de
exe2027/dripus main. Capturas PNG/JPG son binarias y push_files solo
acepta UTF-8: paquete local completo en
`~/workspace/dripus-frente3-subida/monstruos-mapas-poblacion/`
(incluye capturas-frente3/). Sin MuMain/Data Webzen ni secretos.
