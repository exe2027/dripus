# Inventario de cambios de código cliente propios (Dripus)

Base: MuMain commit `3c9b5483022d6d5ecc62f0911b60b049540f0390`
(2026-12-18). MuMain es fork de fuentes filtradas Season 5.2, **sin
licencia**: este respaldo NO copia su fuente completa ni su `Data/` de
Webzen. Solo va el parche de nuestros cambios
(`parche-dripus-cliente.patch`, 25 archivos, +596/-57, contexto mínimo
-U1) para reaplicarlo sobre un clon original obtenido por el dueño.

Verificado: `git apply --check` y aplicación completa del parche sobre
archivos limpios del commit base en carpeta temporal = OK.

## Cómo reaplicar (Gemini/Antigravity o humano)

```bash
git clone <repo MuMain original> MuMain
cd MuMain
git checkout 3c9b5483022d6d5ecc62f0911b60b049540f0390
git apply /ruta/al/respaldo/cliente-codigo/parche-dripus-cliente.patch
# copiar archivos nuevos de interfaz del overlay (ver abajo)
# compilar: cmake preset linux-x64-mueditor (o plataforma), Release
MU_DATA_OVERLAY=/ruta/al/overlay ./Main
```

Si el commit base ya no existe en el repo original, aplicar con
`git apply --3way` y resolver a mano usando este inventario.

## Qué hace cada grupo de cambios

- **glTF jugador/NPC/monstruos** (`ModelFileSymbols.cpp/.h` +243,
  `MonsterModelLoader.cpp`, `ItemModelLoader.cpp`, `ZzzOpenData.cpp`,
  `GlbLoader.cpp`, `SkinnedModel.cpp/.h`, `docs/glb-models.md`,
  `tests/data/test_model_files.cpp`): símbolos
  `MODEL_BODY_<parte>_CLASS<clase/etapa>` y modelos NPC en
  `ModelFiles.json`; `ApplyModelFile` también en cuerpo del jugador,
  NPC e ítems con fallback a BMD; tabla cargada antes de `OpenPlayers()`;
  acciones más allá de la única acción del BMD de la parte.
- **Pose de joints extra** (`ZzzObject.cpp/.h`, `ZzzCharacter.cpp`,
  `PlayerBodyModels.cpp`): el rig propio va como joints extra tras los
  huesos Bip01 y se posa desde clips `PLAYER_*`; pose local solo
  rotación (sin hornear posición/escala mundial, que duplicaba el
  desplazamiento); en `RenderLinkObject` rama glb, `BodyOrigin/BodyScale`
  son los del personaje. Esto hace que cuerpo con ropa + set/alas/arma
  equipados se vean sin que el cuerpo desaparezca. **Alas solo si el
  ítem está equipado**: ningún cambio de código pone alas al evolucionar.
- **Minimapa circular permanente** (`MiniMap.cpp/.h`, `MiniMapRmlModel.h`,
  `SlideWindow.cpp`, `RmlStackingOrder.cpp` + archivos nuevos
  `Data/Interface/RmlUi/corner_minimap.rml` y
  `themes/{dripus,legacy,modern}/corner_minimap.rcss` en el overlay):
  minimapa de esquina arriba a la derecha con anillo dorado.
- **Islas del Cielo** (`MainScene.cpp`): quitada la exclusión de render
  del mapa 10; el terreno de islas se dibuja y se conservan alas/vuelo.
- **Título/localización** (`Winmain.cpp`, `GameConfigConstants.h`,
  `src/bin/config.ini.template`): ventana `DRIPUS`, español primero en
  config fresca (`Language=Spn`, `Locale=es`, `RmlTheme=dripus`).
  Textos visibles: overlay de localización 372 reemplazos en
  `cliente-overlay/` + renombrado por datos (scripts reproducibles).
- **Interfaz** (`LoadingScene.cpp`, `MuEditorUI.cpp` + tema
  `themes/dripus/` completo en overlay, `loading.rcss`): pantalla de
  carga propia sin arte MU, sin botón verde «Open Editor» en el cliente
  de juego, tema piedra/dorado con orbes rojo/azul.

## Archivos nuevos que van en el overlay (no en el parche)

- `Data/Interface/RmlUi/themes/dripus/` (tema completo + arte propio).
- `Data/Interface/RmlUi/corner_minimap.rml`,
  `themes/legacy/corner_minimap.rcss`, `themes/modern/corner_minimap.rcss`,
  `themes/legacy/loading.rcss`, `themes/modern/loading.rcss`.
- Overlays de modelos/audio/mapas: ver `cliente-overlay/` y carpetas
  híbridas del respaldo. `MU_DATA_OVERLAY` se busca antes que `Data/`.

## Lo que NO va y por qué

- Fuente MuMain completa y `Data/` Webzen: sin licencia / material
  ajeno. Se obtiene del repo original; nuestros cambios van como parche
  + overlay.
- Binarios compilados, BD local, credenciales, config local con claves.
