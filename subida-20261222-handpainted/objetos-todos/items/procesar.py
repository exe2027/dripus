#!/usr/bin/env python3
"""Dripus items 80: recorta hojas 5x4 (4 llamadas image_gen = 80), normaliza fondo #808080, PNG 1024."""
import csv, json, zipfile
from pathlib import Path
import numpy as np
from PIL import Image

BASE = Path(__file__).parent
IMG, HOJAS, PILOTO = BASE/'imagenes', BASE/'hojas', BASE/'piloto'
for d in (IMG, HOJAS, PILOTO): d.mkdir(parents=True, exist_ok=True)

# (categoria, nombre) en orden de celda, hoja por hoja (5 col x 4 filas)
EVENTO = ['Trofeo','Caja de evento','Llave dorada de evento','Moneda de evento','Huevo dorado',
 'Calabaza de Halloween','Árbol de Navidad mini','Corazón','Estrella caída','Medalla',
 'Corona de evento','Cofre del tesoro','Mapa del tesoro','Brújula','Reloj de arena',
 'Gema de aniversario','Pastel de cumpleaños','Caja de fuegos artificiales','Banderín de festival','Tambor de festival',
 'Máscara de carnaval','Linterna de festival','Copo de cristal','Sol mini']
JOYAS = ['Anillo de rubí','Anillo de zafiro','Anillo de esmeralda','Anillo de amatista','Anillo de topacio','Anillo de diamante',
 'Collar de rubí','Collar de zafiro','Collar de esmeralda','Collar de perlas','Collar de amatista',
 'Pendientes de rubí','Pendientes de zafiro','Pendientes de esmeralda','Pendientes de perla','Pendientes de diamante']
POCIONES = ['Poción de vida pequeña','Poción de vida mediana','Poción de vida grande',
 'Poción de maná pequeña','Poción de maná mediana','Poción de maná grande',
 'Poción antídoto','Poción de velocidad','Poción de fuerza','Poción de defensa',
 'Poción de experiencia','Poción de resurrección','Poción de invisibilidad','Poción de regeneración',
 'Poción de sabiduría','Elixir de restauración total']
MATERIALES = ['Lingote de cobre','Lingote de hierro','Lingote de plata','Lingote de oro',
 'Rubí bruto','Zafiro bruto','Esmeralda bruta','Amatista bruta','Cuero','Hueso',
 'Escama de dragón','Pluma','Hierba roja','Hierba azul','Hierba dorada',
 'Llave de bronce','Llave de plata','Llave de oro','Libro de hechizos',
 'Gema de bendición','Gema del alma','Gema del caos','Gema de creación','Piedra de reset']
assert (len(EVENTO),len(JOYAS),len(POCIONES),len(MATERIALES)) == (24,16,16,24)

SHEETS = [  # archivo generado, [(categoria, nombre), ...] x20
 ('media-generation-strict-uniform-grid-sprite-she-0-ef6a163d-0628-465e-a767-69ec12570b81.webp',
  [('evento',n) for n in EVENTO[:20]]),
 ('media-generation-strict-uniform-grid-sprite-she-0-d4056ef9-83f7-48f6-aa75-41eae304f9fe.webp',
  [('evento',n) for n in EVENTO[20:]] + [('joyas',n) for n in JOYAS]),
 ('media-generation-strict-uniform-grid-sprite-she-0-645a61f4-0900-4ae0-a2ea-362dc1afa786.webp',
  [('pociones',n) for n in POCIONES] + [('materiales',n) for n in MATERIALES[:4]]),
 ('media-generation-strict-uniform-grid-sprite-she-0-e39a9e6e-1f09-4a80-ace9-8aa0ec1cb5ef.webp',
  [('materiales',n) for n in MATERIALES[4:]]),
]

def normalize(im):
    """Fondo gris casi neutro (115-145, saturación<=8) -> #808080 exacto."""
    a = np.asarray(im).astype(np.int16)
    mx, mn = a.max(2), a.min(2)
    mask = (mx-mn <= 8) & (mn >= 115) & (mx <= 145)
    a[mask] = 128
    return Image.fromarray(a.astype(np.uint8)), mask

catalogo, counters, outputs = [], {}, []
for si, (fname, items) in enumerate(SHEETS, 1):
    im = Image.open(HOJAS/fname).convert('RGB')
    assert im.size == (2048, 2048), im.size
    im, _ = normalize(im)
    im.save(HOJAS/f'hoja-{si:02d}.png', compress_level=1)
    W, H = im.size
    for idx, (cat, nombre) in enumerate(items):
        col, row = idx % 5, idx // 5
        cell = im.crop((round(col*W/5), round(row*H/4), round((col+1)*W/5), round((row+1)*H/4)))
        a = np.asarray(cell).astype(np.int16)
        fg = (np.abs(a-128).max(2) > 18)  # objeto vs fondo normalizado
        from scipy import ndimage
        lab, n = ndimage.label(fg)
        if n > 1:  # borrar astillas del objeto vecino que cruza la celda
            areas = ndimage.sum(fg, lab, range(1, n+1))
            keep = np.isin(lab, [i+1 for i, ar in enumerate(areas) if ar >= max(200, 0.02*areas.max())])
            arr = np.asarray(cell).copy(); arr[fg & ~keep] = 128
            cell = Image.fromarray(arr); fg = keep
        ys, xs = np.where(fg)
        x0,x1,y0,y1 = xs.min(), xs.max()+1, ys.min(), ys.max()+1
        pad = 6
        x0,y0 = max(0,x0-pad), max(0,y0-pad)
        x1,y1 = min(cell.width,x1+pad), min(cell.height,y1+pad)
        obj = cell.crop((x0,y0,x1,y1))
        scale = min(1.9, 880/max(obj.size))  # escala uniforme: conserva tamaños relativos
        obj = obj.resize((round(obj.width*scale), round(obj.height*scale)), Image.LANCZOS)
        # re-normalizar tras el resize (bordes interpolados del fondo)
        obj, _ = normalize(obj)
        canvas = Image.new('RGB', (1024,1024), (128,128,128))
        canvas.paste(obj, ((1024-obj.width)//2, (1024-obj.height)//2))
        counters[cat] = counters.get(cat,0)+1
        archivo = f'{cat}-{counters[cat]:02d}.png'
        canvas.save(IMG/archivo, compress_level=1)
        outputs.append(canvas)
        catalogo.append(dict(id=f'{cat}-{counters[cat]:02d}', categoria=cat, nombre=nombre,
                             archivo=f'imagenes/{archivo}', hoja=f'hojas/hoja-{si:02d}.png',
                             fila=row+1, columna=col+1, ancho=1024, alto=1024, fondo='#808080'))

assert len(catalogo) == 80 and counters == {'evento':24,'joyas':16,'pociones':16,'materiales':24}, counters

# Piloto 2x2: primeros 4 de evento (trofeo, caja, llave, moneda)
piloto = Image.new('RGB', (1024,1024), (128,128,128))
for i in range(4):
    t = outputs[i].resize((512,512), Image.LANCZOS)
    piloto.paste(t, ((i%2)*512, (i//2)*512))
    outputs[i].save(PILOTO/f'piloto-{i+1:02d}.png')
piloto.save(PILOTO/'piloto-2x2.png', compress_level=1)

# Hoja completa 80: 8 col x 10 filas, miniatura 256
completa = Image.new('RGB', (8*256, 10*256), (128,128,128))
for i, im in enumerate(outputs):
    completa.paste(im.resize((256,256), Image.LANCZOS), ((i%8)*256, (i//8)*256))
completa.save(BASE/'hoja-completa-80.png', compress_level=1)

(BASE/'catalogo.json').write_text(json.dumps(catalogo, ensure_ascii=False, indent=2), encoding='utf-8')
with open(BASE/'catalogo.csv','w',newline='',encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(catalogo[0])); w.writeheader(); w.writerows(catalogo)

# Verificación: 80 PNG 1024, esquinas #808080 exactas
for c in catalogo:
    im = Image.open(BASE/c['archivo']); assert im.size==(1024,1024), c
    assert im.getpixel((0,0))==(128,128,128) and im.getpixel((1023,1023))==(128,128,128), c
print('OK 80/80', counters)
