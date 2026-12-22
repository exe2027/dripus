# Suelos cuadrados corregidos — 8 mapas (2026-12-22)

![Antes/después](sandbox://workspace/openmu-test/mapas-nuevos-20261222/suelos-v3/hoja-suelos-antes-despues.jpg)
![8 mapas después](sandbox://workspace/openmu-test/mapas-nuevos-20261222/suelos-v3/hoja-8-mapas-suelos.jpg)

## Causa (verificada en código y captura)
El suelo es grilla de tiles 256×256 con capa1 (tipo), capa2 y alpha por
vértice (`ZzzLodTerrain.cpp`: alpha interpolado, textura repite cada
4 baldosas con tile 256). Se leía cuadrado por: (1) bordes capa1 en
escalera sin mezcla, (2) alpha de detalle por umbral de ruido = diamantes
por tile (Islas), (3) damero literal dungeon_floor/dungeon_floor2 en
Mazmorra, (4) slots tallados oscuros (stone_light/shrine) = banda
verde-azul en Capital/Islas, (5) repetición de textura cada 4 baldosas.

## Aplicado permanente (3 copias Data, 128 archivos, sha verificados 0 fallos)
- **Texturas 112 Tile\*.OZJ a 512×512**: 4 variantes 256 (giro/espejo de la
  v2 sin costura, bordes continuos) → repetición cada 8 baldosas;
  aplanado de baja frecuencia, juntas suavizadas, pincelada fbm periódica
  hand-painted, +14% brillo medio (la mezcla oscurecía). Recolor piedra
  cálida en stone_light/shrine, temple/city_teal suavizados, coral y
  runas boss menos neón.
- **EncTerrain.map ×8 rehechos**: capa2/alpha por campo de pesos
  (one-hot desenfocado σ1.15 + deformación por ruido ±2.5 tiles = bordes
  ondulados orgánicos, alpha máx 0.88, lava 0.55, agua sin mezcla);
  interior con variante hermana (grass↔grass_dark, snow↔snow_shadow…)
  alpha de ruido suave máx 0.22 sin diamantes; capa1 desruidada en
  tiles aislados/damero (851–3.356 por mapa, nunca agua/lava/madera).
  Borde mezclado 27–45% de tiles por mapa, alpha medio 0.07–0.12.
- **TerrainLight ×8**: desenfoque + moteado fbm ±7%, media conservada.
- Respaldo previo y manifiesto sha: `suelos-v3/respaldo/`,
  `suelos-v3/manifiesto-suelos-v3.json`; script reproducible
  `suelos-v3/aplicar_suelos_v3.py` (idempotente desde respaldo).
- Props: no se añadieron objetos nuevos (riesgo de slot); los existentes
  ya cubren plaza/aldeas. Sin assets Webzen nuevos.

## Validación cliente real
16 capturas en `capturas-suelos/` (8 mapas + minimapa Tab), mismas vistas
que `capturas/`; hoja antes/después revisada imagen por imagen. BD
restaurada (hash igual, posición 150,215), cliente/servidor detenidos.
Verificado en captura: banda verde Capital fuera (piedra cálida), zigzag
y diamantes de Islas fuera (pasto continuo, camino de piedra gris),
damero Mazmorra fuera, bordes nieve/pasto/arena mezclados sin escalera.

## Honesto / pendiente
- Cumbres aún muestra franjas rectas nieve/hielo (son terrazas/caminos del
  diseño, no damero) y Selva sigue plana y oscura sin props en cuadro.
- Sumergida/Volcán/Mazmorra oscuros: es luz de escena, no suelo; el
  patrón tallado de Sumergida aún se repite aunque suavizado.
- Adoquín Capital/Mazmorra repite motivo cada 8 baldosas (antes 4);
  romperlo del todo exige textura fuente nueva por slot, no variantes.
