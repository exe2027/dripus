# Dripus — Monstruos + Jefes (80/80)

## Entregado
- **80/80 PNG 1024×1024** en `imagenes/`: por mapa 8 normales (`<mapa>-monstruo-01..08.png`) + 2 jefes (`<mapa>-jefe-01/02.png`), 8 mapas × 10.
- Mapas: Capital/Valle (nv 1–25), Cumbres Heladas (20–45), Ciudad Sumergida (40–65), Selva Oscura (60–85), Desierto Ceniza (80–105), Islas Cielo (100–134), Volcán Infernal (125–159), Mazmorra Inframundo (150–184). Niveles sugeridos crecientes en el catálogo.
- Nombres propios inventados en inglés, temática por bioma (ver `catalogo.json` / `catalogo.csv`: id, nombre, mapa, tipo, nivel_sugerido, archivo).
- `piloto/piloto-jefes-2x2.png` (jefes de Capital/Valle + Cumbres Heladas) + los 4 PNG individuales.
- `hoja-completa-80.png` (2560×2048, 10×8, una fila por mapa, jefes en columnas 9–10).
- `dripus-monstruos-80.zip` (80 PNG + catálogos + hoja completa + piloto + este archivo).
- Hojas fuente en `hojas/hoja-01..04-5x4.png` (+ webp originales).

## Método
- 4 hojas generadas con media.image_gen (2048×2048), **grid 5×4 = 20 criaturas por hoja** (2 mapas por hoja) en vez de 4×4: el límite de 4 llamadas por respuesta no permitía 5 hojas 4×4 + piloto; el piloto 2×2 se compuso desde los recortes de jefes. Desviación consciente para entregar los 80.
- Prompt por hoja: criatura sola completa 3/4, sin personaje/suelo/escena/texto, fondo gris plano, luz plana hand-painted diffuse-only dark fantasy, silueta gruesa; jefes llenando su celda.
- Recorte PIL/scipy por componentes conectados (no por celda ciega): se conserva solo el componente de cada criatura (+ secundarios de su celda: rocas flotantes, destellos), se descarta el vecino aunque un arma cruce la celda, fondo normalizado a **#808080** exacto, criatura escalada al 92 % del lienzo (jefes 97 %).

## Verificación
- 80 archivos, todos 1024×1024, esquina = (128,128,128) en los 80. Catálogo: 64 monstruos + 16 jefes, 10 por mapa. Zip: 85 entradas.
- Inspección visual de las 4 hojas, la hoja completa y el piloto: orden correcto, sin texto, sin suelo, sin fragmentos de vecinos (salvo mota mínima junto a Zorathul).

## Defectos honestos
1. **Thalorax (ciudad-sumergida-jefe-01)**: el modelo lo dibujó saliendo de la celda; se ve cabeza y tren delantero, el cuerpo queda cortado a la derecha. No es criatura completa.
2. **Zorathul (selva-oscura-jefe-01)**: trasero/cola cortados a la derecha (tocaba a Vexalith; se partió por la frontera de celda). Queda una mota de la araña junto a su lomo.
3. **Vexalith (selva-oscura-jefe-02)**: patas extremas recortadas en los bordes de su celda original.
4. Los jefes no son sistemáticamente más grandes que los normales dentro de la hoja fuente; en su PNG individual sí ocupan más lienzo (97 % vs 92 %) y son más imponentes por diseño/corona/armas, pero la diferencia de escala es modesta.
5. Algunos normales humanoides (caballeros, momia, vampiro, reina) rozan «personaje»; son criaturas/revenants con armas, sin personaje jugador, pero conviene revisarlos si se busca bestia pura.
6. Resolución efectiva por criatura ≈ 400 px de origen escalados a 1024 (suave al ampliar); suficiente como referencia/concepto, no como textura final.
7. Estilo más «concept art pintado» que low-poly estricto en algunas piezas (dragones, reinas).
