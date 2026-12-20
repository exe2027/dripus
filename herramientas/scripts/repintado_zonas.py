#!/usr/bin/env python3
"""Repintado por zonas de la textura baseColor de un GLB propio.
Zonas por color: acero oscuro / dorado / rubi / cuero. Genera mascaras
(importables en Material Maker / ArmorPaint) y un GLB repintado.
Sin IA, sin assets ajenos: solo recolorea pixeles existentes."""
import json,struct,sys,io,os
import numpy as np
from PIL import Image, ImageFilter
src,outdir=sys.argv[1],sys.argv[2]; os.makedirs(outdir,exist_ok=True)
d=open(src,'rb').read(); assert d[:4]==b'glTF'
jl,=struct.unpack_from('<I',d,12); gltf=json.loads(d[20:20+jl])
off=20+jl; bl,=struct.unpack_from('<I',d,off); binchunk=d[off+8:off+8+bl]
img=gltf['images'][0]; bv=gltf['bufferViews'][img['bufferView']]
raw=binchunk[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']]
tex=Image.open(io.BytesIO(raw)).convert('RGB'); tex.save(f'{outdir}/basecolor_original.png')
a=np.asarray(tex).astype(np.float32)/255; r,g,b=a[...,0],a[...,1],a[...,2]
mx=a.max(2); mn=a.min(2); sat=np.where(mx>0,(mx-mn)/np.maximum(mx,1e-6),0)
zonas={
 'rubi':  (r>0.25)&(r>g*1.8)&(r>b*1.8),
 'dorado':(r>0.35)&(g>0.22)&(b<r*0.65)&(sat>0.35),
 'acero': (sat<0.35)&(mx>=0.12),
 'oscuro':(mx<0.12),
}
zonas['dorado']&=~zonas['rubi']; zonas['acero']&=~(zonas['rubi']|zonas['dorado'])
# paleta Dripus Shadow: acero azulado, dorado vivo, rubi saturado, oscuro violaceo
out=a.copy()
def tint(mask,target,keep=0.55):
    lum=(0.299*r+0.587*g+0.114*b)[...,None]
    t=np.array(target,dtype=np.float32)
    out[mask]=(lum[mask]*keep+t*(1-keep)*np.maximum(lum[mask],0.25)/0.5)
tint(zonas['acero'],(0.35,0.42,0.55)); tint(zonas['dorado'],(0.85,0.58,0.18))
tint(zonas['rubi'],(0.95,0.05,0.12),keep=0.25); tint(zonas['oscuro'],(0.10,0.07,0.16))
rep=Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8))
rep.save(f'{outdir}/basecolor_repintado_zonas.png')
stats={}
for k,m in zonas.items():
    Image.fromarray((m*255).astype(np.uint8)).save(f'{outdir}/mascara_{k}.png')
    stats[k]=round(float(m.mean())*100,2)
json.dump({"textura":tex.size,"zonas_pct":stats},open(f'{outdir}/zonas.json','w'),indent=1)
# reinyectar textura repintada en GLB nuevo (reconstruye chunk binario)
buf=io.BytesIO(); rep.save(buf,format='PNG'); png=buf.getvalue()
newbin=bytearray(binchunk); 
# append al final y apuntar bufferView ahi (el viejo queda huerfano, prune lo limpia)
while len(newbin)%4: newbin.append(0)
gltf['bufferViews'][img['bufferView']]={'buffer':0,'byteOffset':len(newbin),'byteLength':len(png)}
newbin+=png
while len(newbin)%4: newbin.append(0)
gltf['buffers'][0]['byteLength']=len(newbin); img['mimeType']='image/png'
js=json.dumps(gltf).encode(); js+=b' '*((4-len(js)%4)%4)
glb=b'glTF'+struct.pack('<II',2,12+8+len(js)+8+len(newbin))+struct.pack('<I',len(js))+b'JSON'+js+struct.pack('<I',len(newbin))+b'BIN\x00'+bytes(newbin)
open(f'{outdir}/casco_repintado_zonas.glb','wb').write(glb)
print(stats, tex.size, len(glb))
