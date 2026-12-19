# DRIPUS — Catálogo de ítems

Sistema de ítems de **DRIPUS** (medieval dark fantasy) adaptado sobre la plantilla de **OpenMU Season 6**: se reutilizan sus grupos de ítems, alas por clase, joyas de mejora, pociones, mascotas y mezcla del caos, con nombres y visuales propios.

## Base real inspeccionada en OpenMU

- Grupos (`src/Persistence/Initialization/Items/ItemGroups.cs`): Swords=0, Axes=1, Scepters=2, Spears=3, Bows=4, Staff=5, Shields=6, Helm=7, Armor=8, Pants=9, Gloves=10, Boots=11, Orbs=12, Misc1=13 (mascotas/anillos/pendientes), Misc2=14 (pociones), Scrolls=15.
- Definiciones S6 en `VersionSeasonSix/Items/`: Weapons.cs, Armors.cs, Wings.cs, Jewels.cs, Potions.cs, Pets.cs, Jewelery.cs, Quest.cs, Scrolls.cs, Orbs.cs, AncientSets.cs, SocketSystem.cs, HarmonyOptions.cs.
- Alas reales por clase y nivel (Wings.cs): 1er nivel WingsOfElf/Heaven/Satan/Curse; 2º nivel WingsOfSpirits/Soul/Dragon/Darkness/Despair + CapeOfLord/CapeOfFighter; 3er nivel WingOfStorm/Eternal/Illusion/Ruin/Dimension + CapeOfEmperor/CapeOfOverrule; además alas pequeñas (SmallWings/SmallCape). Nuestro tier Base/Evolución I/Épico mapea a esos 3 niveles.
- Mejora de ítems: nivel máximo +15 (Weapons.cs `MaximumItemLevel = 15`) con tablas de daño/defensa por nivel; joyas Bless/Soul/Life/Chaos/Creation y en S6 Guardian/Harmony (Jewels.cs).
- Opciones Excellent, Harmony y sockets ya existen en OpenMU: se heredan sin cambios de reglas.

## Tiers de progresión (alineados a los 8 mapas)

| Tier | Niveles / mapas | Qué se consigue |
|---|---|---|
| Base | 1–120 · Valle de las Quests, Cumbres Heladas | Arma, set completo y alas menores; drops comunes y tienda NPC |
| Evolución I | 80–280 · Ciudad Sumergida, Selva Oscura, Desierto de Ceniza, Islas del Cielo | Arma/set reforzados y alas medianas; requiere quest de 1ª evolución |
| Épico (Evolución II) | 200–400 · Volcán Infernal, Mazmorra del Inframundo | Arma/set épicos brillantes y alas enormes; requiere quest de 2ª evolución; drops de boss |

Regla de evolución: sin alas en la etapa inicial del personaje; las alas Base se equipan tras la primera quest corta del Valle, las de Evolución I con la quest de clase y las Épicas con la quest final (equivalente a las quests de clase de MU que OpenMU ya trae). Mejora +0 a +15 con joyas en cualquier tier.

## Equipo por clase

### Caballero oscuro  (= DarkKnight en OpenMU)

| Tier | Arma | Set (casco/pecho/pantalón/guantes/botas) | Alas | Mapeo alas OpenMU |
|---|---|---|---|---|
| Base (1–120 (mapas 1–2)) | Espada del Juramento Roto | Set del Juramento Roto | Alas de Murciélago Menor | WingsOfSatan |
| Evolución I (80–280 (mapas 3–6)) | Espada de la Legión Negra | Set de la Legión Negra | Alas de Dragón Negro | WingsOfDragon |
| Épico (Evolución II) (200–400 (mapas 7–8)) | Espada Corazón de Dragón | Set Corazón de Dragón | Alas del Señor de la Guerra | WingOfStorm |

Escudo propio en los 3 tiers (Shields=6). Iconos de arma, alas y las 5 piezas del set en los 3 tiers en `iconos/`; arma emblemática en 3D (.glb) en tier Base y Épico en `modelos/`.

### Mago oscuro  (= DarkWizard en OpenMU)

| Tier | Arma | Set (casco/pecho/pantalón/guantes/botas) | Alas | Mapeo alas OpenMU |
|---|---|---|---|---|
| Base (1–120 (mapas 1–2)) | Bastón del Aprendiz Sombrío | Set del Aprendiz Sombrío | Alas de Pluma Negra | WingsOfHeaven |
| Evolución I (80–280 (mapas 3–6)) | Bastón del Eclipse | Set del Eclipse | Alas del Alma Errante | WingsOfSoul |
| Épico (Evolución II) (200–400 (mapas 7–8)) | Bastón del Vacío Eterno | Set del Vacío Eterno | Alas de la Eternidad | WingOfEternal |

Sin escudo (arma a dos manos / foco mágico). Iconos de arma, alas y las 5 piezas del set en los 3 tiers en `iconos/`; arma emblemática en 3D (.glb) en tier Base y Épico en `modelos/`.

### Elfa  (= FairyElf en OpenMU)

| Tier | Arma | Set (casco/pecho/pantalón/guantes/botas) | Alas | Mapeo alas OpenMU |
|---|---|---|---|---|
| Base (1–120 (mapas 1–2)) | Arco del Bosque Joven | Set del Bosque Joven | Alas de Pluma Blanca | WingsOfElf |
| Evolución I (80–280 (mapas 3–6)) | Arco de la Luna Verde | Set de la Luna Verde | Alas del Espíritu del Bosque | WingsOfSpirits |
| Épico (Evolución II) (200–400 (mapas 7–8)) | Arco del Alba Eterna | Set del Alba Eterna | Alas de la Ilusión Celeste | WingOfIllusion |

Sin escudo (arma a dos manos / foco mágico). Iconos de arma, alas y las 5 piezas del set en los 3 tiers en `iconos/`; arma emblemática en 3D (.glb) en tier Base y Épico en `modelos/`.

### Caballero de hielo  (= MagicGladiator en OpenMU)

| Tier | Arma | Set (casco/pecho/pantalón/guantes/botas) | Alas | Mapeo alas OpenMU |
|---|---|---|---|---|
| Base (1–120 (mapas 1–2)) | Espada de Escarcha | Set de Escarcha | Alas Metálicas Menores | WingsOfSatan |
| Evolución I (80–280 (mapas 3–6)) | Espada del Invierno Largo | Set del Invierno Largo | Alas de la Oscuridad Helada | WingsOfDarkness |
| Épico (Evolución II) (200–400 (mapas 7–8)) | Espada Corazón de Glaciar | Set Corazón de Glaciar | Alas de la Ruina Glacial | WingOfRuin |

Escudo propio en los 3 tiers (Shields=6). Iconos de arma, alas y las 5 piezas del set en los 3 tiers en `iconos/`; arma emblemática en 3D (.glb) en tier Base y Épico en `modelos/`.

### Vikingo  (= DarkLord en OpenMU)

| Tier | Arma | Set (casco/pecho/pantalón/guantes/botas) | Alas | Mapeo alas OpenMU |
|---|---|---|---|---|
| Base (1–120 (mapas 1–2)) | Hacha del Clan del Lobo | Set del Clan del Lobo | Capa de Piel del Señor | SmallCapeOfLord |
| Evolución I (80–280 (mapas 3–6)) | Hacha del Jarl Errante | Set del Jarl Errante | Capa de Plumas del Jarl | CapeOfLord |
| Épico (Evolución II) (200–400 (mapas 7–8)) | Hacha del Emperador del Norte | Set del Emperador del Norte | Capa del Emperador del Norte | CapeOfEmperor |

Escudo propio en los 3 tiers (Shields=6). Iconos de arma, alas y las 5 piezas del set en los 3 tiers en `iconos/`; arma emblemática en 3D (.glb) en tier Base y Épico en `modelos/`.

### Orco  (= RageFighter en OpenMU)

| Tier | Arma | Set (casco/pecho/pantalón/guantes/botas) | Alas | Mapeo alas OpenMU |
|---|---|---|---|---|
| Base (1–120 (mapas 1–2)) | Espada Dentada del Exilio | Set del Exilio | Alas de Hueso Menores | SmallCapeOfLord (slot capa) |
| Evolución I (80–280 (mapas 3–6)) | Espada Dentada del Puño Furioso | Set del Puño Furioso | Alas de Murciélago Ancestral | CapeOfFighter |
| Épico (Evolución II) (200–400 (mapas 7–8)) | Espada Dentada del Rey Hueso | Set del Rey Hueso | Alas del Dominio Óseo | CapeOfOverrule |

Sin escudo (arma a dos manos / foco mágico). Iconos de arma, alas y las 5 piezas del set en los 3 tiers en `iconos/`; arma emblemática en 3D (.glb) en tier Base y Épico en `modelos/`.

### Bruja  (= Summoner en OpenMU)

| Tier | Arma | Set (casco/pecho/pantalón/guantes/botas) | Alas | Mapeo alas OpenMU |
|---|---|---|---|---|
| Base (1–120 (mapas 1–2)) | Bastón de la Novicia Nocturna | Set de la Novicia Nocturna | Alas de la Maldición Menor | WingsOfCurse |
| Evolución I (80–280 (mapas 3–6)) | Bastón de la Desesperación | Set de la Desesperación | Alas de la Desesperación | WingsOfDespair |
| Épico (Evolución II) (200–400 (mapas 7–8)) | Bastón de la Dimensión Violeta | Set de la Dimensión Violeta | Alas de la Dimensión | WingOfDimension |

Sin escudo (arma a dos manos / foco mágico). Iconos de arma, alas y las 5 piezas del set en los 3 tiers en `iconos/`; arma emblemática en 3D (.glb) en tier Base y Épico en `modelos/`.

## Consumibles, joyas, joyería y especiales

| Ítem | Tipo | Mapeo OpenMU | Uso en DRIPUS |
|---|---|---|---|
| Poción de vida menor | consumible | Misc2=14 (Potions.cs) | Restaura vida (mapas 1–2) |
| Poción de vida mayor | consumible | Misc2=14 (Potions.cs) | Restaura mucha vida (mapas 5–8) |
| Poción de maná menor | consumible | Misc2=14 (Potions.cs) | Restaura maná (mapas 1–2) |
| Poción de maná mayor | consumible | Misc2=14 (Potions.cs) | Restaura mucho maná (mapas 5–8) |
| Antídoto de hierbas | consumible | Misc2=14 | Quita veneno (Selva Oscura) |
| Elixir de furia | consumible | Misc2=14 (BuffItems.cs) | Buff temporal de daño (BuffItems) |
| Joya de la Bendición | joya_mejora | Misc1=13 (Jewels: Jewel of Bless) | Sube ítem hasta +6 sin riesgo |
| Joya del Alma | joya_mejora | Misc1=13 (Jewel of Soul) | Sube de +7 a +9 con riesgo |
| Joya de la Vida | joya_mejora | Misc1=13 (Jewel of Life) | Añade opción adicional |
| Joya del Caos | joya_mejora | Misc1=13 (Jewel of Chaos) | Mezcla del caos: crear alas/ítems |
| Joya de la Creación | joya_mejora | Misc1=13 (Jewel of Creation) | Mezclas avanzadas |
| Joya del Guardián | joya_mejora | Misc1=13 (Jewel of Guardian, Jewels.cs S6) | Protege en mejoras altas (S6) |
| Anillo de fuego | anillo | Misc1=13 (Jewelery.cs) | Resistencia/daño de fuego |
| Anillo de hielo | anillo | Misc1=13 (Jewelery.cs) | Resistencia/daño de hielo |
| Amuleto de la luna | amuleto | Misc1=13 (pendant, Jewelery.cs) | Regeneración de maná |
| Amuleto de sangre | amuleto | Misc1=13 (pendant, Jewelery.cs) | Robo de vida |
| Moneda de oro | moneda | Zen (moneda OpenMU) | Moneda del juego (equivalente a Zen) |
| Lobo acompañante | mascota | Misc1=13 (Pets.cs; DarkHorse/DarkRaven slot) | Mascota del vikingo |
| Cuervo acompañante | mascota | Misc1=13 (Pets.cs) | Mascota de la bruja |
| Caballo de guerra | mascota | Misc1=13 (Pets.cs; DarkHorse) | Montura (slot DarkHorse) |
| Pergamino de la Primera Evolución | quest | Scrolls=15 / Quest.cs | Quest de 1ª evolución |
| Pergamino de la Segunda Evolución | quest | Scrolls=15 / Quest.cs | Quest de 2ª evolución |
| Fragmento de ala ancestral | quest | Quest.cs / ChaosMixes (mezcla de alas) | Material para crear alas en la mezcla del caos |
| Corazón del jefe caído | quest | Quest.cs | Prueba de boss para quests |
| Flechas de guerra | municion | Bows=4 (munición, Weapons.cs) | Munición de la elfa |
| Escudo redondo del clan | escudo | Shields=6 | Escudo redondo alternativo del vikingo |

## Drops de bosses de los 8 mapas

| Mapa | Boss | Drop emblemático |
|---|---|---|
| 1. Valle de las Quests (1–40) | Gorgon | Pergamino de la Primera Evolución, Joya de la Bendición |
| 2. Cumbres Heladas (40–120) | Ice Queen | Anillo de hielo, Fragmento de ala ancestral |
| 3. Ciudad Sumergida (80–160) | Bahamut | Amuleto de la luna, Joya del Alma |
| 4. Selva Oscura (120–200) | Erohim | Antídoto mayor, Joya de la Vida |
| 5. Desierto de Ceniza (150–250) | Balrog | Anillo de fuego, Joya del Caos |
| 6. Islas del Cielo (180–280) | Dark Phoenix | Fragmento de ala ancestral ×3, Joya de la Creación |
| 7. Volcán Infernal (200–320) | Balgass | Pergamino de la Segunda Evolución, Joya del Guardián |
| 8. Mazmorra del Inframundo (250–400) | Kundun | Corazón del jefe caído, pieza épica aleatoria de tu clase |

## Archivos de este pack

- `iconos/` — 182 iconos PNG 256×256 (fondo oscuro, borde dorado; brillo en tier épico).
- `hoja-contacto-iconos.png` — armas y alas por clase ×3 tiers + consumibles/joyas/mascotas/quest.
- `modelos/` — 16 modelos .glb low-poly de armas emblemáticas (Base + Épico brillante).
- `previews/` + `hoja-contacto-armas-3d.png` — renders de cada modelo.
- `manifest.json` — cada ítem con nombre, clase, tier, tipo, mapeo OpenMU, icono y modelo.
- Total ítems en catálogo: **182** (7 clases × (arma+alas+5 piezas de set) × 3 tiers = 147, + 9 escudos de clase, + 26 especiales).

> Honestidad: iconos y modelos base para el prototipo de DRIPUS. Todavía no están integrados al cliente MuMain ni dados de alta como definiciones en el servidor OpenMU; eso va en la fase de integración.
