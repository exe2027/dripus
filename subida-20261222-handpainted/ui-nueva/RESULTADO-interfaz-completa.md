# Interfaz completa estilo barra delgada aprobada (2026-12-22)

![Maqueta PIL de la interfaz completa](sandbox://workspace/openmu-test/ui-nueva/hoja-interfaz-completa-maqueta.png)

**Sin correr el cliente** (lock ocupado por otra corrida): todo quedó en
staging `ui-nueva/tema-nuevo/`, validado por sintaxis y maqueta. La barra
aprobada no se tocó: `main_frame.rcss` md5 `b81cfb0c…` antes y después,
`tokens.ini` intacto (sin cambios globales que pudieran mover la barra).

## Diagnóstico de partida (capturas barra-delgada)
- Inventario/personaje: azul-grisáceos planos, lejos de la piedra
  marrón-negra tallada de la barra; personaje y tiendas solo tenían la
  animación de entrada, sin pintura propia.
- Chat: texto flotando sobre el suelo, sin fondo legible.
- Tooltip: padding 6/9dp que podía recortar líneas (C++ mide el ancho
  del panel contra la fuente; el original es 3/5dp).
- El arte `panel-ninepatch` existente es ladrillo azul-gris con mortero
  blanco: no calza con la barra, no se usó.

## Arte nuevo
- `tema-nuevo/art/panel-piedra.png` + `.OZT` (256×256, ninepatch borde
  20px, roundtrip OZT maxdiff=0): piedra cálida casi negra moteada
  hand-painted (PIL, generador `ui-nueva/art/generar_panel_piedra.py`),
  doble filete dorado envejecido con bisel, rombos en esquinas y gema
  rubí arriba al centro como el minimapa. Paleta muestreada de la barra
  aprobada (piedra 26,20,14–56,40,27; dorado 150,120,80–180,145,100),
  sin modificarla.

## Estilo aplicado (bloque «INTERFAZ COMPLETA» anexado por hoja)
Solo se anexó al final de cada RCSS (la cascada hace ganar el bloque
nuevo; nada reescrito, geometrías intactas):
- **Inventario** (`my_inventory.rcss` + `item_grid.rcss`): panel
  ninepatch piedra (fuera el fondo ZSS), riel de cabecera cálido, título
  dorado, slots de equipo y grilla hundidos en piedra con borde dorado,
  billetera ZEN hundida con monto dorado, botones piedra/dorado con
  hover luminoso (salir en rojo cálido), etiquetas Set/Socket doradas.
- **Personaje** (`character_info.rcss` + `docked_panel_frame.rcss`):
  mismo panel ninepatch, resumen y cajas de atributo hundidas, valores
  en dorado de la barra (antes amarillo puro), líneas pergamino,
  botones «+» y fila de acciones cálidos con hover. El marco acoplado
  también tiñe misiones/mascota/grupo/diálogos NPC (misma familia).
- **Tienda** (`npc_shop.rcss`, `purchase_shop.rcss`): mismo panel, riel
  con impuesto dorado, placa del dueño como riel cálido, billetera de
  reparación y botones como el inventario. Avisos rojo/dorado intactos.
- **Minimapa** (`corner_minimap.rcss`, `mini_map.rcss`): esquina solo
  luz cálida sobre el marco con gema ya aprobado (geometría/arte
  intactos); mapa Tab con velo cálido opaco, esquinas doradas, aviso
  como tooltip de piedra y cerrar con hover.
- **Chat** (`chat_log.rcss`, `chat_input.rcss`): fondo piedra opaco con
  marco dorado cuando el marco está puesto, cada línea sobre piedra
  oscura legible sin marco (borde izquierdo dorado en chat normal),
  scrollbar y asa doradas; entrada con botones/campos hundidos y estado
  activo dorado. Colores por tipo de mensaje intactos (significado) y
  el toggle de marco (F5) no se alteró.
- **Tooltip** (`tooltip.rcss`, `item_help.rcss`): piedra cálida con
  borde dorado e interior hundido, nombre en dorado, texto pergamino,
  padding restaurado a 3/5dp. Colores semánticos (azul/rojo/verde…)
  intactos.

## Validación (sin cliente)
- `check_rml_rcss_syntax.py --asset-root ui-nueva/tema-nuevo` →
  **OK (6 .rml, 23 .rcss)**.
- Ninguna propiedad CSS inventada: todas las del bloque nuevo ya
  existían en el tema/modern (solo son nuevos los nombres de sprite).
- Maqueta PIL `hoja-interfaz-completa-maqueta.png` con los colores
  exactos del RCSS, el panel real y la barra aprobada real abajo:
  coherencia de paleta verificada a ojo. **No es el cliente**; los
  glifos de botones salen como tofu en la maqueta (fuente DejaVu), en
  el cliente son los iconos reales.
- OZT roundtrip fiel (maxdiff=0); referencia `art/panel-piedra.tga`
  sigue la convención del tema (`.tga` → `.OZT`, como login/minimapa).

## Pendiente para cuando se libere el lock
1. Instalar en el tema del cliente (`MuMain/src/bin/Data/Interface/
   RmlUi/themes/dripus/` + cliente-run): las 12 hojas modificadas
   (`my_inventory`, `character_info`, `docked_panel_frame`, `npc_shop`,
   `purchase_shop`, `item_grid`, `chat_log`, `chat_input`, `tooltip`,
   `item_help`, `corner_minimap`, `mini_map`) y
   `art/panel-piedra.OZT` (+ `.png` de revisión si se quiere).
   **No copiar `main_frame.rcss` desde staging**: ya difería del
   instalado antes de esta corrida y es la barra aprobada.
2. Capturar en cliente real 1280×720: inventario, personaje, tienda
   NPC, tienda de compra, chat con/sin marco, tooltip de ítem,
   minimapa esquina y Tab; revisar que el ninepatch de 20px no tape
   grilla (empieza en x=15) ni botones (fila inferior sobre el filete)
   y que la gema superior queda tras el riel (esperado: se ven rombos
   de esquina y el inferior).
