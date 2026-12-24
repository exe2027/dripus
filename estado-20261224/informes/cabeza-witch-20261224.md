# Cabeza y pelo con el gorro — 2026-12-24

![Witch antes/después](hoja-witch-cabeza.jpg)
![7 cabezas con casco](hoja-7-cabezas-con-casco.jpg)

## Tenías razón
En la hoja de 7 cascos no se le veía la cabeza a la Witch. Verificado:
la cabeza existía como malla (y159–189), pero era una **columna de piel
plana sin rostro ni pelo** (material `piel_sombra`, sin textura de cara),
igual en las 7 clases. Por eso se leía «gorro sin cabeza».

## Arreglo: gorro/casco CON cabeza y pelo integrados (tu idea)
`cabeza-con-gorro.py`, por clase según tu imagen base
(`1000019640`–`1000019646`):

- Cabeza remodelada: mandíbula estrecha, mejillas y coronilla (ya no
  columna), ancho por clase (Orc más ancha, Elf/Witch más finas).
- Cara y pelo proyectados de tu imagen de frente (Witch: cara pálida,
  pelo negro largo; Elf: pelo blanco y orejas; Viking: barba rubia
  trenzada; Orc: cara verde con colmillos; Ice: pelo blanco azulado;
  Dark Sage: pelo negro; Shadow: pelo castaño), pelo atrás y a los
  lados, cuello acortado. Material mate, textura embebida siempre.
- **La pieza casco trae cabeza + pelo + cuello integrados**
  (`glb-piezas/<clase>-casco-con-cabeza.glb`, mallas cabeza/cuello/
  casco/contorno con el mismo rig y animaciones): al equipar el gorro
  viene la cabeza con él, no hay cabeza separada que se pierda.
- Cascos cerrados (Shadow, Ice, Viking, Orc) abiertos al frente bajo
  la frente: queda el casco arriba y la cara visible. Witch, Elf y
  Dark Sage ya dejaban la cara libre.
- Sets completos actualizados:
  `glb-sets/<clase>-completo-v11-cabeza.glb` (7).

## Validado
Render offline grande frente/perfil/espalda (hojas arriba): Witch con
cara y pelo negro bajo el gorro, y las 7 clases con cara visible bajo
su casco/gorro/diadema/capucha.

## Honesto
- **Captura en cliente real pendiente**: el lock de cliente estaba
  ocupado por otro frente (cliente corriendo) al cerrar esto; no afirmo
  captura cliente hasta que salga. Las piezas están listas para
  instalar en el slot de casco en la próxima corrida serial.
- De perfil la cabeza sigue siendo tubo remodelado: se lee pelo, no
  nariz/perfil real. Subir el techo = cabeza 3D propia por clase
  (Hunyuan desde tu imagen) con la misma proyección.
- La pieza casco sola muestra el cuello largo porque no lleva torso;
  con set puesto el torso lo cubre.
- GLB de pieza pesan ~52–67 MB porque conservan rig/animaciones del
  set completo; compactar antes de empaquetar.
- Regla para masa 140: todo casco/gorro se genera con cabeza y pelo
  de su clase integrados y cara visible; ningún casco cerrado al frente.
