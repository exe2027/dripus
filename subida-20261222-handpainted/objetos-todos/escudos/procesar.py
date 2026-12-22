import json, csv, pathlib, shutil, zipfile
from PIL import Image, ImageDraw, ImageFont
base=pathlib.Path.home()/"workspace/openmu-test/objetos-todos/escudos"
src=json.loads((pathlib.Path.home()/"workspace/openmu-test/sets-masa/catalogo.json").read_text())['sets']
by={s['id']:s for s in src}
order=[f"shadow-knight-{i:02d}" for i in range(1,24)]+[f"shadow-knight-bk-{i:02d}" for i in range(1,16)]+[f"ice-knight-{i:02d}" for i in range(1,18)]+[f"viking-{i:02d}" for i in range(1,17)]
assert len(order)==71 and all(i in by for i in order), (len(order),[i for i in order if i not in by])
sheets=sorted((base/"hojas").glob("*.webp"))
# rename by mtime order of generation
sheets=sorted(sheets, key=lambda p:p.stat().st_mtime)
print("hojas",[p.name for p in sheets])
hoja_files=[]
for i,p in enumerate(sheets,1):
    dest=base/"hojas"/f"hoja-{i:02d}.webp"
    if p!=dest: p.rename(dest)
    hoja_files.append(dest)
pilot_src=sorted((base/"piloto").glob("*.webp"),key=lambda p:p.stat().st_mtime)
pilot_dest=base/"piloto"/"piloto-2x2.webp"
if pilot_src and pilot_src[0]!=pilot_dest: pilot_src[0].rename(pilot_dest)

def normalize_bg(im):
    import numpy as np
    from scipy import ndimage
    a=np.asarray(im.convert("RGB")).astype(int)
    mx,mn=a.max(2),a.min(2); mean=a.mean(2)
    mask=(mx-mn<20)&(mean>85)&(mean<180)
    lab,n=ndimage.label(mask)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    bg=np.isin(lab,list(border))
    a[bg]=[128,128,128]
    return Image.fromarray(a.astype("uint8"))

_cache={}
def crop_cell(sheet, idx, cols, rows):
    if sheet not in _cache: _cache[sheet]=Image.open(sheet).convert("RGB")
    im=_cache[sheet]; w,h=im.size
    cw,ch=w//cols,h//rows
    r,c=divmod(idx,cols)
    cell=im.crop((c*cw,r*ch,(c+1)*cw,(r+1)*ch))
    cell=normalize_bg(cell)
    return cell.resize((1024,1024),Image.LANCZOS)

rows=[]
for n,sid in enumerate(order):
    sheet_idx=n//16; cell_idx=n%16
    cols,rows_n=(4,4) if sheet_idx<4 else (4,2)
    if sheet_idx==4: cell_idx=n-64
    img=crop_cell(hoja_files[sheet_idx],cell_idx,cols,rows_n)
    out=base/"imagenes"/f"{sid}-escudo.png"; img.save(out,compress_level=1)
    s=by[sid]
    rows.append({"set_id":sid,"nombre_dripus":s.get("nombre_dripus",""),"clase_dripus":s.get("clase_dripus",""),
      "paleta":s.get("paleta",""),"rasgo_unico":s.get("rasgo_unico",""),"archivo":f"imagenes/{sid}-escudo.png",
      "hoja":f"hojas/hoja-{sheet_idx+1:02d}.webp","celda":cell_idx+1,"tamano":"1024x1024","fondo":"#808080"})
# pilot crops
pilot_ids=["shadow-knight-08","ice-knight-10","viking-08","shadow-knight-bk-08"]
for i,sid in enumerate(pilot_ids):
    img=crop_cell(pilot_dest,i,2,2)
    img.save(base/"piloto"/f"{sid}-escudo-piloto.png",compress_level=1)
# catalogs
(base/"catalogo.json").write_text(json.dumps({"total":71,"conteo":{"shadow-knight":38,"ice-knight":17,"viking":16},
 "nota":"shadow-knight 38 = 23 base + 15 bk; objeto solo escudo, sin personaje/mano","escudos":rows},ensure_ascii=False,indent=2))
with open(base/"catalogo.csv","w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
# contact sheet 8x9 with labels
cols,thumb,label_h=8,256,28
rows_n=(71+cols-1)//cols
sheet=Image.new("RGB",(cols*thumb,rows_n*(thumb+label_h)),(128,128,128))
d=ImageDraw.Draw(sheet)
try: font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",17)
except: font=ImageFont.load_default()
for i,r in enumerate(rows):
    im=Image.open(base/r["archivo"]).resize((thumb,thumb),Image.LANCZOS)
    x=(i%cols)*thumb; y=(i//cols)*(thumb+label_h)
    sheet.paste(im,(x,y)); d.rectangle([x,y+thumb,x+thumb,y+thumb+label_h],fill=(40,40,40))
    d.text((x+6,y+thumb+5),r["set_id"],fill=(255,255,255),font=font)
sheet.save(base/"hoja-completa-71.jpg",quality=88)
print("done",len(rows),sheet.size)

# --- correcciones post-recorte (idempotentes sobre salidas ya generadas) ---
def _clean_border_components(path, edges=("bottom",)):
    import numpy as np
    from scipy import ndimage
    im=Image.open(path).convert("RGB"); a=np.asarray(im).astype(int)
    mask=np.abs(a-128).max(2)>14
    lab,n=ndimage.label(mask)
    bad=set()
    if "bottom" in edges: bad|=set(np.unique(lab[-1]))-{0}
    if "top" in edges: bad|=set(np.unique(lab[0]))-{0}
    # no borrar el componente mayor (el escudo)
    if n:
        sizes=ndimage.sum(mask,lab,range(1,n+1)); bad.discard(int(np.argmax(sizes))+1)
    a[np.isin(lab,list(bad))]=[128,128,128]
    Image.fromarray(a.astype("uint8")).save(path,compress_level=1)
    return sorted(bad)
for sid in ("shadow-knight-11","shadow-knight-12"):
    print(sid,"limpio",_clean_border_components(base/"imagenes"/f"{sid}-escudo.png"))
# shadow 15/16: ventana extendida hacia arriba para cuernos completos
sheet=Image.open(hoja_files[0]).convert("RGB")
for sid,col in (("shadow-knight-15",2),("shadow-knight-16",3)):
    crop=sheet.crop((col*512,1440,(col+1)*512,2048))
    crop=normalize_bg(crop)
    canvas=Image.new("RGB",(640,640),(128,128,128))
    canvas.paste(crop,((640-512)//2,(640-608)//2))
    out=base/"imagenes"/f"{sid}-escudo.png"
    canvas.resize((1024,1024),Image.LANCZOS).save(out,compress_level=1)
    # borrar fragmento (punta del escudo de la fila superior) en franja superior
    import numpy as np
    from scipy import ndimage as _ndi
    _im=Image.open(out).convert("RGB"); _a=np.asarray(_im).astype(int)
    _mask=np.abs(_a-128).max(2)>14; _lab,_n=_ndi.label(_mask)
    _sizes=_ndi.sum(_mask,_lab,range(1,_n+1)); _big=int(np.argmax(_sizes))+1
    for _i,_sl in enumerate(_ndi.find_objects(_lab),1):
        if _i!=_big and _sl[0].stop<180: _a[_lab==_i]=[128,128,128]
    Image.fromarray(_a.astype("uint8")).save(out,compress_level=1)
    print(sid,"extendido + fragmento superior limpio")
# ice-17: margen inferior escaso -> encoger con padding gris
p=base/"imagenes"/"ice-knight-17-escudo.png"
im=Image.open(p).convert("RGB").resize((940,940),Image.LANCZOS)
canvas=Image.new("RGB",(1024,1024),(128,128,128)); canvas.paste(im,(42,42))
canvas.save(p,compress_level=1); print("ice-17 padding")
# regenerar hoja completa tras correcciones
sheet=Image.new("RGB",(cols*thumb,rows_n*(thumb+label_h)),(128,128,128)); d=ImageDraw.Draw(sheet)
for i,r in enumerate(rows):
    im=Image.open(base/r["archivo"]).resize((thumb,thumb),Image.LANCZOS)
    x=(i%cols)*thumb; y=(i//cols)*(thumb+label_h)
    sheet.paste(im,(x,y)); d.rectangle([x,y+thumb,x+thumb,y+thumb+label_h],fill=(40,40,40))
    d.text((x+6,y+thumb+5),r["set_id"],fill=(255,255,255),font=font)
sheet.save(base/"hoja-completa-71.jpg",quality=88); print("hoja regenerada")
