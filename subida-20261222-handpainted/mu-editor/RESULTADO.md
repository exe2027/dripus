# Mu Editor — disponibilidad y uso (2026-12-22)

## Verificado
- Build ya compilado con editor: `MuMain/out/build/linux-x64-mueditor`, `ENABLE_EDITOR=ON`, preset `linux-x64-mueditor` (editor + control socket + in-game tests). No hizo falta compilar.
- El cliente que usamos en todas las corridas (`monstruos-mapas-poblacion/cliente-run/Main`) ES ese build mueditor; se usaba el control socket, pero nunca se abrió la ventana del editor (F12 / `--editor`).
- Editor: F12 en juego o `./Main --editor`. Ventanas: Item, Monster, Colors, Style Editor, Skill, Dev (cámara/render), Map Editor (terreno/objetos/sonidos), Effect Browser, consola, Data Checks, Sound Mixer/Editor, Server/Warp List.
- Brillo: Style Editor (looks de ítem) + Graphics Look (`Data/Render/Look.json`: diffuse, rim, specular, bloom, mood.brightScale) en vivo sin recompilar.
- Cámara: Dev window (FOV, far, fog, FreeFly, offsets, distancias terreno/objetos).
- Objetos mapa: Map Editor (colocar/editar objetos, sonidos, minimapa).

## Intento captura
- Lanzado `--editor` en Xvfb :98 concurrente con otra corrida cliente: ventana DRIPUS creada pero captura negra (concurrencia SwiftShader). Evidencia: capturas/editor-login.png (negra, no válida como prueba visual).
- Pendiente: corrida serial con lock libre, login, F12, captura editor + Dev/Style/Map, ajuste brillo en vivo.

## Por qué no se usaba
Descuido: el build ya traía editor y se trabajó por control socket + reemplazo de archivos, sin abrir F12.
