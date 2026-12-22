#!/usr/bin/env python3
import json, csv, zipfile, shutil
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

BASE = Path.home()/"workspace/openmu-test/objetos-todos/monstruos"
HOJAS = [
 "media-generation-square-creature-sprite-sheet-e-0-a1be4967-8764-4169-bf0b-919f9f3a7ffd.webp",
 "media-generation-square-creature-sprite-sheet-e-0-f51e5d79-17b2-47b2-a1ec-807a9a4d8c28.webp",
 "media-generation-square-creature-sprite-sheet-e-0-9d2838d0-d187-40f7-822d-17e7141a8e64.webp",
 "media-generation-square-creature-sprite-sheet-e-0-1e8a1535-c148-4bb9-9745-649deee6753c.webp",
]
# (slug, nombre mapa, nivel base, [8 normales], [2 jefes])
MAPS = [
 ("capital-valle","Capital / Valle",1,
  ["Thornback Boar","Mossback Wolf","Scarecrow Revenant","Riverbank Snapper","Briar Goblin Brute","Stonefield Golemite","Duskwing Bat Fiend","Gnarled Treant"],
  ["King Thistlehorn, the Briar Stag Lord","Hollow Knight of the Valley"]),
 ("cumbres-heladas","Cumbres Heladas",20,
  ["Frostfang Wolf","Ice Shard Imp","Snowmane Yeti Brute","Glacier Golem","Whiteout Harpy","Frozen Revenant","Crystal Antler Elk Fiend","Avalanche Maw Worm"],
  ["Hrimthara, Frost Giant Queen","Skarndrax, the Glacier Dragon"]),
 ("ciudad-sumergida","Ciudad Sumergida",40,
  ["Coral Crab Brute","Drowned Sailor Husk","Lantern Angler Fiend","Reef Serpent","Barnacle Golem","Siren Eel Witch","Sunken Knight Revenant","Abyssal Jelly Horror"],
  ["Thalorax, the Sunken Leviathan","Nerithia, Queen of the Drowned City"]),
 ("selva-oscura","Selva Oscura",60,
  ["Venomspitter Frog Fiend","Shadow Jaguar Beast","Strangler Vine Horror","Poison Moth Fiend","Swamp Troll","Obsidian Ape Brute","Blood Orchid Dryad","Nightwing Pterosaur Fiend"],
  ["Zorathul, the Jungle Tyrant","Vexalith, Mother of the Dark Canopy"]),
 ("desierto-ceniza","Desierto Ceniza",80,
  ["Ash Scorpion","Dust Devil Djinn","Bone Jackal","Cinder Vulture Fiend","Sand Burrower Worm","Obsidian Mummy Revenant","Mirage Serpent","Ashen Minotaur Brute"],
  ["Kharzun, the Ash Sphinx","The Cinder Pharaoh"]),
 ("islas-cielo","Islas Cielo",100,
  ["Storm Hawk Fiend","Cloud Jelly Drifter","Sky Ray Manta","Gale Revenant","Floating Rock Golem","Thunder Serpent","Feathered Gryphon Beast","Starfall Imp"],
  ["Aurelion, the Storm Dragon","Veylana, Queen of Broken Heavens"]),
 ("volcan-infernal","Volcán Infernal",125,
  ["Magma Imp","Lava Hound","Basalt Golem","Ember Salamander","Ashwing Demon Bat","Obsidian Hell Knight","Sulfur Serpent","Pyroclast Spider"],
  ["Ignivar, the Magma Colossus","Malachar, Lord of the Infernal Caldera"]),
 ("mazmorra-inframundo","Mazmorra Inframundo",150,
  ["Bone Skeleton Warrior","Crypt Ghoul","Soul Lantern Wraith","Chained Prisoner Hulk","Blood Vampire Fiend","Crypt Broodmother Spider","Stone Gargoyle Sentinel","Plague Rat King Beast"],
  ["Mortivane, the Lich King","Xargoth, Warden of the Underworld"]),
]
GREY=(128,128,128)
catalog=[]; order=[]  # order: (sheet_idx, cell_idx, entry)

for mi,(slug,mapa,base,normales,jefes) in enumerate(MAPS):
    step = 2 if base<100 else 3
    for i,name in enumerate(normales):
        e={"id":f"{slug}-monstruo-{i+1:02d}","nombre":name,"mapa":mapa,"mapa_slug":slug,
           "tipo":"monstruo","nivel_sugerido":base+i*step,"archivo":f"imagenes/{slug}-monstruo-{i+1:02d}.png"}
        catalog.append(e); order.append((mi//2,(mi%2)*10+i,e))
    for i,name in enumerate(jefes):
        e={"id":f"{slug}-jefe-{i+1:02d}","nombre":name,"mapa":mapa,"mapa_slug":slug,
           "tipo":"jefe","nivel_sugerido":base+8*step+ (5 if i==0 else 10),"archivo":f"imagenes/{slug}-jefe-{i+1:02d}.png"}
        catalog.append(e); order.append((mi//2,(mi%2)*10+8+i,e))

assert len(catalog)==80, len(catalog)

for si,sheet in enumerate(HOJAS):
    im = Image.open(BASE/"hojas"/sheet).convert("RGB")
    a = np.asarray(im).astype(np.int16)
    H,W,_ = a.shape
    # fondo estimado: mediana de bordes
    border = np.concatenate([a[0],a[-1],a[:,0],a[:,-1]])
    bg = np.median(border,axis=0)
    dist = np.sqrt(((a-bg)**2).sum(axis=2))
    mask = dist>22
    lab,n = ndimage.label(mask)
    areas=np.bincount(lab.ravel(),minlength=n+1)
    cellw,cellh=W/5,H/4
    # solape de cada componente con cada celda
    overlap={}
    for cell in range(20):
        r,c=divmod(cell,5)
        sub=lab[int(r*cellh):int((r+1)*cellh), int(c*cellw):int((c+1)*cellw)]
        bc=np.bincount(sub.ravel(),minlength=n+1); bc[0]=0
        overlap[cell]=bc
    main={cell:int(np.argmax(overlap[cell])) for cell in range(20)}
    # celda principal de cada componente (max solape)
    comp_cell={}
    for lbl in range(1,n+1):
        if areas[lbl]<80: continue
        comp_cell[lbl]=max(range(20), key=lambda cell: overlap[cell][lbl])
    print(f"hoja {si+1}: bg={bg} comps={len(comp_cell)} principales_unicos={len(set(main.values()))}/20",flush=True)
    for cell in range(20):
        entry=[e for s,ci,e in order if s==si and ci==cell][0]
        m=main[cell]
        keep=[lbl for lbl,cc in comp_cell.items() if cc==cell]
        if m not in keep: keep.append(m)
        lut=np.zeros(n+1,bool); lut[keep]=True
        keep_mask=lut[lab]
        # si el componente principal esta fusionado con el de otra celda, partir por la frontera
        shared=[c2 for c2 in range(20) if c2!=cell and main[c2]==m]
        if shared:
            r,c=divmod(cell,5)
            yy,xx=np.mgrid[0:H,0:W]
            for c2 in shared:
                r2,c2x=divmod(c2,5)
                if c2x>c: keep_mask &= xx < (c+1)*cellw
                elif c2x<c: keep_mask &= xx >= c*cellw
                if r2>r: keep_mask &= yy < (r+1)*cellh
                elif r2<r: keep_mask &= yy >= r*cellh
        ys,xs=np.where(keep_mask)
        y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
        pad=14
        y0=max(0,y0-pad); x0=max(0,x0-pad); y1=min(H,y1+pad); x1=min(W,x1+pad)
        crop=np.full((y1-y0,x1-x0,3),GREY,dtype=np.uint8)
        sub=np.asarray(im)[y0:y1,x0:x1]
        km=keep_mask[y0:y1,x0:x1]
        dil=ndimage.binary_dilation(km,iterations=2)
        crop[dil]=sub[dil]
        crop[km]=sub[km]
        d=np.sqrt(((crop.astype(np.int16)-bg)**2).sum(axis=2))
        far=~ndimage.binary_dilation(km,iterations=4)
        crop[(d<26)&far]=GREY
        cim=Image.fromarray(crop)
        frac=0.97 if entry["tipo"]=="jefe" else 0.92
        scale=min(1024*frac/cim.width,1024*frac/cim.height)
        nw,nh=max(1,int(cim.width*scale)),max(1,int(cim.height*scale))
        cim=cim.resize((nw,nh),Image.LANCZOS)
        canvas=Image.new("RGB",(1024,1024),GREY)
        canvas.paste(cim,((1024-nw)//2,(1024-nh)//2))
        canvas.save(BASE/entry["archivo"])
        entry["_area"]=int(areas[m])

# piloto 2x2: jefes de Capital/Valle + Cumbres Heladas
piloto=[e for e in catalog if e["tipo"]=="jefe"][:4]
sheet=Image.new("RGB",(1024,1024),GREY)
for i,e in enumerate(piloto):
    t=Image.open(BASE/e["archivo"]).resize((512,512),Image.LANCZOS)
    sheet.paste(t,((i%2)*512,(i//2)*512))
    shutil.copy(BASE/e["archivo"], BASE/"piloto"/Path(e["archivo"]).name)
sheet.save(BASE/"piloto"/"piloto-jefes-2x2.png")

# hoja completa 80: 10 cols x 8 filas (una fila por mapa), thumb 256
full=Image.new("RGB",(2560,2048),GREY)
for i,e in enumerate(catalog):
    t=Image.open(BASE/e["archivo"]).resize((256,256),Image.LANCZOS)
    full.paste(t,((i%10)*256,(i//10)*256))
full.save(BASE/"hoja-completa-80.png")
# hojas fuente renombradas como PNG
for si,sheetname in enumerate(HOJAS):
    Image.open(BASE/"hojas"/sheetname).convert("RGB").save(BASE/"hojas"/f"hoja-{si+1:02d}-5x4.png")

for e in catalog: e.pop("_bbox",None); e.pop("_area",None)
(BASE/"catalogo.json").write_text(json.dumps(catalog,ensure_ascii=False,indent=2),encoding="utf-8")
with open(BASE/"catalogo.csv","w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=["id","nombre","mapa","tipo","nivel_sugerido","archivo"]); w.writeheader()
    for e in catalog: w.writerow({k:e[k] for k in w.fieldnames})

with zipfile.ZipFile(BASE/"dripus-monstruos-80.zip","w",zipfile.ZIP_DEFLATED) as z:
    for e in catalog: z.write(BASE/e["archivo"],e["archivo"])
    for p in ["catalogo.json","catalogo.csv","hoja-completa-80.png","piloto/piloto-jefes-2x2.png"]:
        z.write(BASE/p,p)
print("OK",len(catalog))
