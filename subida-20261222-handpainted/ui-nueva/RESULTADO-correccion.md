# UI corrección — minimapa entero y barra inferior opaca (2026-12-22)

![Hoja corrección](sandbox://workspace/openmu-test/ui-nueva/hoja-ui-correccion.jpg)
![HUD](sandbox://workspace/openmu-test/ui-nueva/capturas-correccion/04-hud-plaza.png)

Objetivo aprobado por el usuario: `media-generation-hand-painted-medieval-dark-fan-0-caba03c8-b253-4882-be88-689cb3f9634b.webp`
(minimapa circular grande arriba a la derecha entero, inventario derecho
ornado, chat oscuro, barra inferior opaca a todo el ancho con orbes en
las esquinas).

## Corregido en el tema dripus instalado y en `tema-nuevo/`
- **Barra inferior opaca completa**: banda de piedra oscura a todo el
  ancho de pantalla, pegada al borde inferior, borde superior dorado;
  ya no se ve el suelo entre orbes/slots ni bajo la barra.
- **Orbes en esquinas** (vida izquierda, maná derecha) como el diseño,
  más grandes, anillo dorado grueso; píldoras SD/AG enteras.
- **Minimapa entero**: panel corrido hacia adentro, anillo ornado más
  grande que el recorte y escala 1,12; gemas y puntas completas, sin
  recorte por el borde derecho.
- **Chat** con fondo oscuro opaco dorado (solo el backdrop; una primera
  pasada pintó el body entero y se corrigió antes de entregar).
- **Minimapa Tab**: velo opaco completo y esquinas doradas.
- Inventario/personaje/tienda ya bifurcados oscuro/dorado; inventario
  capturado completo a la derecha.

## Verificación
- Sintaxis RML/RCSS OK (163 .rml, 358 .rcss).
- Captura cliente real 1280×720 en `capturas-correccion/`:
  servidor, login, selección, HUD plaza, inventario, personaje y
  minimapa Tab. BD restaurada (hash igual, posición 150,215).

## Honesto / pendiente vs diseño objetivo
- No es aún el nivel ornado del diseño: faltan dragones esculpidos en
  orbes, retrato con marco arriba a la izquierda, iconos de habilidad
  propios pintados y ornamentos de esquina en paneles.
- El inventario se solapa parcialmente con el minimapa al abrirse.
- Tienda NPC estilada, no capturada en vivo en esta corrida.
