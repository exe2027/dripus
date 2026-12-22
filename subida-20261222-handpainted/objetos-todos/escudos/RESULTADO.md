# Dripus objetos-todos — ESCUDOS (71)

## Conteo
- **71/71 PNG** en `imagenes/<set-id>-escudo.png`, todos **1024×1024**, verificados con PIL (conteo, tamaño, esquinas fondo exacto `#808080`, margen mínimo ≥8 px, sin hashes duplicados).
- Filtro desde `~/workspace/openmu-test/sets-masa/catalogo.json`: **shadow-knight 38** (23 base + 15 `shadow-knight-bk`) + **ice-knight 17** + **viking 16** = **71**.
- Objeto solo: escudo sin personaje, sin mano/brazo, sin arma, sin texto (revisado hoja por hoja y en `hoja-completa-71.jpg`). Viking = escudos redondos; shadow/ice = heater/kite/torre. Vista frontal con leve 3/4, silueta gruesa, hand-painted diffuse-only, luz plana albedo, fondo gris plano `#808080` normalizado con PIL/numpy (componente de fondo conectado al borde → 128,128,128).

## Método
- Piloto 2×2 alta calidad en `piloto/` (`piloto-2x2.webp` 2048×2048 + 4 recortes 1024 nativos: shadow-knight-08, ice-knight-10, viking-08, shadow-knight-bk-08). Validado antes de la masa: objeto solo, sin mano, margen completo.
- Masa: 5 hojas `hojas/hoja-01..05.webp` con `media.image_gen` 2048×2048 en grid 4×4 (16 por hoja: shadow 01-16 / shadow 17-23+bk 01-09 / bk 10-15+ice 01-10 / ice 11-17+viking 01-09) y hoja 05 en 4×2 2048×1024 (viking 10-16, 7 + celda vacía) para no desperdiciar resolución.
- Recorte por celda a 1024×1024 (celda nativa 512, upscale Lanczos; el piloto sí es 1024 nativo), fondo normalizado a `#808080`. Script reproducible: `procesar.py`.
- Correcciones de recorte: puntas de cuernos de shadow-15/16 invadían shadow-11/12 (limpiadas por componentes) y quedaban cortadas (15/16 re-recortados con ventana extendida + padding gris, quedan algo más chicos en cuadro); ice-17 con padding por margen inferior escaso.
- Entregables: `hoja-completa-71.jpg` (8×9 con etiqueta por set), `catalogo.json`, `catalogo.csv`, `dripus-escudos-71.zip` (imagenes + piloto + hojas + catálogos + hoja completa + este archivo). No se tocó ropa ni mapas.

## Defectos / observaciones honestas
- `shadow-knight-18`: fragmentos rubí flotantes desprendidos alrededor del escudo (único caso claro de fragmentos sueltos).
- Relieves con cara (no personaje ni mano, es relieve del escudo): `shadow-knight-22` y `shadow-knight-bk-11` calavera, `viking-05`/`viking-15` cabeza de lobo, `viking-09` casco alado, `shadow-knight-20` ojo de hielo.
- `viking-10`: el estandarte salió como banderita literal con asta sobre el escudo (no es arma, pero no es solo relieve).
- `viking-07`: colores turquesa/escarlata invertidos respecto a la paleta (marcas de garra rojas sobre turquesa).
- Sets mastery/awakened sin paleta en el catálogo fuente: se derivaron escalando la familia (más ornamento/oro/gema) según el nombre.
- Finales upscale desde celda 512 → suavidad leve frente al piloto 1024 nativo; posible halo de antialiasing de 1 px en bordes contra el gris.
