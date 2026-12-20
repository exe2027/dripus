#!/usr/bin/env python3
"""Repintado propio herrero: oscurecer, quitar blancos, grime, brasa en delantal."""
import numpy as np
from PIL import Image, ImageFilter
SRC='/home/hatch/workspace/openmu-test/npc-mazat-piloto/modelo/textura-original.png'
OUT='/home/hatch/workspace/openmu-test/npc-mazat-piloto/modelo/textura-repintada.png'
im=Image.open(SRC).convert('RGB'); a=np.asarray(im).astype(np.float32)/255.0
h,w,_=a.shape; rng=np.random.default_rng(20)
# blancos de fondo fusionados -> cuero/madera oscura con ruido
white=(a.min(2)>0.78)|((a.min(2)>0.60)&((a.max(2)-a.min(2))<0.12)&(np.arange(h)[:,None]>h*0.55))
noise=rng.random((h//16+1,w//16+1)).astype(np.float32)
noise=np.asarray(Image.fromarray((noise*255).astype(np.uint8)).resize((w,h),Image.BILINEAR)).astype(np.float32)/255
dark=np.stack([0.10+0.08*noise,0.07+0.05*noise,0.05+0.03*noise],2)
a[white]=dark[white]
# camisa clara desaturada -> oscurecer (no quemar a blanco en cliente)
lum=a.mean(2); sat=a.max(2)-a.min(2)
shirt=(lum>0.52)&(sat<0.28)
a[shirt]*=0.70
# curva oscura + contraste, tinte calido fragua / sombras azuladas
a=np.clip((a-0.5)*1.14+0.47,0,1)**1.12
a[...,0]*=1.05; a[...,1]*=0.99; a[...,2]*=0.92
shadow=(1-lum)[...,None]
a=a*(1-0.10*shadow)+np.array([0.015,0.02,0.035])*shadow
# grime moteado suave
grime=np.asarray(Image.fromarray((rng.random((h//8+1,w//8+1))*255).astype(np.uint8)).resize((w,h),Image.BILINEAR)).astype(np.float32)/255
a*= (0.88+0.20*grime)[...,None]
# brasa sutil en emblema del delantal (centro torso)
yy,xx=np.mgrid[0:h,0:w]
mask=np.exp(-(((xx-w*0.50)/(w*0.055))**2+((yy-h*0.345)/(h*0.035))**2))
a[...,0]=np.clip(a[...,0]+mask*0.16,0,1); a[...,1]=np.clip(a[...,1]+mask*0.045,0,1)
out=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(2,85,2))
out.save(OUT); print(OUT,out.size,'blancos_reemplazados',int(white.sum()))
