# DRIPUS — Arreglo Islas del Cielo (18-dic-2026)

## Causa y arreglo
- El cliente excluía el mapa 10 (WD_10HEAVEN) del render de terreno en
  `MuMain/src/source/Scenes/MainScene.cpp` (`RenderGameWorldPass`).
  Se quitó esa exclusión (queda solo el guard `WorldActive != -1`); no se
  tocaron las reglas de alas/vuelo (`EquipmentRestrictions` sigue exigiendo
  alas en ese mundo).
- Recompilación incremental Release OK (12/12, checks RML/RCSS y guardas en
  verde). Binario oficial `Main` actualizado; copia de captura `Main-islas`.
- Textura del slot madera de World11 (dominaba la llegada como tablones
  marrones) reemplazada por la textura de nube propia del mapa
  (`TileGround03.OZJ` → `TileWood01.OZJ`) en ambas copias de Data, con
  respaldo `TileWood01.OZJ.bak-islas`.

## Verificado en cliente real (capturas revisadas imagen por imagen)
- `capturas-islas/06-islas-llegada-nube.png`: terreno de nubes visible,
  isla de pasto, personaje con alas desplegadas, minimapa circular,
  «Bienvenido a Islas del Cielo».
- `capturas-islas/07-islas-central-nube.png`: isla central con monstruos
  atacando sobre el terreno visible.
- `capturas-islas/00-capital-entrada.png`: entrada normal a Capital, sin
  regresión visible del cambio.

## Mensajes en español (bonus)
- «testgmDk entró al juego.» ya sale en español en captura: parche binario
  UTF-8 de igual largo en `MUnique.OpenMU.GameLogic.dll` (respaldo
  `.bak-islas`). El satélite `es` no viene en la imagen; el parche es el
  arreglo local, recompilar OpenMU con resx es la vía limpia futura.
- Mensajes de entrada de eventos en BD (`config.PlugInConfiguration`,
  respaldo `PlugInConfiguration_backup_islas`): Castillo Carmesí, Plaza del
  Juicio, Castillo del Caos y Torre de la Fragua, apertura y cierre en
  español. No se vieron en vivo (dependen del horario del evento); están
  cargados porque el servidor se levantó después del cambio.

## Defectos que quedan, nombrados
- Nube plana y bordes de pasto en damero: se lee isla sobre nubes, no
  acabado mockup. Lluvia y remolinos heredados del mapa original siguen.
- Ticker en inglés («You can access in-game shop…») y otros avisos de
  plantilla; etiqueta Fenrir solapada con el ticker.
- Vuelo: alas visibles y requisito intacto por código; no se probó entrar
  sin alas para ver el rechazo.

## Estado
- Solo local: servidor OpenMU + Postgres en loopback corriendo, panel
  127.0.0.1:8080 HTTP 200. Cliente cerrado al terminar.
