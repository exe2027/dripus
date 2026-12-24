# Inventario: giro al hover + detalle — 2026-12-24

![Hover y detalle](hoja-hover-detalle.jpg)
![Frames hover](hoja-hover-giro-viking.jpg)

## Respuesta corta
Sí gira al poner el mouse encima, pero giraba demasiado rápido para verse:
450° por segundo (una vuelta en 0,8 s). En las capturas hover la pieza se
ve casi igual entre frames por aliasing. Dejé el giro suave en código
(45°/s, una vuelta en 8 s); falta enlazar el binario para verlo en cliente
(bloqueo abajo). Sin mouse, la pieza queda de frente como el 2D. Solo gira
la pieza bajo el mouse, no todas.

## Evidencia en cliente real (1920×1080, plaza Capital, +0)
- Corrida `capturar.py` (flock cliente, esperó al piloto igual-2D):
  viking-01 completo, shadow-knight-04 parcial (cliente muerto por OOM de
  la VM en hover3; BD restaurada igual: hash igual, 0 ítems distintos,
  posición 124,114, ver `corrida.log`).
- Sin hover (`*-sin-hover.png`): armadura de frente, como el 2D.
- Con hover sobre la armadura (`*-hover1/2/3.png`, `*-hover-detalle.png`):
  tooltip visible y pieza en ángulo distinto al de frente; diferencia media
  de píxel en la casilla hover vs sin-hover ≈ 6,5, entre frames hover
  0,13–0,32 (aliasing del giro rápido: frames a ~0,8 s caen casi en el
  mismo ángulo). Al sacar el mouse vuelve de frente (dif. 0,18).
- Lo turquesa diagonal sobre la casilla en hover es el cursor mano-gauntlet,
  no parte de la pieza.

## Código (causa y arreglo)
- `RenderItem3D` (`ZzzInventory.cpp`): `ShouldAnimatePreview(hovered, …)`
  → `RenderObjectScreen(..., Select=1)` → `angle[1] = WorldTime *
  SelectedItemTurnSpeed`. WorldTime va en ms y el ángulo en grados:
  0,45 = 450°/s.
- Arreglo aplicado: `SelectedItemTurnSpeed 0.45f → 0.045f` (45°/s) con
  comentario. El objeto compila: `ZzzInventory.cpp.o` Release reconstruido
  2026-12-24 04:05 UTC sin errores.
- **Bloqueo de enlace**: `ninja` no puede enlazar `src/Release/Main` porque
  faltan librerías de desarrollo del sistema tras el reemplazo de VM:
  `/usr/lib/x86_64-linux-gnu/libcurl.so` (resuelto con symlink en
  `~/workspace/tools-bin/linklibs/` + `-DCURL_LIBRARY_RELEASE`) y
  `/usr/lib/x86_64-linux-gnu/libcrypto++.a` (sin copia en tools-bin, sin
  listas apt para descargarla). Hasta reponer libcrypto++-dev, el giro
  suave está en código y objeto, **no verificado en cliente**.

## Detalle al hover (tooltip)
Verificado en captura hover viking y shadow, en español:
- Nombre: «Armadura Caballero Dragón» (genérico del ítem nº 29; cuando cada
  set tenga su ítem propio, llevará su nombre Dripus).
- Defensa: 88 · Durabilidad [82/90] · Requisito de nivel mínimo: 380 ·
  fuerza 754 · agilidad 272 · «Puede ser equipado con Blade Warden»
  (clase en inglés por diseño: nombres de clase Dripus en inglés).
- Opciones: Suerte +25%/+5%, Defensa adicional +16. A +0 no muestra mejora
  (correcto; +9/+13 se lee en el nombre cuando el ítem tiene nivel).
- Corregido: «Jewel of Soul» → «Joya de Alma» en la línea es de
  `Data/Items/Tooltips/OptionTexts.json` (cliente-run y Release; en
  `MuMain/src/bin` ya estaba en español). Sin nombres MU ni Zen en el tooltip.

## Honesto / pendiente
- Giro suave sin verificar en cliente hasta enlazar (libcrypto++).
- Nombre de pieza genérico hasta cablear ítem propio por set (140).
- Shadow sin frame hover-detalle por OOM; viking completo.
