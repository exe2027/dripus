# Cabeza grande + cuerpo bajo el set — 2026-12-24

![Antes/después](hoja-antes-despues.jpg)
![7 cabezas grandes](hoja-7-cabeza-grande.jpg)
![7 cuerpo completo](hoja-7-cuerpo-completo.jpg)
![Piezas con cuerpo Witch](hoja-piezas-con-cuerpo-witch.jpg)

## Cabeza chica corregida
Cabeza/pelo agrandados proporción WoW/LoL: ancho ×1,38–1,50, alto
×1,28–1,34, profundidad ×1,32–1,38 por clase; casco/gorro escalado
con ella y borde despegado de la cara. Ancho cabeza 22–29 → 32–39
unidades, cara legible cerca y a distancia de juego en render.
Witch cara pálida/pelo negro bajo gorro, Elf pelo blanco, Viking
barba rubia, Orc verde colmillos, Ice pelo blanco azulado, Dark y
Shadow con su pelo.

## Cuerpo base siempre presente, set encima
El set ya no reemplaza el cuerpo: mallas de cuerpo 0–11 con piel
propia por clase (Orc verde, Elf/Witch pálida, Viking/Shadow
tostada, Ice pálida azulada), textura embebida, mate. Donde el set
abre, raja o lleva manga corta se ve piel: brazos, piernas, cuello
y torso.

Cada pieza trae su parte de cuerpo visible (35 GLB en
`glb-piezas-cuerpo/`):
- casco = cabeza grande + pelo + cuello + casco
- armadura = brazos superiores + torso piel + armadura
- guantes = antebrazos/manos piel + guantes
- pantalón = muslos/pelvis piel + pantalón
- botas = pantorrillas/pies piel + botas

Sets completos v13 en `glb-sets/*-completo-v13-cuerpo.glb` (7),
con rig/animaciones conservados.

## Validado / honesto
Render offline grande frente: 7 clases cabeza grande cara visible,
cuerpo completo brazos/piernas piel bajo set, piezas Witch con su
cuerpo. Captura cliente real pendiente: lock de cliente ocupado
por otros frentes en cola; no afirmo captura hasta que salga.
En render offline el contorno inflado se ve negro sobre armadura/
pantalón (material contorno opaco en este render); en cliente ese
contorno ya se validó fino antes, pero hay que revalidarlo con v13.
Cabeza de perfil sigue tubo remodelado con pelo, sin nariz real.
Regla masa 140: ninguna pieza sin su cuerpo, ningún casco sin
cabeza grande y pelo.
