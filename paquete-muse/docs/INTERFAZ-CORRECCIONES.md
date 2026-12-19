# DRIPUS — Frente INTERFAZ: correcciones y verificación visual

Fecha: 2026-12-18. Cliente MuMain (tema RmlUi `dripus`, identidad Gota de Rubí),
servidor OpenMU loopback (el que ya estaba arriba del frente mapas-8; no se
levantó otro). Solo local. Capturas en `continuacion/capturas-interfaz/`,
revisadas imagen por imagen contra el mockup
`referencias/ciudad-plaza-ui.jpg` (minimapa circular arriba-derecha, chat
abajo-izquierda, orbes rojo/azul abajo).

Binarios capturados: `Main` oficial del preset `linux-x64-mueditor`
(build completo EXIT=0, logs `build-interfaz-3/4/6.log`) para
servidores/canales/login/selección/mundo/minimapa/chat/ventana M, y al
cierre otra vez el `Main` oficial ya con todo (carga propia
`05-carga-main-oficial.png`, ventana M con «Cerrar»
`08-ventana-m-main-oficial.png`). `Main-interfaz2` (mismo árbol, objetos
recompilados) solo sirvió de atajo intermedio para iterar.

## Causa raíz del inglés (punto 2)

No faltaban traducciones: la config de usuario
(`~/.local/share/MuMain/Release-02755773/config.ini`) tenía `Locale=en`.
Se fijó `Locale=es` ahí, en `MuMain/src/bin/config.ini.template` y el
default C++ `CfgDefaultUILocale` pasó a `L"es"`
(`GameConfigConstants.h`). Log del cliente: «UI language = es».
Config propia de captura: `continuacion/config-interfaz.ini`
(`MU_CONFIG_PATH`, Locale=es, RmlTheme=dripus, Language=Spn).

## Hecho y verificado en captura

1. **Sin botón verde «Open Editor»** — `MuEditorUI.cpp::RenderToolbarOpen`
   retorna salvo `MU_SHOW_EDITOR_BUTTON=1` (F12 sigue abriendo el editor).
   Verificado: ninguna captura 01–10 muestra el botón. El preset player
   `linux-x64` (ENABLE_EDITOR=OFF) ya existía; no se compiló en esta pasada.
2. **Español visible**
   - Canales: «Dripus-1/2/3 (no PvP Oro)» (`02-canales.png`).
   - Login: Cuenta/Clave/Recordar cuenta/Recordar clave/ENTRAR/Cancelar
     (`03-login.png`).
   - Selección: «Elige a tu héroe», Crear/Menú/Conectar/Borrar,
     (Plebeyo), Elfa, caballero oscuro/Mago Oscuro/señor oscuro
     (`04-seleccion.png`). Claves resx corregidas en el overlay
     `renombrado/localizacion-overlay/Game.es.resx`: Elf→Elfa,
     Menu→Menú (faltaba), close→Cerrar y Close388→Cerrar (decía «Cerca»),
     Warp Command Window→Ventana de viaje.
   - Mundo: barra superior TIENDA/HÉROE/BOLSA/AMIGOS/MENÚ (fork
     `themes/dripus/main_frame_top.rml`), ticker en español, globo NPC
     «Amy la Chica de las Pócimas…», bienvenida en español, «Maná: 25/25»
     (`06/07/10`).
3. **Ventana M sin recorte ni solape** — fork
   `themes/dripus/move_command.rcss`: panel 360px, columna de mapa
   alineada a la izquierda (9%), nivel 76%, costo 90%. Verificado
   (`08-ventana-m.png`): «Ventana de viaje», Mapa/Mín. Nivel/Costo, los 8
   nombres completos (Valle de las Quests — Capital … Mazmorra del
   Inframundo) sin pisar nivel ni costo, barra «Cerrar».
4. **Textos superiores sin solape** — `SlideWindow.cpp`: constante
   `kTickerTopOffset=30.f`; el ticker corre en carril bajo la barra
   superior. Verificado en `05/06/07/08/10` (banda negra con texto bajo
   TIENDA…MENÚ, sin pisar botones ni el nombre del mapa).
5. **Pantalla de carga propia sin arte MU** — fork
   `themes/dripus/loading.rml` + `loading.rcss` (fondo castillo propio,
   logo DRIPUS Gota de Rubí, «Cargando… / La Gota de Rubí te espera»).
   Hubo que corregir el cargador: `LoadingScene.cpp` cargaba el documento
   directo sin tema (se veía el mapa del continente MU «Now Loading…»);
   ahora usa `ThemedView` como el resto de ventanas, con
   `loading.rcss` añadido a modern/legacy para no romper esos temas.
   Verificado en `05-carga.png`.
6. **Minimapa circular permanente arriba-derecha** — documento nuevo
   `corner_minimap.rml` + modelo `CornerMiniMapRmlModel` en
   `MiniMapRmlModel.h`; `CMiniMap::SyncCorner()` reutiliza la geometría
   `MiniMapLayout.h` (MapQuad/MarkerQuad 45°) con pantalla falsa 176×176,
   marcadores fuera del círculo descartados, se oculta con el mapa Tab
   abierto. Tema dripus: círculo 176px con recorte circular real
   (`border-radius` + `overflow:hidden`), anillo dorado, héroe centrado
   (triángulo rojo), marcadores verdes de NPC. modern/legacy lo ocultan
   (`display:none`). Stacking `corner_minimap.rml` 1.04 MainScene.
   Verificado en `06/07/08/10`; orientación coincide con el mapa Tab
   (`09-mapa-tab.png`, donde el circular se oculta).
7. **Chat abajo-izquierda** — el log y el input quedaban a media altura
   izquierda; `themes/dripus/workspace.rcss` chat-stack `bottom:128dp`→
   `bottom:0`. Verificado: mensaje «test1Dk : Chat abajo a la izquierda
   verificado» sobre el orbe rojo (`07-mundo-chat-mensaje.png`) e input
   abierto en la esquina inferior izquierda (`07b-chat-input.png`).

Validación estática: `tools/check_rml_rcss_drift.py` OK (112 documentos,
448 variantes) y `tools/check_rml_rcss_syntax.py` OK (163 rml, 348 rcss).

## Defectos restantes, nombrados (no corregidos en esta pasada)

- **«test1Dk entered the game.»** sigue en inglés: es mensaje del
  **servidor** (`OpenMU/src/GameLogic/Properties/PlayerMessage.resx`,
  compilado en `rootfs-openmu/app/MUnique.OpenMU.GameLogic.dll`). No se
  tocó el servidor (lo usa otro frente). Arreglo: recompilar OpenMU con
  el resx en español o parche binario UTF-16 con respaldo, coordinando
  reinicio.
- **«Blood Castle entrance closed.»** (centro, transitorio): texto de
  evento en inglés, mismo origen servidor/datos; visto en
  `07b-chat-input.png` de la pasada anterior.
- **Globo NPC recortado a la izquierda** cuando el NPC está al borde:
  «Amy la Chica de las Pócimas» se sale por el borde izquierdo
  (`06/07/10`). Es etiqueta del mundo, no se clampa a pantalla.
- **Ticker**: el texto largo se corta a la derecha sin marquesina
  completa visible en captura; no solapa, pero se lee truncado.
- Clases en selección con minúscula inicial («caballero oscuro»,
  «señor oscuro» vs «Mago Oscuro»): inconsistencia del overlay resx.
- Personajes de selección pequeños/oscuros: ya nombrado en
  CONTINUACION.md, fuera de este frente.
- El chat con foco captura las teclas (M no abre la ventana de viaje
  hasta salir del mundo); comportamiento existente, no introducido aquí.

## Pendiente exacto

- Build oficial final: hecho, EXIT=0 (`build-interfaz-6.log`, tras
  instalar `libdecor-0-dev` de la caché de debs porque la reconfiguración
  detectó Wayland); `Main` oficial verificado en captura con carga propia
  y «Cerrar» (ver arriba). Quedan en Release los binarios de atajo
  `Main-interfaz`/`Main-interfaz2`, prescindibles.
- Preset player `linux-x64` sin editor: existe, no compilado ni
  capturado en esta pasada (el botón ya está oculto en el build editor).
- Español del servidor («entered the game», eventos): ver arriba.
- Nada expuesto a internet; cliente propio cerrado al terminar; no se
  mataron procesos ajenos (se esperó al cliente del frente mapas).
