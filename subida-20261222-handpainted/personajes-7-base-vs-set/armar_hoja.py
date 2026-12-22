from PIL import Image, ImageDraw, ImageFont
import os
base_dir=os.path.expanduser('~/workspace/openmu-test/personajes-7-base-vs-set')
def font(sz):
    for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        if os.path.exists(p): return ImageFont.truetype(p,sz)
    return ImageFont.load_default()
labels=['Shadow Knight','Dark Sage','Elf Huntress','Ice Knight','Viking','Orc Brute','Witch']
fila_b=Image.open(f'{base_dir}/renders/fila-base.png').convert('RGB')
fila_s=Image.open(f'{base_dir}/renders/fila-set.png').convert('RGB')
W=fila_b.width; label_h=54; title_h=70
H=title_h+label_h+fila_b.height+label_h+fila_s.height+20
sheet=Image.new('RGB',(W,H),(18,18,24)); d=ImageDraw.Draw(sheet)
d.text((30,14),'7 PERSONAJES — SIN SET (ropa base)  /  CON SET',font=font(38),fill=(240,210,140))
y=title_h
for fila,tag in [(fila_b,'SIN SET — ropa base'),(fila_s,'CON SET — piloto 01 de cada clase')]:
    d.rectangle([0,y,W,y+label_h],fill=(35,30,45))
    d.text((30,y+10),tag,font=font(30),fill=(255,255,255))
    sheet.paste(fila,(0,y+label_h))
    for i,lab in enumerate(labels):
        cx=int((i+0.5)*W/7); tw=d.textlength(lab,font=font(26))
        d.rectangle([cx-tw/2-8,y+label_h+fila.height-40,cx+tw/2+8,y+label_h+fila.height-4],fill=(18,18,24))
        d.text((cx-tw/2,y+label_h+fila.height-36),lab,font=font(26),fill=(240,220,170))
    y+=label_h+fila.height
sheet.save(f'{base_dir}/hoja-7-base-vs-set.jpg',quality=90)
print(sheet.size)
