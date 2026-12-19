"""Refs media-generation-<slug>-*.webp -> <slug>/input-gray.png + textura.png"""
import glob, os
import numpy as np
from PIL import Image
from scipy import ndimage
B=os.path.expanduser('~/workspace/openmu-test/hibrido-monstruos')
SLUGS=['golem_piedra','golem_lava','caballero_esqueleto','arquero_esqueleto','orco_guerrero','goblin','trol','ogro','minotauro','hombre_lobo','vampiro','dragon_joven','arana_gigante','escorpion_gigante','slime','murcielago_gigante','herrero','mercader','guardia','sacerdote']
def fg_mask(im):
    a=np.array(im).astype(int); border=np.concatenate([a[0],a[-1],a[:,0],a[:,-1]])
    med=np.median(border,0); val,sat=a.mean(2),a.max(2)-a.min(2)
    bg_like=(sat<22)&(np.abs(val-med.mean())<52)
    lab,_=ndimage.label(bg_like)
    bl=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    fg=~np.isin(lab,list(bl))
    lab2,n2=ndimage.label(fg)
    if n2:
        sizes=ndimage.sum(fg,lab2,range(1,n2+1))
        keep=np.where(sizes>=max(200,0.003*sizes.max()))[0]+1
        fg=np.isin(lab2,keep)
    return ndimage.binary_closing(fg,iterations=2)
for slug in SLUGS:
    refs=sorted(glob.glob(f'{B}/referencias/{slug}.webp'),key=os.path.getmtime)
    if not refs: print('FALTA',slug); continue
    out=f'{B}/{slug}'; os.makedirs(out,exist_ok=True)
    im=Image.open(refs[-1]).convert('RGB'); fg=fg_mask(im)
    rows=np.where(fg.any(1))[0]; cols=np.where(fg.any(0))[0]
    x0,x1,y0,y1=cols.min(),cols.max(),rows.min(),rows.max()
    comp=np.full_like(np.array(im),128); keep=ndimage.binary_dilation(fg,iterations=1)
    comp[keep]=np.array(im)[keep]
    subj=Image.fromarray(comp).crop((x0,y0,x1+1,y1+1)); subj.thumbnail((942,942),Image.LANCZOS)
    canvas=Image.new('RGB',(1024,1024),(128,128,128))
    canvas.paste(subj,((1024-subj.width)//2,(1024-subj.height)//2)); canvas.save(f'{out}/input-gray.png')
    m=6; tx0,ty0=max(0,x0-m),max(0,y0-m); tx1,ty1=min(im.width,x1+m),min(im.height,y1+m)
    tex=np.array(im.crop((tx0,ty0,tx1,ty1))).copy(); tex[~keep[ty0:ty1,tx0:tx1]]=(16,18,24)
    Image.fromarray(tex).save(f'{out}/textura.png')
    print(slug,'bbox',x1-x0,y1-y0,'aspect',round((x1-x0)/max(y1-y0,1),2))
print('PREP OK')
