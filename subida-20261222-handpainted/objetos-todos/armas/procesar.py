import json,csv,os,re,zipfile
from PIL import Image,ImageDraw
BASE='/home/hatch/workspace/openmu-test/objetos-todos/armas'
items=json.load(open('/tmp/items.json'))
NOUN={'Shadow Knight':'Blade','Dark Sage':'Staff','Elf Huntress':'Bow','Ice Knight':'Frostblade','Viking':'Axe','Orc Brute':'Claws','Witch':'Scepter'}
TIPO={'Shadow Knight':'espada','Dark Sage':'báculo','Elf Huntress':'arco','Ice Knight':'espada de hielo','Viking':'hacha','Orc Brute':'garras/puños','Witch':'cetro'}
def normalize(im):
    im=im.convert('RGB')
    w,h=im.size
    seeds=[(0,0),(w-1,0),(0,h-1),(w-1,h-1),(w//2,0),(w//2,h-1),(0,h//2),(w-1,h//2),(3,3),(w-4,3),(3,h-4),(w-4,h-4)]
    for s in seeds:
        try: ImageDraw.floodfill(im,s,(128,128,128),thresh=14)
        except Exception: pass
    return im
# prompt lines per sheet
sheet_prompts={}
for sh in range(1,10):
    txt=open(f'{BASE}/prompts/hoja-{sh:02d}.txt').read()
    hdr,rest=txt.split(':\n',1)
    lines={}
    for ln in rest.strip().split('\n'):
        m=re.match(r'(\d+)\.\s*(.*)',ln)
        if m: lines[int(m.group(1))]=m.group(2)
    sheet_prompts[sh]=(hdr+':',lines)
rows=[]; stats=[]
for idx,s in enumerate(items):
    sh=idx//16+1; cell=idx%16; cx,cy=cell%4,cell//4
    sheet=Image.open(f'{BASE}/hojas/hoja-{sh:02d}.webp').convert('RGB')
    c=sheet.crop((cx*512,cy*512,cx*512+512,cy*512+512))
    c=normalize(c).resize((1024,1024),Image.LANCZOS)
    c=normalize(c)
    out=f"{BASE}/imagenes/{s['id']}-arma.png"; c.save(out,optimize=True)
    hdr,lines=sheet_prompts[sh]
    base=re.sub(r'\s+Set$','',s['nombre_dripus'])
    nombre=f"{base} {NOUN[s['clase_dripus']]}"
    rows.append({'id':s['id'],'nombre_arma':nombre,'clase':s['clase_dripus'],'tipo_arma':TIPO[s['clase_dripus']],
      'set_origen':s['nombre_dripus'],'paleta':s['paleta_derivada'],'imagen':f"imagenes/{s['id']}-arma.png",
      'hoja':sh,'celda':cell+1,'prompt':hdr+' '+lines.get(cell+1,'')})
# pilot 2x2
pilot_ids=['viking-01','shadow-knight-01','elf-huntress-01','dark-sage-01']
ps=Image.open(f'{BASE}/hojas/piloto-2x2.webp').convert('RGB')
for i,pid in enumerate(pilot_ids):
    c=ps.crop(((i%2)*1024,(i//2)*1024,(i%2)*1024+1024,(i//2)*1024+1024))
    normalize(c).save(f'{BASE}/piloto/{pid}-arma.png',optimize=True)
# catalogs
json.dump({'total':len(rows),'armas':rows},open(f'{BASE}/catalogo.json','w'),ensure_ascii=False,indent=1)
with open(f'{BASE}/catalogo.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
# contact sheet 14x10
cols,rowsn,th,lab=14,10,170,20
sheet=Image.new('RGB',(cols*th,rowsn*(th+lab)),(30,30,30)); d=ImageDraw.Draw(sheet)
for i,r in enumerate(rows):
    im=Image.open(f"{BASE}/{r['imagen']}").resize((th,th))
    x,y=(i%cols)*th,(i//cols)*(th+lab); sheet.paste(im,(x,y))
    d.text((x+3,y+th+4),r['id'],fill=(255,255,255))
sheet.save(f'{BASE}/hoja-completa-140.jpg',quality=85)
# validation
import collections
bad=[]; corner_bad=[]; edge_touch=[]; cover=[]
for r in rows:
    p=f"{BASE}/{r['imagen']}"
    try:
        im=Image.open(p); im.verify()
        im=Image.open(p).convert('RGB')
        assert im.size==(1024,1024), im.size
    except Exception as e:
        bad.append((r['id'],str(e))); continue
    corners=[im.getpixel(q) for q in [(0,0),(1023,0),(0,1023),(1023,1023)]]
    if any(c!=(128,128,128) for c in corners): corner_bad.append((r['id'],corners))
    px=im.load(); border=0
    for x in range(1024):
        for y in (0,1023):
            if px[x,y]!=(128,128,128): border+=1
    for y in range(1024):
        for x in (0,1023):
            if px[x,y]!=(128,128,128): border+=1
    if border>20: edge_touch.append((r['id'],border))
    small=im.resize((128,128)); sp=list(small.getdata())
    cover.append(sum(1 for c in sp if abs(c[0]-128)+abs(c[1]-128)+abs(c[2]-128)>45)/len(sp))
print('total',len(rows),'corruptos',bad)
print('esquinas_no_128',corner_bad)
print('borde_tocado>20px',edge_touch)
print('cobertura_no_gris min/med/max %.3f %.3f %.3f'%(min(cover),sorted(cover)[70],max(cover)))
print('por clase',collections.Counter(r['clase'] for r in rows))
json.dump({'corruptos':bad,'esquinas_no_128':corner_bad,'borde_tocado':edge_touch,
 'cobertura_min':min(cover),'cobertura_mediana':sorted(cover)[70],'cobertura_max':max(cover)},
 open('/tmp/validacion-armas.json','w'),ensure_ascii=False,indent=1)
# zip
with zipfile.ZipFile(f'{BASE}/dripus-armas-140.zip','w',zipfile.ZIP_DEFLATED) as z:
    for r in rows: z.write(f"{BASE}/{r['imagen']}",r['imagen'])
    z.write(f'{BASE}/catalogo.json','catalogo.json'); z.write(f'{BASE}/catalogo.csv','catalogo.csv')
print('zip MB',round(os.path.getsize(f'{BASE}/dripus-armas-140.zip')/1e6,1))
