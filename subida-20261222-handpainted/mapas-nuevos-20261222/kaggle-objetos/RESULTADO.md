# Objetos de mapa para Kaggle — resultado (2026-12-22)

![Hoja completa 64](sandbox://workspace/openmu-test/mapas-nuevos-20261222/kaggle-objetos/hoja-completa-64.jpg)
![Piloto casa Capital](sandbox://workspace/openmu-test/mapas-nuevos-20261222/kaggle-objetos/piloto/capital-casa-01.jpg)

## Hecho
- **64/64 imágenes** objeto solo, fondo gris plano, vista 3/4 elevada,
  hand-painted: 8 biomas (capital, cumbres, sumergida, selva, desierto,
  islas, volcan, mazmorra) × 8 tipos (casa-01, casa-02, arbol-01, arbol-02,
  fuente, estatua, prop-01, prop-02). Hojas 2×2 por bioma en `hojas/`,
  PNG individuales 1024×1024 en `imagenes/<bioma>-<tipo>.png`.
- **QA automática 64/64** (`qa-64.json`): 1024×1024, fondo ≈#808080
  (7 imágenes normalizadas de 135–136 a 128), margen mínimo 12 px
  (`selva-arbol-01`), cobertura de silueta 0,11–0,47, sha256 por objeto.
  Sin texto, personas, animales vivos ni suelo (las figuras son estatuas).
- **Notebook Kaggle** `dripus-objetos-mapa-kaggle.ipynb`: forma
  Hunyuan3D-2mini-turbo (steps 8, octree 380, versiones fijadas
  transformers==4.49.0/diffusers==0.32.2) + limpieza de islas con estado
  `revisar` + Hunyuan Paint difusa 2048 + post hand-painted (saturación,
  posterizado 14, delineado interior, Metallic 0 / Roughness 0.85), todo
  en Kaggle. Validado nbformat + AST de celdas y workers. Protocolo en
  `PROTOCOLO.md`.
- **Piloto casa Capital**: `MODO="piloto"` = solo `capital-casa-01`;
  zip listo `piloto/dripus-piloto-casa-capital.zip` (0,6 MB, imagen +
  catálogos). Masa: `dripus-objetos-mapa-64.zip` (36 MB, 64 PNG +
  catálogos), `MODO="masa"`, `BIOMA="todos"` o un bioma (8).

## Siguiente paso (padre/navegador, no subagente)
Subir zip piloto + notebook a Kaggle (GPU T4, Run All), descargar
`dripus-objetos-mapa-piloto-glb-pintado.zip`, hoja
diseño|frente|perfil|espalda de `capital-casa-01` y aprobación del usuario
antes de cualquier masa. Ojo: 1 sola sesión GPU simultánea en Kaggle;
si la ropa sola está corriendo, esto espera.

## Defectos honestos menores
- Luz no 100% albedo plana: sombreado suave hand-painted y brillos
  ámbar/lava/cristal algo emisivos en varias piezas.
- Props pegados a la base en algunas casas (barriles/cajas en
  `capital-casa-02`, macetas en `desierto-casa-01`): en malla pueden
  quedar como componentes separados (el notebook los marca `revisar`).
- Islas: roquitas flotantes decorativas sueltas en fuente/estatua/props;
  `islas-prop-02` globo + bomba son dos piezas separadas.
- Márgenes justos (12–24 px): `selva-arbol-01`, `selva-casa-02`,
  `islas-casa-02`, `islas-estatua`, `islas-prop-02`. Completos, no truncados.
- Estatuas de volcán/mazmorra leen muy «personaje» aunque van sobre pedestal.
- `desierto-arbol-01`: base del tronco de palmera con corte visible.
- Sin rig, colisión ni montaje en cliente todavía: eso es frente aparte
  tras aprobar el piloto (escala, apoyo por bbox_min, `.att`, captura).
