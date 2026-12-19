# DRIPUS — Biblia de identidad propia

> Orden del usuario (18-dic-2026 01:52): «Identidad propia». Dripus no puede
> parecer MU con otro nombre. Estilo ancla: MU Online original (dark fantasy,
> armaduras ornamentadas, alas enormes, isometría), con marca, símbolos y
> lenguaje propios. Referencias: mockups del usuario en `referencias/` y video
> concepto aprobado. Piezas en `identidad/`, generadas localmente con
> `identidad/generar_identidad.py`. Sin assets, nombres ni símbolos de
> MU/Webzen. Nada chileno, nada pixelart/caja/catálogo/Blender.

## 1. El mundo en una página

**Qué es Dripus.** Un reino medieval oscuro construido alrededor de una sola
gota: la **Gota de Rubí**, la primera gota de sangre de los dioses caídos,
que al tocar la piedra de la Capital le dio alas a los mortales. Todo héroe
de Dripus nace sin alas y las gana evolucionando: la gota lo marca, la
evolución lo eleva. Por eso el emblema del juego es una gota de rubí alada
y por eso las alas no se compran: se merecen.

**Tono.** Dark fantasy serio y luminoso a la vez: noche azulada, faroles
cálidos, piedra mojada, dorado envejecido, gemas que brillan. Épico sin ser
sombrío sin salida; la plaza capital es hogar, los 8 mapas son el peligro.
Lenguaje en español, directo y de crónica: «Elige a tu héroe», «¡Bienvenido
a DRIPUS!», nada de inglés decorativo en pantalla.

**Promesa al jugador.** Empiezas con tu ropa de clase y una espada modesta;
terminas con alas enormes, set ornamentado y arma luminosa que todos
reconocen en la plaza. La evolución se ve: base sin alas → alas medianas →
alas épicas. Si no se ve en pantalla, no cuenta.

**Los 8 mapas** (256×256, ya definidos): Valle de las Quests — Capital,
Cumbres Heladas, Ciudad Sumergida, Selva Oscura, Desierto de Ceniza, Islas
del Cielo, Volcán Infernal y Mazmorra del Inframundo. Cada bioma tiñe la
identidad sin romperla: misma piedra, mismo dorado, acento de color propio.

## 2. Logo principal y variantes

- **Principal** (`identidad/logo-dripus.png`, transparente): DRIPUS en
  serif display dorada con degradado de metal, gota de rubí alada sobre la
  palabra y filigrana dorada con gota pequeña bajo ella. Es la versión
  limpia y reproducible del logo del video concepto.
- **Chico** (`logo-dripus-chico.png`): mismo logo a 900 px para ventanas,
  selección y documentos.
- **Emblema solo** (`emblema-gota-rubi.png`): para estandartes, carga,
  minimapa, iconos y sello de eventos.
- **Emblema simple sin alas** (`emblema-simple.png`): tamaños pequeños
  (orbes, slots, chat), donde las alas se pierden.
- **Monocromo dorado** (`emblema-monocromo-dorado.png`): grabado en piedra,
  marca de agua, sellos y fondos.
- Reglas: nunca sobre fondo blanco de catálogo; sobre piedra noche o escena
  nocturna. Nunca estirar, nunca recolorear fuera de la paleta, nunca
  ponerle el nombre de otro juego al lado.

## 3. Emblema propio: la Gota de Rubí alada

Rombo-gota de rubí facetado dentro de marco dorado en rombo con remaches en
las puntas y alas doradas a los lados. Significado cerrado: la **gota** da
el nombre (Dripus), el **rubí** es la sangre/vida (orbe rojo), las **alas**
son la evolución, el **marco dorado** es la Capital. Aparece en: logo,
estandartes de la plaza, centro de la barra HUD, marco de ventanas, pantalla
de carga (gota que late), minimapa (norte), sello de la moneda y de las
joyas de evolución. Ningún símbolo heredado convive con ella: donde hoy haya
un logo o escudo de la plantilla, entra la Gota.

## 4. Paleta oficial

| Nombre | Código | Uso |
|---|---|---|
| Piedra noche | `#0A0D12` | fondo de ventanas y pantallas |
| Piedra panel | `#161C26` | paneles y barra HUD |
| Piedra levantada | `#232C3C` | controles y hover |
| Dorado envejecido | `#C9A227` | marcos, logo, ornamento |
| Dorado luz | `#F0D078` | títulos, selección, brillos |
| Dorado sombra | `#8A6D2F` | bordes y grabados |
| Rubí vida | `#B01A12` | orbe de vida, emblema, peligro |
| Zafiro maná | `#1449B8` | orbe de maná, magia |
| Carmesí | `#8F1D10` | botones principales, eventos |
| Pergamino | `#E8DFC8` | texto principal |
| Pergamino tenue | `#C4B896` | texto secundario |
| Ámbar farol | `#E0A83C` | avisos, luz cálida, moneda |

Acentos por clase (sobre la base oscura): caballero oscuro rubí, mago oscuro
azul-violeta, elfa blanco-verde, caballero celeste hielo, vikingo
marrón-ámbar, orco verde hueso, bruja morado. Estos códigos ya viven en el
tema de interfaz (`tokens.ini`); la biblia los declara oficiales.

## 5. Tipografía (libre, usable por el cliente)

- **Display/títulos: Cinzel** (OFL, Google Fonts) — serif romana de
  inscripción, la familia del logo del video. Respaldo ya instalado en la VM
  y usado en las piezas: **Noto Serif Display Black** (OFL).
- **Texto/interfaz: Alegreya Sans** (OFL) o **Noto Sans** (OFL) para chat,
  descripciones e inventario; legible a tamaño chico sobre piedra oscura.
- Reglas: títulos en dorado luz con sombra oscura; texto en pergamino;
  nunca tipografía pixel, nunca sans geométrica futurista, nunca texto en
  inglés salvo nombres propios del jugador.

## 6. Iconografía

- Iconos pintados con borde dorado fino y fondo de piedra oscura; el tier
  épico suma resplandor del color de la clase (ya aplicado en los 182 iconos
  de `items/`).
- Cada familia tiene silueta propia: poción = frasco con gota, joya = gema
  facetada con su color, ala = pluma/membrana, moneda = disco con la Gota
  grabada, quest = pergamino con sello de rubí, evento = estandarte.
- Prohibido: iconos planos de un color, emoji, iconos de la plantilla.

## 7. Marcos, ventanas y botones

- Ventana Dripus: piedra azul-grisácea oscura, marco dorado envejecido con
  remaches en esquinas, gota simple centrada en el borde superior, título en
  Cinzel dorado. Interior en piedra panel, nunca blanco ni gris claro.
- Botón principal (ENTRAR, ACEPTAR): placa dorada con texto serif oscuro o
  pergamino, brillo al pasar el cursor. Botón secundario: piedra con borde
  dorado sombra. Botón de peligro: carmesí.
- Campos de texto: hueco negro azulado con borde dorado fino, texto
  pergamino, cursor dorado.

## 8. HUD: orbes, barra y minimapa

- **Orbe de vida** a la izquierda: esfera rubí saturada con brillo superior,
  anillo dorado grueso ornamentado, número dentro. **Orbe de maná** a la
  derecha: igual en zafiro. Como el mockup de la plaza.
- Barra central de piedra con slots de pociones Q/W/E/R y skills 1–5 con
  marco dorado; la Gota simple marca el centro. Experiencia en verde bajo el
  centro. Chat abajo a la izquierda, translúcido piedra/dorado, sobre el
  orbe de vida sin taparlo.
- **Minimapa circular** arriba a la derecha con anillo dorado y la Gota como
  marca de norte (hoy exige documento/modelo nuevo en el cliente; queda
  definido aquí como identidad, no como hecho).

## 9. Pantallas de ingreso, selección y carga

- **Ingreso**: fondo de plaza/castillo nocturno con luna y faroles
  (`identidad/fondo-ingreso.jpg`), logo principal arriba al centro, panel de
  piedra con Cuenta/Clave y botón ENTRAR dorado. Mock de referencia:
  `identidad/mock-ingreso-identidad.jpg`. Sin escena ni logo heredados.
- **Selección**: fondo nocturno propio (`fondo-seleccion.jpg`), título
  DRIPUS + «Elige a tu héroe», las 7 clases en pedestales con alas por
  evolución, vikingo con su lobo y bruja con su cuervo, anillo dorado en el
  elegido.
- **Carga**: fondo de mapa oscurecido (`fondo-carga.jpg`), emblema al centro
  latiendo, barra dorada y un consejo de crónica en pergamino.

## 10. Nombres propios (español)

- **Moneda: Oro** (ya aplicado en el renombrado; sello con la Gota).
- **Joyas de mejora**: Bendición, Alma, Vida, Caos, Creación y Guardián
  (ya definidas en el catálogo de ítems).
- **Clases y evoluciones**: Caballero Oscuro → Caballero de la Sombra →
  Señor de la Gota; Mago Oscuro → Hechicero del Vacío → Archiduque Arcano;
  Elfa → Guardiana del Bosque → Reina de las Alas Blancas; Caballero de
  Hielo → Paladín Glacial → Campeón del Invierno Eterno; Vikingo → Señor de
  la Manada → Rey Lobo; Orco → Rompehuesos → Caudillo de la Horda; Bruja →
  Hechicera del Cuervo → Reina del Aquelarre. (Nombres de evolución
  propuestos por esta biblia; los de clase ya están en el renombrado.)
- **Eventos**: Castillo Carmesí, Plaza del Juicio, Castillo del Abismo y
  Reino Oscuro (ya en el renombrado); la invasión mayor se llama **La Caída
  de la Gota**. Servidor: **Dripus**; reinos: Reino Oscuro y Tierras Altas.

## 11. Lo que nunca se usa

- Logos, nombres, símbolos, textos, iconos, música ni sonidos de MU/Webzen
  ni de ningún otro juego. Si algo heredado se ve en pantalla, está en la
  lista de reemplazo, no en la identidad.
- Nombres de mapas, clases, ítems o eventos de la plantilla en pantalla.
- Pixelart, low-poly plano, cajas, fondo blanco de catálogo, look de
  viewport de Blender, superficies lisas de un color.
- Referencias chilenas o de cualquier país real: Dripus es medieval
  fantástico, sin banderas ni modismos locales.
- Inglés decorativo en interfaz; todo texto visible va en español.

## 12. Piezas entregadas y estado de aplicación

En `identidad/`: logo principal y chico transparentes, emblema alado,
simple y monocromo, fondos de ingreso/selección/carga 1920×1080, mock de
ingreso con identidad aplicada y hoja de identidad para celular comparada
con el mockup y el video (`hoja-identidad-dripus.png`).

**Aplicación al tema de interfaz:** el frente de pasada de arte estaba
modificando el tema `dripus` en el mismo momento (arte de login/selección
generado minutos antes), así que **no se tocó el tema para no chocar**. Las
piezas quedan listas en `identidad/` para que ese frente las aplique:
logo → `art/logo-dripus`, fondo ingreso → `art/bg-login`, fondo selección →
`art/bg-seleccion`, emblema → marcos/orbes/carga. La paleta de esta biblia
ya coincide con `tokens.ini`, así que aplicar es cambiar arte, no colores.

## Actualización 2026-12-18 — piezas pegadas al mockup (v2)
Corrección del usuario «Apegate al mockup»: las piezas planas v1 quedaron reemplazadas. Logo principal y emblema Gota de Rubí alada rehacer en arte pintado ornamentado dorado con filigrana y letras con puntas, al nivel del logo del video concepto; emblema con alas de plumas claras legibles a tamaño chico. Mocks de ingreso y HUD/plaza compuestos desde las anclas propias del video (plaza nocturna, panel de piedra, ENTRAR dorado, orbes rojo/azul con marco ornamentado, minimapa circular, chat en español). Comparación lado a lado en identidad/comparacion-mockup-vs-identidad.png. Paleta y nombres sin cambios.
