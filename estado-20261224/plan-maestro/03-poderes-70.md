# DRIPUS — Poderes por clase (10 por clase, 70 total)

Fecha 2026-12-24. Nombres reutilizados de `ARQUITECTURA-LORE-Y-PODERES.md` (aprobado 18-dic);
renombrados los que eran nombre de plantilla visible y reasignados los números compartidos
entre clases a números calificados propios verificados en BD viva (`bd-skills-por-clase-final.txt`).
Ultimate solo tras evolución final (etapa final, nivel diseño 400).

**Cómo leer:** daño % = diseño propuesto sobre el básico (no aplicado; el daño real hoy es
`AttackDamage` de BD, 0 = multiplicador de arma). Cooldown = `delay` del cliente en ms
(OpenMU servidor no tiene cooldown por skill; 0 = ritmo de animación). Maná/AG/nivel BD = reales.
Animación = acción `PLAYER_*` exacta en `MuMain/src/source/Core/Globals/_enum.h` asignada en
`GameLogic/Combat/ClassAttack.cpp`/`SkillCast.cpp`, o «sin animación propia: reutilizar X».

## Shadow Knight → Blade Warden → Blade Sovereign

| # | Poder | Etapa | Tipo | Daño % diseño (base BD) | CD ms | Maná/AG | Nivel diseño (BD) | Animación / efecto | Descripción |
|---:|---|---|---|---:|---:|---|---:|---|---|
| 23 | **Crimson Slash** | Shadow Knight | basico | 100% (0) | 0 | 10/0 | 1 (—) | PLAYER_ATTACK_SKILL_SWORD1; AT_SKILL_SLASH; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Corte carmesí del juramento contra un enemigo cercano. |
| 19 | **Falling Oath** | Shadow Knight | directo | 130% (0) | 0 | 9/0 | 20 (—) | PLAYER_ATTACK_SKILL_SWORD2; AT_SKILL_FALLING_SLASH; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Golpe descendente que castiga desde arriba y empuja al objetivo. |
| 22 | **Cyclone Guard** | Shadow Knight | directo | 120% (0) | 0 | 9/0 | 40 (—) | PLAYER_ATTACK_SKILL_WHEEL; AT_SKILL_CYCLONE; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Tajo circular corto: nadie cruza el círculo del guardia. |
| 48 | **Swell of the Drop** | Shadow Knight | buff | 0% (0) | 0 | 22/24 | 80 (120) | PLAYER_SKILL_VITALITY; AT_SKILL_SWELL_LIFE; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | La Gota presta su pulso: aumenta la vida máxima propia y del grupo. |
| 41 | **Blood Storm** | Blade Warden | area | 160% (0) | 0 | 10/10 | 150 (150) | PLAYER_ATTACK_SKILL_WHEEL; AT_SKILL_TWISTING_SLASH; srv AreaSkillAttackAction.cs | Giro de frontera que hiere a todos los enemigos alrededor. |
| 43 | **Death Mark** | Blade Warden | directo | 180% (70) | 0 | 15/12 | 160 (160) | PLAYER_ATTACK_DEATHSTAB; AT_SKILL_DEATHSTAB; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Estocada que marca a quien rompió el juramento. |
| 42 | **Wrath of the Oath** | Blade Warden | area | 190% (60) | 0 | 25/20 | 170 (170) | PLAYER_ATTACK_SKILL_FURY_STRIKE; AT_SKILL_RAGEFUL_BLOW; srv AreaSkillAttackAction.cs | Ira contenida que estalla en un arco frente al caballero. |
| 232 | **Sovereign Fall** | Blade Sovereign | area | 240% (110) | 0 | 30/24 | 380 (380) | PLAYER_SKILL_BLOW_OF_DESTRUCTION; AT_SKILL_STRIKE_OF_DESTRUCTION; srv AreaSkillAttackAction.cs | Una hoja cae como sentencia sobre una zona amplia. |
| 44 | **Crescent Eclipse** | Blade Sovereign | area | 230% (90) | 0 | 22/15 | 390 (380) | PLAYER_ATTACK_RUSH; AT_SKILL_RUSH; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Arco de eclipse rojo que barre a los enemigos cercanos. |
| 344 | **Ruby Judgment** | Blade Sovereign | ultimate | 350% (180) | 10000 | 87/29 | 400 (400) | PLAYER_ATTACK_RUSH; AT_SKILL_RUBY_JUDGMENT; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | La Gota juzga a través de su espada: golpe final devastador. |

## Dark Sage → Soul Sage → Archmage

| # | Poder | Etapa | Tipo | Daño % diseño (base BD) | CD ms | Maná/AG | Nivel diseño (BD) | Animación / efecto | Descripción |
|---:|---|---|---|---:|---:|---|---:|---|---|
| 17 | **Void Bolt** | Dark Sage | basico | 100% (3) | 0 | 1/0 | 1 (—) | PLAYER_ATTACK_DEATH_CANNON; AT_SKILL_ENERGYBALL; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Una palabra lanzada: proyectil arcano rápido y barato. |
| 4 | **Ember Word** | Dark Sage | directo | 120% (8) | 0 | 3/0 | 20 (—) | PLAYER_ATTACK_DEATH_CANNON; AT_SKILL_FIREBALL; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Primera sílaba de fuego contra un solo enemigo. |
| 7 | **Frost Script** | Dark Sage | control | 90% (10) | 0 | 38/0 | 40 (—) | PLAYER_ATTACK_DEATH_CANNON; AT_SKILL_ICE; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Escritura que congela y frena al objetivo. |
| 16 | **Soulward Veil** | Dark Sage | buff | 0% (0) | 0 | 70/22 | 80 (—) | PLAYER_SKILL_FLASH; AT_SKILL_SOUL_BARRIER; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Su alma como escudo: reduce el daño recibido. |
| 40 | **Soul Nova** | Soul Sage | area | 200% (0) | 0 | 15/45 | 150 (100) | PLAYER_SKILL_HELL_BEGIN/PLAYER_SKILL_HELL_START; AT_SKILL_NOVA; srv NovaSkillStartPlugin.cs/NovaSkillStopPlugin.cs | El alma se expande y detona alrededor del sabio. |
| 3 | **Syllable of Storms** | Soul Sage | directo | 150% (17) | 0 | 15/0 | 160 (—) | PLAYER_ATTACK_DEATH_CANNON; AT_SKILL_LIGHTNING; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Un rayo pronunciado que cae sobre el enemigo nombrado. |
| 10 | **Hellfire Lecture** | Soul Sage | area | 210% (120) | 0 | 160/0 | 170 (—) | PLAYER_SKILL_HELL; AT_SKILL_HELL_FIRE; srv AreaSkillAttackAction.cs | Una lección que quema el suelo frente al sabio. |
| 2 | **Starfall Ruin** | Archmage | area | 240% (21) | 0 | 12/0 | 380 (—) | PLAYER_ATTACK_DEATH_CANNON; AT_SKILL_METEO; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Hace caer una frase del cielo sobre una zona. |
| 39 | **Thesis of Winter** | Archmage | area | 230% (80) | 0 | 100/5 | 390 (—) | PLAYER_SKILL_FLASH; AT_SKILL_ICE_STORM; srv AreaSkillAttackAction.cs | Tesis final del invierno: tormenta de hielo en área. |
| 14 | **Eighth Wound** | Archmage | ultimate | 350% (100) | 0 | 200/0 | 400 (—) | PLAYER_SKILL_INFERNO; AT_SKILL_INFERNO; srv AreaSkillAttackAction.cs | Abre por un instante la herida completa de la Gota. |

## Elf Huntress → Elf Muse → Elf Queen

| # | Poder | Etapa | Tipo | Daño % diseño (base BD) | CD ms | Maná/AG | Nivel diseño (BD) | Animación / efecto | Descripción |
|---:|---|---|---|---:|---:|---|---:|---|---|
| 24 | **Triple Bloom Shot** | Elf Huntress | basico | 110% (0) | 0 | 5/0 | 1 (—) | PLAYER_ATTACK_BOW; AT_SKILL_TRIPLE_SHOT; srv AreaSkillAttackAction.cs | Tres flores, tres blancos: abanico de flechas. |
| 52 | **Piercing Arrow** | Elf Huntress | directo | 170% (70) | 0 | 7/9 | 20 (130) | PLAYER_ATTACK_BOW; AT_SKILL_PENETRATION; srv AreaSkillAttackAction.cs | Flecha que pide permiso y atraviesa en línea. |
| 26 | **Healing Bloom** | Elf Huntress | curacion | 0% (0) | 0 | 20/0 | 40 (—) | PLAYER_SKILL_ELF1; AT_SKILL_HEALING; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | La selva cierra la herida de un aliado. |
| 27 | **Rootward Blessing** | Elf Huntress | buff | 0% (0) | 0 | 30/0 | 80 (—) | PLAYER_SKILL_ELF1; AT_SKILL_DEFENSE; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Raíz que sostiene: aumenta la defensa del grupo. |
| 28 | **Song of Edges** | Elf Muse | buff | 0% (0) | 0 | 40/0 | 150 (—) | PLAYER_SKILL_ELF1; AT_SKILL_ATTACK; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Canción que afila: aumenta el daño del grupo. |
| 32 | **Summon Grove Spirit** | Elf Muse | invocacion | 0% (0) | 0 | 110/0 | 160 (—) | PLAYER_SKILL_ELF1; sin AT_SKILL: reutilizar familia; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Llama a un espíritu menor de la selva a pelear a su lado. |
| 51 | **Frostnote Arrow** | Elf Muse | control | 140% (105) | 0 | 10/12 | 170 (—) | PLAYER_ATTACK_BOW; AT_SKILL_ICE_ARROW; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Nota fría que detiene al enemigo con hielo. |
| 235 | **Arrow Rain** | Elf Queen | area | 220% (40) | 0 | 10/7 | 380 (100) | PLAYER_SKILL_FLAMESTRIKE; AT_SKILL_MULTI_SHOT; srv AreaSkillAttackAction.cs | La copa del árbol llueve flechas sobre una zona. |
| 234 | **Grove of Mending** | Elf Queen | curacion | 0% (0) | 0 | 40/10 | 390 (100) | PLAYER_RECOVER_SKILL; AT_SKILL_RECOVER; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Un claro seguro en plena guerra: cura al grupo. |
| 77 | **Queen's Canopy** | Elf Queen | ultimate | 0% (0) | 200 | 50/10 | 400 (220) | PLAYER_SKILL_ELF1; sin AT_SKILL: reutilizar familia; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | El cielo se vuelve bosque: flechas sin pausa por un tiempo. |

## Ice Knight → Frost Duelist

| # | Poder | Etapa | Tipo | Daño % diseño (base BD) | CD ms | Maná/AG | Nivel diseño (BD) | Animación / efecto | Descripción |
|---:|---|---|---|---:|---:|---|---:|---|---|
| 56 | **Frost Strike** | Ice Knight | basico | 120% (0) | 0 | 15/0 | 1 (—) | PLAYER_FENRIR_ATTACK_MAGIC; AT_SKILL_POWER_SLASH; srv AreaSkillAttackAction.cs | Corte de escarcha en línea corta frente al duelista. |
| 57 | **Spiral Frost** | Ice Knight | area | 140% (75) | 0 | 20/15 | 20 (—) | sin animación propia: reutilizar PLAYER_ATTACK_SKILL_WHEEL; AT_SKILL_SPIRAL_SLASH; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Torbellino de nieve que barre a su alrededor. |
| 55 | **Ember Denied** | Ice Knight | area | 150% (80) | 0 | 15/20 | 40 (—) | PLAYER_ATTACK_SKILL_WHEEL; AT_SKILL_FIRE_SLASH; srv AreaSkillAttackAction.cs | Fuego robado y apagado: arco ígneo domado por el hielo. |
| 18 | **Ice Vein Guard** | Ice Knight | buff | 0% (0) | 0 | 30/0 | 60 (—) | PLAYER_DEFENSE1; AT_SKILL_BLOCKING; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Sangre fría, defensa alta: guardia personal de escarcha. |
| 11 | **Frostwave Pulse** | Ice Knight | directo | 130% (14) | 0 | 5/0 | 80 (—) | PLAYER_ATTACK_DEATH_CANNON; AT_SKILL_POWERWAVE; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Pulso de onda helada contra un enemigo. |
| 47 | **Frostspike Impale** | Ice Knight | directo | 150% (15) | 0 | 8/0 | 100 (28) | PLAYER_ATTACK_SKILL_SPEAR; AT_SKILL_IMPALE; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Estaca de hielo que ensarta y empuja al objetivo. |
| 67 | **Frozen Prison** | Frost Duelist | control | 60% (0) | 0 | 70/50 | 380 (—) | PLAYER_ATTACK_STUN; sin AT_SKILL: reutilizar familia; srv AreaSkillAttackAction.cs | Jaula de hielo que aturde y detiene al enemigo. |
| 73 | **Glacier Lance** | Frost Duelist | directo | 190% (85) | 0 | 130/7 | 385 (—) | sin animación propia: reutilizar PLAYER_ATTACK_DEATH_CANNON; sin AT_SKILL: reutilizar familia; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Lanza de glaciar de energía concentrada a distancia. |
| 237 | **Glacier Break** | Frost Duelist | area | 240% (110) | 0 | 120/10 | 390 (220) | PLAYER_SKILL_GIGANTICSTORM; AT_SKILL_GIGANTIC_STORM; srv AreaSkillAttackAction.cs | El glaciar se parte: tormenta helada sobre una zona. |
| 12 | **Absolute Zero Oath** | Frost Duelist | ultimate | 350% (80) | 0 | 140/0 | 400 (—) | PLAYER_SKILL_FLASH; AT_SKILL_FLASH; srv AreaSkillAttackAction.cs | Todo se detiene menos su juramento: haz de frío absoluto. |

## Viking → Wolf Emperor

| # | Poder | Etapa | Tipo | Daño % diseño (base BD) | CD ms | Maná/AG | Nivel diseño (BD) | Animación / efecto | Descripción |
|---:|---|---|---|---:|---:|---|---:|---|---|
| 60 | **Wolf Charge** | Viking | basico | 130% (10) | 0 | 10/0 | 1 (—) | PLAYER_ATTACK_RUSH; AT_SKILL_FORCE; srv ForceSkillAction.cs | El lobo abre camino: embestida que empuja al enemigo. |
| 66 | **Clanwave Shove** | Viking | control | 110% (50) | 0 | 10/0 | 20 (—) | sin animación propia: reutilizar PLAYER_ATTACK_RUSH; sin AT_SKILL: reutilizar familia; srv ForceSkillAction.cs (ForceWave) | Golpe que empuja como viento de clan. |
| 61 | **Forgebrand Burst** | Viking | directo | 160% (100) | 0 | 25/0 | 40 (—) | sin animación propia: reutilizar PLAYER_ATTACK_SKILL_SWORD3; sin AT_SKILL: reutilizar familia; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Hacha de fragua y ceniza contra un enemigo lejano. |
| 64 | **War Howl** | Viking | buff | 0% (0) | 0 | 50/50 | 60 (—) | sin animación propia: reutilizar PLAYER_SKILL_ATT_UP_OURFORCES; sin AT_SKILL: reutilizar familia; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Aullido de clan: sube el daño crítico del grupo. |
| 62 | **Packquake Stomp** | Viking | area | 200% (150) | 10000 | None/50 | 80 (—) | sin animación propia: reutilizar PLAYER_ATTACK_STUN; sin AT_SKILL: reutilizar familia; srv EarthShakeSkillPlugIn.cs | La tierra escucha las botas: sismo alrededor del vikingo. |
| 78 | **Ashen War Cry** | Viking | area | 190% (130) | 0 | 45/10 | 100 (—) | sin animación propia: reutilizar PLAYER_SKILL_FLAMESTRIKE; sin AT_SKILL: reutilizar familia; srv AreaSkillAttackAction.cs | Grito de guerra ardiente que quema en área. |
| 63 | **Call the Witness** | Wolf Emperor | invocacion | 0% (0) | 30000 | 70/30 | 380 (—) | sin animación propia: reutilizar PLAYER_SKILL_ATT_UP_OURFORCES; sin AT_SKILL: reutilizar familia; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Llama a su compañero de manada, testigo y juez. |
| 76 | **Pack Hunt** | Wolf Emperor | area | 220% (60) | 1500 | 50/20 | 385 (110) | sin animación propia: reutilizar PLAYER_ATTACK_RUSH; AT_SKILL_PLASMA_STORM_FENRIR; srv AreaSkillAttackAction.cs | Lobos espectrales cazan en tormenta sobre la zona. |
| 238 | **Storm of the Alpha** | Wolf Emperor | area | 240% (190) | 0 | 50/15 | 390 (100) | PLAYER_SKILL_FLAMESTRIKE; AT_SKILL_CHAOTIC_DISEIER; srv AreaSkillAttackAction.cs | Tormenta del alfa que arrasa el campo cercano. |
| 65 | **Night of the Pack** | Wolf Emperor | ultimate | 350% (250) | 5000 | None/100 | 400 (—) | sin animación propia: reutilizar PLAYER_ATTACK_RUSH; sin AT_SKILL: reutilizar familia; srv AreaSkillAttackAction.cs (ElectricSpikeSkillId) | Toda la manada ataca a la vez en una descarga brutal. |

## Orc Brute → Fist Tyrant

| # | Poder | Etapa | Tipo | Daño % diseño (base BD) | CD ms | Maná/AG | Nivel diseño (BD) | Animación / efecto | Descripción |
|---:|---|---|---|---:|---:|---|---:|---|---|
| 260 | **Bone Crush** | Orc Brute | basico | 120% (0) | 0 | 9/0 | 1 (—) | PLAYER_ATTACK_FIST; AT_SKILL_KILLING_BLOW; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Hueso contra hueso: puñetazo múltiple a quemarropa. |
| 261 | **Beast Uppercut** | Orc Brute | directo | 140% (0) | 0 | 9/0 | 20 (—) | PLAYER_ATTACK_FIST; AT_SKILL_BEAST_UPPERCUT; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Golpe de bestia noble que levanta al enemigo. |
| 262 | **Chain of the Mine** | Orc Brute | directo | 160% (0) | 700 | 15/20 | 40 (150) | sin animación propia: reutilizar PLAYER_SKILL_HAND1; AT_SKILL_CHAIN_DRIVE; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | La cadena ahora obedece: azote que arrastra. |
| 263 | **Greenshadow Rush** | Orc Brute | area | 180% (0) | 0 | 70/0 | 60 (180) | PLAYER_SKILL_DARKSIDE_ATTACK; AT_SKILL_DARKSIDE; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Sombra verde en carga contra los enemigos cercanos. |
| 266 | **Armorbreaker Oath** | Orc Brute | buff | 0% (0) | 0 | 50/10 | 80 (120) | PLAYER_SKILL_ATT_UP_OURFORCES; AT_SKILL_ATT_UP_OURFORCES; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | No pregunta por la armadura: penetra la defensa enemiga. |
| 267 | **Mineheart Vigor** | Orc Brute | buff | 0% (0) | 0 | 50/10 | 100 (80) | PLAYER_SKILL_ATT_UP_OURFORCES; AT_SKILL_HP_UP_OURFORCES; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Cuerpo de mina y volcán: más vida para él y su grupo. |
| 268 | **Ironhide Stance** | Fist Tyrant | buff | 0% (0) | 0 | 50/10 | 380 (50) | PLAYER_SKILL_ATT_UP_OURFORCES; AT_SKILL_DEF_UP_OURFORCES; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Piel de hierro: más bloqueo y aguante. |
| 264 | **Roar of the Deep Mine** | Fist Tyrant | area | 210% (0) | 700 | 50/30 | 385 (150) | sin animación propia: reutilizar PLAYER_SKILL_DRAGONLORE; AT_SKILL_DRAGON_ROAR; srv DragonRoarSkillPlugIn.cs | La mina entera ruge y aturde a su alrededor. |
| 270 | **Ember Fist Volley** | Fist Tyrant | area | 220% (0) | 1200 | 30/0 | 390 (—) | sin animación propia: reutilizar PLAYER_SKILL_HAND2; AT_SKILL_PHOENIX_SHOT; srv AreaSkillAttackAction.cs | Lluvia de puños de brasa sobre una zona. |
| 269 | **Tyrant Slam** | Fist Tyrant | ultimate | 350% (90) | 0 | 20/15 | 400 (—) | sin animación propia: reutilizar PLAYER_ATTACK_RUSH; AT_SKILL_OCCUPY; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Carga rompiendo filas: el suelo recuerda quién manda. |

## Witch → Blood Witch → Void Witch

| # | Poder | Etapa | Tipo | Daño % diseño (base BD) | CD ms | Maná/AG | Nivel diseño (BD) | Animación / efecto | Descripción |
|---:|---|---|---|---:|---:|---|---:|---|---|
| 214 | **Raven Curse** | Witch | basico | 120% (35) | 0 | 50/0 | 1 (—) | PLAYER_SKILL_DRAIN_LIFE_UNI; AT_SKILL_ALICE_DRAINLIFE; srv DrainLifeSkillPlugIn.cs | El cuervo cobra una deuda: drena vida del enemigo. |
| 221 | **Blood Hex** | Witch | control | 60% (0) | 4000 | 50/15 | 20 (—) | PLAYER_SKILL_FLASH; AT_SKILL_ALICE_WEAKNESS; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Marca de sangre que debilita el ataque enemigo. |
| 219 | **Sleep of Ashes** | Witch | control | 40% (0) | 0 | 20/3 | 40 (—) | sin animación propia: reutilizar PLAYER_SKILL_DRAIN_LIFE_UNI; AT_SKILL_ALICE_SLEEP; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Ceniza en los ojos: duerme al objetivo. |
| 222 | **Shattered Certainty** | Witch | control | 60% (0) | 4000 | 70/15 | 80 (—) | PLAYER_SKILL_FLASH; AT_SKILL_ALICE_ENERVATION; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Rompe la certeza enemiga: baja su defensa. |
| 215 | **Bloodbound Lightning** | Blood Witch | area | 190% (70) | 0 | 85/0 | 150 (—) | PLAYER_SKILL_CHAIN_LIGHTNING_UNI; AT_SKILL_ALICE_CHAINLIGHTNING; srv ChainLightningSkillPlugIn.cs | Rayo firmado en sangre que salta entre enemigos. |
| 218 | **Debt of Fury** | Blood Witch | buff | 0% (0) | 5000 | 100/50 | 160 (—) | PLAYER_SKILL_LIGHTNING_SHOCK; AT_SKILL_ALICE_BERSERKER; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Poder a crédito: más daño a cambio de defensa. |
| 223 | **Debt Detonation** | Blood Witch | area | 200% (40) | 4000 | 90/5 | 170 (—) | sin animación propia: reutilizar PLAYER_SKILL_DRAIN_LIFE_UNI; AT_SKILL_SUMMON_EXPLOSION; srv SkillExplosion.cs | La deuda estalla sobre los enemigos marcados. |
| 224 | **Void Rift** | Void Witch | area | 230% (65) | 4000 | 110/10 | 380 (—) | sin animación propia: reutilizar PLAYER_SKILL_DRAIN_LIFE_UNI; sin AT_SKILL: reutilizar familia; srv RequiemSkillPlugIn.cs | Abre una grieta negociada con el vacío. |
| 225 | **Rot of Names** | Void Witch | area | 240% (80) | 4000 | 120/15 | 390 (—) | sin animación propia: reutilizar PLAYER_SKILL_DRAIN_LIFE_UNI; AT_SKILL_SUMMON_POLLUTION; srv PollutionSkillPlugIn.cs | Nombres podridos en el aire que corroen en área. |
| 230 | **Raven Court** | Void Witch | ultimate | 350% (95) | 0 | 115/7 | 400 (—) | PLAYER_SKILL_LIGHTNING_SHOCK; AT_SKILL_LIGHTNING_SHOCK; srv AreaSkillAttackAction.cs | El cuervo trae a todos los muertos en una descarga final. |
