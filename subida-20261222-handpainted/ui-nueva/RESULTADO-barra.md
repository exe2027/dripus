# Barra inferior del diseño elegido — implementada en cliente (2026-12-22)

![Diseño vs cliente](sandbox://workspace/openmu-test/ui-nueva/hoja-barra-diseno-vs-cliente.jpg)
![HUD cliente](sandbox://workspace/openmu-test/ui-nueva/capturas-barra/04-hud-plaza.png)

## Qué se hizo
- La misma imagen elegida por el usuario
  (`media-generation-hand-painted-medieval-dark-fan-0-70acf4a6-1823-416b-b30f-f19aba061ebd.webp`)
  recortada en piezas en `barra-piezas/` (PNG + .OZT, roundtrip verificado):
  `barra-orbe-hp` (orbe rojo con garras), `barra-orbe-mp` (orbe azul con
  garras), `barra-banda` (piedra oscura opaca), `barra-slot` (marco dorado
  de habilidad, centro oscurecido para el icono real), `barra-xp-nueva`
  (XP violeta del diseño) y `barra-completa`.
- Piezas instaladas en el tema dripus (staging `tema-nuevo/art/`, fuente
  `MuMain/src/bin/.../themes/dripus/art/` y cliente-run) y aplicadas en
  `main_frame.rcss`: orbes del diseño en esquinas sin marco cuadrado,
  banda de piedra opaca a todo el ancho pegada al borde inferior (sin
  suelo visible), slots pociones/habilidades con el marco del diseño,
  XP violeta, píldoras SD/AG bajo cada orbe, números sobre el orbe.

## Verificación
- Captura cliente real 1280×720 en `capturas-barra/` (servidor, login,
  selección, HUD plaza, inventario, personaje, minimapa Tab), BD
  restaurada (hash igual, posición 150,215). Iterado 3 veces: marco
  cuadrado dorado eliminado, orbes enteros sin recorte inferior.

## Honesto
- Es la misma arte recortada, no un redibujo: orbes/garras/slots/XP son
  píxeles del diseño. La banda central es la piedra del diseño estirada;
  el ornamento central con gema violeta del diseño no va como pieza
  separada (quedaría bajo los slots). El relleno de vida/maná ya no se
  ve como nivel dentro del orbe (la imagen es fija); el número manda.
  Iconos dentro de slots siguen siendo los del cliente.
