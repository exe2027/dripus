# Fase 2B — Personaje jugable glTF + monstruos/NPC en masa (2026-12-18)

## Resultado

**El caballero oscuro con ropa por defecto es jugable real** en el cliente
local: login, selección, entrada al mundo, caminar y atacar (3 ataques
ejecutados contra una araña, con daño en pantalla), capturas y video en
`fase2b-capturas/`. **Los 16 monstruos + 4 NPC del pack están en la tabla**
(25 entradas con las 5 partes del cuerpo), cliente cargó sin rechazos de
modelos en el log (0 "not used/refused") y se vieron en el mundo golem de
piedra, dragón joven, araña gigante, minotauro y escorpión/cluster.

## Cómo quedó la extensión (plan B1)

Código en MuMain (12 archivos, +331/−21, sin tocar datos shipped):

- `ModelFileSymbols.cpp`: símbolos `MODEL_BODY_<HELM|ARMOR|PANTS|GLOVES|BOOTS>_CLASS<01-07|201-207|301-307>`
  y los 78 modelos NPC de `Monsters/Models.json`; `FindModelFileSymbol` busca
  monstruos + partes + NPC.
- `PlayerBodyModels.cpp`: `OpenBodyPart` llama `ApplyModelFile` tras cargar el
  BMD (fallback BMD si no hay glb o se rechaza) y abre texturas del glb;
  `OpenBodyTextures` salta las partes glb.
- `ZzzOpenData.cpp`: la tabla `ModelFiles.json` se carga antes de
  `OpenPlayers()` (antes era paso 4, después de los cuerpos).
- `GlbLoader.cpp`: `actionClips` cubre la acción mapeada más alta (las partes
  de jugador mapean acciones `PLAYER_*` 0–289, más allá de la única acción
  del BMD de la parte).
- `SkinnedModel::PoseExtraJoints` + `ZzzObject.cpp::PoseGlbPartJoints`: el
  rig propio va como joints extra tras los 56 huesos Bip01; al dibujar la
  parte se posan desde el clip mapeado a la acción del jugador, bajo la
  transformada del objeto. Los huesos BMD conservan la pose del jugador, así
  el equipo anclado a link bones (hacha en mano) sigue funcionando.
- `MonsterModelLoader.cpp`: `ApplyModelFile` también en rango NPC (antes solo
  monstruos).
- `docs/glb-models.md` documenta partes de jugador; test de símbolo en
  `tests/data/test_model_files.cpp`.

Overlay en `fase2b-gltf/overlay/` (scripts `build_overlay.py`,
`add_monsters.py`): cuerpo DK escala 85 (alto 176,8) en la parte armor +
partes helm/pants/gloves/boots vacías (triángulo degenerado) porque el
cuerpo ya es completo; acciones 0–289 → idle/walk/attack/die. Monstruos/NPC
adaptados con `adapt_glb.py` al slot temático más cercano (golem→STONE_GOLEM,
dragon→BUDGE_DRAGON, minotauro→BULL_FIGHTER, vampiro→LICH, slime→GHOST_MONSTER,
murciélago→DEVIL, herrero→SMITH, mercader→MERCHANT_MAN, guardia→MASTER,
sacerdote→NPC_SEVINA, etc.).

Mejoras al conversor: primitivas fusionadas por material (dragón 55→7
mallas, límite MAX_MESH=50) y `bmd.py` descifra BMD v12 (golem de lava,
hombre lobo).

## Evidencia (`fase2b-capturas/`)

- `hoja-contacto-fase2b.png`, `02-seleccion.png`, `03c-sin-set.png` +
  `03d-cuerpo-cerca.png`, `04-caminando.jpg`, `05-monstruos.jpg`,
  `05b-cuatro-monstruos.png` (minotauro propio visible), `06-atacando.png`
  (araña/golem/dragón propios + daño), `07-npc-ciudad.jpg`.
- `jugable-en-el-mundo.mp4`: 18 s, 1280×960, caminando y creando monstruos.
- Log cliente sin rechazos; servidor local restaurado tras reemplazo de VM
  (Postgres pgserver en `~/workspace/tools-bin/pgserver`, cluster
  `/var/lib/postgresql/dripus-pgdata`, OpenMU loopback 44405/44406).

## Límites honestos

- Con set equipado se dibuja el modelo del ítem, no el cuerpo: el cuerpo con
  ropa se ve sin armadura equipada (se desequipó cuero en la prueba;
  guantes/botas de cuero quedaron puestos y se ven sobre el cuerpo). El
  equipo propio por capas es la fase siguiente.
- Solo clase caballero oscuro base tiene cuerpo; las otras 6 clases y
  evoluciones siguen con partes BMD hasta generar sus entradas.
- NPC en tabla sin captura cercana verificada de cada uno (herrero/mercader
  no quedaron en cuadro); monstruos verificados en mundo: golem, dragón,
  araña, minotauro (+ cluster). El resto cargó sin rechazo en log.
- Arte sigue siendo pack base low-poly, no aspecto final estilo MU.
- La tabla debe usar rutas relativas a `Data/` sin prefijo y acciones
  `{"clip": "..."}`: con el formato erróneo el cliente se colgaba cargando.
- Binario usado: Release 05:13 con la extensión; recompilar tras el
  reemplazo de VM exige reinstalar deps (ninja/libcrypto++/mesa); quedan
  libs locales en `~/workspace/tools-bin/` (ninja pip, libturbojpeg,
  lavapipe+LLVM15) para correr el cliente.
- Nada expuesto a internet: servidor y cliente solo locales.
