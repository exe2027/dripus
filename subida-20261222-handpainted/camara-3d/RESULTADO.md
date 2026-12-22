# Cámara 3D orbital Dripus

## Hecho
- Verificado en código/docs MuMain: cámara **Orbital 3D ya existe** en cliente gameplay. **F9** alterna Default ↔ Orbital, **arrastre con botón central** gira, rueda zoom (persistido `[Camera] Zoom` en config.ini, hoy 1735), **F11** resetea rotación/zoom, `$details on` muestra cámara activa y rotación. Fuente: `MuMain/docs/camera-system.md`.
- Mu Editor: build `linux-x64-mueditor` presente, binario `MuEditor` enlazado en cliente-run, **F12** alterna editor (DevEditor: cámara FreeFly, FOV, niebla, overrides orbital). Fuente: `MuMain/docs/dev-editor.md`.
- Script de captura listo: `capturar_camara.py` (login, teleport Capital, captura Default, F9 orbital, 4 giros con drag central, inclinación, F12 Mu Editor, BD restaurada).

## Bloqueo honesto
- Captura en cliente **no ejecutada**: `/tmp/dripus-client.lock` ocupado por otra corrida (cliente `./Main` corriendo + compilación mueditor en paralelo) durante toda la ventana. No se pisó la corrida ajena.
- Siguiente paso: correr `python3 ~/workspace/openmu-test/camara-3d/capturar_camara.py` con cliente libre; capturas quedan en `camara-3d/capturas/` (01-default … 08-mueditor-f12) y armar hoja giro.
