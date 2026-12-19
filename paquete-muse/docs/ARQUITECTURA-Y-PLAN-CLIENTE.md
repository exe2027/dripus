# Arquitectura y planificación — Modificación completa del cliente MuMain

Juego medieval dark fantasy (línea WoW / LoL / MU Online / Ragnarok) sobre
servidor **OpenMU Season 6** como plantilla de todo el contenido, con cliente
**MuMain** (Mutizens/MuMain) modificado: interfaz nueva, personajes y
monstruos propios en Blender→glTF, 7 clases con 3 evoluciones con alas y
solo 8 mapas de 256×256.

Fecha: 17-dic-2026. Estado: planificación, sin cambios de código todavía.

Referencias visuales oficiales del proyecto:

- `referencias/personajes-evolucion-alas.jpg` — grilla 7 clases × 3
  evoluciones (base sin alas → alas medianas → alas épicas enormes,
  armadura ornamentada, arma brillante).
- `referencias/ciudad-plaza-ui.jpg` — plaza medieval nocturna de piedra,
  faroles cálidos, fragua, puesto de pociones, fuente, y la interfaz:
  orbe rojo de vida y azul de maná con marco dorado ornamentado abajo,
  barra de skills/pociones entre los orbes, minimapa circular arriba a la
  derecha, chat abajo a la izquierda, inventario y ventanas de
  pergamino/piedra oscura con dorados.

---

## 1. Lo que se verificó del cliente real (no inventado)

El clon local en `~/workspace/openmu-test/MuMain` aún se está descargando
(~305 MB de ~1 GB, sin checkout todavía). Todo lo siguiente se leyó de la
API de GitHub del repo `Mutizens/MuMain` el 17-dic-2026. Lo que no se pudo
ver se marca **«por confirmar al completar el clon»**.

### 1.1 Base técnica

- Fork de las fuentes del cliente Season 5.2, modernizado para Season 6
  Episode 3 y jugable con OpenMU (`README.md`).
- C++20, CMake 3.25+, render **SDL GPU** (Vulkan en Linux, D3D12 en
  Windows, Metal en macOS), shaders HLSL en `src/shaders/` (41 archivos,
  incluidos `skinned_*.hlsl`, `world_lit.*`, post-proceso bloom/FXAA/FSR).
- Red: librería C# .NET 10 Native AOT en `ClientLibrary/`
  (`MUnique.Client.Library.dll/.so`, basada en MUnique.OpenMU.Network).
  El cliente se conecta por defecto a `localhost:44406` (`config.ini`,
  `[CONNECTION SETTINGS]`), versión `2.04d`, serial `k1Pk2jcET48mxL3b`.
- Builds: presets CMake (`CMakePresets.json`); preset de jugador sin
  editor, preset `-mueditor` con editor in-game y socket de control,
  preset `-in-game-tests` con tester automático. Guía en
  `docs/build/README.md` (Linux nativo x64 = cliente completo jugable).
- Los releases **excluyen `Data/` y `fonts/`**: van en una descarga de
  datos aparte (`data-<id>`). La carpeta `Data/` completa es del usuario.

### 1.2 Estructura real de carpetas

```
MuMain/
├── CMakeLists.txt, CMakePresets.json, vcpkg.json
├── ClientLibrary/          # red C# .NET 10 AOT (ConnectionManager*.cs)
├── ConstantsReplacer/      # herramienta (por confirmar detalle)
├── cmake/  scripts/  tools/  tests/  docs/
├── src/
│   ├── CMakeLists.txt
│   ├── Localization/       # .resx por idioma: Game.es.resx, Dialog.es.resx…
│   ├── MuEditor/           # editor in-game (Config/, Core/, UI/)
│   ├── ThirdParty/  dependencies/  shaders/
│   ├── bin/                # Data/, fonts/, config.ini.template
│   └── source/
│       ├── App/ Audio/ Camera/ Character/ Core/ Data/ Dotnet/
│       ├── Engine/ ExternalObject/ GameLogic/ GameShop/ Guild/
│       ├── Input/ MUHelper/ Network/ Render/ Scenes/ UI/ World/
└── docs/                   # 42 documentos, ver §1.6
```

Módulos confirmados por listado:

- `src/source/UI/` — Character, Chat, Combat, Core, Dialogs, Events, HUD,
  Inventory, MuHelper, NPCs, Options, Party, Placement, Quests, RmlBridge,
  Scaling, Social, Theme, Tooltip, Widgets, Windows.
- `src/source/UI/HUD/` — `MainFrameWindow`, `MiniMap` (+`MiniMapLayout`),
  `ChatLogWindow`, `ChatInputBox`, `HotKey`, `ItemHotKey`, `SkillList`,
  `BuffStrip`, `MasterLevel`, `MoveCommandWindow` (warp), `HudStatus`.
- `src/source/Render/` — Drawing, Effects, Items, Lighting, Look, Models,
  Monsters, PostProcessing, Renderer, RmlUi, Sprites, Terrain, Text,
  Textures. En `Render/Models/`: `ZzzBMD` (cargador BMD), `SMD`/`SMD2BMD`,
  `BoneManager`, `ModelDraw`, `ModelLod`, y **`Gltf/`** (ver §1.4).
- `src/source/Character/` — `CharacterManager`, `CharSelMainWin`,
  `CharMakeWin`, `CSParts` (piezas del cuerpo), `ClassStep.h`
  (etapas de clase), `CharInfoBalloon`.
- `src/source/Scenes/` — `LoginScene`, `CharacterScene`, `MainScene`,
  `LoadingScene`, `WebzenScene` (logo inicial), `TitleSceneUI`.
- `src/source/World/` — `GameMaps/`, `MapInfra/`.
- `src/source/Data/` — `DataHandler/`, `GameConfig/`, `GameData/`,
  `Translation/`.
- `src/source/Audio/` — `DSPlaySound`, `SoundMixer`, `SoundLoads`,
  `SoundPlaces` (música por lugar), `SoundIds`.
- `src/bin/Data/` — 123 entradas: `Interface/` (642 archivos OZT/OZJ),
  `Player/`, `Monster/`, `Monsters/`, `NPC/`, `Item/`, `Items/`,
  `Skill/`, `Skills/`, `Effect/`, `Effects/`, `Maps/` (`Maps.json`,
  `Warps.json`, `ObjectSounds.json`), `Models/` (`ModelFiles.json`),
  `World1…World82/` y `Object1…Object82/` (terreno y objetos por mapa),
  `Local/`, `Logo/`, `Audio/`.

### 1.3 Interfaz: RmlUi con temas sin recompilar

De `docs/rmlui-ui-system/` (README, theming-and-modding, component-catalog):

- La migración de UI está completa: **RML/RCSS** (HTML/CSS de RmlUi) define
  presentación y layout; C++ define comportamiento y datos. Cubre login,
  selección de personaje, HUD, inventario, diálogos, opciones, ventanas
  sociales, eventos, NPC y etiquetas del mundo.
- Temas incluidos: `legacy`, `modern` y `classic` (interfaz 0.97).
  **Un tema nuevo es una carpeta** en `Data/Interface/RmlUi/themes/<nombre>/`,
  puede heredar de otro tema y funciona **sin recompilar**. Se elige con
  `[UI] RmlTheme=<nombre>` en `config.ini` y se puede cambiar en caliente.
- Contrato: el tema debe proveer los ids y callbacks que el C++ busca;
  `tools/check_rml_rcss_drift.py` lo verifica (corre también en el build).
- Queda nativo a propósito: contenido 3D en vivo (grillas de ítems,
  paperdoll, previews de personaje/ítem vía RenderTarget), cursor y
  overlays de desarrollo.
- Límites conocidos: el minimapa se maqueta en píxeles físicos
  (`UI/HUD/MiniMapLayout.cpp`), la barra de carga del título sigue con
  sprites nativos, posiciones de ventanas arrastradas solo de sesión.

**Consecuencia para nosotros:** la interfaz nueva del mockup es, en su
mayor parte, **un tema RmlUi nuevo** (carpeta + RML/RCSS + arte), no una
reescritura de C++. Solo los orbes de vida/maná con marco ornamentado y el
minimapa circular pueden exigir tocar C++ si el tema no alcanza.

### 1.4 Modelos glTF: ya existe soporte para monstruos

De `docs/glb-models.md` (verificado, es la mejor noticia del proyecto):

- Un monstruo puede dibujarse desde un **`.glb` (glTF 2.0 binario)** en vez
  de su BMD. El BMD se queda: define acciones (cantidad de frames,
  velocidad, loop) y es el fallback si el archivo se rechaza.
- Se activa por tabla `src/bin/Data/Models/ModelFiles.json` (hoy vacía):
  cada entrada mapea un modelo (`MODEL_MONSTER01 + N`) a un archivo
  relativo a `Data/`, con clips por acción y LODs opcionales.
- Código: `src/source/Data/GameData/ModelData/` (tabla),
  `src/source/Data/DataHandler/ModelData/` (carga),
  `src/source/Render/Models/Gltf/` (cargador y modelo skinned).
- Requisitos del `.glb`: autocontenido, **una sola skin**, máximo 200
  huesos, **los huesos deben llamarse igual que los del BMD** y colgar del
  mismo padre (huesos extra permitidos después), sin escala en huesos,
  clips LINEAR llamados `actionNN` o nombrados en la tabla, mallas
  indexadas con POSITION/NORMAL/TEXCOORD_0/JOINTS_0/WEIGHTS_0, texturas
  PNG embebidas, LOD 1/2 opcionales con `extras.lod`.
- Overlay de desarrollo: `MU_DATA_OVERLAY=<dir>` busca primero en ese
  `Data/` sin tocar los archivos del juego. Ideal para probar assets.
- Hay test de la tabla: `tests/check_model_files.py`.

**Consecuencia:** para monstruos y NPC no hay que escribir cargador; hay
que **cumplir el contrato** (nombres de huesos del BMD, clips por acción).
Para personajes jugables el soporte glb **no está confirmado** — los
cuerpos son piezas BMD (`docs/player-base-models.md`: `HelmClass`,
`ArmorClass`, `PantClass`, `GloveClass`, `BootClass` por clase y etapa,
ej. Dark Knight `02`, Blade Knight `202`, Blade Master `302`; en
`Data/Player/` y `Data/Player/Updated/`). Extender glTF a personajes es
trabajo de código propio (Fase 2/3) o, como plan B, generar BMD desde
Blender. **Por confirmar al completar el clon** si `Render/Models/Gltf/`
ya se usa también fuera de monstruos.

### 1.5 Mapas, editor y datos

- `docs/map-data.md`: `Data/Maps/Maps.json` define cada mapa por número
  de servidor (0–255): nombre por idioma, carpeta `Data/World<n>` +
  `Data/Object<n>`, cantidad de tipos de objeto, texturas de tiles.
  `Data/Maps/Warps.json` define la lista de warp (ventana M).
  Escenas de login/personaje: mapas 54, 55, 73, 74, 77, 78.
- Editor in-game (`docs/dev-editor.md`, `src/MuEditor/`): F12 o
  `--editor`, solo en builds con `_EDITOR`. Incluye **Map Editor**
  (terreno y objetos), Monster, Item, Skill, Effect Browser, Sound
  Editor/Mixer, Warp List, Server List, Data Checks y consola. En Linux
  corre con X11/XWayland.
- Herramientas útiles ya presentes: `tools/rml_preview.py` (preview de UI
  sin abrir el juego), `tools/check_rml_rcss_drift.py`,
  `tools/convert_master_skill_tree.py`, `tools/MapFileLists/`,
  socket de control + tester in-game (`docs/in-game-tests.md`) para
  automatizar capturas y pruebas.

### 1.6 Documentación del repo que manda

`docs/`: `glb-models.md`, `player-base-models.md`, `map-data.md`,
`monster-data.md`, `item-data.md`, `skill-data.md`, `effect-data.md`,
`warp-list.md`, `options-window.md`, `translation-system.md`,
`texture-packs.md`, `enhanced-look.md`, `light-mood.md`, `dev-editor.md`,
`rmlui-ui-system/` (9 documentos), `build/` (guías por plataforma),
`characters/`, `adr/`. Antes de tocar cada módulo se lee su documento.

### 1.7 Servidor OpenMU (plantilla)

Clon local completo en `~/workspace/openmu-test/OpenMU`: `src/GameServer`,
`ConnectServer`, `LoginServer`, `ChatServer`, `GuildServer`,
`FriendServer`, `GameLogic`, `Persistence` (inicialización de clases,
mapas, ítems, skills), `Network`, `PlugIns`, `ClientLauncher`.
Despliegue all-in-one en `deploy/all-in-one/` (docker-compose con
PostgreSQL + nginx). Las 7 clases Season 6 y su mapeo a nuestras clases:

| Nuestra clase | Clase OpenMU | Evoluciones (quests) |
|---|---|---|
| Caballero oscuro | DarkKnight | Blade Knight → Blade Master |
| Mago oscuro | DarkWizard | Soul Master → Grand Master |
| Elfa | FairyElf | Muse Elf → High Elf |
| Caballero | MagicGladiator | Duel Master (2 etapas en plantilla) |
| Vikingo | DarkLord | Lord Emperor (lobo = mascota) |
| Orco | RageFighter | Fist Master |
| Bruja | Summoner | Bloody Summoner → Dimension Master |

Nota: MagicGladiator y DarkLord tienen 2 etapas en la plantilla; nuestra
3ª evolución visual (alas épicas) se resuelve como set/alas de nivel alto
sin inventar clase nueva en el servidor, o se agrega etapa en datos del
servidor. Decisión en §8.

---

## 2. Visión y principios

**Visión:** un MMORPG medieval dark fantasy jugable de punta a punta —
crear personaje de una de las 7 clases, levear en 8 mapas grandes por
bioma, evolucionar dos veces ganando alas, pelear monstruos propios,
comerciar en la ciudad de la plaza — usando OpenMU como cerebro y MuMain
como cuerpo, con **todos los visuales rehechos**: interfaz, personajes,
monstruos, NPC, mapas, ítems, efectos y sonido.

Principios que ordenan todo el trabajo:

1. **OpenMU es la plantilla de todo el contenido.** Clases, skills,
   ítems, monstruos, NPC, eventos, quests y balance salen de sus datos.
   No se inventa un sistema nuevo si la plantilla ya lo trae; se renombra,
   se re-visualiza y se re-balancea.
2. **Visuales 100% propios encima.** Cada cosa que se ve (UI, modelos,
   terreno, iconos, efectos, logo) se reemplaza por arte nuestro. Lo que
   no se haya reemplazado todavía se declara como pendiente, no se
   disfraza de propio.
3. **glTF junto a BMD, nunca contra el protocolo.** Los `.glb` de Blender
   conviven con los BMD originales usando los mecanismos que el cliente
   ya trae (`ModelFiles.json`, overlay `MU_DATA_OVERLAY`). El protocolo
   con OpenMU no se toca salvo extensiones ya existentes del cliente.
4. **Tema UI nuevo, no fork de UI.** La interfaz es una carpeta de tema
   RmlUi heredando de `modern`; el C++ solo se toca donde el tema no
   alcanza (orbes, minimapa) y con cambios mínimos y aislados.
5. **Datos antes que código.** Mapas (`Maps.json`, `Warps.json`),
   monstruos (`ModelFiles.json`), textos (`.resx` es), nombres: todo lo
   que se pueda cambiar por datos se cambia por datos.
6. **Verificar en vivo, no «compila».** Cada fase cierra con captura o
   video del cliente real conectado al servidor real, revisado contra el
   mockup. Un build verde sin imagen no cierra ninguna fase.
7. **Prototipo privado honesto.** MuMain no tiene licencia limpia y la
   carpeta `Data/` original es de Webzen: esto es un prototipo privado.
   La arquitectura deja la puerta abierta a un cliente limpio futuro
   (los assets glTF, el tema UI y los datos de mapas son reutilizables).

---

## 3. Diagrama de arquitectura

```mermaid
flowchart TB
    subgraph Cliente["CLIENTE MuMain modificado (C++20 / SDL GPU)"]
        Scenes["Scenes<br/>Login / Personaje / Carga / Mundo"]
        UI["UI RmlUi<br/>tema nuevo dark-fantasy<br/>HUD orbes · inventario · minimapa · chat"]
        Render["Render SDL GPU<br/>terreno · modelos BMD+glTF · efectos · post"]
        Gltf["Render/Models/Gltf<br/>cargador .glb skinned"]
        World["World / GameMaps<br/>8 mapas 256x256 · objetos · portales"]
        Audio["Audio<br/>música por mapa · SFX"]
        Editor["MuEditor (solo dev)<br/>Map Editor · Monster · Item · Effect"]
        Net["ClientLibrary .NET 10 AOT<br/>protocolo OpenMU"]
        Scenes --> UI
        Scenes --> Render
        Render --> Gltf
        Render --> World
        Scenes --> Audio
        Net --> Scenes
        Editor -.-> World
        Editor -.-> Render
    end

    subgraph Datos["Datos del cliente (Data/)"]
        Tema["Interface/RmlUi/themes/&lt;nuestro&gt;/<br/>RML + RCSS + arte UI"]
        Modelos["Models/ModelFiles.json<br/>Monster/*.glb · Player/*.glb"]
        Mapas["Maps/Maps.json · Warps.json<br/>World1..8/ · Object1..8/"]
        Textos["Local/ + Localization/*.es.resx"]
    end

    subgraph Servidor["SERVIDOR OpenMU Season 6 (plantilla)"]
        Connect["ConnectServer :44406"]
        Game["GameServer<br/>clases · skills · ítems · spawns"]
        Persist["Persistence<br/>PostgreSQL · inicialización"]
        Connect --> Game --> Persist
    end

    subgraph Pipeline["Pipelines de producción"]
        Blender["Blender procedural (bpy)<br/>personajes x21 · monstruos · NPC"]
        MapGen["Generador de mapas<br/>heightmap + caminabilidad 256x256"]
        ArteUI["Arte UI<br/>marcos dorados · orbes · iconos"]
    end

    Blender -->|".glb con huesos del BMD"| Modelos
    MapGen -->|"terreno + spawns.json"| Mapas
    ArteUI --> Tema
    Tema --> UI
    Modelos --> Gltf
    Mapas --> World
    Textos --> UI
    Net <-->|"TCP protocolo MU"| Connect
```

Flujo de una sesión: LoginScene → selección de personaje (con su
evolución y alas visibles) → MainScene en el mapa que diga el servidor →
HUD RmlUi con orbes → el servidor manda spawns, el cliente dibuja cada
monstruo desde su `.glb` si `ModelFiles.json` lo nombra, o desde BMD si
no → warp entre los 8 mapas por `Warps.json` + portales del servidor.

---

## 4. Qué se modifica, módulo por módulo

### 4.1 Interfaz completa (tema RmlUi nuevo)

Base: `docs/rmlui-ui-system/` + `src/source/UI/` + arte en
`src/bin/Data/Interface/`. Se crea el tema heredando de `modern` en
`Data/Interface/RmlUi/themes/<nombre>/` con tokens propios: piedra
oscura, dorado envejecido, pergamino, rojo sangre, azul maná, tipografía
medieval legible. Cada ventana se re-viste; el comportamiento C++ no se
toca salvo lo indicado.

| Pieza | Dónde vive hoy | Cambio |
|---|---|---|
| Login | `Scenes/LoginScene*`, `login.rml` | Fondo ciudad nocturna, logo propio, marco dorado, selector de servidor del tema |
| Selección/creación de personaje | `Character/CharSelMainWin`, `CharMakeWin`, `char_sel_main.rml` | Las 7 clases con preview 3D, mostrar las 3 evoluciones por clase (base → alas → alas épicas) como vitrina |
| Pantalla de carga | `Scenes/LoadingScene`, barra nativa 800×600 | Arte por mapa destino + barra con marco; ojo con el límite nativo documentado |
| HUD principal | `UI/HUD/MainFrameWindow`, `HudStatus` | **Orbe rojo vida + orbe azul maná** con marco ornamentado dorado como el mockup, barra de skills/pociones entre orbes, barra de experiencia fina |
| Barra de skills y pociones | `UI/HUD/HotKey`, `ItemHotKey`, `SkillList` | Slots con marco dorado, cooldown visible, iconos propios |
| Minimapa | `UI/HUD/MiniMap*` (píxeles físicos) | **Circular** con marco dorado arriba a la derecha; probable toque C++ en `MiniMapLayout.cpp` |
| Chat | `UI/HUD/ChatLogWindow`, `ChatInputBox`, `UI/Chat/` | Panel translúcido oscuro abajo a la izquierda, colores por canal, fuente legible |
| Inventario y equipo | `UI/Inventory/`, paperdoll nativo | Grilla piedra/dorado, paperdoll con fondo de clase, tooltip pergamino |
| Skills y master tree | `UI/Character/`, `MasterLevel`, `docs/skill-data.md` | Árbol con iconos propios por clase, fondo oscuro |
| Party / guild / social | `UI/Party/`, `UI/Social/`, `Guild/` | Marcos del tema, barras de vida de party con orbe chico |
| Tienda NPC / comercio | `UI/NPCs/`, `UI/Windows/` (trade, personal shop) | Ventana pergamino, precios con moneda dorada |
| Quests | `UI/Quests/` | Ventana pergamino con sello, tracker lateral de quest activa |
| Mapa del mundo / warp | `UI/HUD/MoveCommandWindow`, `Data/Maps/Warps.json` | Mapa ilustrado de los 8 biomas, warp con nivel requerido y costo |
| Eventos | `UI/Events/` (Blood Castle, Devil Square, Chaos Castle…) | Re-vestir con el tema; nombres propios en español |
| Opciones | `UI/Options/`, `docs/options-window.md` | Tema por defecto = el nuestro, idioma español por defecto |
| Etiquetas del mundo | capa world-label de RmlUi | Nombres con placa oscura/dorada, barra de vida de monstruo, daño flotante |
| Cursor | `Data/Interface/Cursor*.ozt` (nativo) | Cursor espada/guantelete propio en todos sus estados |
| Logo y branding | `Scenes/WebzenScene`, `Data/Logo/`, `MU_TITLE.OZT` | Logo y nombre propios; fuera marcas de Webzen/MU |

Verificación de UI: `tools/rml_preview.py` para iterar sin abrir el
juego, `tools/check_rml_rcss_drift.py` para el contrato tema↔C++, y
captura en vivo a 1920×1080 y a una resolución chica por ventana.

### 4.2 Modelos glTF (personajes, monstruos, NPC, mascotas)

Base: `docs/glb-models.md`, `Render/Models/Gltf/`,
`Data/Models/ModelFiles.json`, assets en
`~/workspace/openmu-test/assets-medieval/` (en producción: 7 clases × 3
evoluciones, monstruos, NPC).

- **Monstruos y NPC:** usar el soporte existente. Cada `.glb` debe
  cumplir el contrato: huesos con el nombre y padre del BMD que reemplaza,
  clips `actionNN` o nombrados en la tabla (`idle/walk/attack/die`
  mapeados a los índices de acción MU), una skin, ≤200 huesos, texturas
  PNG embebidas, LOD opcional. El pipeline Blender debe exportar con esa
  nomenclatura desde el principio para no rehacer.
- **Personajes jugables:** hoy son piezas BMD por clase/etapa
  (`Data/Player/`, `CSParts`, `ClassStep.h`). Plan A: extender el
  cargador glTF a piezas de jugador (código en `Render/Models/Gltf/` +
  `Character/CSParts`), manteniendo el BMD como fallback. Plan B si el
  Plan A se atasca: exportar BMD desde Blender con las piezas y nombres
  de la plantilla. Se decide con una prueba acotada en Fase 2.
- **Alas:** parte del modelo de evolución 1 y 2, con huesos propios y
  aleteo en idle/walk. En plantilla MU las alas son ítem equipable; se
  mapea evolución visual ↔ alas equipadas para no romper el servidor.
- **Mascotas:** lobo del vikingo y cuervo de la bruja como modelos
  separados atados a la mascota que la plantilla ya trae (Dark Horse /
  Raven del Dark Lord; Summoner y sus invocaciones).
- **Armas y sets:** modelos de ítem por clase/etapa con brillo de color
  de clase en evolución 2 (rojo caballero oscuro, violeta mago/bruja,
  celeste caballero, verde elfa).
- **Iconos de ítem:** arte 2D propio en el estilo del mockup para
  inventario/tienda; los iconos 3D en vivo siguen siendo RenderTarget.

### 4.3 Los 8 mapas

Base: `docs/map-data.md`, `Data/Maps/Maps.json` + `Warps.json`,
`Data/World<n>/` + `Data/Object<n>/`, editor Map Editor de MuEditor,
base generada en `~/workspace/openmu-test/mapas-8/` (heightmaps y
caminabilidad 256×256, minimapas, `spawns.json`, `DISENO-MAPAS.md`).

| # | Mapa | Bioma | Plantilla OpenMU | Niveles |
|---|---|---|---|---|
| 1 | Valle de las Quests / Capital | Pradera + ciudad plaza | Lorencia/Noria | 1–40 |
| 2 | Cumbres Heladas | Nieve | Devias | 40–120 |
| 3 | Ciudad Sumergida | Océano | Atlans | 80–160 |
| 4 | Selva Oscura | Selva | Aida | 120–200 |
| 5 | Desierto de Ceniza | Desierto | Tarkan | 150–250 |
| 6 | Islas del Cielo | Cielo (exige alas) | Icarus | 180–280 |
| 7 | Volcán Infernal | Fuego | Kanturu/Balgass | 200–320 |
| 8 | Mazmorra del Inframundo | Oscuro, boss final | Dungeon/Lost Tower | 250–400 |

Por mapa: terreno 256×256 completo aprovechado por zonas (entrada
segura, spots de leveo por cuadrante, zona de boss, NPC y portales),
objetos del mundo propios o re-texturizados (casas de piedra, fragua,
puestos, fuente, faroles en la capital según mockup), tiles y hierba por
bioma, luz/niebla por mapa (`docs/light-mood.md`,
`enhanced-look-map-environments.md`), música y sonidos de objetos
(`ObjectSounds.json`), minimapa capturado con el editor, spawns y
portales definidos en el servidor (OpenMU `Persistence` + `GameLogic`)
en espejo con `spawns.json`. Los mapas de evento de la plantilla (Blood
Castle, Devil Square, Chaos Castle) se conservan como instancias aparte;
no cuentan en los 8 de mundo abierto. **Por confirmar al completar el
clon:** formato exacto de archivos de terreno/objetos en `World<n>` y
cómo el Map Editor los guarda, para convertir la base generada sin
pérdida.

### 4.4 Ítems, efectos, sonido, textos, branding

- **Ítems:** datos de plantilla (`docs/item-data.md`, sets por clase y
  etapa, alas, joyas, pociones) con nombres en español, iconos y modelos
  propios por familia; colores de rareza en tooltip según tema.
- **Efectos/partículas:** `Render/Effects/`, `Data/Effect(s)/`,
  `docs/effect-data.md`, Effect Browser del editor. Skills con color de
  clase, brillo de arma +13, auras de evolución, ambiente por bioma
  (nieve, brasas, luciérnagas de selva, burbujas en océano).
- **Sonido/música:** `src/source/Audio/`, `Data/Audio/`, Sound
  Editor/Mixer del editor. Tema musical propio, música por mapa
  (`SoundPlaces`), SFX de UI, golpes por clase y rugidos de boss.
  Nada de audio original de Webzen en el paquete final.
- **Textos/idioma:** español por defecto. UI en
  `src/Localization/Game.es.resx` / `Dialog.es.resx` (ya existen),
  nombres de ítems/monstruos/NPC por el sistema de traducción
  (`docs/translation-system.md`), nombres de mapa en `Maps.json` con
  clave `es`. Revisar que no queden textos de MU/Webzen visibles.
- **Branding:** nombre, logo, icono (`src/bin/MuMainIcon.png`), pantalla
  de título y de carga, créditos. Nombre del juego: decisión pendiente
  (§8).

---

## 5. Plan por fases

Regla de cierre de cada fase: **prueba en vivo con captura o video** del
cliente conectado al servidor, comparada contra el mockup o el criterio
escrito. «Compila» nunca cierra una fase.

### Fase 0 — Servidor andando + cliente compilado sin cambios

- **Objetivo:** la plantilla funcionando tal cual, como línea base.
- **Tareas:** completar el clon de MuMain; instalar .NET 10 SDK y
  dependencias según `docs/build/linux/console.md`; compilar preset
  jugador y preset `-mueditor`; levantar OpenMU por vía directa (esta VM
  no permite contenedores Docker: imagen oficial extraída en
  `rootfs-openmu` + PostgreSQL local, o build desde fuente); conseguir la
  carpeta `Data/` compatible (la aporta el usuario desde su cliente);
  conectar cliente→servidor en `localhost:44406`; crear cuenta y
  personaje de prueba.
- **Listo cuando:** video corto entrando al mundo con un personaje de la
  plantilla, moviéndose y pegándole a un monstruo, con el editor F12
  abriendo. Se guarda esa captura como «antes».
- **Riesgos:** descarga de dependencias del build (FetchContent) tras el
  proxy; GPU/Vulkan en la VM para SDL GPU (puede exigir correr el cliente
  en el PC del usuario y verificar por captura suya); `Data/` incompleta.

### Fase 1 — Interfaz nueva (tema RmlUi)

- **Objetivo:** el juego se ve como el mockup de la plaza.
- **Tareas:** crear tema heredando de `modern` con tokens piedra/dorado/
  pergamino; arte de marcos, orbes, botones y slots; re-vestir en orden:
  HUD (orbes + barra), login, selección de personaje, inventario/equipo,
  chat, minimapa circular (toque C++ si hace falta), skills/master tree,
  party/guild, tienda NPC, quests, warp con mapa ilustrado de 8 biomas,
  opciones con español y tema por defecto, cursor y logo propios.
  Iterar con `tools/rml_preview.py`; contrato con
  `tools/check_rml_rcss_drift.py`.
- **Listo cuando:** captura en vivo en la ciudad con HUD de orbes,
  minimapa circular, chat e inventario abierto, lado a lado con
  `referencias/ciudad-plaza-ui.jpg`, a dos resoluciones.
- **Riesgos:** orbes/minimapa pueden exigir C++ (`MiniMapLayout.cpp`);
  ventanas con layout en píxeles de referencia que se deforman al
  escalar; arte UI insuficiente se nota al tiro (marcos estirados).

### Fase 2 — Cargador glTF probado + 1 personaje completo

- **Objetivo:** demostrar el pipeline Blender→juego con una sola pieza.
- **Tareas:** tomar el golem de piedra ya producido, ajustarlo al
  contrato glb (huesos del BMD que reemplaza, clips por acción),
  registrarlo en `ModelFiles.json` vía overlay `MU_DATA_OVERLAY`, verlo
  en el mundo peleando; repetir con el caballero oscuro base y decidir
  Plan A (extender glTF a jugador) vs Plan B (exportar BMD) con esa
  prueba; documentar la receta de exportación para producción en masa.
- **Listo cuando:** video del golem caminando, atacando y muriendo en el
  mapa, y del caballero oscuro como personaje jugable moviéndose y
  atacando, sin crash y con fallback BMD comprobado al quitar el `.glb`.
- **Riesgos:** nombres de huesos del BMD desconocidos hasta inspeccionar
  el archivo real; acciones MU con frames fijos (25 FPS de timing) que
  pueden hacer ver la animación a saltos; skinning de alas.

### Fase 3 — Las 7 clases × 3 evoluciones

- **Objetivo:** roster completo jugable con alas.
- **Tareas:** producir/ajustar los 21 modelos al contrato de la Fase 2;
  mapear evolución↔quest de clase y alas equipadas en servidor y cliente;
  selección de personaje mostrando las 3 etapas; armas y sets por etapa
  con brillo de clase; mascotas lobo (vikingo) y cuervo (bruja);
  iconos de clase para party/UI.
- **Listo cuando:** grilla en vivo 7×3 dentro del juego (o en selección
  de personaje) comparable con `referencias/personajes-evolucion-alas.jpg`,
  y una evolución completa jugada: quest → alas nuevas visibles.
- **Riesgos:** fidelidad vs concept art (nuestro low-poly estilizado no
  es el render del mockup; se juzga silueta, color y alas); MagicGladiator
  y DarkLord con 2 etapas en plantilla; rendimiento con 21 modelos de
  alas grandes en pantalla.

### Fase 4 — Monstruos y NPC en masa

- **Objetivo:** el mundo poblado con criaturas propias.
- **Tareas:** registrar en `ModelFiles.json` el pack de monstruos/NPC ya
  en producción, mapeado a definiciones OpenMU (SkeletonWarrior,
  SkeletonArcher, Lich, Yeti, HellSpider, Gorgon, Giant/Golem,
  BudgeDragon…); NPC de ciudad (herrero, mercader, guardia, sacerdote)
  con sus tiendas y diálogos en español; bosses por mapa con modelo
  grande y barra de vida; LODs para spots densos.
- **Listo cuando:** recorrido en video por la capital y un spot de leveo
  con al menos 6 criaturas propias distintas peleando, sin modelos de la
  plantilla a la vista.
- **Riesgos:** contrato de huesos por cada BMD reemplazado (trabajo
  repetitivo, se automatiza en el exportador); acciones especiales de
  boss sin clip equivalente.

### Fase 5 — Los 8 mapas 256×256

- **Objetivo:** mundo propio de 8 biomas, sin mapas de la plantilla a la
  vista.
- **Tareas:** convertir la base de `mapas-8/` (heightmap, caminabilidad,
  spawns) al formato de terreno del cliente; definir los 8 en
  `Maps.json`/`Warps.json` y en el servidor (spawns, portales, niveles);
  objetos y decoración por bioma con el Map Editor; ciudad capital con
  plaza, fragua, puestos y fuente según mockup; luz/niebla/música por
  mapa; minimapas capturados; mapa del cielo exige alas para entrar;
  retirar del warp todo mapa que no sea de los 8 (eventos quedan como
  instancias).
- **Listo cuando:** tour en video entrando a los 8 mapas por portal,
  cada uno reconocible por bioma en 3 segundos, con monstruos de su nivel
  y minimapa correcto; coordenadas de spawn verificadas en tiles
  caminables.
- **Riesgos:** formato de terreno/objetos por confirmar al completar el
  clon; objetos del mundo (casas, árboles) son otro pack de modelos que
  hay que producir; balance de niveles 1–400 repartido en 8 mapas.

### Fase 6 — Ítems, efectos y audio

- **Objetivo:** que todo lo que se ve y se oye sea nuestro.
- **Tareas:** iconos y modelos de ítems por familia/clase/etapa; efectos
  de skills con color de clase y ambiente por bioma; música propia por
  mapa y SFX de UI/combate; textos completos en español sin restos de
  MU/Webzen; logo, título, carga y créditos finales.
- **Listo cuando:** inventario lleno de ítems propios, una skill por
  clase en video con su efecto, y barrido de pantallas sin texto ni arte
  de la plantilla visible.
- **Riesgos:** volumen de iconos (cientos); efectos atados a ids de la
  plantilla; derechos si se cuela audio/arte original.

### Fase 7 — Pulido, balance y prueba jugable

- **Objetivo:** una partida completa de principio a fin.
- **Tareas:** balance de experiencia/drops para 8 mapas; quests de
  evolución probadas en las 7 clases; eventos (Blood Castle, Devil
  Square, Chaos Castle) re-vestidos; rendimiento (FPS con spot lleno,
  LODs, sombras); empaquetado: cliente + tema + datos + servidor con
  instrucciones de instalación en un PC limpio; prueba con el usuario
  jugando en su máquina y su pantalla.
- **Listo cuando:** el usuario crea personaje, levea, evoluciona una vez,
  cruza a otro mapa y mata un boss, sin ayuda y sin crash, en video o en
  vivo. Recién ahí se dice «jugable».
- **Riesgos:** todo lo acumulado; por eso cada fase anterior cierra con
  evidencia y no se deja la integración para el final.

### Dependencias entre fases

```
Fase 0 ──► Fase 1 ──┐
   │                ├──► Fase 3 ──► Fase 4 ──► Fase 5 ──► Fase 6 ──► Fase 7
   └──► Fase 2 ─────┘
```
Fase 1 (UI) y Fase 2 (glTF) pueden avanzar en paralelo tras la Fase 0.
Los packs de assets y mapas ya en producción alimentan las Fases 3–5,
pero ninguno se da por bueno hasta verlo dentro del cliente.

---

## 6. Riesgos y límites honestos

- **Licencia de MuMain:** fork de fuentes filtradas del cliente S5.2, sin
  licencia. Prototipo privado; no publicable ni vendible como propio.
  El usuario ya lo sabe y aceptó que no sea 100% suyo. Los assets, el
  tema UI y los datos que produzcamos sí son reutilizables en un cliente
  limpio futuro.
- **Carpeta `Data/` de Webzen:** el cliente no corre sin ella y no viene
  en los releases; la aporta el usuario desde su cliente. Todo visual de
  esa carpeta que no reemplacemos sigue siendo de Webzen.
- **Fidelidad vs mockup:** los mockups son concept art detallado. Nuestro
  low-poly procedural captura silueta, colores, alas y ambiente; no el
  nivel de detalle del render. Se juzga contra esa vara, declarada.
- **VM sin contenedores:** Docker no corre aquí (operation not
  permitted); OpenMU va por vía directa y el cliente gráfico puede
  necesitar el PC del usuario para verificación visual real.
- **Contrato glTF estricto:** huesos con nombre/padre del BMD, una skin,
  clips por acción. Si el pack en producción no cumple, hay retrabajo de
  exportación (mitigado probando en Fase 2 con una pieza).
- **Personajes glTF no confirmado:** el soporte `.glb` documentado es
  para monstruos. Jugador puede exigir código nuevo o exportar BMD.
- **Rendimiento:** alas enormes + spots densos + sombras en SDL GPU;
  LODs y límites de huesos/mallas del cargador mandan.

---

## 7. Decisiones pendientes del usuario

| # | Decisión | Opciones |
|---|---|---|
| 1 | Nombre del juego | a) Nombre dark fantasy nuevo (proponer 3) · b) Nombre ligado a las alas/evoluciones · c) Nombre ligado a la ciudad capital |
| 2 | Plataforma principal | a) Windows en tu PC · b) Linux · c) Ambas, Windows primero |
| 3 | 3ª evolución de caballero y vikingo (plantilla trae 2 etapas) | a) Solo visual: alas/set épico sin clase nueva · b) Etapa nueva en datos del servidor · c) Quedan con 2 etapas y alas más grandes |
| 4 | Idioma | a) Solo español · b) Español + inglés · c) Español primero, inglés después |
| 5 | Estilo de arte final | a) Low-poly estilizado como va el pack · b) Más detalle y texturas pintadas · c) Mezcla: personajes detallados, monstruos simples |
| 6 | Eventos de plantilla | a) Blood Castle + Devil Square + Chaos Castle re-vestidos · b) Solo Blood Castle · c) Sin eventos al principio |

---

## 8. Primer paso concreto

Completar el clon de MuMain, instalar .NET 10 SDK, compilar el preset
`-mueditor` en Linux y levantar OpenMU por vía directa, para cerrar la
Fase 0 con el video «antes»: personaje de la plantilla entrando al mundo.
Sin esa línea base verificada, todo lo demás es planificación sobre
papel. En paralelo, el tema UI (Fase 1) puede empezar por el HUD de
orbes usando `tools/rml_preview.py`, que no necesita el juego corriendo.
