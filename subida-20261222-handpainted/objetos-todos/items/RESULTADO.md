# Dripus — Items (80/80)

**Estado: 80/80 generados, recortados y verificados visualmente hoja por hoja + hoja completa.**

## Entrega
- `imagenes/` — 80 PNG 1024×1024, objeto solo centrado, fondo plano `#808080` exacto (esquinas verificadas por script), luz plana, hand-painted diffuse-only, sin texto ni manos.
  - `evento-01..24.png` (24): trofeo, caja evento, llave dorada evento, moneda evento, huevo dorado, calabaza, árbol navidad mini, corazón, estrella caída, medalla, corona evento, cofre tesoro, mapa tesoro, brújula, reloj arena, gema aniversario, pastel, caja fuegos artificiales, banderín, tambor festival, máscara carnaval, linterna festival, copo cristal, sol mini.
  - `joyas-01..16.png` (16): anillos rubí/zafiro/esmeralda/amatista/topacio/diamante, collares rubí/zafiro/esmeralda/perlas/amatista, pendientes rubí/zafiro/esmeralda/perla/diamante (par por imagen).
  - `pociones-01..16.png` (16): vida pequeña/mediana/grande, maná pequeña/mediana/grande, antídoto, velocidad, fuerza, defensa, experiencia, resurrección, invisibilidad, regeneración, sabiduría, elixir restauración total.
  - `materiales-01..24.png` (24): lingotes cobre/hierro/plata/oro, rubí/zafiro/esmeralda/amatista brutos, cuero, hueso, escama dragón, pluma, hierbas roja/azul/dorada, llaves bronce/plata/oro, libro hechizos, gema bendición, gema alma, gema caos, gema creación, piedra reset.
- `piloto/piloto-2x2.png` + `piloto-01..04.png` — piloto 2×2 (trofeo, caja, llave dorada, moneda), armado desde los recortes finales.
- `hoja-completa-80.png` — los 80 en grilla 8×10.
- `hojas/hoja-01..04.png` — hojas generadas 2048×2048 con fondo normalizado (+ `.webp` originales).
- `catalogo.json` / `catalogo.csv` — 80 filas: id, categoría, nombre, archivo, hoja, fila, columna.
- `dripus-items-80.zip` — todo lo anterior.
- `procesar.py` — recorte + normalización de fondo reproducible.

## Método y desviaciones (honestas)
- Límite de 4 llamadas `media.image_gen` por respuesta: en vez de hojas 4×4 (5 hojas + piloto = 6 llamadas) se hicieron **4 hojas de 5×4 = 20 objetos** (2048×2048). Resultado final idéntico en conteo: 80 PNG 1024. El piloto 2×2 se armó desde recortes, no con llamada extra.
- La lista de materiales sumaba **28** ítems para una categoría de 24 (total habría sido 84). Para cerrar en 80 se omitieron 4 genéricos/duplicados: **tela, madera, pergamino y montón de monedas de oro** (ya hay moneda de evento y mapa/pergamino). Si se quieren, es una hoja extra de 4.
- Recorte PIL: celda → detección de objeto vs fondo → centrado en lienzo 1024 `#808080` con escala uniforme ×1,9 (conserva tamaños relativos, p. ej. pociones). Normalización: píxeles gris neutro 115–145 → `#808080` exacto. Astillas de objetos vecinos que cruzaban celda eliminadas por componentes conexas.

## Defectos conocidos (menores, ninguno bloqueante)
- `evento-21` máscara: borde derecho levemente recortado por el límite de celda en la hoja.
- `evento-22` linterna: borla inferior con corte plano leve (límite de celda).
- Pociones pequeña vs mediana: diferencia de tamaño sutil; se distinguen por forma/adorno (la grande lleva cruz/ornamento dorado).
- `pociones-10` defensa: frasco-escudo opaco, no se ve líquido. `pociones-13` invisibilidad: lleva fantasma visible (lectura de icono, intencional).
- Objetos grises/plateados (lingote plata/hierro, piedra reset, anillos plata): la normalización aplana levemente los medios tonos grises cercanos al fondo.
- Resolución efectiva por objeto ≈ 410×512 de origen escalado a 1024: nítido como icono, no es detalle 1024 nativo.
- Mapa del tesoro lleva X y ruta punteada (sin texto); brújula con marcas cardinales sin letras.
