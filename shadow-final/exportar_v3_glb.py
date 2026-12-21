import os, sys, json, struct, io, math
import numpy as np
src=open(os.path.expanduser('~/workspace/openmu-test/piloto-shadow-plantilla-v3/mejorar_v3.py')).read()
cut=src.index('allpts = np.vstack')
g={'__file__':os.path.expanduser('~/workspace/openmu-test/piloto-shadow-plantilla-v3/mejorar_v3.py')}
exec(compile(src[:cut],'mejorar_v3_head','exec'),g)
tris=g['tris_world']; Z=float(g['zmax'])
allpts=np.vstack([t[0] for t in tris]); print('bbox',allpts.min(0),allpts.max(0),'Z',Z,'tris',len(tris))
S=0.01
def conv(p): return np.array([p[0],p[2],-p[1]],float)*S
# bones: name,parent,pos(bmd coords)
B=[('root',None,(0,0,0)),('dripus_hips','root',(0,0,0.52*Z)),('dripus_torso','dripus_hips',(0,0,0.68*Z)),
('dripus_head','dripus_torso',(0,0,0.87*Z)),
('dripus_upperarm.L','dripus_torso',(26,0,0.82*Z)),('dripus_forearm.L','dripus_upperarm.L',(35,0,0.60*Z)),
('dripus_upperarm.R','dripus_torso',(-26,0,0.82*Z)),('dripus_forearm.R','dripus_upperarm.R',(-35,0,0.60*Z)),
('dripus_thigh.L','dripus_hips',(12,0,0.50*Z)),('dripus_shin.L','dripus_thigh.L',(13,0,0.27*Z)),
('dripus_thigh.R','dripus_hips',(-12,0,0.50*Z)),('dripus_shin.R','dripus_thigh.R',(-13,0,0.27*Z))]
bi={n:i for i,(n,_,_) in enumerate(B)}
def weights(p):
    x,y,z=p; ax=abs(x); side='L' if x>=0 else 'R'; zf=z/Z
    # cape/back plates: y>13
    if y>13 and zf<0.88:
        return [(bi['dripus_torso'] if zf>0.62 else bi['dripus_hips'],1.0)]
    if zf>0.855 and ax<30: return [(bi['dripus_head'],1.0)]
    if ax>23 and zf>0.745: return [(bi['dripus_torso'],1.0)]  # hombreras con torso
    if ax>23 and zf>0.34:  # arms+hands
        if zf>0.66: return [(bi[f'dripus_upperarm.{side}'],1.0)]
        if zf<0.56: return [(bi[f'dripus_forearm.{side}'],1.0)]
        t=(zf-0.56)/0.10; return [(bi[f'dripus_forearm.{side}'],1-t),(bi[f'dripus_upperarm.{side}'],t)]
    if zf<0.545 and ax>3.5 and y<13:  # legs (faldon center ax small -> hips)
        # faldon plates: z .30-.545, y front very negative or side; keep hips if zf>0.40 and (y<-9 or ax>20)
        if zf>0.40 and (y<-9 or ax>20): return [(bi['dripus_hips'],1.0)]
        if zf>0.33: return [(bi[f'dripus_thigh.{side}'],1.0)]
        if zf<0.23: return [(bi[f'dripus_shin.{side}'],1.0)]
        t=(zf-0.23)/0.10; return [(bi[f'dripus_shin.{side}'],1-t),(bi[f'dripus_thigh.{side}'],t)]
    if zf>0.60: return [(bi['dripus_torso'],1.0)]
    return [(bi['dripus_hips'],1.0)]
# group by texture
from collections import OrderedDict
groups=OrderedDict()
for pts,uvs,nrm,tex in tris: groups.setdefault(id(tex),(tex,[]))[1].append((pts,uvs))
buf=bytearray(); views=[]; accs=[]; images=[]; textures=[]; materials=[]; meshes=[]
def add_view(data):
    while len(buf)%4: buf.append(0)
    off=len(buf); buf.extend(data); views.append({'buffer':0,'byteOffset':off,'byteLength':len(data)}); return len(views)-1
def add_acc(arr,typ,ctype=5126):
    arr=np.asarray(arr); raw=arr.tobytes(); v=add_view(raw)
    a={'bufferView':v,'componentType':ctype,'count':len(arr),'type':typ}
    if ctype==5126 and arr.ndim>1: a['min']=arr.min(0).tolist(); a['max']=arr.max(0).tolist()
    accs.append(a); return len(accs)-1
for tex,items in groups.values():
    bio=io.BytesIO(); tex.convert('RGB').save(bio,'PNG')
    iv=add_view(bio.getvalue()); images.append({'bufferView':iv,'mimeType':'image/png'})
    textures.append({'source':len(images)-1})
    materials.append({'pbrMetallicRoughness':{'baseColorTexture':{'index':len(textures)-1},'metallicFactor':0.15,'roughnessFactor':0.75},'doubleSided':True})
    P=[];UV=[];N=[];J=[];W=[]
    for pts,uvs in items:
        cp=np.array([conv(p) for p in pts],np.float32)
        n=np.cross(cp[1]-cp[0],cp[2]-cp[0]); ln=np.linalg.norm(n); n=n/ln if ln>0 else np.array([0,0,1],float)
        for k in range(3):
            P.append(cp[k]); UV.append(uvs[k]); N.append(n)
            w=weights(pts[k]); jj=[0,0,0,0]; ww=[0.,0,0,0]
            for i,(b,wt) in enumerate(w[:4]): jj[i]=b; ww[i]=wt
            J.append(jj); W.append(ww)
    prim={'attributes':{'POSITION':add_acc(np.array(P,np.float32),'VEC3'),'NORMAL':add_acc(np.array(N,np.float32),'VEC3'),
      'TEXCOORD_0':add_acc(np.array(UV,np.float32),'VEC2'),'JOINTS_0':add_acc(np.array(J,np.uint8),'VEC4',5121),
      'WEIGHTS_0':add_acc(np.array(W,np.float32),'VEC4')},'material':len(materials)-1}
    meshes.append({'primitives':[prim]})
# nodes: bones first (mesh nodes after), joints = bone indices
nodes=[]
for name,parent,pos in B:
    ppos=dict((n,p) for n,_,p in B)[parent] if parent else (0,0,0)
    local=conv(np.array(pos,float)-np.array(ppos,float))
    nodes.append({'name':name,'translation':local.tolist(),'children':[]})
for i,(name,parent,pos) in enumerate(B):
    if parent: nodes[bi[parent]]['children'].append(i)
mesh_nodes=[]
for i in range(len(meshes)):
    mesh_nodes.append(len(nodes)); nodes.append({'name':f'pieza_{i}','mesh':i,'skin':0})
# inverse bind: translation -world pos
ibm=[]
for name,parent,pos in B:
    w=conv(np.array(pos,float)); m=np.eye(4,dtype=np.float32); m[:3,3]=-w; ibm.append(m.T.copy())  # column-major flatten via transpose
ibm_acc=add_acc(np.array([m.flatten() for m in ibm],np.float32),'MAT4')
gltf={'asset':{'version':'2.0','generator':'Dripus v3 export'},'scene':0,
 'scenes':[{'nodes':[0]+mesh_nodes}],'nodes':nodes,'meshes':meshes,'materials':materials,
 'images':images,'textures':textures,'bufferViews':views,'accessors':accs,
 'skins':[{'joints':list(range(len(B))),'inverseBindMatrices':ibm_acc,'skeleton':0}],
 'buffers':[{'byteLength':len(buf)}]}
out=os.path.expanduser('~/workspace/openmu-test/shadow-final/shadow_v3_rig.glb')
js=json.dumps(gltf,separators=(',',':')).encode()
while len(js)%4: js+=b' '
while len(buf)%4: buf.append(0)
with open(out,'wb') as f:
    f.write(struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(buf)))
    f.write(struct.pack('<II',len(js),0x4E4F534A)); f.write(js)
    f.write(struct.pack('<II',len(buf),0x004E4942)); f.write(buf)
print('OK',out,os.path.getsize(out),'meshes',len(meshes))
