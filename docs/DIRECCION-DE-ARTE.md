# DRIPUS — Dirección de arte

> Corrección del usuario (18-dic-2026 00:33): «Igual parece muy pixelart, apegate al modelo de mu original, no lo mismo pero tampoco tan diferente, te di referencias de otros juegos como lol wow mu Ragnarok etc».

## Estilo ancla

**MU Online original es el modelo principal.** Dripus debe reconocerse como heredero de ese lenguaje visual: fantasía medieval oscura, vista isométrica, personajes heroicos con armaduras ornamentadas y brillantes, alas enormes que crecen con la evolución, armas exageradas con gemas y brillo, colores saturados sobre fondos oscuros, detalle pintado en cada superficie.

Referencias secundarias, en este orden:

1. **MU Online** — proporciones, alas, sets por tier, brillo de ítems, isometría, plaza medieval nocturna.
2. **World of Warcraft** — siluetas legibles a distancia, hombreras y armas sobredimensionadas, color por clase.
3. **League of Legends** — acabado pintado, contraste de valores, lectura inmediata del personaje.
4. **Ragnarok Online** — encanto de ciudad medieval y NPC, sin caer en chibi ni pixelart.

Los mockups del usuario en `referencias/` (grilla de 7 clases × 3 evoluciones y plaza con HUD de orbes) son la meta visual concreta.

## Regla de cercanía

- **No lo mismo:** diseños, nombres, sets, mapas y textos son propios. Nada de assets, texturas, iconos ni nombres de Webzen.
- **Tampoco tan diferente:** si una pieza no podría convivir en pantalla con un set de MU, está fuera de dirección. La silueta, el nivel de ornamento y el brillo deben estar en esa familia.
- **Prohibido:** pixelart, low-poly plano de colores lisos, torsos caja, superficies sin textura, fondo blanco de catálogo, look de viewport de Blender.

## Proporciones

- Personajes heroicos: hombros anchos, torso en V, cabeza ligeramente pequeña respecto al torso (no chibi), manos y armas sobredimensionadas para leerse en isometría.
- Hombreras grandes y en capas; faldones, capas y telas con caída.
- Alas: evolución 1 medianas, evolución 2 enormes (envergadura mayor que la altura del personaje), con plumas o membrana detalladas, nunca dos triángulos planos.
- Armas: hoja ancha y larga, guarda ornamentada, gema central con brillo; el tier épico suma runas luminosas y filo con resplandor del color de la clase.
- Props y arquitectura: escala generosa y silueta marcada (fuente, fragua, faroles, arcos), pensados para leerse desde la cámara isométrica del juego.

## Materiales y texturas

- **Ninguna superficie lisa de un solo color.** Toda pieza lleva textura pintada o procedural: desgaste en bordes, rayas, manchas, remaches, costuras, vetas.
- Metal: acero oscuro azulado o plateado según clase, con brillo especular fuerte en filos y bordes; dorado/bronce envejecido en ornamentos, nunca amarillo plano.
- Cuero y tela: rugosos, con costuras y desgaste; colores profundos (carmesí, verde oscuro, morado) saturados pero no neón.
- Piedra: azulada-grisácea, con bloques, juntas, musgo o humedad según bioma; bordes claros por desgaste.
- Gemas y cristales: color saturado con emisión propia (rubí rojo, cristal azul-violeta, esmeralda verde); son el acento luminoso de cada clase.
- Agua: azul profundo translúcido con brillo especular y espuma en bordes; nunca celeste plano.
- Piel, pelo y plumas con detalle pintado por mechones/plumas, no masas lisas.

## Paleta

- Base oscura: negros azulados, grises piedra, marrones cuero.
- Acentos saturados por clase: rojo rubí (caballero oscuro), azul-violeta (mago oscuro), blanco-verde (elfa), celeste hielo (caballero), marrón-ámbar (vikingo), verde hueso (orco), morado (bruja).
- Dorado cálido para UI, ornamentos y luz de faroles/fragua.
- Contraste alto de valores: personaje claro/brillante contra fondo oscuro, como en el mockup.

## Iluminación y presentación

- Noche medieval cálida: luz principal cálida de faroles y fragua, relleno frío azulado de luna, rim light que separa la silueta del fondo.
- Fondo oscuro de juego en toda presentación; nunca fondo blanco ni gris de estudio.
- Sombras suaves con oclusión ambiental; brillos especulares visibles en metal y gemas.
- Toda pieza se juzga en cámara isométrica de juego y también de cerca: debe leerse en ambas.

## Personajes y equipo por capas

- Cuerpo con ropa por defecto de clase; set, alas, arma y escudo como ítems separados equipables (corrección 17-dic).
- Cada tier sube ornamento y brillo: base sobrio → evolución 1 reforzado con alas medianas → épico ornamentado, alas enormes, arma luminosa.
- Caras, pelo, barba, orejas, colmillos y mascotas (lobo, cuervo) con detalle, no masas.

## Mapas

- 8 mapas 256×256, uno por bioma, con la plaza capital como referencia de acabado: adoquín con textura, edificios de piedra con tejas, faroles cálidos, puestos y props con desgaste.
- Cada bioma con su paleta e iluminación, dentro de la misma familia oscura y saturada.

## Rol de Sculta

- Sculta **solo aporta geometría base** de props, arquitectura y armas rígidas. Su salida cruda (colores planos, sin textura) **nunca se muestra como pieza Dripus**.
- Toda pieza Sculta exige pasada de arte antes de presentarse: materiales metálicos/piedra con textura procedural o pintada, desgaste, gemas con emisión, iluminación cálida nocturna y fondo oscuro de juego.
- Personajes, monstruos, NPC, alas y animaciones siguen en Blender (Sculta no hace rig ni animación).

## Criterio de aceptación visual

Una pieza está en dirección si, puesta junto al mockup del usuario:

1. Comparte familia de silueta, ornamento y brillo.
2. No se lee pixelart, caja ni low-poly plano.
3. Tiene textura/desgaste en todas sus superficies.
4. Se lee en isometría y de cerca, con fondo oscuro y luz cálida.

Si falla cualquiera, se rehace la pasada de arte antes de mostrarla como avance.
