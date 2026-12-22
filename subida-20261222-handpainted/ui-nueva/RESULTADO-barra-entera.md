# Barra inferior entera — la misma imagen a todo el ancho (2026-12-22)

![Diseño vs cliente](sandbox://workspace/openmu-test/ui-nueva/hoja-barra-entera-diseno-vs-cliente.jpg)
![HUD cliente](sandbox://workspace/openmu-test/ui-nueva/capturas-barra-entera/04-hud-plaza.png)

## Qué se hizo
- La imagen exacta elegida
  (`media-generation-ultra-wide-hand-painted-mediev-0-0ec40f65-b9f6-4d42-97c9-eb9aa5f6fb68.webp`,
  2352x1008) como **una sola imagen** de fondo del HUD, sin recortarla en
  piezas y sin estirar el centro. Solo se quitaron los márgenes negros
  superior/inferior (queda 2352x588, proporción 4:1) y el fondo negro
  exterior se hizo transparente por flood-fill desde los bordes; los
  píxeles de la barra son los del diseño.
- En cliente se usa `art/barra-entera-1024.OZT` (1024x256, misma imagen
  reducida): a 2352 y 2048 de ancho la textura no renderizaba (silencio,
  sin error en log); a 1024 sí. Roundtrip OZT verificado.
- Geometría en `vw` en `main_frame.rcss` (bloque BARRA ENTERA): barra
  100% x 25vw pegada abajo, proporción intacta a cualquier ancho.
- Slots reales alineados encima de los 10 pintados: 4 pociones (Q/W/E/R)
  + 5 habilidades + habilidad actual, transparentes, con icono, tecla y
  conteo encima. Orbes: control transparente, número real sobre la
  etiqueta pintada; píldoras SD/AG bajo la etiqueta. XP real encima de la
  barra violeta pintada.
- Instalado en staging (`tema-nuevo/`), fuente
  (`MuMain/src/bin/.../themes/dripus/`) y cliente-run.

## Verificación
- Captura cliente real 1280x720 en `capturas-barra-entera/` (HUD plaza,
  inventario, personaje, minimapa Tab), BD restaurada (hash igual,
  posición 150,215). Iterado: textura 2352/2048 invisible -> 1024 visible;
  números/píldoras reposicionados sobre las etiquetas.

## Honesto
- A todo el ancho con proporción intacta, la barra ocupa 320px de 720
  (44% del alto): es la consecuencia directa de "la misma, todo el ancho".
  Achicarla sin deformar exige que no llegue a los bordes.
- Los textos falsos del diseño (24,580 / 12,340 / LEVEL 87 / XP
  1,284,930) siguen pintados en la imagen; el número real va encima con
  fondo oscuro y tapa casi todo el de HP/MP, pero LEVEL/XP falsos se ven.
  Para quitarlos hay que regenerar la imagen sin textos.
- El nivel de vida/maná no se ve dentro del orbe (imagen fija); manda el
  número. Iconos de habilidad vacíos porque el personaje de prueba no
  tiene habilidades asignadas a esos slots.
