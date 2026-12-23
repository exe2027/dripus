# objetos-todos — imágenes para Hunyuan (armas, escudos, alas, monstruos207)

463 imágenes hand-painted objeto solo, fondo #808080, 1024x1024:
armas 140, escudos 71, alas 45, monstruos207 207.

Están como WebP calidad 90 codificado en base64 (`*.webp.b64`) porque el
conector de GitHub solo sube texto UTF-8 (máx. 16 MiB por push) y los PNG
originales pesan 226 MB. Para recuperar las imágenes:

    python3 decodificar.py

Eso crea `imagenes/<categoria>/*.webp` junto a este README.
`manifiesto.json` trae nombre original PNG, bytes y sha256 de cada WebP.
