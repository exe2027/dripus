#!/usr/bin/env python3
import json, csv, zipfile, hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

BASE = Path.home()/"workspace/openmu-test/objetos-todos/monturas-mascotas"
IMG = BASE/"imagenes"; HOJAS = BASE/"hojas"; PILOTO = BASE/"piloto"

# (id, tipo, clase, nombre, hoja, cuadrante TL/TR/BL/BR)
ITEMS = [
 ("montura-01","montura","","Lobo con armadura",1,"TL"),
 ("montura-02","montura","","Fenrir dragón rojo",1,"TR"),
 ("montura-03","montura","","Fenrir azul",1,"BL"),
 ("montura-04","montura","","Fenrir negro dorado",1,"BR"),
 ("montura-05","montura","","Fenrir violeta",2,"TL"),
 ("montura-06","montura","","Oso con armadura",2,"TR"),
 ("montura-07","montura","","Unicornio plata/oro",2,"BL"),
 ("mascota-shadow-01","mascota","shadow","Cuervo de acero",2,"BR"),
 ("mascota-shadow-02","mascota","shadow","Murciélago sombra",3,"TL"),
 ("mascota-dark-01","mascota","dark","Búho de tinta",3,"TR"),
 ("mascota-dark-02","mascota","dark","Imp con libro",3,"BL"),
 ("mascota-elf-01","mascota","elf","Zorro hoja",3,"BR"),
 ("mascota-elf-02","mascota","elf","Ciervo mini",4,"TL"),
 ("mascota-ice-01","mascota","ice","Pingüino de cristal",4,"TR"),
 ("mascota-ice-02","mascota","ice","Zorro de nieve",4,"BL"),
 ("mascota-viking-01","mascota","viking","Lobo cachorro",4,"BR"),
 ("mascota-viking-02","mascota","viking","Cuervo vikingo",5,"TL"),
 ("mascota-orc-01","mascota","orc","Jabalí mini",5,"TR"),
 ("mascota-orc-02","mascota","orc","Murciélago hueso",5,"BL"),
 ("mascota-witch-01","mascota","witch","Cuervo bruja",5,"BR"),
 ("mascota-witch-02","mascota","witch","Gato negro",6,"TL"),
]
SHEET_SRC = {
 1: PILOTO/"media-generation-create-one-square-image-that-i-0-4d77372d-1de2-4d4f-83a0-728a07f7234d.webp",
 2: HOJAS/"media-generation-create-one-square-image-that-i-0-1093e548-5dcd-415e-8df2-074434ef232a.webp",
 3: HOJAS/"media-generation-create-one-square-image-that-i-0-e4e82e56-319b-43ce-b7b3-df039a841a25.webp",
 4: HOJAS/"media-generation-create-one-square-image-that-i-0-a17ba5dd-cbd6-4bfb-b758-fa31eb980a4f.webp",
 5: HOJAS/"media-generation-create-one-square-image-that-i-0-c71c6e85-5a74-4cc2-9330-4462c1f2c2d8.webp",
 6: HOJAS/"media-generation-create-one-square-image-that-i-0-cdca4be4-59d4-4d7f-b735-055b9db85298.webp",
}
BOX = {"TL":(0,0,1024,1024),"TR":(1024,0,2048,1024),"BL":(0,1024,1024,2048),"BR":(1024,1024,2048,2048)}

def normalize_bg(im):
    a = np.array(im).astype(np.int16)
    mx, mn = a.max(2), a.min(2)
    mean = a.mean(2)
    grayish = (mx-mn < 10) & (mean > 108) & (mean < 152)
    lab, n = ndimage.label(grayish)
    border = set(np.unique(np.concatenate([lab[0,:],lab[-1,:],lab[:,0],lab[:,-1]]))) - {0}
    bg = np.isin(lab, list(border))
    # 1px halo cleanup only into broader grayish pixels
    halo = ndimage.binary_dilation(bg, iterations=1) & ((mx-mn < 16) & (mean > 98) & (mean < 168))
    bg = bg | halo
    out = np.array(im)
    out[bg] = (128,128,128)
    return Image.fromarray(out), float(bg.mean())

rows=[]
sheets={}
for num, src in SHEET_SRC.items():
    im = Image.open(src).convert("RGB")
    assert im.size==(2048,2048), (src, im.size)
    sheets[num]=im
    im.save(HOJAS/f"hoja-{num:02d}.png")
# piloto copy
sheets[1].save(PILOTO/"piloto-2x2.png")

for id_,tipo,clase,nombre,hoja,cuad in ITEMS:
    crop = sheets[hoja].crop(BOX[cuad])
    norm, bgfrac = normalize_bg(crop)
    assert norm.size==(1024,1024)
    p = IMG/f"{id_}.png"
    norm.save(p)
    corners = [norm.getpixel((x,y)) for x,y in [(0,0),(1023,0),(0,1023),(1023,1023)]]
    rows.append(dict(id=id_,tipo=tipo,clase=clase,nombre=nombre,archivo=f"imagenes/{id_}.png",
        hoja=f"hojas/hoja-{hoja:02d}.png",cuadrante=cuad,ancho=1024,alto=1024,fondo="#808080",
        esquinas_808080=all(c==(128,128,128) for c in corners),
        fraccion_fondo=round(bgfrac,4),bytes=p.stat().st_size,
        sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    print(id_, p.stat().st_size, corners, round(bgfrac,3))

# hoja completa 7x3 thumbs 512
thumb=512; cols,rows_n=7,3
sheet = Image.new("RGB",(cols*thumb,rows_n*thumb),(128,128,128))
for i,r in enumerate(rows):
    im = Image.open(BASE/r["archivo"]).resize((thumb,thumb), Image.LANCZOS)
    sheet.paste(im,((i%cols)*thumb,(i//cols)*thumb))
sheet.save(BASE/"hoja-completa.png")

(BASE/"catalogo.json").write_text(json.dumps(
  {"total":len(rows),"monturas":7,"mascotas":14,"fondo":"#808080","tamano":"1024x1024","items":rows},
  ensure_ascii=False,indent=2),encoding="utf-8")
with open(BASE/"catalogo.csv","w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

print("total",len(rows))
