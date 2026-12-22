#!/usr/bin/env python3
import csv, json, os, shutil, zipfile
from collections import deque
from PIL import Image

BASE = os.path.expanduser("~/workspace/openmu-test/objetos-todos/mapa-extra")
IMG = os.path.join(BASE, "imagenes"); PILOTO = os.path.join(BASE, "piloto"); HOJAS = os.path.join(BASE, "hojas")
for d in (IMG, PILOTO, HOJAS): os.makedirs(d, exist_ok=True)

TIPOS = ["puente","puerta-portal","cofre","barril-caja","farola-antorcha","valla-muro","altar-pozo","cristal-roca"]
# hoja -> (archivo generado, [bioma fila01-02, bioma fila03-04])
SHEETS = [
 ("media-generation-a-single-square-4x4-grid-conta-0-bb2a0624-b0ed-4884-988f-c4bf8ed7030d.webp", ["capital","cumbres"]),
 ("media-generation-a-single-square-4x4-grid-conta-0-a3d3f262-9d10-40fe-a2a7-16717e5b49da.webp", ["sumergida","selva"]),
 ("media-generation-a-single-square-4x4-grid-conta-0-73fae5ac-dd2f-4078-b9a0-ef606b987d2d.webp", ["desierto","islas"]),
 ("media-generation-a-single-square-4x4-grid-conta-0-baa96ab3-9c6d-4aa6-85f6-2cd7a3c6b851.webp", ["volcan","mazmorra"]),
]
BIOMAS = ["capital","cumbres","sumergida","selva","desierto","islas","volcan","mazmorra"]
TEMA = {
 "capital":"capital real: piedra clara, azul y dorado",
 "cumbres":"cumbres nevadas: pino, piedra, nieve y hielo",
 "sumergida":"ciudad sumergida: bronce con patina teal, coral, conchas y algas",
 "selva":"selva: piedra musgosa tallada, enredaderas, hojas y jade",
 "desierto":"desierto: arenisca, terracota, laton y turquesa",
 "islas":"islas piratas: madera, bambu, cuerda, conchas y turquesa",
 "volcan":"volcan: basalto negro, obsidiana y grietas de lava",
 "mazmorra":"mazmorra gotica: piedra oscura, hierro, cadenas y morado",
}
DEFECTOS = {
 ("capital","altar-pozo"):"glifos tallados abstractos en el frente (sin texto legible)",
 ("cumbres","altar-pozo"):"glifos tallados abstractos en el frente (sin texto legible)",
 ("sumergida","farola-antorcha"):"farola con forma de caballito de mar (estatua, no persona)",
 ("selva","valla-muro"):"talla abstracta en pilar que recuerda un numeral (sin texto legible)",
 ("desierto","barril-caja"):"incluye anfora de terracota ademas de barril y caja; pano con greca abstracta",
 ("islas","barril-caja"):"marca de calavera pintada en el barril",
 ("islas","cofre"):"estrellas de mar decorativas sobre la tapa",
 ("volcan","puente"):"tramo plano tipo plataforma, arco poco marcado",
 ("volcan","farola-antorcha"):"formato brasero-antorcha en vez de farola cerrada",
 ("mazmorra","barril-caja"):"calavera decorativa sobre la caja",
 ("mazmorra","cristal-roca"):"huesos/costillar decorativos en la base",
}

def normalize_bg(im):
    """Fondo conectado a los bordes (pixeles neutros cercanos al gris) -> #808080 exacto. Vectorizado."""
    import numpy as np
    from scipy import ndimage
    a = np.asarray(im.convert("RGB")).astype(np.int16)
    corners = np.array([a[2,2], a[2,-3], a[-3,2], a[-3,-3]])
    bg = np.median(corners, axis=0)
    neutral = (a.max(axis=2) - a.min(axis=2)) <= 16
    close = (np.abs(a - bg).max(axis=2)) <= 26
    mask = neutral & close
    lab, _ = ndimage.label(mask)
    border_labels = set(np.unique(np.concatenate([lab[0,:], lab[-1,:], lab[:,0], lab[:,-1]]))) - {0}
    bgmask = np.isin(lab, list(border_labels))
    out = a.astype(np.uint8)
    out[bgmask] = (128,128,128)
    return Image.fromarray(out)

catalogo = []
for si, (fname, biomas_hoja) in enumerate(SHEETS, 1):
    src = os.path.join(HOJAS, fname)
    hoja_name = f"hoja-{si:02d}-{'_'.join(biomas_hoja)}.png"
    sheet = Image.open(src).convert("RGB")
    assert sheet.size == (2048,2048), sheet.size
    normalize_bg(sheet.copy()).save(os.path.join(HOJAS, hoja_name))
    cell = 512
    for row in range(4):
        bioma = biomas_hoja[row//2]
        for col in range(4):
            tipo = TIPOS[(row%2)*4+col]
            crop = sheet.crop((col*cell, row*cell, (col+1)*cell, (row+1)*cell))
            crop = normalize_bg(crop)
            out = crop.resize((1024,1024), Image.LANCZOS)
            # re-normalizar tras escalar: bordes exactos #808080
            out = normalize_bg(out)
            name = f"{bioma}-{tipo}.png"
            out.save(os.path.join(IMG, name))
            catalogo.append({
                "id": f"{bioma}-{tipo}", "bioma": bioma, "tipo": tipo,
                "archivo": f"imagenes/{name}", "hoja": f"hojas/{hoja_name}",
                "fila_hoja": row+1, "columna_hoja": col+1,
                "ancho": 1024, "alto": 1024, "fondo": "#808080",
                "tema": TEMA[bioma],
                "descripcion": f"{tipo} de {bioma}, objeto solo 3/4 elevado, hand-painted diffuse-only, luz plana, sin texto/personas/suelo",
                "defectos": DEFECTOS.get((bioma,tipo), "ninguno visible"),
            })

# orden catalogo: bioma (orden pedido) x tipo
catalogo.sort(key=lambda r: (BIOMAS.index(r["bioma"]), TIPOS.index(r["tipo"])))
assert len(catalogo) == 64 and len({r["id"] for r in catalogo}) == 64

# Piloto 2x2 capital: puente, puerta-portal / cofre, barril-caja
piloto_tipos = ["puente","puerta-portal","cofre","barril-caja"]
pil = Image.new("RGB", (1024,1024), (128,128,128))
for i, t in enumerate(piloto_tipos):
    im = Image.open(os.path.join(IMG, f"capital-{t}.png")).resize((512,512), Image.LANCZOS)
    pil.paste(im, ((i%2)*512, (i//2)*512))
    shutil.copy(os.path.join(IMG, f"capital-{t}.png"), os.path.join(PILOTO, f"capital-{t}.png"))
pil.save(os.path.join(PILOTO, "piloto-capital-2x2.png"))

# Hoja completa 64: filas=biomas, columnas=tipos, 256px c/u -> 2048
full = Image.new("RGB", (2048,2048), (128,128,128))
for r, b in enumerate(BIOMAS):
    for c, t in enumerate(TIPOS):
        im = Image.open(os.path.join(IMG, f"{b}-{t}.png")).resize((256,256), Image.LANCZOS)
        full.paste(im, (c*256, r*256))
full.save(os.path.join(BASE, "hoja-completa-64.png"))

with open(os.path.join(BASE,"catalogo.json"),"w",encoding="utf-8") as f:
    json.dump({"total":64,"biomas":BIOMAS,"tipos":TIPOS,"fondo":"#808080","tamano_px":1024,"items":catalogo}, f, ensure_ascii=False, indent=2)
with open(os.path.join(BASE,"catalogo.csv"),"w",newline="",encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(catalogo[0].keys())); w.writeheader(); w.writerows(catalogo)

# verificacion
for r in catalogo:
    im = Image.open(os.path.join(BASE, r["archivo"]))
    assert im.size == (1024,1024) and im.mode == "RGB", (r["id"], im.size, im.mode)
    for xy in [(0,0),(1023,0),(0,1023),(1023,1023)]:
        assert im.getpixel(xy) == (128,128,128), (r["id"], xy, im.getpixel(xy))
print("OK 64 imagenes 1024x1024 fondo esquinas #808080 exacto")
print("piloto:", sorted(os.listdir(PILOTO)))
