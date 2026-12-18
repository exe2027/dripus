# DRIPUS — Plan escrito de poderes (skills)

Estado: mockup presentado y **decisiones aprobadas el 18-dic-2026**: lore oscuro
épico, **10 poderes por clase** (70 principales + árbol maestro), **ultimate solo
tras la evolución final** y **reset conserva evolución/lore, re-aprende poderes**.
No producir poderes todavía hasta orden expresa. Piloto futuro: **Shadow Knight**.
Arquitectura: `ARQUITECTURA-LORE-Y-PODERES.md`.

Mockup: `mockup-poderes/media-generation-create-a-tall-vertical-skills-0-334a6f31-cbf1-46d4-819d-7ae97fcd38a4.webp`

## 1. Regla madre

Plantilla MU/OpenMU **por dentro**, identidad Dripus **por fuera**:

- La lógica (daño, área, buff, curación, invocación, requisitos, consumo,
  cooldown implícito por velocidad de animación, árbol maestro) se apoya en
  las skills que OpenMU ya trae. No se inventa un motor de poderes nuevo.
- Nombre visible propio en inglés, icono propio, efecto propio, animación
  propia y sonido propio. Ningún nombre MU visible.
- Cada poder se valida en cliente real con video de movimiento real antes de
  darlo por listo. Una imagen fija no prueba un poder.

## 2. Con qué programa se hace cada parte (verificado en código local)

| Parte | Programa / herramienta real | Dónde vive |
|---|---|---|
| Lógica del poder (daño, tipo, rango, objetivo, requisitos, consumo, clases que lo aprenden) | **OpenMU en C# (.NET)** + base de datos PostgreSQL. La definición es la clase `Skill` | `OpenMU/src/DataModel/Configuration/Skill.cs`; inicialización en `OpenMU/src/Persistence/Initialization/VersionSeasonSix/SkillsInitializer.cs`; números en `.../Skills/SkillNumber.cs` |
| Comportamientos especiales (área, explosión, cadena, nova, etc.) | **Plugins C# de OpenMU** ya existentes; solo se escribe código nuevo si un poder no calza en ningún comportamiento de plantilla | `OpenMU/src/GameLogic/PlayerActions/Skills/` (`AreaSkillAttackAction.cs`, `ChainLightningSkillPlugIn.cs`, `NovaSkillStartPlugin.cs`, etc.) |
| Qué hace el cliente al castear (apuntar, declarar hits, mover al objetivo) | **Cliente MuMain en C++** | `MuMain/src/source/GameLogic/Combat/SkillCast.cpp`, `ClassAttack.cpp`, `SkillAim.h`; IDs `AT_SKILL_*` en `Core/Globals/_enum.h` |
| Efecto visual (partículas, estelas, explosiones, círculos en el suelo) | **Motor de efectos C++ del cliente** + datos JSON + texturas sprite propias | `MuMain/src/source/Render/Effects/` (`ZzzEffectParticle.cpp`, `ZzzEffectMagicSkill.cpp`, `ZzzEffectJoint.cpp`, `zzzeffectsprite.cpp`, `EffectRegistry.cpp`); datos en `Data/Effects/Effects.json` y `EffectTypes.json`; texturas en `Data/Effect/*.OZJ/OZT` |
| Animación del personaje al castear | **Blender 4.2.3 portable** (en `tools/blender-4.2.3-linux-x64/`) para crear los clips sobre el rig, exportados a glTF; el cliente los posa por acción | Acciones `PLAYER_*` en `MuMain/src/source/Core/Globals/_enum.h` (292 constantes en ese archivo; ~298 en total de headers); pose glTF en `Render/Models/Gltf/SkinnedModel.cpp::PoseExtraJoints` |
| Icono del poder en barra/ventana | **Generador de imágenes** solo como base de arte + **scripts Python (PIL)** para recortar, enmarcar y armar el atlas; interfaz **RmlUi** del tema `dripus` | Datos en `Data/Skills/Skills.json` (campo icon: atlas/columna/fila); atlas normales 12×9, maestro 25×18 (`Data/GameData/SkillData/SkillsJson.cpp`); HUD en `UI/HUD/MainFrameWindow.cpp`, lista en `UI/HUD/SkillList.cpp` |
| Nombre y descripción visibles | Datos del cliente + localización; servidor guarda nombre localizado | `Data/Skills/Skills.json`, `MasterSkillTooltips.json`; servidor: `Skill.Name` (LocalizedString) |
| Sonido del poder | **Scripts Python de síntesis local** ya usados en el reemplazo total de audio; se asigna a la ruta que el cliente pide | IDs `SOUND_SKILL_*` en `MuMain/src/source/Audio/DSPlaySound.h`; mapa en `Data/Audio/SoundFiles.json`; generador en `audio/scripts/generar_reemplazo.py` |
| Mockups y referencias de arte | **Generador de imágenes** | Solo referencia visual e iconos base. **No** genera el efecto jugable ni la animación |
| Automatización (renombrar, generar atlas, verificar, empaquetar overlay) | **Scripts Python** reproducibles e idempotentes, como los de renombrado/mapas/audio | Carpeta del frente `poderes/` con script + informe |

### Qué NO hace cada programa

- Blender no hace la lógica ni las partículas del juego: hace el **cuerpo**
  (clip de casteo) y, si hace falta, mallas de efecto (una espada gigante que
  cae, una jaula de hielo) como modelo glTF.
- El generador de imágenes no hace poderes jugables: hace el mockup y la base
  de los iconos.
- El servidor no dibuja nada: decide daño, objetivos y tiempos, y avisa al
  cliente qué animación mostrar (`IShowSkillAnimationPlugIn`,
  `IShowAreaSkillAnimationPlugIn` en `OpenMU/src/GameLogic/Views/World/`).

## 3. Cómo se define un poder hoy (verificado)

### Servidor (OpenMU, C#)

La clase `Skill` (`Skill.cs`) define por poder:

- `Number`: el número con que el cliente lo referencia. **Es la llave que une
  servidor y cliente**; por eso el mapeo de la sección 5 reutiliza números de
  plantilla en vez de inventar IDs nuevos.
- `Name` localizado, `AttackDamage`, `Range`, `DamageType`
  (físico/wizardry/curse), `SkillType` (DirectHit, AreaSkillAutomaticHits,
  AreaSkillExplicitHits, Buff, Regeneration, PassiveBoost, SummonMonster…),
  `Target` y `TargetRestriction`, `ImplicitTargetRange`,
  `MovesToTarget` / `MovesTarget`, efecto elemental, `MagicEffectDef`
  (buffs), `QualifiedCharacters` (qué clases lo aprenden),
  `AreaSkillSettings`, `ExplosionSettings`, `RageSettings`,
  `NumberOfHitsPerAttack`, requisitos y consumo (mana/AG/etc.),
  relaciones de atributos para el cálculo de daño y definición maestra.

Los comportamientos que no son «pegar y listo» ya existen como plugins:
área, explosión, cadena de rayos, nova, drenaje, rugido, terremoto, etc.
(`GameLogic/PlayerActions/Skills/`).

### Cliente (MuMain, C++ + datos)

- IDs `AT_SKILL_*` en `_enum.h` con el mismo número que el servidor
  (ej. verificado: `AT_SKILL_TWISTING_SLASH = 41`).
- `SkillCast.cpp` / `ClassAttack.cpp`: cómo se castea, a quién se apunta,
  qué hits se declaran y qué acción `PLAYER_*` se reproduce.
- Efectos: sistema de partículas/sprites/estelas en `Render/Effects/`,
  parametrizado por `Data/Effects/Effects.json` + `EffectTypes.json` y
  texturas en `Data/Effect/`. Ahí se cambia color, tamaño, vida, velocidad y
  textura sin tocar el motor en la mayoría de los casos.
- Iconos: `Data/Skills/Skills.json` apunta a celda de atlas; el HUD RmlUi
  (`MainFrameWindow.cpp`) y la ventana de skills (`SkillList.cpp`) lo dibujan.
- Sonido: ID `SOUND_SKILL_*` → archivo en `Data/Audio/SoundFiles.json`.
  El audio ya es 100% propio; solo se reasigna/refina por poder.
- Animación: el cliente elige una acción `PLAYER_*` por poder y arma
  (hay acciones de skill por arma: `PLAYER_ATTACK_SKILL_SWORD1..5`,
  `PLAYER_ATTACK_SKILL_WHEEL`, `PLAYER_ATTACK_DEATHSTAB`, etc., con velocidad
  ajustada por velocidad de ataque en `ZzzCharacter.cpp`).

### Animaciones: estado real

- El cliente define ~298 acciones `PLAYER_*` (quieto/caminar/atacar por arma,
  skill, montura, vuelo, gestos).
- Nuestros modelos hoy traen 4 clips base (idle/walk/attack/die) reutilizados
  para muchas acciones. **Eso no es el set completo.**
- Para poderes se crean clips nuevos en Blender por familia de casteo
  (tajo, giro, estocada, casteo con bastón, arco, rugido, golpe al suelo,
  invocación) y se mapean a las acciones `PLAYER_*` que cada poder usa.
  Un clip bien hecho sirve a varios poderes de la misma familia; el efecto
  (partículas/color) es lo que los diferencia en pantalla.

## 4. Anatomía de un poder Dripus (checklist por poder)

1. **Servidor**: número de plantilla reutilizado, nombre propio en inglés,
   daño/rango/tipo/objetivo/clases/requisitos/consumo revisados contra rates
   generosos y PvP libre con castigo.
2. **Cliente — casteo**: acción `PLAYER_*` asignada, comportamiento de
   apuntado correcto (objetivo, área, suelo, buff propio/party).
3. **Animación**: clip Blender propio de la familia, con el arma equipada
   calzando en la mano durante todo el clip; sin alas/arma pegadas al cuerpo
   (el arma es ítem, el clip la mueve porque está equipada).
4. **Efecto**: partículas/estela/explosión con color de clase, textura propia,
   legible en cámara isométrica lejana y sin tapar al personaje.
5. **Icono**: arte propio en atlas, legible a tamaño de barra (20×28 px en HUD).
6. **Sonido**: propio, asignado en `SoundFiles.json`, sin clipping.
7. **Texto**: nombre y descripción en inglés propio, sin nombres MU.
8. **Validación**: video en cliente real casteando contra monstruos
   (movimiento real, daño en pantalla), captura de icono en barra y ventana,
   y revisión imagen por imagen contra el mockup antes de mostrarlo.

## 5. Mapeo inicial de los 21 poderes del mockup a la plantilla (subconjunto de los 70)

Mapeo **propuesto** sobre números de plantilla verificados en
`SkillNumber.cs`. Antes de producir cada uno se confirma en código que la
clase califica (`QualifiedCharacters`) y que el comportamiento calza; si no
calza, se cambia el número base, no se fuerza.

| Clase Dripus | Poder (mockup) | Base de plantilla (interno) | N° | Tipo |
|---|---|---|---:|---|
| Blade Sovereign | Crimson Slash | Slash | 23 | DirectHit, mueve al objetivo |
| Blade Sovereign | Blood Storm | Twisting Slash | 41 | Área alrededor |
| Blade Sovereign | Sovereign Fall | Strike of Destruction | 232 | Área / golpe pesado |
| Archmage | Void Bolt | Energy Ball | 17 | Proyectil directo |
| Archmage | Soul Nova | Nova | 40 | Área cargada |
| Archmage | Starfall Ruin | Meteorite / Cometfall | 2 / 13 | Área en punto |
| Elf Queen | Piercing Arrow | Penetration | 52 | Línea / atraviesa |
| Elf Queen | Healing Bloom | Heal | 26 | Regeneración |
| Elf Queen | Arrow Rain | Triple Shot / Multi Shot | 24 / 235 | Área de flechas |
| Frost Duelist | Frost Strike | Power Slash | 56 | DirectHit hielo |
| Frost Duelist | Frozen Prison | Ice Arrow (efecto hielo) | 51 | Control / congelar |
| Frost Duelist | Glacier Break | Gigantic Storm | 237 | Área hielo |
| Wolf Emperor | Wolf Charge | Force | 60 | Embestida / mascota |
| Wolf Emperor | War Howl | Increase Critical Damage | 64 | Buff party |
| Wolf Emperor | Pack Hunt | Plasma Storm | 76 | Área con lobos espectrales |
| Fist Tyrant | Bone Crush | Killing Blow | 260 | DirectHit puño |
| Fist Tyrant | Rage Roar | Dragon Roar | 264 | Área / rugido |
| Fist Tyrant | Tyrant Slam | Earth Shake | 62 | Área suelo |
| Void Witch | Raven Curse | Drain Life | 214 | Curse / drenaje |
| Void Witch | Blood Hex | Weakness | 221 | Curse / debuff |
| Void Witch | Void Rift | Explosion / Requiem | 223 / 224 | Área vacío |

Notas honestas del mapeo:

- Son 3 poderes **emblemáticos** por clase del mockup. El alcance aprobado es
  **10 por clase**: el mapeo completo de los 70 está en
  `ARQUITECTURA-LORE-Y-PODERES.md`; el árbol maestro va aparte.
- Frozen Prison y Pack Hunt son los que más se alejan de su base: el primero
  exige efecto de control visible (jaula de hielo = malla glTF + partículas) y
  el segundo lobos espectrales (modelo + estela). Si el comportamiento de
  plantilla no da, se ajusta el diseño al comportamiento real, no al revés.
- Los buffs de Elf Queen y Wolf Emperor deben probarse en party, no solo solo.

## 6. Orden de producción

1. **Decisiones aprobadas** (oscuro épico, 10/clase, ultimate final, reset con
   evolución conservada). Producción aún no ordenada.
2. **Piloto Shadow Knight** cuando se ordene: sus **10 poderes** completos —
   servidor, clip Blender, efecto, icono, sonido, lore de quest — validados en
   cliente con video; ultimate solo en Blade Sovereign. Recién con su sí se replica.
3. Réplica por clase en el orden del mockup: Archmage, Elf Queen,
   Frost Duelist, Wolf Emperor, Fist Tyrant, Void Witch.
4. Pasada de familia al resto de skills de plantilla: renombrado propio en
   inglés, color de clase, icono y sonido, sin cambiar lógica.
5. Árbol maestro: nombres/iconos propios sobre `MasterSkillTree.json` /
   `MasterSkills.json`, sin tocar la estructura de puntos.
6. Balance: daño/alcance/consumo contra rates generosos, PvP libre con
   castigo y eventos; prueba en los 8 mapas y en evento.

## 7. Validación (antes de mostrar cualquier poder)

- Video en cliente real: casteo completo con movimiento real, impacto y daño
  en pantalla; nada de imagen fija con zoom.
- Captura de barra y ventana de skills con el icono nuevo legible.
- Comparación contra el mockup: color, forma del efecto y silueta del casteo.
- Checklist anti-errores: sin nombres MU visibles, sin efecto heredado sin
  recolorear, sin clip genérico reutilizado si el poder pide gesto propio,
  sin glow que queme el efecto a blanco/naranja, efecto legible de lejos.
- Un solo cliente a la vez en la VM (memoria); servidor y cliente locales,
  nada expuesto a internet.

## 8. Riesgos y límites honestos

- **Efectos heredados**: el motor de partículas es del cliente de plantilla;
  recolorear y retexturar alcanza para identidad propia en la mayoría, pero
  formas muy específicas (jaula, portal, lobos) exigen malla glTF propia +
  código C++ de enganche. Se decide poder por poder en el piloto.
- **Licencia**: MuMain no tiene licencia y su `Data/` es de Webzen; todo esto
  es prototipo privado local. A GitHub va solo lo propio (scripts, datos
  propios, iconos, texturas propias, instrucciones), nunca el cliente ni la
  Data heredada. Publicar exigiría cliente limpio.
- **Animaciones**: crear clips por familia es trabajo de Blender clase por
  clase; el set completo tipo MU (160–180 por personaje) es una pasada larga,
  priorizada: casteos emblemáticos primero, resto por familia.
- **Balance PvP**: poderes de área fuertes + PvP libre pueden romper el
  castigo por matar inocentes si el daño salpica; se prueba en el piloto.
- **Rendimiento**: partículas en masa en eventos; se mide en cliente antes de
  subir densidad de efectos.
