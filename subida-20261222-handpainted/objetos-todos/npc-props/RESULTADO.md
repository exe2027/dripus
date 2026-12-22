# Dripus objetos-todos — Props NPC/ciudad (32)

**Resultado: 32/32.** Objetos solos, sin personaje, sin duplicar mapas64 (sin casas, árboles, fuente, estatua ni props de bioma).

## Método
- Piloto 2×2 (`piloto/piloto-hoja-2x2.png` + recortes `piloto-01..04.png`): yunque, forja, mesa de herrero y mostrador. Aprobado visualmente antes de producir: fondo gris limpio, sin texto ni personas.
- 2 hojas 4×4 generadas con `media.image_gen` a 2048×2048 (`hojas/hoja-01.png` = 01–16, `hojas/hoja-02.png` = 17–32; originales `.webp` conservados junto a cada hoja).
- Recorte por celda con PIL (`procesar.py`): cada objeto a PNG 1024×1024 en `imagenes/npc-prop-01.png` … `npc-prop-32.png`.
- Normalización de fondo con PIL: el gris generado (muestreado 127–128) se llevó a **#808080 exacto** solo en el fondo conectado al borde, sin tocar grises interiores de piedra/metal. Verificado: 32/32 PNG con esquinas y bordes en (128,128,128).
- Estilo en las 32: fondo gris plano #808080, luz plana difusa, hand-painted diffuse-only, vista 3/4 ligeramente desde arriba, sin texto, sin personas, sin animales, sin suelo ni sombras proyectadas.
- `hoja-completa.png`: contacto 8×4 (4096×2048) con los 32.
- `catalogo.json` / `catalogo.csv`: id, nombre, slug, archivo, hoja, fila/columna, margen y notas por objeto.
- `dripus-npc-props-32.zip`: paquete completo (imágenes, hojas, piloto, hoja completa, catálogos y este resultado).

## Lista 01–32
01 yunque · 02 forja · 03 mesa herrero con herramientas · 04 mostrador tienda · 05 estantería pociones · 06 estantería libros · 07 caldero alquimia · 08 mesa encantamiento · 09 altar bendición · 10 puesto mercado · 11 barril cerveza/taverna · 12 mesa taverna · 13 cama posada · 14 baúl banco · 15 caja fuerte gremio · 16 tablón misiones · 17 cartel tienda (sin texto) · 18 farola ciudad · 19 pozo · 20 carro mercancías · 21 jaula mascotas · 22 establo mini · 23 puesto armas · 24 puesto armaduras · 25 horno pan · 26 telar sastre · 27 mesa joyero · 28 atril mago · 29 jaula pájaro mensajero · 30 campana torre · 31 reloj plaza · 32 buzón correo.

## Verificación
- Identidad visual revisada objeto por objeto en ambas hojas: 32/32 correctos, ninguno duplicado, ninguno recortado por el borde de su celda (margen mínimo medido por celda de 512: 4 px en el carro antes del reencuadre; resto ≥10 px).
- Reencuadre al 90% centrado sobre gris #808080 en 15, 18, 20 y 31 por margen justo en la celda original.
- Sin texto en ninguna pieza: etiquetas de pociones, lomos de libros, pergaminos del tablón, cartel, libro del atril y sobres del buzón van en blanco; la esfera del reloj lleva marcas sin números; el dial de la caja fuerte no lleva números.

## Defectos / notas (menores, ninguno bloqueante)
- 02 forja: el fuelle lateral tiene forma de bolsa/cofre; se lee como fuelle pero es la pieza menos fina.
- 09 altar: motivo dorado decorativo en el paño rojo (sin símbolo religioso ni texto).
- 17 cartel: pictograma de jarra tallada en vez de tabla totalmente lisa; sin texto, como se pidió.
- 21 jaula mascotas: se ve una percha interior (guiño a jaula de pájaro); está vacía, sin animal.
- 22 establo mini: briznas de paja sueltas en la base, leve ruido de silueta.
- 24 puesto armaduras: escudo con león heráldico dorado; sin texto.
- 18 farola y 31 reloj: siluetas altas y estrechas, ocupan menos ancho de celda que el resto (normal por su forma).
- Escala relativa entre objetos no es métrica real (la farola y el reloj no miden su altura real frente a una mesa); es escala de catálogo, consistente en lenguaje visual.
