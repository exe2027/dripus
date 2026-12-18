# Los 8 mapas — diseño base (256×256 tiles)

Juego medieval dark fantasy sobre OpenMU Season 6. Solo 8 mapas: 1 de quests/capital
+ 7 de biomas. Todos aprovechan el tamaño completo de **256×256 tiles**
(`MapSize = 256` en el código de OpenMU), con zonas por cuadrante para que el
tamaño se juegue y no sea relleno: entrada segura, spots de leveo escalonados
por nivel, zona de boss y portales.

**Convención de coordenadas:** `x` = este 0–255, `y` = sur 0–255 (igual que la
fila de las imágenes). Norte = y chica. Cada carpeta de mapa trae:

- `heightmap.png` — 256×256 escala de grises (blanco = alto).
- `caminabilidad.png` — 256×256, blanco = caminable, negro = bloqueado
  (agua profunda, lava, vacío, muros, cumbres).
- `minimapa.png` — preview en color 512×512 con marcadores:
  amarillo = spot de leveo, rojo = boss, verde = NPC, morado = portal.
- Los datos exactos de spawns/NPC/portales están en `spawns.json`
  (coordenadas ya ajustadas a tiles caminables).
- `generar_mapas.py` regenera todo de forma determinista.

**Plantilla:** definiciones de OpenMU Season 6
(`src/Persistence/Initialization/VersionSeasonSix/Maps/`) y sus monstruos
definidos; nombres y visuales propios encima. Referencia visual de ciudad:
`../referencias/ciudad-plaza-ui.jpg` (plaza medieval nocturna de piedra,
faroles cálidos, fragua, puesto de pociones, fuente, orbes rojo/azul).

**Formato de mundo / integración (etapa siguiente, no en esta entrega):**
referencia del formato de terreno de MU: [VDraven/MuOnline-WorldEditor](https://github.com/VDraven/MuOnline-WorldEditor)
(60 estrellas, C++, MIT, editor in-game para Season 16, cerrado en 2021) —
archivos de mundo, objetos y atributos de tiles. La herramienta principal de
integración será el **editor in-game de terreno y objetos que trae el cliente
MuMain** (según su README). Honestidad: esta entrega es diseño + datos de
terreno (heightmap/caminabilidad/spawns); **todavía no carga en el cliente**,
el formato final de terreno se adapta en la etapa de integración.

**Conexión general:** la Capital es el hub. Warp desde la Capital a cada mapa
con nivel requerido; cada mapa devuelve a la Capital. Islas del Cielo exige
alas (evolución), como Icarus en MU.

---

## 1. Valle de las Quests — Capital · niveles 1–40
- **Bioma:** pradera verde con río al sur, lago sureste, colinas y bosque en
  las esquinas. Ciudad amurallada al centro (128,118) con plaza de piedra,
  fragua, puesto de pociones y fuente según el mockup. Zona segura.
- **Plantilla OpenMU:** Lorencia + Noria.
- **Zonas:** pradera sur = inicio (Larva); bosque NO (Spider); colinas NE
  (Hound); ribera (BudgeDragon); ruinas del este (SkeletonWarrior); cueva del
  oeste (HellSpider); lago SE (PoisonBull); **boss Gorgon** en la esquina SE.
- **NPC/quests:** herrero, mercader, baúl, gremios, entrenador de mascotas,
  **sacerdotisa de quests de evolución** en la plaza y Marlon (quest 2ª clase)
  en el campo. Aquí se hacen las quests de evolución de las 7 clases.
- **Portales:** norte → Cumbres Heladas (nv 40), este → Selva Oscura (120),
  oeste → Desierto de Ceniza (150), sur → warp Ciudad Sumergida (80).

## 2. Cumbres Heladas · niveles 40–120
- **Bioma:** cordillera nevada, valle central como ruta, lago congelado
  caminable al SO, grieta bloqueada cruzando el centro, aldea segura al sur.
- **Plantilla OpenMU:** Devias.
- **Zonas:** valle de entrada (Yeti), pinos oeste (EliteYeti), lago
  (IceMonster), paso central (Assassin), ladera este (Hommerd), grieta norte
  (IceQueen), cima NE (EliteYeti élite); **boss IceQueen** al norte.
- **Portales:** sur → Capital, SO → Ciudad Sumergida (80), norte → Islas del
  Cielo (180, con alas).

## 3. Ciudad Sumergida · niveles 80–160
- **Bioma:** fondo oceánico teal, ciudad hundida con calles en grilla al
  centro, trincheras profundas bloqueadas al norte y oeste, coral.
- **Plantilla OpenMU:** Atlans.
- **Zonas:** arrecife sur (Vepar), ruinas oeste (LizardWarrior), plaza
  sumergida (LizardKing), canal norte (Hydra), templo este (Tantallos),
  trinchera (Zaikan); **boss Bahamut** en la plaza norte.
- **Portales:** sur → Capital, este → Selva Oscura (120).

## 4. Selva Oscura · niveles 120–200
- **Bioma:** selva densa, río serpenteante con un puente, pantano SE
  bloqueado, aldea al oeste, templo en la colina NE.
- **Plantilla OpenMU:** Aida.
- **Zonas:** claro de la aldea (ForestMonster), ribera (Hunter), canopia
  central (ForestOrc), pantano (DeathTree), ruinas del río (Werewolf),
  templo norte (DeathSpirit); **boss Erohim** en el templo.
- **Portales:** oeste → Capital, NE → Desierto (150), SE → Mazmorra (250).

## 5. Desierto de Ceniza · niveles 150–250
- **Bioma:** dunas con crestas, oasis con palmeras al centro-oeste, cañón al
  este, ruinas al norte, campamento seguro al sur. Camino oasis→ruinas.
- **Plantilla OpenMU:** Tarkan.
- **Zonas:** campamento (ChainScorpion), oasis (BeetleMonster), dunas oeste
  (EliteGoblin), dunas centrales (DeathCow), cañón (Cyclops), ruinas
  (DeathGorgon); **boss Balrog** en las ruinas.
- **Portales:** sur → Capital, este → Volcán Infernal (200), norte → Islas
  del Cielo (180).

## 6. Islas del Cielo · niveles 180–280 (requiere alas)
- **Bioma:** 7 islas flotantes unidas por puentes, vacío bloqueado entre
  ellas. Es el mapa que premia la evolución: sin alas no se entra.
- **Plantilla OpenMU:** Icarus.
- **Zonas:** isla de llegada sur (Alquamos), oeste (Valkyrie), este
  (SilverValkyrie), central (BeamKnight), NO (DeathBeamKnight), NE
  (DarkPhoenix); **boss DarkPhoenix** en el santuario norte.
- **Portales:** sur → Capital, NE → Volcán Infernal (200).

## 7. Volcán Infernal · niveles 200–320
- **Bioma:** volcán con cráter de lava al NO, dos ríos de lava bloqueados,
  llanura de ceniza, arena de boss al SE y fortaleza segura.
- **Plantilla OpenMU:** Kanturu + Balgass (Barracks/Refuge).
- **Zonas:** ceniza (FireGolem), río de lava (BurningLavaGiant), laderas
  (HellHound, Balram), arena (Soram), borde del cráter (Persona);
  **boss Balgass** en la arena.
- **Portales:** SE → Capital, este → Mazmorra del Inframundo (250).

## 8. Mazmorra del Inframundo · niveles 250–400
- **Bioma:** mazmorra de salas y corredores de piedra oscura, pozo de lava,
  cámara del boss al norte. Solo ~41% caminable: el resto es muro.
- **Plantilla OpenMU:** Dungeon + Lost Tower.
- **Zonas:** entrada sur (SkeletonWarrior), salas bajas (SkeletonArcher),
  criptas (Ghost, CursedWizard), salas de élite (EliteSkeleton), cámara
  Death Knight, antesala (Shadow); **boss final Kundun** al norte.
- **Portales:** sur → Capital.

---

## Progresión y warp

| Mapa | Niveles | Plantilla | Boss | Entrada desde |
|---|---|---|---|---|
| 1 Valle de las Quests — Capital | 1–40 | Lorencia/Noria | Gorgon | inicio |
| 2 Cumbres Heladas | 40–120 | Devias | IceQueen | Capital nv 40 |
| 3 Ciudad Sumergida | 80–160 | Atlans | Bahamut | Capital nv 80 |
| 4 Selva Oscura | 120–200 | Aida | Erohim | Capital nv 120 |
| 5 Desierto de Ceniza | 150–250 | Tarkan | Balrog | Capital nv 150 |
| 6 Islas del Cielo | 180–280 | Icarus | DarkPhoenix | Capital nv 180 + alas |
| 7 Volcán Infernal | 200–320 | Kanturu/Balgass | Balgass | Desierto/Cielo nv 200 |
| 8 Mazmorra del Inframundo | 250–400 | Dungeon/Lost Tower | Kundun | Selva/Volcán nv 250 |

## Verificación
`verificar.py` comprueba: cada heightmap y caminabilidad es exactamente
256×256, cada minimapa 512×512, todas las coordenadas de `spawns.json` están
en 0–255 y caen en tiles caminables, y cada monstruo citado existe en las
definiciones de OpenMU (`MonsterNames.resx`).
