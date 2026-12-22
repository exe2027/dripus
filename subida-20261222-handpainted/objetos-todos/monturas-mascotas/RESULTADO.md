# Dripus — Monturas + Mascotas (21/21)

## Resultado
- **21/21** imágenes individuales PNG 1024×1024 en `imagenes/`: 7 monturas (`montura-01`…`montura-07`) y 14 mascotas (`mascota-<clase>-01/02`, 2 por clase: shadow, dark, elf, ice, viking, orc, witch).
- Generadas con `media.image_gen` en 6 hojas 2×2 de 2048×2048 (`hojas/hoja-01.png`…`hoja-06.png`); la hoja 01 es el piloto, también en `piloto/piloto-2x2.png`. La hoja 06 solo lleva la última mascota (gato negro, cuadrante TL) y el resto gris vacío.
- Cada imagen: criatura completa sola, vista 3/4, sin jinete ni personaje, sillas vacías en monturas, fondo gris plano normalizado a **#808080** con PIL (flood desde bordes, tolerancia estrecha para no comer pelaje blanco), luz plana, hand-painted diffuse-only, sin texto.
- `hoja-completa.png`: contacto 7×3 con las 21 en orden de catálogo.
- `catalogo.json` / `catalogo.csv`: id, tipo, clase, nombre, archivo, hoja, cuadrante, tamaño, fondo, esquinas #808080 verificadas, bytes y sha256.
- `dripus-monturas-mascotas-21.zip`: paquete completo.

## Lista
| ID | Nombre |
|---|---|
| montura-01 | Lobo con armadura |
| montura-02 | Fenrir dragón rojo |
| montura-03 | Fenrir azul |
| montura-04 | Fenrir negro dorado |
| montura-05 | Fenrir violeta |
| montura-06 | Oso con armadura |
| montura-07 | Unicornio plata/oro |
| mascota-shadow-01 | Cuervo de acero |
| mascota-shadow-02 | Murciélago sombra |
| mascota-dark-01 | Búho de tinta |
| mascota-dark-02 | Imp con libro |
| mascota-elf-01 | Zorro hoja |
| mascota-elf-02 | Ciervo mini |
| mascota-ice-01 | Pingüino de cristal |
| mascota-ice-02 | Zorro de nieve |
| mascota-viking-01 | Lobo cachorro |
| mascota-viking-02 | Cuervo vikingo |
| mascota-orc-01 | Jabalí mini |
| mascota-orc-02 | Murciélago hueso |
| mascota-witch-01 | Cuervo bruja |
| mascota-witch-02 | Gato negro |

## Verificación
- Conteo en disco: 21 PNG en `imagenes/`, todos 1024×1024 (assert en `procesar.py`).
- Esquinas de las 21 = (128,128,128) exacto tras normalizar.
- Revisión visual hoja por hoja y de `hoja-completa.png`: ninguna criatura cortada por cuadrante, sin jinetes/personajes, sin texto.

## Defectos / observaciones menores
- `montura-01` y `montura-03`: la punta de la cola toca el borde izquierdo del recorte (visible, no cortada de forma apreciable).
- `mascota-orc-02`: puntas de ala muy cerca de ambos bordes laterales.
- `mascota-witch-02`: el gato ocupa ~50 % del ancho (más pequeño que el resto de mascotas).
- `mascota-dark-02`: el imp es humanoide por diseño (criatura, no personaje/jinete), sentado sobre su libro.
- Algunas mascotas miran más de frente que 3/4 estricto (pingüino, ciervo, gato); silueta completa igualmente.
- Primera pasada de normalización comía pelaje blanco (unicornio/zorro nieve); corregida con tolerancia estrecha y re-verificada en la hoja completa.
