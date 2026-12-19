# DRIPUS — Plaza Capital nocturna (18-dic-2026)

Solo datos, sin tocar código. Script idempotente `plaza_nocturna.py`,
respaldo en `respaldo-antes-plaza-nocturna/`, capturas en
`capturas-plaza-nocturna/` validadas imagen por imagen contra
`referencias/ciudad-plaza-ui.jpg`.

## Qué cambió (ambas copias de Data, World1)

- `TerrainLight.OZJ`: noche azulada en todo el mapa Capital + charcos
  cálidos gaussianos en 20 faroles, fragua (naranja fuerte), puesto de
  pociones y ventanas de casas; brillo frío en la fuente.
- Adoquines/caminos (`TileGround01/02/03`) teñidos azul noche.
- `EncTerrain1.obj`: pozo rústico (106) → **fuente de piedra Waterspout
  (105)** escala 1.15; +4 faroles anillo interior, FireLight en fragua,
  Light sobre fuente, velas en pociones/fragua. 1554 → 1565 objetos.
- `Data/Render/Look.json` mapa 0: mood nocturno (base 0.34, figures 0.52,
  background 0.34, sun 0.22, shadeCool 0.55, dynamicGain 2.2).
- `config.ini` cliente: `Look=Enhanced` + EnhancedLighting/DynamicLights/
  LightMood/PostProcessing/Bloom=1, Sunlight=0. **Clave**: en Classic el
  mood se ignora y la plaza seguía de día pese al lightmap oscuro.

## Verificado en cliente real

Login testgm → Capital, 3 capturas (fuente, fragua/pociones, general) +
comparación lado a lado `comparacion-mockup-vs-plaza.jpg`. Se ve: adoquín
azul noche, charcos cálidos, fuente de piedra con agua y chorro, fragua
encendida arriba a la izquierda, candelabros, minimapa circular, orbes.
Cliente cerrado al terminar; servidor/Postgres locales intactos, nada expuesto.

## Defectos que quedan

1. Más oscura y vacía que el mockup: casas del anillo fuera de encuadre,
   sin puestos techados con botellas ni estandartes; NPC/puesto de pociones
   apenas se leen en los bordes.
2. Fuente con textura moteada tipo leopardo y roca central gris; agua oscura,
   no azul luminosa como el mockup.
3. Banda diagonal de camino cálido cruza la plaza (heredada del diseño).
4. Sin niebla ni brasas visibles; personaje de captura con glow +15 quema.
5. Minimapa sigue con colores de día; etiqueta Fenrir solapada arriba.
