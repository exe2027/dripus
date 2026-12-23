# DRIPUS — Identidad visual completa: planificación extensa y lluvia de ideas

Orden del dueño (Sebastián, 2026-12-19): Muse hace las imágenes, las recorta y las convierte;
todo más definido y detallado para que no se parezca a MU. Esto es la identidad del juego,
por eso la planificación es extensa. Complementa CONTINUAR-CON-OPENCODE.md y PLAN-IMAGENES-DRIPUS.md.
Norte visual aprobado por Sebastián («me encantó», 2026-12-19): referencias 06–16 en
workspace/your_files/dripus-mapa/referencias/ (interfaz completa, piezas, inventario, stats,
barra inferior, login, selección, minimapa/chat/tienda, plaza ordenada, texturas definidas).

## 1. Idea central de identidad (la frase que manda)
**Dripus es dark fantasy medieval de piedra, hierro y fuego**: ciudades de pizarra oscura con
faroles cálidos, estandartes rojos, latón antiguo y pergamino; fuera de la ciudad, mundo hostil
de ruinas, niebla y brasas. Todo lo que se ve tiene que poder describirse con esa frase.
Si una pieza parece de otro juego (brillante, limpia, anime, sci-fi, MU clásico), no entra.

## 2. Paleta y materiales (cerrados, no se improvisan)
- Base: pizarra casi negra azulada, piedra gris oscura, hierro forjado, madera oscura.
- Acentos: latón/dorado viejo (marcos, bordes, títulos), rojo sangre (estandartes, vida),
  azul profundo (maná, noche), ámbar de farol (luz cálida), verde musgo apagado (naturaleza).
- Rareza: gris común, verde, azul, morado, dorado legendario. Siempre el mismo código en
  inventario, suelo (loot), nombres y tienda.
- Materiales con textura definida: adoquín con relieve, piedra con grietas y musgo, madera con
  vetas, teja, cuero cosido, metal con filos gastados, tela de estandarte con desgarros.
- Prohibido: colores planos saturados tipo MU clásico, brillo plástico, neón, blanco quemado.

## 3. Regla de definición (que no se vea básico ni pixel art)
- Texturas nuevas grandes (mínimo 2× y objetivo 4× el tamaño original cuando el cliente lo acepte,
  a verificar por categoría en el piloto), detalle pintado en **formas grandes** que se lea a
  distancia de juego: bordes marcados, contraste local, sombras pintadas suaves.
- Nada de detalle fino que a distancia se vuelva ruido/pixel art (lección Shadow Knight V3).
- Filtrado suave y render a resolución alta en el cliente: sin eso, la textura definida se pierde.
  Verificación obligatoria con captura antes/después a igual cámara.
- Cada textura se juzga en cliente real, cerca y lejos, frente y espalda. La lámina bonita no basta.

## 4. Lluvia de ideas por frente (todo lo que forma la identidad)

### 4.1 Entrada al juego
- Logo DRIPUS dorado gótico con gota de sangre/brasas, sobre catedral oscura y fogata.
- Login con panel de pizarra/latón, selector de realms con nombre propio, fondo animado si se puede
  (brasas subiendo, niebla, faroles titilando) o imagen fija de alta definición.
- Pantalla de carga por mapa: arte propio de cada zona con su nombre y una frase de lore corta.
- Selección de héroe: plaza de piedra, pedestales, las 7 clases con su identidad, tarjetas con
  nombre/clase/nivel en español, botones Crear/Borrar/Entrar. Nada de nombres de plantilla.

### 4.2 Interfaz en juego (ya aprobada en objetivo)
- Barra inferior: orbes vida/maná con marco ornamentado, hotbar con iconos pintados por poder,
  pociones con conteo, experiencia dorada, botones circulares de menú con iconos propios.
- Inventario: equipo por siluetas, cuadrícula con rareza, monedas, peso, ordenar/organizar,
  tooltip de ítem en pergamino oscuro con stats y rareza.
- Stats: retrato de la clase, barras, stats con iconos, puntos por asignar, defensa/daño/crítico.
- Minimapa circular con marco dorado, mapa dibujado de la zona, marcadores de tienda/herrería/
  baúl/puertas, coordenadas y nombre de zona en español.
- Chat semitransparente con pestañas (general, grupo, clan, comercio, sistema) y colores por canal.
- Ventanas: tienda, baúl, herrería/mejora (+0 a +13 con brillo desde +9), grupo, clan, misiones en
  pergamino con sello, árbol de poderes con nodos encendidos, mapa grande, opciones, ayuda.
- Cursores góticos por acción (normal, atacar, recoger, hablar, prohibido), iconos de buff/debuff,
  barra de vida de monstruo/jefe con nombre propio, números de daño con estilo propio.
- Tipografía: títulos góticos dorados, texto legible claro sobre oscuro, todo en español.

### 4.3 Personajes (7 clases, máscaras sobre el cuerpo plantilla)
- Identidad por textura: cara, piel, pelo/barba, ropa base y paleta por clase; capas separadas
  siempre (cuerpo, casco, pecho, pantalón, guantes, botas, arma, escudo, alas ítem, mascota ítem).
- Shadow Knight: acero oscuro y rojo sangre. Dark Sage: túnica violeta/negra, runas.
  Elf Huntress: verde bosque y cuero claro, orejas pintadas. Ice Knight: azul hielo y plata.
  Viking: pieles, barba, cuero y bronce, lobo mascota. Orc Brute: piel verde grisácea, mohawk,
  colmillos pintados, tribal oscuro (comparte cuerpo grande con Viking, imágenes distintas).
  Witch: negro y morado, cuervo mascota.
- Evoluciones se notan: ropa/armadura base más imponente por etapa, sin perder la cara de la clase.
- Sets: 105 sets multicolor con casco; cada set con silueta de color propia y brillo por mejora.
  Iconos de ítem pintados en el mismo estilo, fondo oscuro, borde de rareza.

### 4.4 Mapas (que no se vean cuadrados ni desordenados)
- Diseño antes que objetos: plaza con forma, caminos curvos pintados en el suelo que guían,
  bordes irregulares (muros bajos, rocas, río, acantilados) que disimulan la grilla 256×256.
- Zonas claras por mapa: segura compacta con tiendas/herrería/baúl, bandas de caza por nivel con
  bordes naturales (puentes, pasos, escaleras, portones), jefe/ruina como hito visual.
- Suelos con textura definida por tema: adoquín de ciudad, tierra y hierba oscura, nieve, arena,
  piedra de mazmorra, suelo volcánico; transiciones suaves, sin parches de colores mezclados.
- Objetos alineados y con sentido: puestos de mercado en fila, faroles siguiendo el camino,
  estandartes en la plaza, barriles/cajas junto a tiendas, árboles y maceteros en bordes.
  Nada flotando, nada atravesado, nada suelto sin función.
- Luz y ambiente por mapa: faroles cálidos en ciudad, niebla y brasas fuera, cielo/fondo propio,
  partículas si el cliente lo permite (brasas, nieve, polvo).
- Los 8 mapas con identidad propia y nombre Dripus; minimapa dibujado a juego con cada uno.

### 4.5 Monstruos, NPC y jefes
- Repintado sobre patrón de cada monstruo a paleta Dripus, ojos y rasgos marcados, variantes por
  banda de nivel (mismo linaje, color/armadura más temible). Jefes con arte héroe y barra propia.
- NPC con ropa de oficio (herrero, vendedora, guardia, anciano de misiones) y nombre en español.
- Loot en el suelo con brillo por rareza y nombre flotante en el color de rareza.

### 4.6 Efectos, poderes y sonido visual
- Iconos de los 10 poderes por clase + árbol maestro, pintados, fondo oscuro, borde de clase.
- Efectos en el mundo a paleta propia: fuego ámbar, hielo azul, sangre, sombras violetas;
  nada de efectos brillantes genéricos de plantilla sin repintar.
- Subida de nivel, mejora de ítem y muerte con identidad propia (luz dorada, brasas, pantalla oscura).

### 4.7 Textos y nombres
- Todo en español y con nombres Dripus: clases, mapas, monstruos, ítems, misiones, botones,
  mensajes del sistema («entró al juego», no «entered the game»). Cero restos de plantilla.

## 5. Reparto y método (quién hace qué)
- **Muse**: pinta todas las imágenes héroe y de identidad, las recorta y convierte a PNG con
  transparencia/tamaño exacto; Flow MCP solo volumen repetitivo en tandas ≤50 si el piloto valida.
- **OpenCode (DeepSeek gratis, tareas acotadas)**: instala en el cliente de Sebastián, conecta cada
  pieza, ajusta filtrado/render, captura en cliente real, una pantalla/zona por vez con reporte.
- **Sebastián**: juzga cada captura. Sin su sí, no se replica en masa.
- Método por pieza: patrón real extraído → repintado Muse → recorte/conversión Muse →
  montaje OpenCode → captura real cerca/lejos → juicio → inventario % actualizado → commit/push.

## 6. Orden de construcción (identidad visible primero)
1. Auditoría pantalla por pantalla de lo que hay hoy en el cliente local (en curso).
2. Interfaz completa: barra inferior, inventario, stats, minimapa, chat (objetivo ya aprobado).
3. Entrada: login, carga, selección de héroe.
4. Piloto Orc Brute + Viking mismo cuerpo (valida máscaras y definición en personaje).
5. Las 7 clases y evoluciones; sets e iconos por tandas.
6. Mapa principal ordenado y definido (plaza primero, después bandas y ruina).
7. Monstruos/NPC/jefes, efectos/poderes, textos completos.
8. Los otros 7 mapas con el molde validado; inventario 100% y pasada final pantalla por pantalla.

## 6.1 Ajustes tras revisión goldfish (2026-12-19)
- **Piloto de montaje de interfaz primero**: una sola pantalla (barra inferior) montada y capturada
  antes/después valida formato, tamaño, filtrado y rendimiento antes de replicar el resto.
  Igual que el piloto orco valida las máscaras. Sin pilotos aprobados no hay masa.
- **Imagen vs código**: cada frente se marca en el inventario como solo-imagen o requiere-código
  (fondo animado, partículas, cursores por acción, tooltip, mapa grande). Lo que exige código lo
  programa OpenCode en tareas acotadas o se reduce a imagen fija si se atasca.
- **Tamaños con límite**: 2× por defecto; 4× solo si el piloto demuestra que el cliente lo acepta
  sin perder rendimiento (captura + fluidez en el PC de Sebastián). Si no, se queda en 2× definido.
- **Idioma en pantalla**: interfaz y textos en español; nombres de clase/mapa propios de Dripus
  se quedan como están cerrados (Shadow Knight, Orc Brute, Cinderhaven) por ser nombres propios.
- **Color de set vs rareza**: el set manda en el cuerpo; la rareza manda en borde de slot, nombre
  y brillo de loot. No compiten porque viven en capas distintas.
- **Checklist medible por pantalla**: paleta correcta, tipografía, rareza consistente, definición
  cerca/lejos, cero texto de plantilla, cero objetos flotando/atrasados, captura antes/después.
  «Se reconoce Dripus» se juzga contra esa lista, no a ojo suelto.
- **Alcance con conteo**: el inventario del Frente 0 da el número real por categoría antes de
  comprometer plazos; el orden se ajusta a ese conteo y al rendimiento medido de la primera tanda.
- **Respaldo probado** antes de montar cada tanda y material derivado: imágenes propias y evidencia
  al repo; patrones originales de plantilla solo locales.

## 7. Criterios de aceptación (qué es «quedó bien»)
- En captura real se reconoce Dripus sin leer el nombre: paleta, marcos, orbes, plaza y personaje
  hablan el mismo idioma visual. Nada recuerda a MU a primera vista.
- Definición: a distancia de juego se leen bordes y materiales; de cerca no se pixela ni se borronea.
- Orden: caminos, zonas y objetos tienen sentido; nada cuadrado/desordenado a la vista.
- Consistencia: la misma rareza, el mismo dorado y la misma tipografía en todas las pantallas.
- Si una pieza no cumple, se corrige la imagen o el montaje; no se declara lista por informe.

## Estilo hand-painted aprobado (2026-12-23)

Sebastián comparó la textura actual de placas de acero oscuro con oro contra una piloto más hand-painted y ordenó usar el estilo de la piloto.

- Referencia visual: `cliente-overlay/tema-interfaz-dripus/art/texturas/placas-acero-oscuro-oro-hand-painted-piloto.png`.
- Acabado obligatorio para texturas e imágenes nuevas de mundo, personajes, sets, monstruos y props: pincelada visible y segura, formas grandes simplificadas, luces y sombras pintadas y estilizadas, biseles exagerados, poco ruido fotográfico, nada de fotorrealismo.
- Las texturas hechas antes del 2026-12-23 quedan como estilo anterior, no finales: se repintan por tandas en este acabado, empezando por lo más visible (suelos/muros de la plaza y materiales de sets).
- La interfaz aprobada mantiene su diseño piedra/oro/rubí y su distribución; si se repinta, debe quedar coherente con este acabado.
- Nada de esto cuenta como montado sin captura del cliente real y juicio de Sebastián.
