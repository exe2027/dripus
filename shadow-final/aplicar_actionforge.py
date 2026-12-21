import sys, os, numpy as np
sys.path.insert(0, os.path.expanduser('~/workspace/openmu-test/actionforge-piloto'))
from retarget import read_glb, add_animation, write_glb, Rig, sample_clip, qmul, qconj, qnorm, MAP
base=os.path.expanduser('~/workspace/openmu-test/actionforge-piloto')
# target limb dirs (glTF: x, up, front) bind pose arms-down
TDIR={'dripus_hips':(0,1,0),'dripus_torso':(0,1,0),'dripus_head':(0,1,0),
 'dripus_upperarm.L':(0.20,-0.98,0),'dripus_forearm.L':(0.17,-0.99,0),
 'dripus_upperarm.R':(-0.20,-0.98,0),'dripus_forearm.R':(-0.17,-0.99,0),
 'dripus_thigh.L':(0.02,-1,0),'dripus_shin.L':(0,-1,0.05),
 'dripus_thigh.R':(-0.02,-1,0),'dripus_shin.R':(0,-1,0.05)}
CHILD={'pelvis':'spine_03','spine_03':'neck_01','Head':None,'upperarm_l':'lowerarm_l','lowerarm_l':'hand_l',
 'upperarm_r':'lowerarm_r','lowerarm_r':'hand_r','thigh_l':'calf_l','calf_l':'foot_l','thigh_r':'calf_r','calf_r':'foot_r'}
def arc(a,b):
    a=np.array(a,float); a/=np.linalg.norm(a); b=np.array(b,float); b/=np.linalg.norm(b)
    v=np.cross(a,b); w=1+np.dot(a,b)
    if w<1e-6: return np.array([1.,0,0,0])
    q=np.array([v[0],v[1],v[2],w]); return q/np.linalg.norm(q)
def retarget2(tg,tb,src):
    srig,frames,SWQ,SLT,dur=sample_clip(src); trig=Rig(tg,tb); F=len(frames)
    desired={}
    for sname,tname in MAP.items():
        si=srig.idx[sname]; ti=trig.idx[tname]
        delta=qnorm(qmul(SWQ[:,si],qconj(np.tile(srig.rest_world_q[si],(F,1)))))
        ch=CHILD.get(sname)
        if ch and ch in srig.idx:
            sd=srig.rest_world_t[srig.idx[ch]]-srig.rest_world_t[si]
        else: sd=np.array([0.,1,0])
        A=arc(sd,TDIR[tname])
        skin=qnorm(qmul(delta,np.tile(qconj(A),(F,1))))
        desired[ti]=qnorm(qmul(skin,np.tile(trig.rest_world_q[ti],(F,1))))
    TWQ=np.zeros((F,len(trig.names),4)); TLQ={}
    for i in trig.order:
        p=trig.parent.get(i)
        if i in desired:
            TWQ[:,i]=desired[i]
            TLQ[i]=desired[i] if p is None else qnorm(qmul(qconj(TWQ[:,p]),desired[i]))
        else:
            local=np.tile(trig.rest_q[i],(F,1))
            TWQ[:,i]=local if p is None else qnorm(qmul(TWQ[:,p],local))
    # pelvis translation (same as retarget.py)
    si=srig.idx['pelvis']; ti=trig.idx['dripus_hips']
    chain=[]; i=si
    while i is not None: chain.append(i); i=srig.parent.get(i)
    chain=chain[::-1]; acc=np.zeros((F,3))
    for pos,node in enumerate(chain):
        if pos==0: acc=acc+SLT[:,node]
        else:
            pq=SWQ[:,chain[pos-1]]; v=SLT[:,node]
            qv=np.concatenate([v,np.zeros((F,1))],axis=1)
            acc=acc+qmul(qmul(pq,qv),qconj(pq))[:,:3]
    rest_wt=srig.rest_world_t[si]
    ratio=abs(trig.rest_world_t[ti][1])/max(abs(rest_wt[1]),1e-6)
    parent=trig.parent[ti]; delta_w=(acc-rest_wt)*ratio
    pq=np.tile(trig.rest_world_q[parent],(F,1))
    qv=np.concatenate([delta_w,np.zeros((F,1))],axis=1)
    delta_l=qmul(qmul(qconj(pq),qv),pq)[:,:3]
    pelvis_t=np.tile(trig.rest_t[ti],(F,1))+delta_l
    return frames,TLQ,pelvis_t,ti,dur
g,buf=read_glb(os.path.expanduser('~/workspace/openmu-test/shadow-final/shadow_v3_rig.glb'))
g['animations']=[]
for src,name in [('idle_loop','af_idle'),('walk_loop','af_walk'),('sword_regular_combo','af_sword_combo'),
                 ('spell_simple_shoot','af_spell_shoot'),('shield_oneshot','af_shield')]:
    frames,TLQ,pelvis_t,ti,dur=retarget2(g,buf,f'{base}/clips/{src}.glb')
    add_animation(g,buf,name,frames,TLQ,pelvis_t,ti); print(name,round(dur,2),len(frames))
out=os.path.expanduser('~/workspace/openmu-test/shadow-final/shadow_final_actionforge.glb')
write_glb(g,buf,out); print('OK',out,os.path.getsize(out))
