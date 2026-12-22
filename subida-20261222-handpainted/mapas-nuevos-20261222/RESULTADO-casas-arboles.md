# Casas/árboles/fuente visibles por mapa (2026-12-22)

![Hoja casas y árboles](sandbox://workspace/openmu-test/mapas-nuevos-20261222/hoja-casas-arboles.jpg)

## Diagnóstico (por qué no se veía ninguna casa ni árbol)
- Los objetos existían y cargaban (EncTerrain.obj: Capital 1.641, Cumbres
  1.058, Sumergida 2.123, Selva 1.337, Desierto 2.416, Islas 268, Volcán
  1.271, Mazmorra 1.733), pero las capturas se tomaban en el centro vacío
  de cada plaza/aldea: las 12 casas de Capital forman anillo en
  x107–149/y99–137 y el encuadre en (128,126) solo cubre ~±6 baldosas.
- Islas: el punto de captura (128,212) no tenía ningún objeto a menos de
  15 baldosas (objetos del mapa en x24–101, y18–188).
- Aldeas de los otros 7 mapas sin casas diseñadas (plantilla podada).
- No era textura/alfa: era encuadre + falta de población en el centro.

## Corrección aplicada (permanente, 2 copias Data)
- `poblar_casas_arboles.py`: agrega registros a `EncTerrain{w}.obj` en el
  centro de ciudad de cada mapa: 2 casas (±5,-3), fuente (0,-2) y
  4 árboles (esquinas), escala reducida para no tapar al jugador.
  Capital usa tipos propios 115/116 + árboles 0–2; los otros 7 usan
  slots 155–159 con House01/House02/Waterspout01/Tree01/Tree02 de
  Object1 copiados con sus texturas (ya hand-painted v2/sin-MU).
- Aplicado en `MuMain/src/bin/Data` (cliente-run enlaza ahí) y
  `MuMain/out/.../Release/Data`. Respaldo de los .obj originales en
  `respaldo-casas-arboles/`, manifiesto `manifiesto-casas-arboles.json`.
- Altura Z por mediana de objetos vecinos (un objeto de Selva con
  z=1202 dejaba la primera versión flotando invisible; corregido).

## Verificación en cliente real
- Capturas 1280×720 en `capturas-casas/` (8 mapas + minimapa),
  hoja `hoja-casas-arboles.jpg` revisada imagen por imagen:
  casa y árbol en cuadro en Capital, Cumbres, Sumergida, Desierto,
  Islas, Volcán y Mazmorra; en Selva se ve la fuente y borde de casa.
  La fuente (dragón) se lee en Cumbres/Sumergida/Selva/Volcán/Mazmorra.
- BD restaurada (hash igual, posición 150,215), cliente/servidor detenidos.

## Honesto / pendiente
- La casa se lee como caja de techo plano: es geometría plantilla
  House01/02 con textura hand-painted, no casa nueva por bioma.
  Modelo de casa propio por bioma = frente modelos.
- Sin colisión nueva: no se tocaron atributos .att, se puede caminar
  a través de las casas agregadas.
- Población es del centro de ciudad; el resto de cada mapa sigue como
  estaba (objetos plantilla repintados).
