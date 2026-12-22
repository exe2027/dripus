# Dripus — Objetos de mapa EXTRA (64)

**Resultado: 64/64** — 8 tipos nuevos × 8 biomas, sin duplicar los mapas64 anteriores
(casa01/02, arbol01/02, fuente, estatua, prop01/02 por bioma).

- **Tipos:** puente, puerta-portal, cofre, barril-caja, farola-antorcha, valla-muro, altar-pozo, cristal-roca
- **Biomas:** capital, cumbres, sumergida, selva, desierto, islas, volcan, mazmorra
- **Formato:** PNG 1024×1024 en `imagenes/<bioma>-<tipo>.png`, objeto solo, vista 3/4 elevada,
  fondo gris plano **#808080** (normalizado con PIL, flood-fill desde bordes), luz plana,
  hand-painted diffuse-only, sin texto, sin personas, sin suelo.
- **Generación:** 4 hojas 4×4 con `media.image_gen` (2048×2048, 2 biomas por hoja, en `hojas/`),
  recorte por celda 512→1024. La hoja 1 (capital+cumbres) se validó primero como piloto;
  el piloto 2×2 de capital (puente, puerta-portal, cofre, barril-caja) quedó en `piloto/`
  (`piloto-capital-2x2.png` + los 4 PNG individuales).
- **Hoja completa:** `hoja-completa-64.png` (8×8: filas = biomas en el orden de arriba,
  columnas = tipos en el orden de arriba).
- **Catálogo:** `catalogo.json` / `catalogo.csv` (64 filas: id, bioma, tipo, archivo, hoja,
  fila/columna, tema, descripción, defectos).
- **Zip:** `dripus-mapa-extra-64.zip` (imagenes + piloto + hojas + hoja completa + catálogos + este archivo).
- **Script reproducible:** `procesar.py` (recorte + normalización de fondo + catálogo + hoja completa).

## Verificación
- 64/64 archivos presentes, 1024×1024 RGB, esquinas exactamente (128,128,128) = #808080.
- Revisión visual de las 4 hojas: los 64 objetos están completos dentro de su celda,
  diferenciados por bioma, sin texto legible, sin personas y sin suelo/escenario.

## Defectos / observaciones (menores, ninguno bloqueante)
- `capital-altar-pozo`, `cumbres-altar-pozo`: glifos tallados abstractos en el frente (sin texto legible).
- `sumergida-farola-antorcha`: farola con forma de caballito de mar (estatua, no persona).
- `selva-valla-muro`: talla abstracta en un pilar que recuerda un numeral (sin texto legible).
- `desierto-barril-caja`: incluye ánfora de terracota además de barril y caja; paño con greca abstracta.
- `islas-barril-caja`: marca de calavera pintada en el barril. `islas-cofre`: estrellas de mar decorativas.
- `volcan-puente`: tramo plano tipo plataforma, arco poco marcado.
- `volcan-farola-antorcha`: formato brasero-antorcha en vez de farola cerrada.
- `mazmorra-barril-caja`: calavera decorativa sobre la caja.
- `mazmorra-cristal-roca`: huesos/costillar decorativos en la base.
- Resto (53): ninguno visible.
- Nota técnica: cada recorte proviene de una celda de 512×512 escalada a 1024 (LANCZOS);
  el detalle fino es el de la hoja 2048, no detalle nativo 1024 por objeto.
