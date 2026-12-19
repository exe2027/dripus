# DRIPUS — poda de mapas a solo 8

Fecha: 2026-12-18. Orden expresa del usuario: «te dije que nos íbamos
a quedar con 8». El renombrado había cambiado el nombre de los 37
mapas de la plantilla; el diseño cerrado (DISENO-MAPAS.md) es solo 8
mapas grandes 256×256. No se tocó interfaz RmlUi (Fase 1) ni modelos
(Fase 2). Nada expuesto a internet.

## Inventario antes

- Cliente `Data/Maps/Maps.json`: **37 entradas** (69 ids de mapa,
  varias entradas agrupan ids de evento: Castillo Carmesí 8 ids, etc.),
  en las dos copias de Data (`MuMain/src/bin/Data` y la viva
  `MuMain/out/build/linux-x64-mueditor/src/Release/Data`).
- Cliente `Data/Maps/Warps.json`: **37 warps** en la ventana M
  (incluye sub-zonas Devias2-4, Dungeon2-3, LostTower1-7…).
- Servidor OpenMU: los mapas se inicializan desde
  `OpenMU/src/Persistence/Initialization/VersionSeasonSix/Maps/`
  (~70 archivos: Lorencia, Noria, Devias, Atlans, Aida, Tarkan, Icarus,
  Kanturu, Dungeon, LostTower, eventos Blood/Chaos Castle, etc.) y la
  lista de warps que el servidor manda al cliente se define en
  `VersionSeasonSix/Gates.cs` (`CreateWarpInfo`, líneas 53–92:
  **40 warps**, 3 con `isWarpable: false`). Esa lista vive en la BD
  ya inicializada; el servidor que corre es el binario de la imagen
  oficial (`rootfs-openmu`), no este clon.

## Los 8 que quedan (tabla 37 → 8)

| # | Mapa Dripus | Plantilla | id | Warp que queda (command / gate) |
|---|---|---|---|---|
| 1 | Valle de las Quests — Capital | Lorencia (+Noria fundida) | 0 | Lorencia / 17 |
| 2 | Cumbres Heladas | Devias | 2 | Devias / 22 |
| 3 | Ciudad Sumergida | Atlans | 7 | Atlans / 49 |
| 4 | Selva Oscura | Aida | 33 | Aida1 / 119 |
| 5 | Desierto de Ceniza | Tarkan | 8 | Tarkan / 57 |
| 6 | Islas del Cielo | Icarus | 10 | Icarus / 63 |
| 7 | Volcán Infernal | Kanturu Relics | 37 | Kanturu_Remain / 139 |
| 8 | Mazmorra del Inframundo | Dungeon | 1 | Dungeon / 2 |

Nota mapa 1: el diseño funde Lorencia+Noria en un solo mapa de
quests/capital. En la lista visible queda una sola entrada (id 0,
«Valle de las Quests — Capital»); Noria (id 3, «Capital del Valle»)
sale de la lista. Si el servidor pone a un personaje en el id 3
(p. ej. elfa nueva), el cliente igual carga el mapa (carpeta por
defecto id+1, sin nombre en UI según `MapManager.h`): no rompe,
pero el spawn inicial de elfa debería moverse al Valle en la fase
de integración de mapas.

## Desactivado ya (cliente/datos, sin recompilar)

Script reproducible e idempotente: `podar_a_8.py` (respaldo previo
en `respaldo-antes-poda/`). Aplicado a las dos copias de Data:

- `Maps.json`: **37 → 8 entradas**, solo los 8 de la tabla, en orden
  de diseño. Fuera de la lista visible: Capital del Valle (Noria),
  Torre Perdida, Lugar del Exilio, Arena de Duelos, Plaza del
  Juicio, Castillo Carmesí, Castillo del Abismo, Reino Perdido,
  Valle de la Corona, Tierra de Pruebas, Fortaleza del Lobo, Reino
  Perdido Profundo, Ruinas del Volcán, Torre de la Forja, Zona de
  Invocación, Cuartel de Ceniza, Reposo del General de Ceniza,
  Templo de la Ilusión, Bosque Élfico, Pantano de la Calma, Llanura
  Helada, Nido de la Reina, Aldea del Solsticio, Monte de Fuego,
  Coliseo, Espejo del Abismo, Fortaleza de Varka, Mercado de la
  Capital y Ruinas Antiguas (29 entradas).
- `Warps.json`: **37 → 8 warps**, uno por mapa (tabla). Fuera los
  warps a sub-zonas (Devias2-4, Atlans2-3, Dungeon2-3, Tarkan2,
  Aida2, Kanturu ruins, LostTower1-7, Elbeland1-3, Arena, Raklion,
  Pantano, Vulcanus, Karutan1-2). Nombres visibles corregidos:
  «Selva Oscura1» → Selva Oscura, warp de Kanturu → Volcán Infernal.
  Los `command` quedan (los parsea el servidor), igual que en el
  renombrado. Niveles/costos de warp quedaron los de plantilla;
  alinearlos a los rangos del diseño (40/80/120/150/180/200/250)
  es decisión de balance pendiente.
- Verificación: conteos 37→8 y 37→8 en ambas copias, segunda
  corrida 8→8 (idempotente), JSON parsean. Los JSON se cargan al
  arrancar el cliente: se ve en el próximo arranque (no se reinició
  porque Fase 1 y 2 lo están usando).

Qué significa «desactivado» acá, sin redondear: los 29 mapas ya no
aparecen en la lista de mapas ni se puede warpear a ellos desde la
ventana M del cliente. Los archivos de terreno y las definiciones
del servidor siguen existiendo: un gate/NPC/evento del servidor
todavía podría mandar a esos mapas. Borrarlos del todo es la fase
de integración de los 8 mapas propios (terreno 256×256 nuevo), no
esta poda.

## Pendiente: paso servidor (documentado, no forzado)

El cliente muestra la lista de warps de `Warps.json` **salvo que el
servidor mande la suya** (`MuMain/src/source/Network/MoveCommandData.h`:
«shown unless the server sends its own»), y OpenMU la manda desde la
BD. Por tanto, para que la ventana M muestre solo 8 también con
servidor conectado hay que podar la `WarpList` del servidor:

- Origen: `OpenMU/src/Persistence/Initialization/VersionSeasonSix/Gates.cs`
  líneas 53–92 (40 `CreateWarpInfo`). Quedan los índices
  2, 4, 8, 11, 21, 23, 25, 30 (Lorencia, Devias, Dungeon, Atlans,
  Tarkan, Icarus, Aida1, KanturuRelics); el resto se marca
  `isWarpable: false` o se quita.
- Pero eso solo afecta una BD nueva: la BD viva ya está inicializada
  y el servidor que corre es el binario de la imagen oficial. Las
  vías reales son (a) actualizar la BD viva o (b) recompilar el
  servidor desde el clon con Gates.cs podado y reinicializar.
  La vía (a) es exacta y chica: la lista que el servidor manda se
  filtra por `IsWarpable`
  (`GameLogic/PlugIns/ShowWarpListAfterEnterWorldPlugIn.cs:46`) y
  `WarpAction.cs:26` bloquea warpear a un warp no-warpable salvo GM.
  En la BD es la tabla `config."WarpInfo"` (columnas `Index`,
  `IsWarpable`, …): basta
  `UPDATE config."WarpInfo" SET "IsWarpable" = false WHERE "Index" NOT IN (2,4,8,11,21,23,25,30);`
  y reiniciar el servidor para que recargue la configuración.
  No se hizo: Fase 1 y 2 están usando el servidor/cliente y tocar
  la BD en vivo era el riesgo a evitar. Queda como paso siguiente
  con el servidor en pausa.
- Igual con los mapas del servidor: desactivar los 29 en
  `VersionSeasonSix/Maps/` + `GameMapsInitializer.cs` exige
  recompilar/reinicializar; no se tocó.

## Estado del servidor tras la poda

No se tocó el servidor. Puertos 44405, 44406, 45901 y 8080 seguían
escuchando al verificar; el panel admin no respondió al curl en
15 s en ese momento (carga de los frentes en paralelo o panel
ocupado; no se reinició nada para no interferir con Fase 1/2).
