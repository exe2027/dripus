# UI nueva hand-painted oscuro/dorado estilo LoL — aplicada en cliente (2026-12-22)

![Hoja UI nueva](sandbox://workspace/openmu-test/ui-nueva/hoja-ui-nueva.jpg)

## Qué se hizo (tema RmlUi `dripus`, sin tocar C++)
- **Arte propio nuevo** (`art/`, PIL, sin assets MU/Webzen): panel ninepatch
  ornamentado con gemas, botón carmesí, botón piedra/dorado, marco circular
  de minimapa, marco de orbe con garras, marco de slot de habilidad,
  tooltip-frame, barra XP, franja de luz de logo y partícula dorada
  (PNG + .OZT). Hoja: `art/hoja-contacto.png`.
- **Login animado**: fondo con paneo lento, panel que entra subiendo,
  logo con brillo pulsante, botón ENTRAR carmesí ninepatch con pulso y
  hover glow, panel ninepatch nuevo.
- **Selección animada**: logo/subtítulo entran suaves, botones
  piedra/dorado con hover que levanta, Conectar dorado pulsante.
- **Servidor**: panel entra suave, filas con hover glow.
- **HUD**: orbes vida/maná con respiración de brillo dorado, slots de
  pociones/habilidades con marco dorado propio + hover glow, seleccionado
  pulsante, cooldown oscuro con borde dorado, XP con marco dorado,
  barra superior TIENDA/HÉROE/BOLSA/AMIGOS/MENÚ piedra/dorado con
  hover y abierto carmesí.
- **Minimapa circular** esquina con marco dorado y gema (arte propio);
  minimapa Tab con entrada suave.
- **Paneles bifurcados desde modern** (antes heredados básicos):
  `character_info`, `npc_shop`, `purchase_shop`, `item_grid`,
  `docked_panel_frame`, `item_help`, `main_frame_top`, `char_make`,
  con entrada animada y marcos oscuro/dorado. Inventario con panel
  degradado piedra, borde dorado y slots hundidos con glow.
- **Chat** piedra/dorado translúcido con sombra de texto; entrada de
  chat con marco dorado y botones hover. **Tooltip** oscuro/dorado con
  borde, sombra y entrada suave; tooltip de ítem igual.

## Verificación
- `check_rml_rcss_syntax.py` OK (163 .rml, 358 .rcss) y
  `check_rml_rcss_drift.py` OK (112 documentos, 448 variantes).
- Captura en cliente real 1280×720 (`capturas/`): canales/servidor,
  selección, HUD en plaza, inventario, personaje y minimapa Tab,
  validadas en `hoja-ui-nueva.jpg`. BD restaurada (hash igual,
  posición 150,215).
- Respaldo del tema anterior en `respaldo-tema/`; staging en `tema-nuevo/`.

## Honesto / pendiente
- Panel de login (cuenta/clave) no capturado en esta corrida: la captura
  02 muestra la lista de canales; el panel se ve en capturas previas y
  el cambio es solo tema, pero queda por capturar con el cliente libre.
- Tienda NPC bifurcada y estilada, no capturada en vivo (requiere abrir
  NPC tienda en cliente).
- Iconos de habilidades: siguen siendo los sprites del cliente dentro
  del marco nuevo; iconos propios por poder quedan para el frente de
  poderes. Partículas doradas y franja de luz generadas pero no
  montadas (exigen elementos extra en RML; paneo+pulso ya dan vida).
- Orbes: arte zss previo dentro de anillo dorado; marco de garras
  generado sin montar (exige elemento overlay en main_frame.rml).
