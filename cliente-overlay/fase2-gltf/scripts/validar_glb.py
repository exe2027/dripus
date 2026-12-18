import json,struct,sys
import numpy as np
sys.path.insert(0,'/home/hatch/workspace/openmu-test/fase2-gltf/scripts')
from adapt_glb import load_glb, acc, quat_m
from bmd import parse_bmd
path,bmdpath=sys.argv[1],sys.argv[2]
g,buf=load_glb(path); bmd=parse_bmd(bmdpath)
parent={}
for i,n in enumerate(g['nodes']):
 for c in n.get('children',[]): parent[c]=i
joints=g['skins'][0]['joints']
names=[g['nodes'][j]['name'] for j in joints]
assert len(names)==len(set(names)), 'nombres duplicados'
for i,bone in enumerate(bmd['bones']):
 assert bone['name'] in names, f"falta {bone['name']}"
print('huesos BMD presentes:',len(bmd['bones']),'joints totales',len(joints))
# mundo rest estilo loader: base GltfToMu para raices sin padre joint, mu_root da identidad
G2M=np.eye(4); G2M[:3,:3]=[[1,0,0],[0,0,-1],[0,1,0]]
world={}
def W(j):
 if j in world: return world[j]
 n=g['nodes'][j]; M=np.eye(4)
 M[:3,:3]=quat_m(n.get('rotation',[0,0,0,1])); M[:3,3]=n.get('translation',[0,0,0])
 p=parent.get(j)
 if p in joints: M=W(p)@M
 elif p is not None: # padre no-joint (mu_root): base = G2M * rot padre
  A=np.eye(4); A[:3,:3]=quat_m(g['nodes'][p].get('rotation',[0,0,0,1])); A[:3,3]=g['nodes'][p].get('translation',[0,0,0])
  M=G2M@A@M
 else: M=G2M@M
 world[j]=M; return M
ibm=acc(g,buf,g['skins'][0]['inverseBindMatrices'])
allpts=[]
for m in g['meshes']:
 for pr in m['primitives']:
  pos=acc(g,buf,pr['attributes']['POSITION']); jt=acc(g,buf,pr['attributes']['JOINTS_0']).astype(int); wt=acc(g,buf,pr['attributes']['WEIGHTS_0'])
  out=np.zeros_like(pos)
  for k in range(4):
   for ji,j in enumerate(joints):
    mask=jt[:,k]==ji
    if mask.any():
     M=W(j)@ibm[ji].reshape(4,4).T
     out[mask]+=(pos[mask]@M[:3,:3].T+M[:3,3])*wt[mask,k:k+1]
  allpts.append(out)
pts=np.vstack(allpts)
print('bounds MU rest min',np.round(pts.min(0),1),'max',np.round(pts.max(0),1))
print('altura z',round(pts[:,2].max()-pts[:,2].min(),1))
for a in g['animations']:
 ts=[acc(g,buf,s['input']).max() for s in a['samplers']]
 print('clip',a['name'],'canales',len(a['channels']),'duracion',round(max(ts),2))
