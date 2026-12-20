#!/usr/bin/env python3
"""GLB final: quita yunque/tronco, textura repintada; renders software con skinning idle/walk."""
import struct, json, io, math
import numpy as np
from PIL import Image
BASE='/home/hatch/workspace/openmu-test/npc-mazat-piloto'
SRC='/home/hatch/workspace/openmu-test/hibrido-monstruos/herrero/glb/herrero.glb'
OUT=f'{BASE}/modelo/herrero-repintado.glb'
def load(p):
    d=open(p,'rb').read(); n=struct.unpack('<I',d[12:16])[0]
    j=json.loads(d[20:20+n]); off=20+n; bl=struct.unpack('<I',d[off:off+4])[0]
    return j, d[off+8:off+8+bl]
DT={5126:'f4',5123:'u2',5125:'u4',5121:'u1'}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def acc(j,buf,i):
    a=j['accessors'][i]; bv=j['bufferViews'][a['bufferView']]
    o=bv.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(buf,dtype='<'+DT[a['componentType']],count=a['count']*NC[a['type']],offset=o).reshape(a['count'],NC[a['type']]).copy()
j,buf=load(SRC); prim=j['meshes'][0]['primitives'][0]
pos=acc(j,buf,prim['attributes']['POSITION']).astype(np.float64)
idx=acc(j,buf,prim['indices']).reshape(-1,3).astype(np.int64)
cent=pos[idx].mean(1)
keep=~((cent[:,0]>0.34)&(cent[:,1]<0.88))
print('caras',len(idx),'quitadas_yunque',int((~keep).sum()),'quedan',int(keep.sum()))
new_idx=idx[keep].astype('<u4').tobytes()
tex=open(f'{BASE}/modelo/textura-repintada.png','rb').read()
# reconstruir buffer sustituyendo indices e imagen
img_bv=j['images'][0]['bufferView']; idx_bv=j['accessors'][prim['indices']]['bufferView']
newbuf=bytearray()
for i,bv in enumerate(j['bufferViews']):
    while len(newbuf)%4: newbuf.append(0)
    data=new_idx if i==idx_bv else tex if i==img_bv else buf[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']]
    bv['byteOffset']=len(newbuf); bv['byteLength']=len(data); newbuf+=data
j['accessors'][prim['indices']]['count']=int(keep.sum()*3)
j['buffers'][0]['byteLength']=len(newbuf)
jb=json.dumps(j).encode(); jb+=b' '*((4-len(jb)%4)%4)
while len(newbuf)%4: newbuf.append(0)
with open(OUT,'wb') as f:
    f.write(struct.pack('<III',0x46546C67,2,12+8+len(jb)+8+len(newbuf)))
    f.write(struct.pack('<II',len(jb),0x4E4F534A)); f.write(jb)
    f.write(struct.pack('<II',len(newbuf),0x004E4942)); f.write(newbuf)
print('GLB',OUT,len(newbuf))

# --- renders software ---
j,buf=load(OUT); prim=j['meshes'][0]['primitives'][0]
pos=acc(j,buf,prim['attributes']['POSITION']).astype(np.float64)
nrm=acc(j,buf,prim['attributes']['NORMAL']).astype(np.float64)
uv=acc(j,buf,prim['attributes']['TEXCOORD_0']).astype(np.float64)
joints=acc(j,buf,prim['attributes']['JOINTS_0']).astype(int)
weights=acc(j,buf,prim['attributes']['WEIGHTS_0']).astype(np.float64)
idx=acc(j,buf,prim['indices']).reshape(-1,3).astype(int)
ibm=acc(j,buf,j['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
teximg=np.asarray(Image.open(io.BytesIO(tex)).convert('RGB')).astype(np.float64)/255
parent={}
for i,n in enumerate(j['nodes']):
    for c in n.get('children',[]): parent[c]=i
def quat_m(q):
    x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def sample(anim_name,frac):
    anim=[a for a in j['animations'] if a['name']==anim_name][0]
    local={}
    for i,n in enumerate(j['nodes']):
        local[i]=(np.array(n.get('translation',[0,0,0]),float),np.array(n.get('rotation',[0,0,0,1]),float),np.array(n.get('scale',[1,1,1]),float))
    for ch in anim['channels']:
        s=anim['samplers'][ch['sampler']]
        times=acc(j,buf,s['input']).reshape(-1); vals=acc(j,buf,s['output']).astype(np.float64)
        t=times[0]+frac*(times[-1]-times[0]); k=np.searchsorted(times,t)-1; k=max(0,min(k,len(times)-2))
        f=0 if times[k+1]==times[k] else (t-times[k])/(times[k+1]-times[k])
        v=vals[k]*(1-f)+vals[k+1]*f
        node=ch['target']['node']; tr,ro,sc=local[node]
        if ch['target']['path']=='translation': tr=v
        elif ch['target']['path']=='rotation': ro=v/np.linalg.norm(v)
        else: sc=v
        local[node]=(tr,ro,sc)
    glob={}
    def G(i):
        if i in glob: return glob[i]
        tr,ro,sc=local[i]; m=np.eye(4); m[:3,:3]=quat_m(ro)@np.diag(sc); m[:3,3]=tr
        if i in parent: m=G(parent[i])@m
        glob[i]=m; return m
    jm=np.array([G(node)@ibm[k] for k,node in enumerate(j['skins'][0]['joints'])])
    p=np.zeros_like(pos); nn=np.zeros_like(nrm)
    ph=np.c_[pos,np.ones(len(pos))]
    for k in range(4):
        w=weights[:,k][:,None]; m=jm[joints[:,k]]
        p+=w*np.einsum('nij,nj->ni',m,ph)[:,:3]
        nn+=w*np.einsum('nij,nj->ni',m[:,:3,:3],nrm)
    nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
    return p,nn
def render(name,p,nn,view,center,scale,W=560,H=700):
    # view: (eje_horizontal, signo, eje_profundidad) profundidad mayor = mas cerca
    ax,sgn,dep=view
    X=sgn*p[:,ax]; Y=p[:,1]; D=p[:,dep]*(1 if dep==2 else sgn)
    sx=(X-center[0])*scale+W/2; sy=H/2-(Y-center[1])*scale
    img=np.tile(np.array([0.03,0.04,0.07]),(H,W,1)); zb=np.full((H,W),-1e9)
    light=np.array([0.5,0.6,0.8]); light/=np.linalg.norm(light)
    # luz en espacio vista aprox: usar normal transformada igual que posicion
    nv=np.zeros_like(nn); nv[:,0]=sgn*nn[:,ax]; nv[:,1]=nn[:,1]; nv[:,2]=nn[:,dep]*(1 if dep==2 else sgn)
    shade=np.clip(0.42+0.75*np.maximum(nv@light,0),0.25,1.12)
    th,tw,_=teximg.shape
    order=np.argsort(D[idx].mean(1))  # lejos primero
    for ti in order:
        tri=idx[ti]; xs=sx[tri]; ys=sy[tri]
        x0,x1=max(0,int(xs.min())),min(W-1,int(xs.max())+1)
        y0,y1=max(0,int(ys.min())),min(H-1,int(ys.max())+1)
        if x1<x0 or y1<y0: continue
        gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
        den=(ys[1]-ys[2])*(xs[0]-xs[2])+(xs[2]-xs[1])*(ys[0]-ys[2])
        if abs(den)<1e-9: continue
        a=((ys[1]-ys[2])*(gx-xs[2])+(xs[2]-xs[1])*(gy-ys[2]))/den
        b=((ys[2]-ys[0])*(gx-xs[2])+(xs[0]-xs[2])*(gy-ys[2]))/den
        c=1-a-b; m=(a>=0)&(b>=0)&(c>=0)
        if not m.any(): continue
        depth=a*D[tri[0]]+b*D[tri[1]]+c*D[tri[2]]
        sub_z=zb[y0:y1+1,x0:x1+1]; m&=depth>sub_z
        if not m.any(): continue
        u=a*uv[tri[0],0]+b*uv[tri[1],0]+c*uv[tri[2],0]
        v=a*uv[tri[0],1]+b*uv[tri[1],1]+c*uv[tri[2],1]
        tx=np.clip((u*(tw-1)).astype(int),0,tw-1); ty=np.clip((v*(th-1)).astype(int),0,th-1)
        sh=a*shade[tri[0]]+b*shade[tri[1]]+c*shade[tri[2]]
        col=teximg[ty,tx]*sh[...,None]
        sub=img[y0:y1+1,x0:x1+1]; sub[m]=col[m]; sub_z[m]=depth[m]
    Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8)).save(f'{BASE}/capturas/{name}.png')
    print('RENDER',name)
p_idle,n_idle=sample('idle',0.25); p_walk,n_walk=sample('walk',0.35)
print('idle bbox',p_idle.min(0),p_idle.max(0),'walk desp x/z',p_walk[:,0].mean()-p_idle[:,0].mean(),p_walk[:,2].mean()-p_idle[:,2].mean())
render('01-frente-idle',p_idle,n_idle,(0,1,2),(0,1.2),265)
render('02-perfil',p_idle,n_idle,(2,1,0),(0,1.2),265)
render('03-espalda',p_idle,n_idle,(0,-1,2),(0,1.2),265)
render('04-rostro',p_idle,n_idle,(0,1,2),(0,2.05),900)
render('05-manos',p_idle,n_idle,(0,1,2),(0,1.0),620)
render('06-pantalon-botas',p_idle,n_idle,(0,1,2),(0,0.42),560)
render('07-frente-walk',p_walk,n_walk,(0,1,2),(0,1.2),265)
print('FIN')
