# Población de los 8 mapas — plan v3 (avisos corregidos, 20-dic-2026)

Plan aprobado 2026-12-18; v3 corrige los avisos conocidos antes de aplicar. La aplicación va con `aplicar.sh` (respaldo previo + confirmación explícita, incluye safezone Sumergida) y validación en cliente serial después; el resultado aplicado queda en `RESULTADO-FRENTE3.md`.

## Resumen

- 8 mapas 256×256, **55 tipos** usados (los mismos de hoy, con nombre/lore propio), **75 zonas** (59 actuales + 16 nuevas, 2 por mapa), **886 spawns** (antes 610), **38 NPC colocados** (27 actuales + 11 nuevos que completan herrero/mercader/sacerdotisa/guardia en cada aldea).
- Sin amontonar: cantidad +20% y radio +15% en zonas actuales; zonas nuevas en tiles caminables lejos de zonas/NPC/portales/llegada (distancias en `poblacion.json`); densidad máxima por zona en la tabla de cada mapa.
- No se mueve ningún centro ya validado en cliente (conectividad 106/106 de la integración); las zonas nuevas reutilizan tipos del mismo mapa y nivel parecido porque los stats son del tipo (`MonsterDefinition`), no de la zona.
- Boss por mapa: 1 por mapa, nivel = techo del mapa; el final (nv 400) cierra la progresión y habilita el reset (400 → 1, sin límite, ya probado en vivo).

## Progresión 1–400 y resets

| Mapa | Niveles | Warp desde | Boss (nv) | Spawns | NPC |
|---|---|---|---|---|---|
| Valle de las Quests — Capital | 1–40 | 1 | Sibila de Piedra del Valle (40) | 114 | 8 |
| Cumbres Heladas | 40–120 | 40 | Reina del Velo Blanco (120) | 116 | 5 |
| Ciudad Sumergida | 80–160 | 80 | Leviatán de la Ciudad Ahogada (160) | 98 | 4 |
| Selva Oscura | 120–200 | 120 | Padre de la Canopia Negra (200) | 105 | 4 |
| Desierto de Ceniza | 150–250 | 150 | Señor Ígneo de las Ruinas de Ceniza (250) | 107 | 5 |
| Islas del Cielo | 180–280 | 180 | Fénix de la Noche Alta (280) | 99 | 4 |
| Volcán Infernal | 200–320 | 200 | Tirano de la Arena Ígnea (320) | 107 | 4 |
| Mazmorra del Inframundo | 250–400 | 250 | Soberano del Pozo Final (400) | 140 | 4 |

Los rangos se solapan a propósito (rutas alternativas de leveo); la unión cubre 1–400 sin huecos. Tras el reset (nv 400 → 1, stats a base + 1500 puntos × reset) la misma ruta se recorre más rápido: no hacen falta zonas post-reset aparte, el contenido de techo (Mazmorra 325–400 + boss final) es el farmeo de cada vuelta.

## Valle de las Quests — Capital · nv 1–40 · mapa servidor 0

_El valle que alimenta a la Capital: praderas domadas a medias, ruinas de la primera guerra y una cueva que nadie sella._ Tiles caminables: 60680 de 65536.

| Zona | Tipo Dripus (slot) | Nivel | Cant. (antes) | Centro | Radio | Dens./100 tiles | Lore |
|---|---|---|---|---|---|---|---|
| Pradera sur (inicio) | Larva de la Pradera Baja (`Larva`) | 3 | 17 (14) | (128,225) | 30 | 1.18 | Gusano palido de las praderas del sur; primer bocado del valle. |
| Bosque noroeste | Araña del Bosque Viejo (`Spider`) | 8 | 14 (12) | (48,52) | 34 | 0.69 | Teje entre los pinos del noroeste y cobra en veneno. |
| Colinas noreste | Sabueso de las Colinas (`Hound`) | 12 | 14 (12) | (208,55) | 32 | 0.83 | Perro de guerra asilvestrado de las colinas del noreste. |
| Manada errante de Sabueso de las Colinas (zona nueva) **NUEVA** | Sabueso de las Colinas (`Hound`) | 12 | 10 (0) | (142,54) | 26 | 0.92 | Perro de guerra asilvestrado de las colinas del noreste. |
| Ribera del río | Dragón Joven de la Ribera (`BudgeDragon`) | 16 | 12 (10) | (70,178) | 28 | 0.88 | Cria de dragon que caza en la ribera; aun no vuela lejos. |
| Ruinas del este | Guerrero Esqueleto de las Ruinas (`SkeletonWarrior`) | 22 | 14 (12) | (222,140) | 28 | 1.02 | Soldado de la primera guerra que no acepto el descanso. |
| Manada errante de Guerrero Esqueleto de las Ruinas (zona nueva) **NUEVA** | Guerrero Esqueleto de las Ruinas (`SkeletonWarrior`) | 22 | 10 (0) | (40,236) | 26 | 0.92 | Soldado de la primera guerra que no acepto el descanso. |
| Cueva del oeste | Araña de la Cueva Honda (`HellSpider`) | 28 | 12 (10) | (34,140) | 25 | 1.1 | La cueva del oeste es su despensa; entra quien quiere. |
| Lago sureste | Toro del Lago Podrido (`PoisonBull`) | 34 | 10 (8) | (185,205) | 23 | 1.19 | Bebe del lago sureste y su aliento pudre la hierba. |
| Boss: Gorgona del valle **BOSS** | Sibila de Piedra del Valle (`Gorgon`) | 40 | 1 (1) | (235,225) | 14 | 2.04 | Su mirada dejo estatuas en la esquina sureste; la Capital paga por su cabeza. |

NPC: Bram el Herrero — Herrero (118,112); Sella la Mercader — Mercader (138,112); Sevina de las Pruebas — Sacerdotisa (quests de evolución) (128,104); Capitán Aldric — Guardia de la plaza (128,128); Runa la Adiestrador — Entrenador de mascotas (112,128); Baz el del Baúl — Banquero / baúl (144,128); Maestro Corvin — Maestro de gremios (120,96); Marlon el Errante — Marlon (quest 2ª clase) (160,160).

## Cumbres Heladas · nv 40–120 · mapa servidor 2

_Cordillera donde el invierno no negocia: la aldea del sur vive de espaldas a una grieta que respira frio._ Tiles caminables: 46608 de 65536.

| Zona | Tipo Dripus (slot) | Nivel | Cant. (antes) | Centro | Radio | Dens./100 tiles | Lore |
|---|---|---|---|---|---|---|---|
| Valle de entrada | Yeti del Valle Blanco (`Yeti`) | 45 | 17 (14) | (128,183) | 30 | 1.12 | Dueno del valle de entrada; baja cuando huele fogatas. |
| Bosque de pinos oeste | Yeti de la Guardia de Pinos (`EliteYeti`) | 60 | 14 (12) | (55,150) | 32 | 0.83 | Veterano de la manada, con cicatrices de hacha y de invierno. |
| Lago congelado | Gólem de Hielo del Lago (`IceMonster`) | 70 | 14 (12) | (55,205) | 28 | 1.02 | Bloque del lago congelado que aprendio a caminar. |
| Manada errante de Gólem de Hielo del Lago (zona nueva) **NUEVA** | Gólem de Hielo del Lago (`IceMonster`) | 70 | 10 (0) | (28,70) | 26 | 0.92 | Bloque del lago congelado que aprendio a caminar. |
| Paso central | Asesino del Paso Blanco (`Assassin`) | 80 | 14 (12) | (135,130) | 28 | 1.02 | Cobra peaje en el paso central y no acepta monedas. |
| Ladera este | Bruto de la Ladera (`Hommerd`) | 92 | 14 (12) | (168,167) | 30 | 0.83 | Masa de musculo y piel de foca que defiende la ladera este. |
| Manada errante de Bruto de la Ladera (zona nueva) **NUEVA** | Bruto de la Ladera (`Hommerd`) | 92 | 10 (0) | (196,226) | 26 | 0.92 | Masa de musculo y piel de foca que defiende la ladera este. |
| Grieta norte | Reina del Velo Blanco (`IceQueen`) | 105 | 10 (8) | (120,80) | 25 | 0.92 | Soberana de la grieta y la cima; su corte es de hielo y hueso. |
| Cima noreste | Yeti de la Guardia de Pinos (`EliteYeti`) | 112 | 12 (10) | (215,55) | 23 | 1.43 | Veterano de la manada, con cicatrices de hacha y de invierno. |
| Boss: Reina de Hielo **BOSS** | Reina del Velo Blanco (`IceQueen`) | 120 | 1 (1) | (150,28) | 16 | 2.04 | Soberana de la grieta y la cima; su corte es de hielo y hueso. |

NPC: Pico el Herrero — Herrero de la aldea (120,224); Nieve la Mercader — Mercader (138,224); Vigía del Paso — Guardia del paso (128,180); Marlon el Errante — Marlon (197,48); Miren la Sacerdotisa — Sacerdotisa de la aldea (129,231) **NUEVO**.

## Ciudad Sumergida · nv 80–160 · mapa servidor 7

_Una ciudad que se ahogo con las campanas puestas; sus calles siguen patrulladas por lo que la hundio._ Tiles caminables: 58783 de 65536.

| Zona | Tipo Dripus (slot) | Nivel | Cant. (antes) | Centro | Radio | Dens./100 tiles | Lore |
|---|---|---|---|---|---|---|---|
| Arrecife sur | Cantor del Arrecife Hundido (`Vepar`) | 85 | 17 (14) | (173,226) | 32 | 1.01 | Su canto guia barcos... hacia el arrecife. |
| Ruinas oeste | Guerrero Lagarto de las Ruinas (`LizardWarrior`) | 100 | 14 (12) | (55,160) | 30 | 0.92 | Infanteria de la ciudad ahogada, aun en formacion. |
| Plaza sumergida | Rey Lagarto de la Plaza Ahogada (`LizardKing`) | 115 | 14 (12) | (140,150) | 34 | 0.69 | Se sienta en la plaza sumergida como si la ciudad siguiera viva. |
| Patrulla de Rey Lagarto de la Plaza Ahogada (zona nueva) **NUEVA** | Rey Lagarto de la Plaza Ahogada (`LizardKing`) | 115 | 10 (0) | (54,94) | 26 | 0.92 | Se sienta en la plaza sumergida como si la ciudad siguiera viva. |
| Canal norte | Hidra del Canal Norte (`Hydra`) | 128 | 10 (8) | (120,95) | 28 | 0.73 | Cada cabeza cortada deja dos deudas en el canal. |
| Templo este | Centinela del Templo Sumergido (`Tantallos`) | 138 | 12 (10) | (215,150) | 28 | 0.88 | Guardia de coral y bronce del templo del este. |
| Manada errante de Centinela del Templo Sumergido (zona nueva) **NUEVA** | Centinela del Templo Sumergido (`Tantallos`) | 138 | 10 (0) | (136,32) | 26 | 0.92 | Guardia de coral y bronce del templo del este. |
| Trinchera profunda | Devorador de la Trinchera (`Zaikan`) | 148 | 10 (8) | (200,70) | 23 | 1.19 | Lo que vive en la trinchera profunda no sube: espera. |
| Boss: Bahamut **BOSS** | Leviatán de la Ciudad Ahogada (`Bahamut`) | 160 | 1 (1) | (140,118) | 16 | 2.04 | La bestia que hundio la ciudad duerme en su plaza norte. |

NPC: Perla la Mercader — Mercader submarino (128,210); Ondina la Sacerdotisa — Sacerdotisa del templo (150,140); Coral el Herrero — Herrero del arrecife (117,206) **NUEVO**; Vigía de la Corriente — Guardia del arrecife (123,205) **NUEVO**.

## Selva Oscura · nv 120–200 · mapa servidor 33

_Selva que crece sobre un templo mas viejo que el reino; la aldea del oeste corta la maleza cada amanecer y pierde._ Tiles caminables: 59019 de 65536.

| Zona | Tipo Dripus (slot) | Nivel | Cant. (antes) | Centro | Radio | Dens./100 tiles | Lore |
|---|---|---|---|---|---|---|---|
| Claro de la aldea | Bestia de la Canopia (`ForestMonster`) | 125 | 17 (14) | (88,162) | 30 | 1.12 | La selva con patas: musgo, garra y paciencia. |
| Ribera oeste | Cazador de la Ribera Oscura (`Hunter`) | 140 | 14 (12) | (85,90) | 28 | 1.02 | Pone trampas en la ribera y caza a quien las esquiva. |
| Canopia central | Orco de la Selva Negra (`ForestOrc`) | 155 | 17 (14) | (140,140) | 32 | 1.01 | Clan de la canopia central; tambores antes que flechas. |
| Manada errante de Orco de la Selva Negra (zona nueva) **NUEVA** | Orco de la Selva Negra (`ForestOrc`) | 155 | 10 (0) | (136,50) | 26 | 0.92 | Clan de la canopia central; tambores antes que flechas. |
| Pantano sureste | Arbol de los Ahorcados (`DeathTree`) | 170 | 12 (10) | (197,177) | 28 | 0.74 | En el pantano, las ramas bajan solas a buscar cuellos. |
| Ruinas del río | Hombre Lobo de las Ruinas del Rio (`Werewolf`) | 182 | 12 (10) | (115,205) | 25 | 1.1 | La luna de la selva lo llama por su nombre viejo. |
| Manada errante de Hombre Lobo de las Ruinas del Rio (zona nueva) **NUEVA** | Hombre Lobo de las Ruinas del Rio (`Werewolf`) | 182 | 10 (0) | (74,26) | 26 | 0.92 | La luna de la selva lo llama por su nombre viejo. |
| Templo norte | Espíritu del Templo Verde (`DeathSpirit`) | 192 | 12 (10) | (195,80) | 25 | 1.1 | Sacerdote del templo norte, muerto y todavia de guardia. |
| Boss: Erohim del templo **BOSS** | Padre de la Canopia Negra (`Erohim`) | 200 | 1 (1) | (215,55) | 16 | 2.04 | El templo de la colina es su cuerpo; la selva, su sotana. |

NPC: Selva la Mercader — Mercader de la aldea (48,120); Raíz el Herrero — Herrero (56,136); Hoja la Sacerdotisa — Sacerdotisa (40,136); Tomás el Vigía — Guardia de la aldea (41,128) **NUEVO**.

## Desierto de Ceniza · nv 150–250 · mapa servidor 8

_Desierto de ceniza de una guerra de fuego: oasis disputado, canon rojo y ruinas que aun humean._ Tiles caminables: 57452 de 65536.

| Zona | Tipo Dripus (slot) | Nivel | Cant. (antes) | Centro | Radio | Dens./100 tiles | Lore |
|---|---|---|---|---|---|---|---|
| Campamento sur | Escorpión de Cadenas de Ceniza (`ChainScorpion`) | 155 | 17 (14) | (104,198) | 28 | 1.24 | Arrastra cadenas de los caravaneros que no llegaron. |
| Oasis | Escarabajo de Guerra del Oasis (`BeetleMonster`) | 170 | 14 (12) | (105,150) | 28 | 1.02 | Caparazon como escudo de asedio alrededor del oasis. |
| Dunas oeste | Goblin Veterano de las Dunas (`EliteGoblin`) | 185 | 17 (14) | (45,110) | 32 | 1.01 | Saqueador de dunas con botin de tres caravanas encima. |
| Patrulla de Goblin Veterano de las Dunas (zona nueva) **NUEVA** | Goblin Veterano de las Dunas (`EliteGoblin`) | 185 | 10 (0) | (162,178) | 26 | 0.92 | Saqueador de dunas con botin de tres caravanas encima. |
| Dunas centrales | Toro Muerto de las Dunas (`DeathCow`) | 200 | 14 (12) | (140,120) | 30 | 0.92 | Reseco y furioso: la duna central es su corral. |
| Cañón este | Cíclope del Canon Rojo (`Cyclops`) | 218 | 12 (10) | (212,140) | 23 | 1.43 | Un ojo, un garrote y el canon entero de peaje. |
| Patrulla de Cíclope del Canon Rojo (zona nueva) **NUEVA** | Cíclope del Canon Rojo (`Cyclops`) | 218 | 10 (0) | (204,74) | 26 | 0.92 | Un ojo, un garrote y el canon entero de peaje. |
| Ruinas norte | Sibila Muerta de las Ruinas (`DeathGorgon`) | 235 | 12 (10) | (105,70) | 25 | 1.1 | Hermana muerta de la del valle; su mirada ya no petrifica, pudre. |
| Boss: Balrog de las ruinas **BOSS** | Señor Ígneo de las Ruinas de Ceniza (`Balrog`) | 250 | 1 (1) | (128,42) | 16 | 2.04 | Demonio de fuego que tomo las ruinas del norte como trono. |

NPC: Duna la Mercader — Mercader del campamento (60,208); Arena el Herrero — Herrero (68,222); Lala la Guía — Guía del desierto (85,138); Alba la Sacerdotisa — Sacerdotisa del campamento (57,218) **NUEVO**; Risco el Guardia — Guardia del campamento (50,221) **NUEVO**.

## Islas del Cielo · nv 180–280 · mapa servidor 10

_Islas rotas sobre el vacio, premio de quien gano alas; las valquirias cobran peaje en sangre._ Tiles caminables: 28264 de 65536.

| Zona | Tipo Dripus (slot) | Nivel | Cant. (antes) | Centro | Radio | Dens./100 tiles | Lore |
|---|---|---|---|---|---|---|---|
| Isla de llegada | Vigia Alado de la Isla Baja (`Alquamos`) | 185 | 14 (12) | (106,246) | 34 | 2.23 | Primer saludo de las islas: garras antes que palabras. |
| Isla oeste | Valquiria de la Isla Oeste (`Valkyrie`) | 205 | 14 (12) | (70,150) | 30 | 0.92 | Cobra el peaje del cielo en la isla del oeste. |
| Isla este | Valquiria de Plata (`SilverValkyrie`) | 220 | 14 (12) | (185,145) | 30 | 0.92 | Armadura de plata viva; la isla este es su ducado. |
| Patrulla de Valquiria de Plata (zona nueva) **NUEVA** | Valquiria de Plata (`SilverValkyrie`) | 220 | 10 (0) | (124,182) | 26 | 0.92 | Armadura de plata viva; la isla este es su ducado. |
| Isla central | Caballero del Rayo Celeste (`BeamKnight`) | 240 | 14 (12) | (128,92) | 30 | 0.92 | Armadura que bebe luz de tormenta en la isla central. |
| Isla noroeste | Caballero del Rayo Muerto (`DeathBeamKnight`) | 258 | 12 (10) | (60,55) | 25 | 1.1 | El mismo juramento, podrido: isla noroeste. |
| Patrulla de Caballero del Rayo Muerto (zona nueva) **NUEVA** | Caballero del Rayo Muerto (`DeathBeamKnight`) | 258 | 10 (0) | (146,130) | 26 | 0.92 | El mismo juramento, podrido: isla noroeste. |
| Isla noreste | Fénix de la Noche Alta (`DarkPhoenix`) | 270 | 10 (8) | (200,48) | 25 | 0.92 | Arde en negro sobre el santuario norte; sus crias guardan la isla noreste. |
| Boss: Fénix Oscuro **BOSS** | Fénix de la Noche Alta (`DarkPhoenix`) | 280 | 1 (1) | (128,30) | 16 | 2.04 | Arde en negro sobre el santuario norte; sus crias guardan la isla noreste. |

NPC: Aire la Sacerdotisa — Sacerdotisa del cielo (118,210); Pluma el Mercader — Mercader alado (140,224); Forja del Viento — Herrero de la isla baja (136,219) **NUEVO**; Centinela del Borde — Guardia de la isla baja (142,218) **NUEVO**.

## Volcán Infernal · nv 200–320 · mapa servidor 38

_Llanura de ceniza al pie de un volcan despierto; la fortaleza mira a una arena donde se decide quien manda en el fuego._ Tiles caminables: 57323 de 65536.

| Zona | Tipo Dripus (slot) | Nivel | Cant. (antes) | Centro | Radio | Dens./100 tiles | Lore |
|---|---|---|---|---|---|---|---|
| Llanura de ceniza | Gólem de Fuego de la Llanura (`FireGolem`) | 205 | 17 (14) | (150,215) | 30 | 1.12 | Piedra y brasa caminando la llanura de ceniza. |
| Río de lava sur | Gigante de Lava Viva (`BurningLavaGiant`) | 222 | 12 (10) | (130,180) | 25 | 1.1 | Se levanta del rio de lava cuando el suelo tiembla. |
| Ladera oeste | Sabueso del Rio de Lava (`HellHound`) | 238 | 17 (14) | (45,150) | 28 | 1.24 | Manada de la ladera oeste, con el pelaje en brasas. |
| Manada errante de Sabueso del Rio de Lava (zona nueva) **NUEVA** | Sabueso del Rio de Lava (`HellHound`) | 238 | 10 (0) | (118,116) | 26 | 0.92 | Manada de la ladera oeste, con el pelaje en brasas. |
| Ladera este | Bruto de la Ladera Ígnea (`Balram`) | 255 | 14 (12) | (205,110) | 28 | 1.02 | Defiende la ladera este a garrotazos de basalto. |
| Arena de Balgass | Duelista de la Arena Ígnea (`Soram`) | 275 | 14 (12) | (200,192) | 30 | 0.92 | Campeon menor de la arena; busca quien lo jubile. |
| Manada errante de Duelista de la Arena Ígnea (zona nueva) **NUEVA** | Duelista de la Arena Ígnea (`Soram`) | 275 | 10 (0) | (66,212) | 26 | 0.92 | Campeon menor de la arena; busca quien lo jubile. |
| Borde del cráter | Máscara del Cráter (`Persona`) | 295 | 12 (10) | (131,42) | 21 | 0.71 | Una mascara sin rostro al borde del crater; mira sin ojos. |
| Boss: Balgass **BOSS** | Tirano de la Arena Ígnea (`Balgass`) | 320 | 1 (1) | (205,185) | 16 | 2.04 | El dueno de la arena y de la ladera: todo el volcan le paga tributo. |

NPC: Brasa el Herrero — Herrero de la fortaleza (208,230); Ascua la Mercader — Mercader (224,240); Muro el Guardia — Guardia (215,220); Ceniza la Sacerdotisa — Sacerdotisa de la fortaleza (220,249) **NUEVO**.

## Mazmorra del Inframundo · nv 250–400 · mapa servidor 1

_La mazmorra bajo el mundo: criptas de reyes sin nombre y, al fondo, el pozo donde termina la progresion y empieza el reset._ Tiles caminables: 27349 de 65536.

| Zona | Tipo Dripus (slot) | Nivel | Cant. (antes) | Centro | Radio | Dens./100 tiles | Lore |
|---|---|---|---|---|---|---|---|
| Entrada sur | Guerrero Esqueleto Veterano del Inframundo (`SkeletonWarrior`) | 255 | 12 (16) | (121,210) | 25 | 2.42 | Soldado de la primera guerra que no acepto el descanso. |
| Salas bajas | Arquero Esqueleto de las Salas Bajas (`SkeletonArcher`) | 270 | 20 (16) | (72,169) | 28 | 2.16 | Dispara desde la oscuridad de las salas bajas. |
| Cripta oeste | Fantasma de la Cripta (`Ghost`) | 288 | 18 (14) | (26,134) | 25 | 2.32 | No recuerda su nombre; recuerda el tuyo si te quedas. |
| Manada errante de Fantasma de la Cripta (zona nueva) **NUEVA** | Fantasma de la Cripta (`Ghost`) | 288 | 11 (0) | (180,174) | 26 | 1.01 | No recuerda su nombre; recuerda el tuyo si te quedas. |
| Cripta este | Mago Maldito de la Cripta Este (`CursedWizard`) | 305 | 18 (14) | (228,131) | 25 | 2.18 | Estudio la muerte hasta que la muerte lo aprobo. |
| Salas de élite | Esqueleto de la Guardia Elite (`EliteSkeleton`) | 325 | 20 (16) | (133,126) | 30 | 2.09 | La guardia personal de los reyes sin nombre. |
| Patrulla de Esqueleto de la Guardia Elite (zona nueva) **NUEVA** | Esqueleto de la Guardia Elite (`EliteSkeleton`) | 325 | 10 (0) | (220,40) | 26 | 0.92 | La guardia personal de los reyes sin nombre. |
| Cámara de los Death Knight | Caballero de la Muerte de la Cámara Sellada (`DeathKnight`) | 348 | 15 (12) | (73,81) | 25 | 2.07 | Juramento roto, camara sellada, espada despierta. |
| Antesala del boss | Sombra de la Antesala (`Shadow`) | 368 | 15 (12) | (170,81) | 23 | 2.07 | La antesala del pozo se oscurece cuando ella respira. |
| Boss final: Kundun **BOSS** | Soberano del Pozo Final (`Kundun`) | 400 | 1 (1) | (128,30) | 20 | 2.04 | El fin de la progresion: tras el, el reset y otra vuelta mas fuerte. |

NPC: Umbral la Sacerdotisa — Sacerdotisa (entrada) (118,238); Caron el Mercader — Mercader oscuro (140,238); Yunque el Herrero — Herrero de la entrada (131,245) **NUEVO**; Portero del Pozo — Guardia de la entrada (135,250) **NUEVO**.

## Densidad y rendimiento estimado

Ver `VALIDACION.md` (salida de `validar_poblacion.py`): densidad por zona, spawns por 1000 tiles caminables por mapa y máximo estimado de monstruos dentro de un radio de visión de 18 tiles (simulación determinista). Es estimación offline: el FPS/RAM real se mide en cliente serial con la zona más densa en pantalla, antes/después; si cae, se baja la densidad de esa zona, no el número de tipos.

## Aplicación (cuando toque, con respaldo)

1. `python3 generar_sql.py` regenera `aplicar-poblacion.sql` y `revertir-poblacion.sql` desde `poblacion.json`.
2. `CONFIRMAR_APLICAR=SI ./aplicar.sh` — hace `pg_dump` de `config."MonsterSpawnArea"` a un archivo con fecha, crea tabla respaldo `MonsterSpawnArea_backup_poblacion_20261218` dentro de la transacción, verifica que los 8 mapas y los 55 tipos + NPC resuelven, reemplaza solo los spawns de los 8 mapas y deja conteos de verificación.
3. Reiniciar servidor, validar en cliente serial por mapa (spawns, NPC nuevos, bosses, rendimiento, conectividad) y recién ahí darlo por poblado.
4. Reversión: `revertir-poblacion.sql` restaura los spawns de los 8 mapas desde la tabla respaldo.

## Avisos corregidos en v3 (20-dic-2026)

- `SkeletonWarrior` Capital (nv 22) / Mazmorra (nv 255): la zona de entrada de Mazmorra usa el clon `Skeleton Warrior Veterano` (mismo Number/modelo, stats escalados nv 75), creado por `aplicar-poblacion.sql`; Capital queda intacto.
- Entradas pegadas a la llegada (Sumergida, Islas, Mazmorra): centros y rectángulos reubicados fuera de safezone (centro ≥26 tiles de la llegada, borde del rect ≥6, sin tiles safezone dentro).
- Rectángulos parciales (<0,65 caminable: Ladera este, Pantano sureste, Borde del cráter y 6 salas de Mazmorra): recentrados sobre el núcleo caminable real, fracción ≥0,84 en todas las zonas.
- Ciudad Sumergida sin safezone: safezone nueva centro (128,214) r=25 (1.929 tiles) cubriendo llegada y NPC del arrecife, en cliente y servidor (`safezone_sumergida.py`).

## Pendientes conocidos

- Respawn de bosses: este plan no cambia temporizadores; verificar el mecanismo de respawn de la plantilla antes de prometer cadencia de boss.
- Nombres Dripus de tipos/NPC: este plan los define; escribirlos en BD/cliente (Designation y textos visibles) es frente de renombrado, no de población.
