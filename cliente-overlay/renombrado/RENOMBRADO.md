# DRIPUS — renombrado total (frente nombres/textos)

Fecha: 2026-12-18. No se tocó interfaz RmlUi (Fase 1) ni modelos (Fase 2).
Nada expuesto a internet. El servidor siguió corriendo todo el rato.

## Aplicado ya, por datos (sin recompilar)

Script reproducible e idempotente: `renombrar_datos.py` (respaldo en
`respaldo-antes/`). Aplica a las dos copias de Data: `MuMain/src/bin/Data`
y la viva `MuMain/out/build/linux-x64-mueditor/src/Release/Data`.
Solo campos visibles (`name`/`displayName`/`description`); nunca claves
internas (`model`, `soundSet`, `command`, `id`), que romperían referencias.

**~4.998 campos cambiados entre las dos copias (~2.499 únicos):**

- **Mapas** (`Maps/Maps.json`, 37 entradas × todos los idiomas): los 8
  propios — Valle de las Quests, Capital del Valle, Cumbres Heladas,
  Ciudad Sumergida, Selva Oscura, Desierto de Ceniza, Islas del Cielo,
  Volcán Infernal, Mazmorra del Inframundo — y el resto renombrado
  (Castillo Carmesí, Castillo del Abismo, Plaza del Juicio, Reino
  Perdido, Bosque Élfico, Fortaleza del Lobo, etc.).
- **Warps** (`Maps/Warps.json`): nombre visible nuevo; el `command`
  (/move Lorencia) queda, lo parsea el servidor.
- **Servidores** (`Local/ServerList.json`): Valhalla → **Dripus**,
  Helheim → Reino Oscuro, Midgard → Tierras Altas.
- **Monstruos + NPC + trampas** (`Monsters/Monsters.json`, 423):
  nombre visible en español y propios fuera (Kundun → Señor del
  Inframundo, Balgass → General de Ceniza, Erohim → Guardián de la
  Selva, Selupan → Reina del Nido…).
- **Ítems** (`Items/Group00–15`, 922): visible en español (alas de
  Elfa/Cielo/Alma/Dragón…), descripciones de eventos renombradas,
  moneda Zen → Oro.
- **Skills** (399) y **buffs**: `displayName` en español.

Verificación: 288 JSON parsean sin error; segunda corrida del script
cambia 0 campos (idempotente); grep de Lorencia/Noria/Devias/Atlans/
Tarkan/Icarus/Kanturu/Blood Castle/Valhalla en los JSON visibles = 0
(quedan solo `command` de warps y rutas de archivos .bmd, no visibles).

**Pendiente de reinicio del cliente para verse**: los JSON se cargan al
arrancar. No se reinició el cliente porque Fase 1 y Fase 2 lo estaban
usando; el próximo arranque de cualquiera de los dos ya muestra los
nombres nuevos. Captura en `renombrado-capturas/` quedó pendiente por
eso (el intento salió negro: cliente de Fase 2 aún cargando).

## Preparado, exige recompilar (no forzado)

- **Overlay de localización** en `localizacion-overlay/`
  (`preparar_overlay_resx.py`): Game.en/es + Dialog.en/es con
  **372 reemplazos** en valores visibles: «¡Bienvenido a DRIPUS!»,
  las 7 clases (Caballero Oscuro, Mago Oscuro, Elfa, Caballero de
  Hielo, Vikingo, Orco, Bruja + evoluciones), mapas, eventos,
  Webzen/MU Online → DRIPUS. Los `name=` quedan intactos (claves).
  Aplicar: reconfigurar CMake con
  `-DMU_LOCALIZATION_OVERLAY_DIR=~/workspace/openmu-test/renombrado/localizacion-overlay`
  (mecanismo oficial, `MuMain/src/CMakeLists.txt:1050`) y recompilar
  target Main. Hasta entonces el cliente sigue diciendo «Welcome to
  Noria» y clases en inglés, porque los .resx van compilados dentro
  del binario.
- **Título de ventana** «MU Online» hardcodeado en
  `MuMain/src/source/App/Platform/Windows/Winmain.cpp:2324`
  (`SDL_CreateWindow`). Cambio de una línea a «DRIPUS», entra en la
  misma recompilación.

## Queda MU y por qué

- **Logo/login en imagen**: `Data/Logo/MU-logo.OZT`, `mulogo_01.OZJ`,
  `Webzenlogo.OZJ`, `Data/Local/webzenlogo.ozj`, `loading01/02.ozj` y
  nombres de mapa en imagen `Data/Local/{Eng,Spn}/ImgsMapName/*.OZT`.
  Son texturas, no texto: van con la Fase 1 (interfaz), no se tocaron.
- **Textos binarios .bmd**: `Data/Local/Quest.bmd`, `NPCDialogue.bmd`,
  `QuestWords.bmd` y variantes Spn/Eng/Por. Formato binario cifrado
  del cliente clásico; reemplazarlos exige herramienta de edición BMD
  o que el cliente los lea desde JSON (no lo hace hoy).
- **Servidor OpenMU**: 81 archivos `.resx` de nombres en
  `OpenMU/src/Persistence/Initialization/Properties/` (MonsterNames
  467 entradas, ItemNames, CharacterClassNames, etc.) alimentan la
  inicialización de la BD. El servidor que corre es el binario de la
  imagen oficial (`rootfs-openmu`), no este clon: renombrar ahí exige
  recompilar el servidor desde el clon o actualizar la BD ya creada
  (nombres de mapas/clases/monstruos en tablas). No se tocó la BD en
  vivo. Ojo: gran parte de lo que el jugador ve lo pone el cliente
  (ya renombrado); el servidor manda nombres en algunos mensajes.
- **Panel admin** «OpenMU AdminPanel»
  (`OpenMU/src/Web/AdminPanel/Properties/Resources.resx:268`): solo
  localhost, no lo ve el jugador; entra si se recompila el servidor.
- **Comandos /move** y nombres de archivo internos: invisibles para
  el jugador, se quedan como están a propósito.
