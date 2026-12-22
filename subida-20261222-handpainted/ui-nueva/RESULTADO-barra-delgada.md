# Barra delgada aprobada — entera a todo el ancho (2026-12-22)

![Diseño vs cliente](sandbox://workspace/openmu-test/ui-nueva/hoja-barra-delgada-diseno-vs-cliente.jpg)
![HUD cliente](sandbox://workspace/openmu-test/ui-nueva/capturas-barra-delgada/04-hud-plaza.png)

## Qué se hizo
- La imagen aprobada exacta (`media-generation-ultra-wide-slim-hand-painted-m-0-14968e0e-1c0c-438b-bff0-e5e35ad2e97c.webp`, 2352x1008) como **una sola imagen** de fondo del HUD, sin recortarla en piezas ni estirarla. Solo se quitaron los márgenes negros superior/inferior (queda 2352x264, proporción 8.909:1) y el fondo negro exterior se hizo transparente por flood-fill desde los bordes; los píxeles de la barra son los del diseño.
- En cliente se usa `art/barra-delgada-1024.OZT` (1024x115, misma imagen reducida, roundtrip OZT verificado), como la barra anterior: a mayor ancho la textura no renderizaba.
- Geometría en `vw` en `main_frame.rcss` (bloque BARRA DELGADA): barra 100% x 11.224vw pegada abajo, proporción intacta a cualquier ancho. A 1280x720 ocupa ~144px de alto (antes 320px).
- Slots reales alineados en orden: poción Q sobre el panel izquierdo, W/E/R + 5 habilidades sobre los 8 slots pintados, habilidad actual sobre el panel derecho. Orbes en los extremos con número real (736 / 420 en captura), píldoras SD/AG bajo el número y XP real sobre la barra violeta delgada.
- Instalado en staging (`tema-nuevo/`), fuente (`MuMain/src/bin/.../themes/dripus/`) y cliente-run (fuente y cliente-run comparten inodo).

## Verificación
- Captura cliente real 1280x720 en `capturas-barra-delgada/` (HUD plaza, inventario, personaje, minimapa Tab), BD restaurada (hash igual, posición 150,215). Iterado: el número de vida quedaba tapado por la píldora SD y se subió sobre el orbe.

## Honesto
- El diseño trae 8 slots pintados y 2 paneles laterales para 10 controles: Q y la habilidad actual van sobre los paneles, sin marco pintado propio.
- El nivel dentro del orbe no se ve (imagen fija); manda el número. Iconos de habilidad vacíos porque el personaje de prueba no tiene habilidades asignadas a esos slots.
